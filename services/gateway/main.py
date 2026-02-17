"""
API Gateway - Entry point for all HeyAtlas requests.

Handles:
- Request routing to appropriate services
- JWT Authentication (signup/login)
- Rate limiting
- Health checks
"""

import os
import uuid
import logging
import time
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from prometheus_fastapi_instrumentator import Instrumentator

import sys
sys.path.append('/app/../..')
from shared.models import (
    HealthResponse, ErrorResponse, UserCreate, UserLogin,
    TokenResponse, UserResponse
)
from shared.utils.database import get_db_session, engine
from shared.utils.logging_config import setup_logging, get_logger, set_request_id, get_request_id
from shared.utils.redis_client import redis_client
from shared.utils.metrics import metrics
from shared.models.orm import UserORM
from shared.auth import (
    create_access_token, get_current_user,
    get_password_hash, verify_password
)

# Setup
setup_logging("api-gateway", os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger("api-gateway")

app = FastAPI(
    title="HeyAtlas API Gateway",
    description="Entry point for HeyAtlas travel planning and booking",
    version="1.0.0"
)

# Auto-instrument all HTTP endpoints → exposes /metrics for Prometheus
Instrumentator().instrument(app).expose(app)

# CORS
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
TRIP_SERVICE_URL = os.getenv("TRIP_SERVICE_URL", "http://localhost:8001")
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:8002")

# Simple in-memory rate limiter
_rate_limit_store: dict = {}
RATE_LIMIT_REQUESTS = 60  # per minute
RATE_LIMIT_WINDOW = 60  # seconds


# ============================================================================
# Middleware
# ============================================================================

@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Stamp every request with a correlation ID and emit an access log entry."""
    rid = set_request_id(request.headers.get("X-Request-ID"))
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    # Use underlying logger — LoggerAdapter drops extra= fields
    logging.getLogger("api-gateway").info(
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


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Simple rate limiting based on client IP."""
    client_ip = request.client.host if request.client else "unknown"
    now = datetime.now(timezone.utc).timestamp()
    key = f"rl:{client_ip}"

    # Clean old entries
    if key in _rate_limit_store:
        _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < RATE_LIMIT_WINDOW]
    else:
        _rate_limit_store[key] = []

    if len(_rate_limit_store[key]) >= RATE_LIMIT_REQUESTS:
        metrics.rate_limit_hits.inc()
        logger.warning("Rate limit exceeded", extra={"client_ip": client_ip})
        return JSONResponse(
            status_code=429,
            content={"error": "Too many requests", "detail": "Rate limit exceeded. Try again later."},
        )

    _rate_limit_store[key].append(now)

    response = await call_next(request)

    # Add rate limit headers
    remaining = RATE_LIMIT_REQUESTS - len(_rate_limit_store.get(key, []))
    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT_REQUESTS)
    response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))

    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    start = datetime.now(timezone.utc)
    response = await call_next(request)
    duration = (datetime.now(timezone.utc) - start).total_seconds()

    logger.info("Request", extra={
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_s": round(duration, 3),
    })
    return response


@app.on_event("startup")
async def startup():
    await redis_client.connect()
    logger.info("API Gateway started")


@app.on_event("shutdown")
async def shutdown():
    await redis_client.disconnect()
    await engine.dispose()


# ============================================================================
# Health Endpoints
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
    return {"status": "healthy", "service": "api-gateway", "timestamp": datetime.now(timezone.utc)}


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {"status": "healthy", "service": "api-gateway", "timestamp": datetime.now(timezone.utc)}


@app.get("/health/all")
async def health_check_all():
    """Check health of all services."""
    services = {"gateway": "healthy", "trip-service": "unknown", "booking-service": "unknown"}

    async with httpx.AsyncClient() as client:
        for svc, url in [("trip-service", TRIP_SERVICE_URL), ("booking-service", BOOKING_SERVICE_URL)]:
            try:
                response = await client.get(f"{url}/health", timeout=3.0)
                services[svc] = "healthy" if response.status_code == 200 else "unhealthy"
            except Exception as e:
                services[svc] = f"error: {type(e).__name__}"

    overall = "healthy" if all(v == "healthy" for v in services.values()) else "degraded"
    return {"status": overall, "services": services, "timestamp": datetime.now(timezone.utc).isoformat()}


# ============================================================================
# Auth Endpoints
# ============================================================================

@app.post("/auth/signup")
async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db_session)):
    """Register a new user."""
    result = await db.execute(select(UserORM).where(UserORM.email == user_data.email))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = UserORM(
        id=uuid.uuid4(),
        email=user_data.email,
        name=user_data.name,
        password_hash=get_password_hash(user_data.password),
    )
    db.add(user)
    await db.flush()

    token = create_access_token({"sub": str(user.id), "email": user.email})

    metrics.user_signups.inc()
    logger.info("User registered", extra={"user_id": str(user.id), "email": user.email})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "created_at": user.created_at.isoformat() if user.created_at else datetime.now(timezone.utc).isoformat(),
            "updated_at": user.updated_at.isoformat() if user.updated_at else datetime.now(timezone.utc).isoformat(),
        },
    }


