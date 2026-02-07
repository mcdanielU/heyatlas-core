"""
Booking Service - The Execution Engine

Handles:
- Phone call booking via Retell AI
- Booking status tracking
- Call recording and transcription
- Confirmation management
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from datetime import datetime
from typing import Dict, Any, Optional
import os
import uuid

# Import shared models
import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, BookingCreate, Booking, BookingStatus

app = FastAPI(
    title="HeyAtlas Booking Service",
    description="AI-powered phone booking execution",
    version="0.1.0"
)

# Retell AI configuration
RETELL_API_KEY = os.getenv("RETELL_API_KEY")
RETELL_BASE_URL = "https://api.retellai.com/v1"

# In-memory storage for MVP (replace with DB later)
bookings_db: Dict[str, Dict[str, Any]] = {}


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - Booking Service status."""
    return {
        "status": "healthy",
        "service": "booking-service",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "booking-service",
        "timestamp": datetime.utcnow()
    }


@app.post("/bookings")
async def create_booking(booking_data: BookingCreate, background_tasks: BackgroundTasks):
    """
    Create a new booking and initiate phone call via Retell AI.
    
    Flow:
    1. Validate booking data
    2. Create booking record
    3. Initiate phone call with Retell AI (async)
    4. Return booking with status 'pending'
    """
    booking_id = str(uuid.uuid4())
    
    # Create booking object
    booking = {
        "id": booking_id,
        "trip_id": str(booking_data.trip_id),
        "booking_type": booking_data.booking_type,
        "venue_name": booking_data.venue_name,
        "venue_phone": booking_data.venue_phone,
        "booking_date": str(booking_data.booking_date),
        "booking_time": str(booking_data.booking_time) if booking_data.booking_time else None,
        "num_people": booking_data.num_people,
        "status": "pending",
        "confirmation_number": None,
        "call_recording_url": None,
        "notes": booking_data.notes,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    # Store booking
    bookings_db[booking_id] = booking
    
    # Initiate phone call in background (will implement Retell AI integration next)
    # background_tasks.add_task(initiate_phone_call, booking_id, booking_data)
    
    return {
        "message": "Booking created successfully",
        "booking_id": booking_id,
        "status": "pending",
        "note": "Phone call execution with Retell AI coming in next phase"
    }


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    """Get booking details and status."""
    if booking_id not in bookings_db:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return bookings_db[booking_id]


@app.get("/bookings")
async def list_bookings(trip_id: Optional[str] = None, status: Optional[str] = None):
    """List all bookings, optionally filtered by trip or status."""
    bookings = list(bookings_db.values())
    
    if trip_id:
        bookings = [b for b in bookings if b["trip_id"] == trip_id]
    
    if status:
        bookings = [b for b in bookings if b["status"] == status]
    
    return bookings


@app.patch("/bookings/{booking_id}/status")
async def update_booking_status(booking_id: str, status: str):
    """Update booking status (for testing/webhooks)."""
    if booking_id not in bookings_db:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    bookings_db[booking_id]["status"] = status
    bookings_db[booking_id]["updated_at"] = datetime.utcnow().isoformat()
    
    return bookings_db[booking_id]


# ============================================================================
# Retell AI Integration (Coming Next)
# ============================================================================

async def initiate_phone_call(booking_id: str, booking_data: BookingCreate):
    """
    Initiate phone call using Retell AI.
    
    This function will:
    1. Build call instructions for AI agent
    2. Call Retell AI API to initiate call
    3. Track call status
    4. Update booking with results
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


def build_call_instructions(booking_data: BookingCreate) -> str:
    """
    Build instructions for Retell AI agent.
    
    Example:
    "You are calling {venue_name} to make a reservation for {num_people} people
    on {date} at {time}. Confirm the booking and get a confirmation number."
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


async def call_retell_api(phone_number: str, instructions: str) -> Dict[str, Any]:
    """
    Call Retell AI API to initiate phone call.
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


@app.post("/webhooks/retell")
async def retell_webhook(webhook_data: Dict[str, Any]):
    """
    Webhook endpoint for Retell AI callbacks.
    
    Retell AI will call this when:
    - Call is initiated
    - Call is in progress
    - Call is completed
    - Call failed
    
    TO BE IMPLEMENTED in Phase 2.
    """
    return {"message": "Webhook received"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
