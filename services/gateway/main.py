"""
API Gateway - Entry point for all HeyAtlas requests
"""

from fastapi import FastAPI, HTTPException
from datetime import datetime
import httpx
import os
import traceback

from shared.models import HealthResponse

app = FastAPI(
    title="HeyAtlas API Gateway",
    description="Central routing for HeyAtlas microservices",
    version="0.1.0"
)

TRIP_SERVICE_URL = os.getenv("TRIP_SERVICE_URL", "http://trip-service:8001")
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://booking-service:8002")


@app.get("/", response_model=HealthResponse)
async def root():
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": datetime.utcnow()
    }


@app.get("/health/all")
async def health_check_all():
    """Check health of all services."""
    health_status = {
        "gateway": "healthy",
        "trip_service": "unknown",
        "booking_service": "unknown",
        "timestamp": datetime.utcnow()
    }
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            response = await client.get(f"{TRIP_SERVICE_URL}/health")
            health_status["trip_service"] = "healthy" if response.status_code == 200 else "unhealthy"
        except Exception as e:
            health_status["trip_service"] = f"error: {str(e)}"
        
        try:
            response = await client.get(f"{BOOKING_SERVICE_URL}/health")
            health_status["booking_service"] = "healthy" if response.status_code == 200 else "unhealthy"
        except Exception as e:
            health_status["booking_service"] = f"error: {str(e)}"
    
    return health_status


@app.post("/trips")
async def create_trip(request_data: dict):
    """Proxy trip creation to Trip Service."""
    print(f"🚀 Gateway received trip request for {request_data.get('destination')}")
    print(f"📍 Forwarding to: {TRIP_SERVICE_URL}/trips")
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{TRIP_SERVICE_URL}/trips",
                json=request_data
            )
            print(f"✅ Trip service responded with status {response.status_code}")
            return response.json()
            
        except httpx.TimeoutException as e:
            print(f"⏱️ Timeout error: {str(e)}")
            raise HTTPException(status_code=504, detail="Trip service timeout - itinerary generation taking too long")
            
        except httpx.ConnectError as e:
            print(f"🔌 Connection error: {str(e)}")
            raise HTTPException(status_code=503, detail="Cannot connect to trip service")
            
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            print(f"📋 Full traceback:")
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Trip service error: {str(e)}")


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str):
    """Proxy trip retrieval to Trip Service."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{TRIP_SERVICE_URL}/trips/{trip_id}")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Trip not found")
            return response.json()
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error getting trip: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Trip service error: {str(e)}")


@app.get("/trips")
async def list_trips(user_id: str = None):
    """Proxy trip listing to Trip Service."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            params = {"user_id": user_id} if user_id else {}
            response = await client.get(f"{TRIP_SERVICE_URL}/trips", params=params)
            return response.json()
        except Exception as e:
            print(f"❌ Error listing trips: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Trip service error: {str(e)}")


@app.post("/bookings")
async def create_booking(request_data: dict):
    """Proxy booking creation to Booking Service."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{BOOKING_SERVICE_URL}/bookings",
                json=request_data
            )
            return response.json()
        except Exception as e:
            print(f"❌ Error creating booking: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Booking service error: {str(e)}")


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    """Proxy booking retrieval to Booking Service."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BOOKING_SERVICE_URL}/bookings/{booking_id}")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Booking not found")
            return response.json()
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error getting booking: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Booking service error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)