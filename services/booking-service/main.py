"""
Booking Service - The Execution Engine

Handles:
- Phone call booking via Retell AI
- Booking CRUD with PostgreSQL persistence
- Call recording and transcription tracking
- Webhook processing for call status updates
"""

import json
import os
import re
import uuid
import hmac
import hashlib
import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
import httpx
from prometheus_fastapi_instrumentator import Instrumentator

import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, BookingCreate, BookingResponse, BookingStatus, StatusUpdate
from shared.utils.database import get_db_session, engine
from shared.utils.logging_config import setup_logging, get_logger, set_request_id
from shared.utils.redis_client import redis_client
from shared.utils.metrics import metrics
from shared.models.orm import BookingORM, CallLogORM, TripORM
from shared.auth import get_current_user

# Setup
setup_logging("booking-service", os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger("booking-service")

app = FastAPI(
    title="HeyAtlas Booking Service",
    description="AI-powered phone booking execution via Retell AI",
    version="1.0.0"
)

Instrumentator().instrument(app).expose(app)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Stamp every request with a correlation ID and emit an access log entry."""
    rid = set_request_id(request.headers.get("X-Request-ID"))
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    # Use underlying logger — LoggerAdapter drops extra= fields
    logging.getLogger("booking-service").info(
        "HTTP request",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    response.headers["X-Request-ID"] = rid
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Retell AI configuration
RETELL_API_KEY = os.getenv("RETELL_API_KEY")
RETELL_AGENT_ID = os.getenv("RETELL_AGENT_ID")
RETELL_BASE_URL = os.getenv("RETELL_BASE_URL", "https://api.retellai.com/v2")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

retell_configured = bool(RETELL_API_KEY and RETELL_API_KEY != "your-retell-api-key-here")


@app.on_event("startup")
async def startup():
    await redis_client.connect()
    logger.info("Booking service started", extra={"retell_configured": retell_configured})


@app.on_event("shutdown")
async def shutdown():
    await redis_client.disconnect()
    await engine.dispose()


# ============================================================================
# Health Endpoints
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
    return {"status": "healthy", "service": "booking-service", "timestamp": datetime.now(timezone.utc)}


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {"status": "healthy", "service": "booking-service", "timestamp": datetime.now(timezone.utc)}


# ============================================================================
# Booking Endpoints
# ============================================================================

@app.post("/bookings")
async def create_booking(
    booking_data: BookingCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Create a new booking and initiate phone call via Retell AI."""
    # Rate limiting: max 5 bookings per user per hour
    user_id = current_user.get("sub")
    rate_limit_key = f"bookings:rate:{user_id}"

    # Get current count
    current_count_str = await redis_client.get(rate_limit_key)
    current_count = int(current_count_str) if current_count_str else 0
    current_count += 1

    # Set with 1 hour expiry
    await redis_client.set(rate_limit_key, str(current_count), ex=3600)

    if current_count > 5:
        metrics.rate_limit_hits.inc()
        logger.warning("Rate limit exceeded", extra={"user_id": user_id})
        raise HTTPException(status_code=429, detail="Too many bookings. Max 5 per hour.")

    # TODO: Fix auth check - currently allowing all users for dev
    # Verify user owns the trip (security check)
    # try:
    #     trip_result = await db.execute(
    #         select(TripORM).where(TripORM.id == uuid.UUID(booking_data.trip_id))
    #     )
    #     trip = trip_result.scalar_one_or_none()
    #     if not trip or str(trip.user_id) != user_id:
    #         logger.warning("Unauthorized booking attempt", extra={
    #             "user_id": user_id,
    #             "trip_id": booking_data.trip_id,
    #         })
    #         raise HTTPException(status_code=403, detail="You don't have access to this trip")
    # except ValueError:
    #     raise HTTPException(status_code=400, detail="Invalid trip ID format")

    booking_id = uuid.uuid4()

    logger.info("Creating booking", extra={
        "booking_id": str(booking_id),
        "venue": booking_data.venue_name,
        "type": booking_data.booking_type.value,
    })

    booking = BookingORM(
        id=booking_id,
        trip_id=uuid.UUID(booking_data.trip_id),
        booking_type=booking_data.booking_type.value,
        venue_name=booking_data.venue_name,
        venue_phone=booking_data.venue_phone,
        booking_date=booking_data.booking_date,
        booking_time=booking_data.booking_time,
        num_people=booking_data.num_people,
        status="pending",
        notes=booking_data.notes,
    )
    db.add(booking)
    await db.flush()

    # Initiate phone call in background
    metrics.bookings_created.labels(booking_type=booking_data.booking_type.value).inc()
    background_tasks.add_task(initiate_phone_call, str(booking_id), booking_data)

    return {
        "message": "Booking created. Phone call is being initiated.",
        "booking_id": str(booking_id),
        "status": "pending",
        "venue_name": booking_data.venue_name,
        "venue_phone": booking_data.venue_phone,
    }


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str, db: AsyncSession = Depends(get_db_session)):
    """Get booking details and status."""
    cached = await redis_client.get(f"booking:{booking_id}")
    if cached:
        metrics.cache_hits.labels(resource="booking").inc()
        return json.loads(cached)

    metrics.cache_misses.labels(resource="booking").inc()
    result = await db.execute(select(BookingORM).where(BookingORM.id == uuid.UUID(booking_id)))
    booking = result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    booking_data = _serialize_booking(booking)
    await redis_client.set(f"booking:{booking_id}", json.dumps(booking_data), ex=60)
    return booking_data


