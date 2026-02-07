"""
API Gateway - Entry point for all HeyAtlas requests.

Handles:
- Request routing to appropriate services
- Authentication (coming soon)
- Rate limiting (coming soon)
- Request validation
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import httpx
import os

# Import shared models
import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, ErrorResponse

app = FastAPI(
    title="HeyAtlas API Gateway",
    description="Entry point for HeyAtlas travel planning and booking",
    version="0.1.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
TRIP_SERVICE_URL = os.getenv("TRIP_SERVICE_URL", "http://localhost:8001")
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:8002")


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - API Gateway status."""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": datetime.utcnow()
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": datetime.utcnow()
    }


@app.get("/health/all")
async def health_check_all():
    """Check health of all services."""
    services = {
        "gateway": "healthy",
        "trip-service": "unknown",
        "booking-service": "unknown"
    }
    
    # Check Trip Service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{TRIP_SERVICE_URL}/health", timeout=2.0)
            if response.status_code == 200:
                services["trip-service"] = "healthy"
            else:
                services["trip-service"] = "unhealthy"
    except Exception as e:
        services["trip-service"] = f"error: {str(e)}"
    
    # Check Booking Service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BOOKING_SERVICE_URL}/health", timeout=2.0)
            if response.status_code == 200:
                services["booking-service"] = "healthy"
            else:
                services["booking-service"] = "unhealthy"
    except Exception as e:
        services["booking-service"] = f"error: {str(e)}"
    
    return {
        "status": "healthy" if all(v == "healthy" for v in services.values()) else "degraded",
        "services": services,
        "timestamp": datetime.utcnow()
    }


# Trip endpoints (proxy to trip-service)

@app.post("/trips")
async def create_trip(trip_data: dict):
    """
    Create a new trip and generate itinerary.
    Proxies to Trip Service.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{TRIP_SERVICE_URL}/trips",
                json=trip_data,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Trip service error: {str(e)}")


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str):
    """
    Get trip details by ID.
    Proxies to Trip Service.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{TRIP_SERVICE_URL}/trips/{trip_id}",
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Trip service error: {str(e)}")


# Booking endpoints (proxy to booking-service)

@app.post("/bookings")
async def create_booking(booking_data: dict):
    """
    Create a new booking and initiate phone call.
    Proxies to Booking Service.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BOOKING_SERVICE_URL}/bookings",
                json=booking_data,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Booking service error: {str(e)}")


@app.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    """
    Get booking details and status.
    Proxies to Booking Service.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{BOOKING_SERVICE_URL}/bookings/{booking_id}",
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Booking service error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
