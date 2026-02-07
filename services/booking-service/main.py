"""
Booking Service - The Execution Engine
Handles phone calls via Retell AI to book restaurants and activities
"""

from fastapi import FastAPI, HTTPException, Request
from datetime import datetime
from typing import Dict, Any, Optional
import os
import uuid
import httpx

import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse

app = FastAPI(
    title="HeyAtlas Booking Service",
    description="AI-powered phone booking via Retell AI",
    version="0.1.0"
)

# In-memory storage for MVP
bookings_db: Dict[str, Dict[str, Any]] = {}

RETELL_API_KEY = os.getenv("RETELL_API_KEY")
RETELL_AGENT_ID = os.getenv("RETELL_AGENT_ID")
RETELL_BASE_URL = "https://api.retellai.com"


@app.get("/", response_model=HealthResponse)
async def root():
    return {
        "status": "healthy",
        "service": "booking-service",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "service": "booking-service",
        "timestamp": datetime.utcnow()
    }


@app.post("/bookings")
async def create_booking(request: Request):
    """
    Create a new booking and initiate phone call via Retell AI.
    """
    booking_data = await request.json()
    booking_id = str(uuid.uuid4())
    
    # Create booking record
    booking = {
        "id": booking_id,
        "trip_id": booking_data.get("trip_id", "manual-booking"),
        "venue_name": booking_data.get("venue_name"),
        "venue_phone": booking_data.get("venue_phone"),
        "venue_type": booking_data.get("venue_type", "restaurant"),
        "booking_date": booking_data.get("booking_date"),
        "booking_time": booking_data.get("booking_time"),
        "party_size": booking_data.get("party_size"),
        "customer_name": booking_data.get("customer_name", "HeyAtlas Customer"),
        "customer_phone": booking_data.get("customer_phone", "+1-555-0100"),
        "status": "initiating_call",
        "call_id": None,
        "confirmation_number": None,
        "call_recording_url": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    bookings_db[booking_id] = booking
    
    # Initiate phone call via Retell AI
    try:
        print(f"📞 Initiating call to {booking['venue_name']} at {booking['venue_phone']}")
        
        call_result = await initiate_retell_call(booking)
        
        # Update booking with call info
        bookings_db[booking_id]["call_id"] = call_result.get("call_id")
        bookings_db[booking_id]["status"] = "call_in_progress"
        bookings_db[booking_id]["updated_at"] = datetime.utcnow().isoformat()
        
        print(f"✅ Call initiated! Call ID: {call_result.get('call_id')}")
        
    except Exception as e:
        print(f"❌ Error initiating call: {str(e)}")
        bookings_db[booking_id]["status"] = "call_failed"
        bookings_db[booking_id]["error"] = str(e)
    
    return bookings_db[booking_id]


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    """Get booking status by ID."""
    if booking_id not in bookings_db:
        raise HTTPException(status_code=404, detail="Booking not found")
    return bookings_db[booking_id]


@app.get("/bookings")
async def list_bookings(trip_id: Optional[str] = None):
    """List all bookings, optionally filtered by trip."""
    if trip_id:
        return [b for b in bookings_db.values() if b.get("trip_id") == trip_id]
    return list(bookings_db.values())


@app.post("/webhooks/retell")
async def retell_webhook(request: Request):
    """
    Webhook endpoint for Retell AI call status updates.
    
    Retell will POST here when:
    - Call starts
    - Call ends
    - Booking is confirmed
    - Issues occur
    """
    payload = await request.json()
    
    print(f"🔔 Retell webhook received: {payload.get('event')}")
    
    event = payload.get("event")
    call_id = payload.get("call_id")
    
    # Find booking by call_id
    booking = None
    for b in bookings_db.values():
        if b.get("call_id") == call_id:
            booking = b
            break
    
    if not booking:
        print(f"⚠️ No booking found for call_id: {call_id}")
        return {"status": "ok"}
    
    # Update booking based on event
    if event == "call_started":
        booking["status"] = "call_in_progress"
        print(f"📞 Call started for {booking['venue_name']}")
        
    elif event == "call_ended":
        # Extract booking details from call transcript
        call_data = payload.get("call", {})
        transcript = call_data.get("transcript", "")
        
        # Check if booking was successful
        if "confirmation" in transcript.lower() or "booked" in transcript.lower():
            booking["status"] = "confirmed"
            booking["confirmation_number"] = extract_confirmation_number(transcript)
        else:
            booking["status"] = "failed"
        
        booking["call_recording_url"] = call_data.get("recording_url")
        booking["call_transcript"] = transcript
        print(f"✅ Call ended for {booking['venue_name']} - Status: {booking['status']}")
    
    booking["updated_at"] = datetime.utcnow().isoformat()
    
    return {"status": "ok"}


# ============================================================================
# Retell AI Integration
# ============================================================================

async def initiate_retell_call(booking: Dict[str, Any]) -> Dict[str, Any]:
    """
    Initiate a phone call via Retell AI.
    
    Returns:
        {"call_id": "...", "status": "..."}
    """
    
    if not RETELL_API_KEY or not RETELL_AGENT_ID:
        raise Exception("Retell API key or Agent ID not configured")
    
    # Build call instructions
    call_instructions = build_call_instructions(booking)
    
    # Make API call to Retell
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{RETELL_BASE_URL}/v2/create-phone-call",
            headers={
                "Authorization": f"Bearer {RETELL_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "agent_id": RETELL_AGENT_ID,
                "to_number": booking["venue_phone"],
                "from_number": None,  # Retell provides a number
                "metadata": {
                    "booking_id": booking["id"],
                    "venue_name": booking["venue_name"],
                    "booking_date": booking["booking_date"],
                    "booking_time": booking["booking_time"],
                    "party_size": booking["party_size"],
                    "customer_name": booking["customer_name"],
                    "customer_phone": booking["customer_phone"]
                },
                "dynamic_variables": [
                    {
                        "name": "customer_name",
                        "value": booking["customer_name"]
                    },
                    {
                        "name": "party_size",
                        "value": str(booking["party_size"])
                    },
                    {
                        "name": "date",
                        "value": booking["booking_date"]
                    },
                    {
                        "name": "time",
                        "value": booking["booking_time"]
                    },
                    {
                        "name": "customer_phone",
                        "value": booking["customer_phone"]
                    }
                ]
            }
        )
        
        if response.status_code != 201:
            raise Exception(f"Retell API error: {response.text}")
        
        result = response.json()
        return {
            "call_id": result.get("call_id"),
            "status": result.get("status")
        }


