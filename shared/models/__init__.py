"""
Shared data models used across all services.
Using Pydantic for data validation and serialization.
"""

from datetime import date, time, datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, EmailStr, UUID4


class TripStatus(str, Enum):
    PLANNING = "planning"
    BOOKING = "booking"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class BookingType(str, Enum):
    RESTAURANT = "restaurant"
    ACTIVITY = "activity"
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"


class BookingStatus(str, Enum):
    PENDING = "pending"
    CALLING = "calling"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class CallStatus(str, Enum):
    INITIATED = "initiated"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    FAILED = "failed"


# Request/Response Models

class UserCreate(BaseModel):
    email: EmailStr
    name: str


class User(BaseModel):
    id: UUID4
    email: EmailStr
    name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TripPreferences(BaseModel):
    interests: List[str] = []
    budget: Optional[str] = None  # budget, moderate, luxury
    dietary_restrictions: List[str] = []
    mobility: Optional[str] = None
    pace: Optional[str] = None  # relaxed, moderate, packed
    

class TripCreate(BaseModel):
    destination: str
    start_date: date
    end_date: date
    num_travelers: int = 1
    preferences: Optional[TripPreferences] = None


class DayItinerary(BaseModel):
    day_number: int
    date: date
    activities: List[Dict[str, Any]]
    meals: List[Dict[str, Any]]
    notes: Optional[str] = None


class Trip(BaseModel):
    id: UUID4
    user_id: UUID4
    destination: str
    start_date: date
    end_date: date
    num_travelers: int
    preferences: Optional[Dict[str, Any]] = None
    itinerary: Optional[Dict[str, Any]] = None
    status: TripStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BookingCreate(BaseModel):
    trip_id: UUID4
    booking_type: BookingType
    venue_name: str
    venue_phone: str
    booking_date: date
    booking_time: Optional[time] = None
    num_people: int
    notes: Optional[str] = None


class Booking(BaseModel):
    id: UUID4
    trip_id: UUID4
    booking_type: BookingType
    venue_name: str
    venue_phone: str
    booking_date: date
    booking_time: Optional[time] = None
    num_people: int
    status: BookingStatus
    confirmation_number: Optional[str] = None
    call_recording_url: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CallLog(BaseModel):
    id: UUID4
    booking_id: UUID4
    call_sid: Optional[str] = None
    duration_seconds: Optional[int] = None
    status: CallStatus
    transcript: Optional[str] = None
    recording_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# API Response Models

class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime
