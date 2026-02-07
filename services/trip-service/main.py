"""
Trip Service - The Planning Brain
"""

from fastapi import FastAPI, HTTPException
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, TripCreate

from llm_client import deepseek_client

app = FastAPI(
    title="HeyAtlas Trip Service",
    description="AI-powered trip planning and itinerary generation",
    version="0.1.0"
)

trips_db: Dict[str, Dict[str, Any]] = {}


@app.get("/", response_model=HealthResponse)
async def root():
    return {
        "status": "healthy",
        "service": "trip-service",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "service": "trip-service",
        "timestamp": datetime.utcnow()
    }


@app.post("/trips")
async def create_trip(trip_data: TripCreate):
    """Create a new trip and generate itinerary using DeepSeek."""
    trip_id = str(uuid.uuid4())
    
    trip = {
        "id": trip_id,
        "user_id": "test-user-id",
        "destination": trip_data.destination,
        "start_date": str(trip_data.start_date),
        "end_date": str(trip_data.end_date),
        "num_travelers": trip_data.num_travelers,
        "preferences": trip_data.preferences.dict() if trip_data.preferences else {},
        "itinerary": None,
        "status": "generating",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    trips_db[trip_id] = trip
    
    try:
        print(f"🧠 Generating itinerary for {trip_data.destination}...")
        
        itinerary = deepseek_client.generate_itinerary(
            destination=trip_data.destination,
            start_date=str(trip_data.start_date),
            end_date=str(trip_data.end_date),
            num_travelers=trip_data.num_travelers,
            preferences=trip_data.preferences.dict() if trip_data.preferences else {}
        )
        
        print(f"✅ Itinerary complete! Found {len(itinerary.get('days', []))} days")
        
        trips_db[trip_id]["itinerary"] = itinerary
        trips_db[trip_id]["status"] = "ready"
        trips_db[trip_id]["bookable_venues"] = itinerary.get("bookable_venues", [])
        trips_db[trip_id]["updated_at"] = datetime.utcnow().isoformat()
        
    except Exception as e:
        print(f"❌ Error generating itinerary: {str(e)}")
        trips_db[trip_id]["status"] = "error"
        trips_db[trip_id]["error"] = str(e)
    
    return trips_db[trip_id]


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str):
    if trip_id not in trips_db:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trips_db[trip_id]


@app.get("/trips")
async def list_trips(user_id: Optional[str] = None):
    if user_id:
        return [trip for trip in trips_db.values() if trip["user_id"] == user_id]
    return list(trips_db.values())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)