def build_call_instructions(booking: Dict[str, Any]) -> str:
    """Build natural language instructions for the AI agent."""
    
    return f"""
You are calling {booking['venue_name']} to make a reservation.

CUSTOMER DETAILS:
- Name: {booking['customer_name']}
- Party size: {booking['party_size']} people
- Date: {booking['booking_date']}
- Time: {booking['booking_time']}
- Callback number: {booking['customer_phone']}

YOUR SCRIPT:
1. Greet: "Hello, I'm calling to make a reservation on behalf of {booking['customer_name']}."
2. Request: "I'd like to book a table for {booking['party_size']} people on {booking['booking_date']} at {booking['booking_time']}."
3. If available: Get confirmation number
4. If NOT available: Ask for times within 1 hour of requested time
5. Provide callback: "{booking['customer_phone']}"
6. Confirm and end call

Be professional and efficient!
"""


def extract_confirmation_number(transcript: str) -> Optional[str]:
    """Extract confirmation number from call transcript."""
    import re
    
    # Look for patterns like "confirmation 12345" or "number 12345"
    patterns = [
        r'confirmation\s+(?:number\s+)?([A-Z0-9]+)',
        r'reference\s+(?:number\s+)?([A-Z0-9]+)',
        r'booking\s+(?:number\s+)?([A-Z0-9]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, transcript, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)