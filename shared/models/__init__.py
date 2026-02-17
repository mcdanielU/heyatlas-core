"""
Shared data models used across all services.
Using Pydantic for data validation and serialization.
"""

import re
from datetime import date, time, datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, EmailStr, UUID4, field_validator, Field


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


# ============================================================================
# Auth Models
# ============================================================================

class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name cannot be blank")
        return v.strip()


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============================================================================
# Trip Models
# ============================================================================

class TripPreferences(BaseModel):
    interests: List[str] = Field(default_factory=list, max_length=20)
    budget: Optional[str] = Field(None, pattern="^(budget|moderate|luxury)$")
    dietary_restrictions: List[str] = Field(default_factory=list, max_length=10)
    mobility: Optional[str] = Field(None, max_length=100)
    pace: Optional[str] = Field(None, pattern="^(relaxed|moderate|packed)$")


class TripCreate(BaseModel):
    destination: str = Field(..., min_length=2, max_length=255)
    start_date: date
    end_date: date
    num_travelers: int = Field(1, ge=1, le=50)
    preferences: Optional[TripPreferences] = None

    @field_validator("destination")
    @classmethod
    def destination_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Destination cannot be blank")
        return v.strip()

    @field_validator("end_date")
    @classmethod
    def end_date_after_start(cls, v: date, info) -> date:
        start = info.data.get("start_date")
        if start and v < start:
            raise ValueError("end_date must be on or after start_date")
        if start and (v - start).days > 30:
            raise ValueError("Trip cannot exceed 30 days")
        return v


class Activity(BaseModel):
    time: str
    name: str
    description: str
    location: Optional[str] = None
    bookable: bool = False
    estimated_cost: Optional[str] = None


class Meal(BaseModel):
    time: str
    name: str
    cuisine: Optional[str] = None
    restaurant: Optional[str] = None
    location: Optional[str] = None
    bookable: bool = False
    phone: Optional[str] = None
    estimated_cost: Optional[str] = None


class DayItinerary(BaseModel):
    day_number: int
    date: str
    title: str = ""
    activities: List[Activity] = []
    meals: List[Meal] = []
    notes: Optional[str] = None


class TripResponse(BaseModel):
    id: str
    user_id: Optional[str] = None
    destination: str
    start_date: str
    end_date: str
    num_travelers: int
    preferences: Optional[Dict[str, Any]] = None
    itinerary: Optional[Dict[str, Any]] = None
    status: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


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


# ============================================================================
# Booking Models
# ============================================================================

class BookingCreate(BaseModel):
    trip_id: str = Field(..., min_length=1)
    booking_type: BookingType
    venue_name: str = Field(..., min_length=1, max_length=255)
    venue_phone: str = Field(..., min_length=7, max_length=20)
    booking_date: date
    booking_time: Optional[time] = None
    num_people: int = Field(..., ge=1, le=100)
    notes: Optional[str] = Field(None, max_length=1000)

    @field_validator("venue_phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned = re.sub(r"[\s\-\(\)\.]", "", v)
        if not re.match(r"^\+?\d{7,15}$", cleaned):
            raise ValueError("Invalid phone number format")
        return v

    @field_validator("booking_date")
    @classmethod
    def validate_booking_date(cls, v: date) -> date:
        from datetime import date as date_type
        if v < date_type.today():
            raise ValueError("Booking date must be in the future")
        return v


class BookingResponse(BaseModel):
    id: str
    trip_id: str
    booking_type: str
    venue_name: str
    venue_phone: str
    booking_date: str
    booking_time: Optional[str] = None
    num_people: int
    status: str
    confirmation_number: Optional[str] = None
    call_recording_url: Optional[str] = None
    notes: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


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


# ============================================================================
# API Response Models
# ============================================================================

class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime


class StatusUpdate(BaseModel):
    status: str = Field(..., min_length=1, max_length=50)