@app.post("/auth/login")
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db_session)):
    """Authenticate user and return JWT token."""
    result = await db.execute(select(UserORM).where(UserORM.email == credentials.email))
    user = result.scalar_one_or_none()

    if not user or not user.password_hash or not verify_password(credentials.password, user.password_hash):
        metrics.auth_failures.labels(reason="invalid_credentials").inc()
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(user.id), "email": user.email})

    metrics.user_logins.inc()
    logger.info("User logged in", extra={"user_id": str(user.id)})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        },
    }


@app.get("/auth/me")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get current authenticated user profile."""
    result = await db.execute(select(UserORM).where(UserORM.id == uuid.UUID(current_user["user_id"])))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.name,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None,
    }


# ============================================================================
# Trip Proxy Endpoints
# ============================================================================

async def _forward_headers(request: Request) -> dict:
    """Forward auth + correlation headers to downstream services."""
    headers = {}
    auth = request.headers.get("authorization")
    if auth:
        headers["Authorization"] = auth
    # Propagate request ID so downstream logs share the same trace
    rid = request.headers.get("X-Request-ID") or get_request_id()
    if rid:
        headers["X-Request-ID"] = rid
    return headers


@app.post("/trips")
async def create_trip(request: Request):
    """Proxy to Trip Service."""
    try:
        body = await request.json()
        headers = await _forward_headers(request)
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{TRIP_SERVICE_URL}/trips",
                json=body,
                headers=headers,
                timeout=30.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="trip-service").inc()
        logger.error("Trip service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Trip service unavailable")


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str, request: Request):
    """Proxy to Trip Service."""
    try:
        headers = await _forward_headers(request)
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{TRIP_SERVICE_URL}/trips/{trip_id}",
                headers=headers,
                timeout=10.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="trip-service").inc()
        logger.error("Trip service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Trip service unavailable")


@app.get("/trips")
async def list_trips(request: Request, user_id: Optional[str] = None, status: Optional[str] = None):
    """Proxy to Trip Service."""
    try:
        headers = await _forward_headers(request)
        params = {}
        if user_id:
            params["user_id"] = user_id
        if status:
            params["status"] = status
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{TRIP_SERVICE_URL}/trips",
                params=params,
                headers=headers,
                timeout=10.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="trip-service").inc()
        logger.error("Trip service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Trip service unavailable")


@app.delete("/trips/{trip_id}")
async def delete_trip(trip_id: str, request: Request):
    """Proxy to Trip Service."""
    try:
        headers = await _forward_headers(request)
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{TRIP_SERVICE_URL}/trips/{trip_id}",
                headers=headers,
                timeout=10.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="trip-service").inc()
        logger.error("Trip service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Trip service unavailable")


# ============================================================================
# Booking Proxy Endpoints
# ============================================================================

@app.post("/bookings")
async def create_booking(request: Request):
    """Proxy to Booking Service."""
    try:
        body = await request.json()
        headers = await _forward_headers(request)
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BOOKING_SERVICE_URL}/bookings",
                json=body,
                headers=headers,
                timeout=30.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="booking-service").inc()
        logger.error("Booking service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Booking service unavailable")


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str, request: Request):
    """Proxy to Booking Service."""
    try:
        headers = await _forward_headers(request)
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{BOOKING_SERVICE_URL}/bookings/{booking_id}",
                headers=headers,
                timeout=10.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="booking-service").inc()
        logger.error("Booking service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Booking service unavailable")


@app.get("/bookings")
async def list_bookings(
    request: Request,
    trip_id: Optional[str] = None,
    status: Optional[str] = None,
):
    """Proxy to Booking Service."""
    try:
        headers = await _forward_headers(request)
        params = {}
        if trip_id:
            params["trip_id"] = trip_id
        if status:
            params["status"] = status
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{BOOKING_SERVICE_URL}/bookings",
                params=params,
                headers=headers,
                timeout=10.0,
            )
            if response.status_code >= 400:
                return JSONResponse(status_code=response.status_code, content=response.json())
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="booking-service").inc()
        logger.error("Booking service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Booking service unavailable")


@app.post("/bookings/{booking_id}/hangup")
async def hangup_booking(booking_id: str, request: Request):
    """Hang up an active call for a booking."""
    set_request_id(request.headers.get("X-Request-ID", str(uuid.uuid4())))
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BOOKING_SERVICE_URL}/bookings/{booking_id}/hangup",
                headers={"X-Request-ID": get_request_id()},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="booking-service").inc()
        logger.error("Booking service error", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Booking service unavailable")


@app.post("/webhooks/retell")
async def retell_webhook(request: Request):
    """Forward Retell AI webhooks to booking service."""
    set_request_id(request.headers.get("X-Request-ID", str(uuid.uuid4())))
    try:
        body = await request.json()
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BOOKING_SERVICE_URL}/webhooks/retell",
                json=body,
                headers={"X-Request-ID": get_request_id()},
                timeout=30.0,
            )
            response.raise_for_status()
            metrics.webhooks_received.inc()
            return response.json()
    except httpx.HTTPError as e:
        metrics.downstream_errors.labels(target_service="booking-service").inc()
        logger.error("Webhook forwarding failed", extra={"error": str(e)})
        raise HTTPException(status_code=502, detail="Booking service unavailable")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