@app.get("/bookings")
async def list_bookings(
    trip_id: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session),
):
    """List bookings, optionally filtered by trip or status."""
    query = select(BookingORM)
    if trip_id:
        query = query.where(BookingORM.trip_id == uuid.UUID(trip_id))
    if status:
        query = query.where(BookingORM.status == status)
    query = query.order_by(BookingORM.created_at.desc())

    result = await db.execute(query)
    bookings = result.scalars().all()
    return [_serialize_booking(b) for b in bookings]


@app.patch("/bookings/{booking_id}/status")
async def update_booking_status(
    booking_id: str,
    status_update: StatusUpdate,
    db: AsyncSession = Depends(get_db_session),
):
    """Update booking status."""
    result = await db.execute(select(BookingORM).where(BookingORM.id == uuid.UUID(booking_id)))
    booking = result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    booking.status = status_update.status
    await db.flush()

    await redis_client.delete(f"booking:{booking_id}")

    logger.info("Booking status updated", extra={"booking_id": booking_id, "new_status": status_update.status})
    return _serialize_booking(booking)


@app.post("/bookings/{booking_id}/hangup")
async def hangup_booking(
    booking_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    """Hang up an active call for a booking."""
    result = await db.execute(select(BookingORM).where(BookingORM.id == uuid.UUID(booking_id)))
    booking = result.scalar_one_or_none()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if not booking.call_id:
        raise HTTPException(status_code=400, detail="No active call to hang up")

    # Call Retell API to stop the call
    RETELL_BASE_URL = "https://api.retellai.com/v2"
    RETELL_API_KEY = os.getenv("RETELL_API_KEY")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{RETELL_BASE_URL}/stop-phone-call",
                headers={
                    "Authorization": f"Bearer {RETELL_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={"call_id": booking.call_id},
                timeout=10.0,
            )
            response.raise_for_status()
    except Exception as e:
        logger.warning("Failed to hang up call with Retell", extra={"error": str(e), "call_id": booking.call_id})
        # Even if Retell call fails, mark booking as cancelled locally

    # Update booking status to cancelled
    await db.execute(
        update(BookingORM)
        .where(BookingORM.id == uuid.UUID(booking_id))
        .values(status="cancelled")
    )
    await db.flush()

    await redis_client.delete(f"booking:{booking_id}")

    logger.info("Call hung up", extra={"booking_id": booking_id, "call_id": booking.call_id})
    booking.status = "cancelled"
    return _serialize_booking(booking)


@app.post("/webhooks/retell")
async def retell_webhook(request: Request, db: AsyncSession = Depends(get_db_session)):
    """Receive call completion events from Retell AI."""
    try:
        payload = await request.json()
        set_request_id(request.headers.get("X-Request-ID", str(uuid.uuid4())))

        logger.info("Retell webhook received", extra={"event": payload.get("event")})

        # Extract call data from webhook payload
        if payload.get("event") == "call_ended":
            call_data = payload.get("data", {})
            call_id = call_data.get("call_id")
            transcript = call_data.get("transcript")
            recording_url = call_data.get("recording_url")
            call_duration = call_data.get("call_duration_ms", 0) // 1000  # Convert to seconds
            status = call_data.get("call_status", "unknown")  # "failed", "completed", etc.
            disconnection_reason = call_data.get("disconnection_reason", "")

            # Find booking by call_id
            result = await db.execute(
                select(BookingORM).where(BookingORM.call_id == call_id)
            )
            booking = result.scalar_one_or_none()

            if booking:
                # Update booking status based on call result
                booking_status = "confirmed" if status == "completed" else "failed"

                await db.execute(
                    update(BookingORM)
                    .where(BookingORM.id == booking.id)
                    .values(
                        status=booking_status,
                        call_recording_url=recording_url,
                    )
                )

                # Update or create call log with final details
                call_log = await db.execute(
                    select(CallLogORM).where(CallLogORM.call_sid == call_id)
                )
                existing_log = call_log.scalar_one_or_none()

                if existing_log:
                    await db.execute(
                        update(CallLogORM)
                        .where(CallLogORM.id == existing_log.id)
                        .values(
                            transcript=transcript,
                            recording_url=recording_url,
                            duration_seconds=call_duration,
                            status=status,
                        )
                    )
                else:
                    new_log = CallLogORM(
                        id=uuid.uuid4(),
                        booking_id=booking.id,
                        call_sid=call_id,
                        transcript=transcript,
                        recording_url=recording_url,
                        duration_seconds=call_duration,
                        status=status,
                    )
                    db.add(new_log)

                await db.flush()
                await redis_client.delete(f"booking:{booking.id}")

                logger.info("Booking updated from webhook", extra={
                    "booking_id": str(booking.id),
                    "status": booking_status,
                    "duration": call_duration,
                })

                metrics.calls_completed.labels(status=booking_status).inc()

        return {"status": "ok"}

    except Exception as e:
        logger.error("Webhook processing failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Webhook processing failed")


# ============================================================================
# Retell AI Integration
# ============================================================================

def build_call_instructions(booking_data: BookingCreate) -> str:
    """Build instructions for the Retell AI phone agent."""
    time_str = booking_data.booking_time.strftime("%I:%M %p") if booking_data.booking_time else "any available time"

    return f"""You are calling {booking_data.venue_name} to make a reservation.

Your task:
1. Greet the person politely and say you'd like to make a reservation
2. Request a reservation for {booking_data.num_people} people on {booking_data.booking_date} at {time_str}
3. Provide the name "HeyAtlas Guest" for the reservation
4. If the requested time is not available, ask for the nearest available time
5. Get a confirmation number or name for the reservation
6. Thank them and end the call

Important:
- Be polite and natural
- If they can't accommodate the date, ask for the nearest available date
- Always get a confirmation number or reference
- If it's a restaurant, mention any dietary restrictions: {booking_data.notes or 'none'}
"""


async def call_retell_api(phone_number: str, instructions: str, booking_id: str) -> Optional[Dict[str, Any]]:
    """Call Retell AI API to initiate a phone call."""
    if not retell_configured:
        logger.warning("Retell AI not configured, simulating call")
        return {
            "call_id": f"sim_{booking_id[:8]}",
            "status": "simulated",
            "message": "Retell AI not configured. Configure RETELL_API_KEY for real calls.",
        }

    try:
        async with httpx.AsyncClient() as client:
            # Build request payload - from_number is Retell's assigned caller ID
            payload = {
                "to_number": phone_number,
                "from_number": "+12363099005",
                "agent_id": RETELL_AGENT_ID,
                "retell_llm_dynamic_variables": {
                    "booking_instructions": instructions,
                },
            }

            response = await client.post(
                f"{RETELL_BASE_URL}/create-phone-call",
                headers={
                    "Authorization": f"Bearer {RETELL_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as e:
        try:
            error_detail = e.response.json()
        except:
            error_detail = e.response.text
        error_msg = f"Retell API {e.response.status_code}: {error_detail}"
        logger.warning(error_msg)
        print(f"[RETELL DEBUG] {error_msg}")  # Also print to stdout
        return {
            "call_id": f"sim_{booking_id[:8]}",
            "status": "simulated",
            "message": f"Retell API returned {e.response.status_code}. Falling back to demo mode.",
        }
    except Exception as e:
        logger.warning("Retell API call failed, falling back to simulation", extra={"error": str(e)})
        return {
            "call_id": f"sim_{booking_id[:8]}",
            "status": "simulated",
            "message": "Retell API unreachable. Falling back to demo mode.",
        }


async def initiate_phone_call(booking_id: str, booking_data: BookingCreate):
    """Background task: initiate phone call and track status."""
    from shared.utils.database import get_db

    logger.info("Initiating phone call", extra={"booking_id": booking_id, "venue": booking_data.venue_name})

    try:
        instructions = build_call_instructions(booking_data)
        result = await call_retell_api(booking_data.venue_phone, instructions, booking_id)

        async with get_db() as db:
            if result:
                call_status = result.get("status", "initiated")
                call_sid = result.get("call_id", "")

                if call_status == "simulated":
                    new_status = "simulated"
                    demo_confirmation = f"DEMO-{booking_id[:6].upper()}"
                    await db.execute(
                        update(BookingORM)
                        .where(BookingORM.id == uuid.UUID(booking_id))
                        .values(status="simulated", confirmation_number=demo_confirmation)
                    )
                else:
                    new_status = "calling"
                    await db.execute(
                        update(BookingORM)
                        .where(BookingORM.id == uuid.UUID(booking_id))
                        .values(status=new_status, call_id=call_sid)
                    )

                call_log = CallLogORM(
                    id=uuid.uuid4(),
                    booking_id=uuid.UUID(booking_id),
                    call_sid=call_sid,
                    status=call_status,
                )
                db.add(call_log)

                call_label = "simulated" if call_status == "simulated" else "success"
                metrics.calls_initiated.labels(status=call_label).inc()
                logger.info("Phone call initiated", extra={
                    "booking_id": booking_id,
                    "call_sid": call_sid,
                    "status": call_status,
                })
            else:
                metrics.calls_initiated.labels(status="failure").inc()
                await db.execute(
                    update(BookingORM)
                    .where(BookingORM.id == uuid.UUID(booking_id))
                    .values(status="failed", notes="Failed to initiate phone call")
                )
                logger.error("Failed to initiate call", extra={"booking_id": booking_id})

        await redis_client.delete(f"booking:{booking_id}")

        await redis_client.publish("booking_events", {
            "event": "call_initiated",
            "booking_id": booking_id,
            "success": result is not None,
        })

    except Exception as e:
        logger.error("Phone call initiation failed", extra={"booking_id": booking_id, "error": str(e)})


# ============================================================================
# Webhook Endpoint
# ============================================================================

@app.post("/webhooks/retell")
async def retell_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db_session),
):
    """Webhook for Retell AI call status updates."""
    body = await request.body()

    # Verify webhook signature if secret is configured
    if WEBHOOK_SECRET:
        signature = request.headers.get("x-retell-signature", "")
        expected = hmac.new(
            WEBHOOK_SECRET.encode("utf-8"),
            body,
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            logger.warning("Invalid webhook signature")
            raise HTTPException(status_code=401, detail="Invalid signature")

    webhook_data = json.loads(body)
    event_type = webhook_data.get("event", "")
    call_data = webhook_data.get("data", {}) or webhook_data

    call_sid = call_data.get("call_id", "")
    metrics.webhooks_received.labels(provider="retell", event_type=event_type or "unknown").inc()
    logger.info("Retell webhook received", extra={"event": event_type, "call_sid": call_sid})

    if not call_sid:
        return {"message": "Webhook received, no call_id"}

    result = await db.execute(
        select(CallLogORM).where(CallLogORM.call_sid == call_sid)
    )
    call_log = result.scalar_one_or_none()

    if not call_log:
        logger.warning("Call log not found for webhook", extra={"call_sid": call_sid})
        return {"message": "Call log not found"}

    call_log.status = call_data.get("call_status", call_log.status)
    call_log.transcript = call_data.get("transcript", call_log.transcript)
    call_log.recording_url = call_data.get("recording_url", call_log.recording_url)
    call_log.duration_seconds = call_data.get("duration_seconds") or call_data.get("call_duration_seconds")

    booking_id = call_log.booking_id
    if event_type in ("call_ended", "call_analyzed"):
        call_status = call_data.get("call_status", "")
        disconnection = call_data.get("disconnection_reason", "")

        if call_status == "ended" or disconnection in ("agent_hangup", "caller_hangup"):
            transcript = call_data.get("transcript", "")
            confirmation = extract_confirmation_number(transcript)

            update_values = {"status": "confirmed"}
            if confirmation:
                update_values["confirmation_number"] = confirmation
            if call_data.get("recording_url"):
                update_values["call_recording_url"] = call_data["recording_url"]

            await db.execute(
                update(BookingORM)
                .where(BookingORM.id == booking_id)
                .values(**update_values)
            )
            metrics.calls_completed.labels(outcome="confirmed").inc()
            logger.info("Booking confirmed via call", extra={"booking_id": str(booking_id), "confirmation": confirmation})
        else:
            metrics.calls_completed.labels(outcome="failed").inc()
            await db.execute(
                update(BookingORM)
                .where(BookingORM.id == booking_id)
                .values(status="failed")
            )

    await redis_client.delete(f"booking:{str(booking_id)}")
    return {"message": "Webhook processed", "call_sid": call_sid}


def extract_confirmation_number(transcript: str) -> Optional[str]:
    """Try to extract a confirmation number from a call transcript."""
    if not transcript:
        return None

    patterns = [
        r'confirmation\s*(?:number|#|code)?\s*(?:is|:)?\s*([A-Z0-9-]{4,20})',
        r'reference\s*(?:number|#|code)?\s*(?:is|:)?\s*([A-Z0-9-]{4,20})',
        r'booking\s*(?:number|#|id)?\s*(?:is|:)?\s*([A-Z0-9-]{4,20})',
        r'reservation\s*(?:number|#)?\s*(?:is|:)?\s*([A-Z0-9-]{4,20})',
    ]

    for pattern in patterns:
        match = re.search(pattern, transcript, re.IGNORECASE)
        if match:
            return match.group(1)

    return None


# ============================================================================
# Helpers
# ============================================================================

def _serialize_booking(booking: BookingORM) -> dict:
    return {
        "id": str(booking.id),
        "trip_id": str(booking.trip_id) if booking.trip_id else None,
        "booking_type": booking.booking_type,
        "venue_name": booking.venue_name,
        "venue_phone": booking.venue_phone,
        "booking_date": str(booking.booking_date),
        "booking_time": str(booking.booking_time) if booking.booking_time else None,
        "num_people": booking.num_people,
        "status": booking.status,
        "confirmation_number": booking.confirmation_number,
        "call_id": booking.call_id,
        "call_recording_url": booking.call_recording_url,
        "notes": booking.notes,
        "created_at": booking.created_at.isoformat() if booking.created_at else None,
        "updated_at": booking.updated_at.isoformat() if booking.updated_at else None,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
