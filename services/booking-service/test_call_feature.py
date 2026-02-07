
import sys
import os
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient

# Add project root to sys.path so we can import shared modules if needed
# The main.py does sys.path.append('/app/../..') which is for Docker
# Here we add the local path relative to this script
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
sys.path.append(project_root)

# Set dummy environment variables BEFORE importing main
os.environ["RETELL_API_KEY"] = "test_key"
os.environ["RETELL_AGENT_ID"] = "test_agent_id"

# Now import the app
from main import app, bookings_db

client = TestClient(app)

def test_booking_call_feature():
    print("🚀 Starting Booking Call Feature Test")

    # Mock payload for booking
    booking_payload = {
        "venue_name": "Test Restaurant",
        "venue_phone": "+15551234567",
        "venue_type": "restaurant",
        "booking_date": "2024-05-20",
        "booking_time": "19:00",
        "party_size": 4,
        "customer_name": "Test User",
        "customer_phone": "+15559876543",
        "trip_id": "test_trip_123"
    }

    print(f"📦 Sending booking payload: {booking_payload}")

    # Mock the initiate_retell_call function
    # We want to intercept the actual API call to Retell
    with patch("main.initiate_retell_call", new_callable=AsyncMock) as mock_call:
        # Configure the mock to return a success response
        mock_call.return_value = {
            "call_id": "mock_call_12345",
            "status": "registered"
        }

        # Make the request to our endpoint
        response = client.post("/bookings", json=booking_payload)

        # Basic validations
        if response.status_code == 200:
            print("✅ API Request Successful (200 OK)")
        else:
            print(f"❌ API Request Failed: {response.status_code} - {response.text}")
            return

        data = response.json()
        print(f"📄 Response Data: {data}")

        # Verify the mock was called
        mock_call.assert_called_once()
        print("✅ Retell API call was intercepted and mocked")

        # Verify internal state
        booking_id = data["id"]
        if booking_id in bookings_db:
            print(f"✅ Booking found in internal DB: {booking_id}")
            stored_booking = bookings_db[booking_id]
            
            if stored_booking["status"] == "call_in_progress":
                 print(f"✅ Booking status correctly updated to: {stored_booking['status']}")
            else:
                 print(f"❌ Booking status mismatch: {stored_booking['status']}")

            if stored_booking["call_id"] == "mock_call_12345":
                 print(f"✅ Call ID correctly stored: {stored_booking['call_id']}")
            else:
                 print(f"❌ Call ID mismatch: {stored_booking['call_id']}")

        else:
            print("❌ Booking NOT found in internal DB")


def test_webhook_handler():
    print("\n🚀 Starting Webhook Handler Test")
    
    # First create a booking to have something to update
    # We can reuse the logic or just manually insert into db
    booking_id = "test_webhook_booking_id"
    call_id = "call_12345_webhook"
    
    bookings_db[booking_id] = {
        "id": booking_id,
        "venue_name": "Webhook Test Venue",
        "status": "call_in_progress",
        "call_id": call_id,
        "updated_at": "2024-01-01T00:00:00"
    }
    
    print(f"📦 Created initial booking state: {bookings_db[booking_id]}")
    
    # 1. Test Call Started Event
    payload_started = {
        "event": "call_started",
        "call_id": call_id
    }
    
    print("📡 Sending 'call_started' webhook...")
    response = client.post("/webhooks/retell", json=payload_started)
    assert response.status_code == 200
    assert bookings_db[booking_id]["status"] == "call_in_progress"
    print("✅ Webhook 'call_started' processed successfully")

    # 2. Test Call Ended Event (Success)
    payload_ended_success = {
        "event": "call_ended",
        "call_id": call_id,
        "call": {
            "transcript": "Hello, I would like to book a table. Yes, we have availability. Your confirmation number is ABC999. Thank you.",
            "recording_url": "http://example.com/recording.mp3"
        }
    }
    
    print("📡 Sending 'call_ended' webhook (success case)...")
    response = client.post("/webhooks/retell", json=payload_ended_success)
    assert response.status_code == 200
    
    updated_booking = bookings_db[booking_id]
    if updated_booking["status"] == "confirmed":
        print(f"✅ Booking status updated to: {updated_booking['status']}")
    else:
        print(f"❌ Booking status mismatch: {updated_booking['status']}")
        
    if updated_booking["confirmation_number"] == "ABC999":
        print(f"✅ Confirmation number extracted: {updated_booking['confirmation_number']}")
    else:
        print(f"❌ Confirmation number mismatch: {updated_booking['confirmation_number']}")

    # 3. Test Call Ended Event (Failure)
    # Reset booking status
    bookings_db[booking_id]["status"] = "call_in_progress"
    
    payload_ended_fail = {
        "event": "call_ended",
        "call_id": call_id,
        "call": {
            "transcript": "Sorry, we are fully booked for that night.",
            "recording_url": "http://example.com/recording_fail.mp3"
        }
    }
    
    print("📡 Sending 'call_ended' webhook (failure case)...")
    response = client.post("/webhooks/retell", json=payload_ended_fail)
    assert response.status_code == 200
    
    updated_booking = bookings_db[booking_id]
    if updated_booking["status"] == "failed":
        print(f"✅ Booking status updated to: {updated_booking['status']}")
    else:
        print(f"❌ Booking status mismatch: {updated_booking['status']}")

if __name__ == "__main__":
    try:
        test_booking_call_feature()
        test_webhook_handler()
    except Exception as e:
        print(f"❌ Test script failed with error: {e}")
        import traceback
        traceback.print_exc()
