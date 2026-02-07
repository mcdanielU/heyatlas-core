"""
Trip Service - The Planning Brain

Handles:
- Trip itinerary generation using DeepSeek LLM
- Trip optimization
- Preference learning
- Restaurant/activity recommendations
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from datetime import datetime
from typing import Dict, Any, Optional
import os
import uuid

# Import shared models
import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, TripCreate, Trip

app = FastAPI(
    title="HeyAtlas Trip Service",
    description="AI-powered trip planning and itinerary generation",
    version="0.1.0"
)

# DeepSeek API configuration
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"

# In-memory storage for MVP (replace with DB later)
trips_db: Dict[str, Dict[str, Any]] = {}


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - Trip Service status."""
    return {
        "status": "healthy",
        "service": "trip-service",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "trip-service",
        "timestamp": datetime.utcnow()
    }


@app.post("/trips")
async def create_trip(trip_data: TripCreate, background_tasks: BackgroundTasks):
    """
    Create a new trip and generate itinerary using DeepSeek.
    
    Flow:
    1. Validate trip data
    2. Generate itinerary with DeepSeek (async)
    3. Identify bookable venues (restaurants, activities)
    4. Return trip with status 'planning'
    """
    trip_id = str(uuid.uuid4())
    
    # Create trip object
    trip = {
        "id": trip_id,
        "user_id": "test-user-id",  # TODO: Get from auth
        "destination": trip_data.destination,
        "start_date": str(trip_data.start_date),
        "end_date": str(trip_data.end_date),
        "num_travelers": trip_data.num_travelers,
        "preferences": trip_data.preferences.dict() if trip_data.preferences else {},
        "itinerary": None,
        "status": "planning",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    # Store trip
    trips_db[trip_id] = trip
    
    # Generate itinerary in background (will implement DeepSeek integration next)
    # background_tasks.add_task(generate_itinerary, trip_id, trip_data)
    
    return {
        "message": "Trip created successfully",
        "trip_id": trip_id,
        "status": "planning",
        "note": "Itinerary generation with DeepSeek coming in next phase"
    }


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str):
    """Get trip details by ID."""
    if trip_id not in trips_db:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    return trips_db[trip_id]


@app.get("/trips")
async def list_trips(user_id: Optional[str] = None):
    """List all trips, optionally filtered by user."""
    if user_id:
        return [trip for trip in trips_db.values() if trip["user_id"] == user_id]
    return list(trips_db.values())


# ============================================================================
# DeepSeek Integration (Coming Next)
# ============================================================================

async def generate_itinerary(trip_id: str, trip_data: TripCreate):
    """
    Generate trip itinerary using DeepSeek LLM.
    
    This function will:
    1. Build prompt with trip details and preferences
    2. Call DeepSeek API
    3. Parse response into structured itinerary
    4. Identify bookable venues
    5. Update trip in database
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


def build_itinerary_prompt(trip_data: TripCreate) -> str:
    """
    Build prompt for DeepSeek to generate itinerary.
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


async def call_deepseek(prompt: str) -> Dict[str, Any]:
    """
    Call DeepSeek API with prompt.
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


def parse_itinerary_response(response: str) -> Dict[str, Any]:
    """
    Parse DeepSeek response into structured itinerary.
    
    TO BE IMPLEMENTED in Phase 2.
    """
    pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
