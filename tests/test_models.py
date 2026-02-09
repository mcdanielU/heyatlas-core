"""
Tests for shared Pydantic models and validation.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from datetime import date, time
from pydantic import ValidationError
from shared.models import (
    TripCreate, TripPreferences, BookingCreate, BookingType,
    UserCreate, UserLogin, StatusUpdate, HealthResponse,
)


class TestTripCreate:
    def test_valid_trip(self, sample_trip_data):
        trip = TripCreate(**sample_trip_data)
        assert trip.destination == "Paris, France"
        assert trip.num_travelers == 2

    def test_destination_too_short(self):
        with pytest.raises(ValidationError):
            TripCreate(destination="X", start_date="2025-06-15", end_date="2025-06-18")

    def test_destination_blank(self):
        with pytest.raises(ValidationError):
            TripCreate(destination="   ", start_date="2025-06-15", end_date="2025-06-18")

    def test_end_date_before_start(self):
        with pytest.raises(ValidationError):
            TripCreate(destination="Paris", start_date="2025-06-18", end_date="2025-06-15")

    def test_trip_too_long(self):
        with pytest.raises(ValidationError):
            TripCreate(destination="Paris", start_date="2025-06-01", end_date="2025-07-15")

    def test_num_travelers_bounds(self):
        with pytest.raises(ValidationError):
            TripCreate(destination="Paris", start_date="2025-06-15", end_date="2025-06-18", num_travelers=0)
        with pytest.raises(ValidationError):
            TripCreate(destination="Paris", start_date="2025-06-15", end_date="2025-06-18", num_travelers=51)

    def test_default_num_travelers(self):
        trip = TripCreate(destination="Paris", start_date="2025-06-15", end_date="2025-06-18")
        assert trip.num_travelers == 1

    def test_with_preferences(self, sample_trip_data):
        trip = TripCreate(**sample_trip_data)
        assert trip.preferences.budget == "moderate"
        assert "food" in trip.preferences.interests


class TestTripPreferences:
    def test_valid_budget(self):
        p = TripPreferences(budget="luxury")
        assert p.budget == "luxury"

    def test_invalid_budget(self):
        with pytest.raises(ValidationError):
            TripPreferences(budget="super-cheap")

    def test_valid_pace(self):
        p = TripPreferences(pace="packed")
        assert p.pace == "packed"

    def test_invalid_pace(self):
        with pytest.raises(ValidationError):
            TripPreferences(pace="ultra-fast")


class TestBookingCreate:
    def test_valid_booking(self, sample_booking_data):
        booking = BookingCreate(**sample_booking_data)
        assert booking.venue_name == "Le Petit Bistro"
        assert booking.num_people == 2

    def test_invalid_phone(self):
        with pytest.raises(ValidationError):
            BookingCreate(
                trip_id="00000000-0000-0000-0000-000000000001",
                booking_type="restaurant",
                venue_name="Test",
                venue_phone="abc",
                booking_date="2025-06-16",
                num_people=2,
            )

    def test_valid_phone_formats(self):
        for phone in ["+1234567890", "123-456-7890", "(123) 456-7890", "+44.20.1234.5678"]:
            b = BookingCreate(
                trip_id="00000000-0000-0000-0000-000000000001",
                booking_type="restaurant",
                venue_name="Test",
                venue_phone=phone,
                booking_date="2025-06-16",
                num_people=2,
            )
            assert b.venue_phone == phone

    def test_num_people_bounds(self):
        with pytest.raises(ValidationError):
            BookingCreate(
                trip_id="00000000-0000-0000-0000-000000000001",
                booking_type="restaurant",
                venue_name="Test",
                venue_phone="+1234567890",
                booking_date="2025-06-16",
                num_people=0,
            )

    def test_notes_length(self):
        with pytest.raises(ValidationError):
            BookingCreate(
                trip_id="00000000-0000-0000-0000-000000000001",
                booking_type="restaurant",
                venue_name="Test",
                venue_phone="+1234567890",
                booking_date="2025-06-16",
                num_people=2,
                notes="x" * 1001,
            )

    def test_booking_types(self):
        for bt in ["restaurant", "activity", "transport", "accommodation"]:
            b = BookingCreate(
                trip_id="00000000-0000-0000-0000-000000000001",
                booking_type=bt,
                venue_name="Test",
                venue_phone="+1234567890",
                booking_date="2025-06-16",
                num_people=1,
            )
            assert b.booking_type.value == bt


class TestUserCreate:
    def test_valid_user(self, sample_user_data):
        user = UserCreate(**sample_user_data)
        assert user.email == "test@example.com"
        assert user.name == "Test User"

    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreate(email="not-an-email", name="Test", password="12345678")

    def test_password_too_short(self):
        with pytest.raises(ValidationError):
            UserCreate(email="test@test.com", name="Test", password="short")

    def test_blank_name(self):
        with pytest.raises(ValidationError):
            UserCreate(email="test@test.com", name="   ", password="12345678")

    def test_name_stripped(self):
        user = UserCreate(email="test@test.com", name="  Test User  ", password="12345678")
        assert user.name == "Test User"


class TestStatusUpdate:
    def test_valid_status(self):
        s = StatusUpdate(status="confirmed")
        assert s.status == "confirmed"

    def test_empty_status(self):
        with pytest.raises(ValidationError):
            StatusUpdate(status="")
