"""
Shared test fixtures for HeyAtlas test suite.
"""

import os
import sys
import pytest

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/heyatlas_test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-testing-only")
os.environ.setdefault("ENVIRONMENT", "testing")
os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
os.environ.setdefault("RETELL_API_KEY", "test-key")


@pytest.fixture
def sample_trip_data():
    return {
        "destination": "Paris, France",
        "start_date": "2025-06-15",
        "end_date": "2025-06-18",
        "num_travelers": 2,
        "preferences": {
            "interests": ["food", "culture", "architecture"],
            "budget": "moderate",
            "dietary_restrictions": ["vegetarian"],
            "pace": "relaxed",
        },
    }


@pytest.fixture
def sample_booking_data():
    return {
        "trip_id": "00000000-0000-0000-0000-000000000001",
        "booking_type": "restaurant",
        "venue_name": "Le Petit Bistro",
        "venue_phone": "+33123456789",
        "booking_date": "2025-06-16",
        "booking_time": "19:00",
        "num_people": 2,
        "notes": "Window table preferred, vegetarian options needed",
    }


@pytest.fixture
def sample_user_data():
    return {
        "email": "test@example.com",
        "name": "Test User",
        "password": "securepassword123",
    }
