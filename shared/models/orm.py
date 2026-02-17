"""
SQLAlchemy ORM models mapped to the PostgreSQL schema.
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Integer, Date, Time, DateTime, Text, ForeignKey, Enum, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from shared.utils.database import Base


class UserORM(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255))
    password_hash = Column(String(512), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    trips = relationship("TripORM", back_populates="user", cascade="all, delete-orphan")


class TripORM(Base):
    __tablename__ = "trips"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    destination = Column(String(255), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    num_travelers = Column(Integer, default=1)
    preferences = Column(JSON, nullable=True)
    itinerary = Column(JSON, nullable=True)
    status = Column(String(50), default="planning")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("UserORM", back_populates="trips")
    bookings = relationship("BookingORM", back_populates="trip", cascade="all, delete-orphan")


class BookingORM(Base):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id = Column(UUID(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=True)
    booking_type = Column(String(50), nullable=False)
    venue_name = Column(String(255), nullable=False)
    venue_phone = Column(String(50))
    booking_date = Column(Date, nullable=False)
    booking_time = Column(Time, nullable=True)
    num_people = Column(Integer)
    status = Column(String(50), default="pending")
    confirmation_number = Column(String(100))
    call_id = Column(String(255))  # Retell call ID for hang-up capability
    call_recording_url = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    trip = relationship("TripORM", back_populates="bookings")
    call_logs = relationship("CallLogORM", back_populates="booking", cascade="all, delete-orphan")


class CallLogORM(Base):
    __tablename__ = "call_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"))
    call_sid = Column(String(255))
    duration_seconds = Column(Integer)
    status = Column(String(50))
    transcript = Column(Text)
    recording_url = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    booking = relationship("BookingORM", back_populates="call_logs")
