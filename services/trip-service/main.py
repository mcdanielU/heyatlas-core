"""
Trip Service - The Planning Brain

Handles:
- Trip itinerary generation using DeepSeek LLM
- Trip CRUD with PostgreSQL persistence
- AI-powered recommendations based on preferences
"""

import json
import os
import uuid
import logging
import time
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from openai import AsyncOpenAI
from prometheus_fastapi_instrumentator import Instrumentator
import httpx

import sys
sys.path.append('/app/../..')
from shared.models import HealthResponse, TripCreate, TripResponse
from shared.utils.database import get_db_session, engine, Base
from shared.utils.logging_config import setup_logging, get_logger, set_request_id
from shared.utils.redis_client import redis_client
from shared.utils.metrics import metrics
from shared.models.orm import TripORM, UserORM
from shared.auth import get_current_user

# Setup
setup_logging("trip-service", os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger("trip-service")

app = FastAPI(
    title="HeyAtlas Trip Service",
    description="AI-powered trip planning and itinerary generation",
    version="1.0.0"
)

Instrumentator().instrument(app).expose(app)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Stamp every request with a correlation ID and emit an access log entry."""
    rid = set_request_id(request.headers.get("X-Request-ID"))
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    # Use underlying logger — LoggerAdapter drops extra= fields
    logging.getLogger("trip-service").info(
        "HTTP request",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    response.headers["X-Request-ID"] = rid
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DeepSeek client (OpenAI-compatible)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-reasoner")
MAX_TOKENS = int(os.getenv("DEEPSEEK_MAX_TOKENS", "30000"))
TEMPERATURE = float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7"))

deepseek_client: Optional[AsyncOpenAI] = None
deepseek_http_client: Optional[httpx.AsyncClient] = None
if DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "your-deepseek-api-key-here":
    # Create custom httpx client with extended timeouts for streaming long responses
    # Use separate read timeout for streaming (None = no limit), connection timeout 10s
    deepseek_http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(10.0, read=None),  # 10s connection timeout, unlimited read timeout
        limits=httpx.Limits(max_connections=100, max_keepalive_connections=20)
    )
    deepseek_client = AsyncOpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL, http_client=deepseek_http_client)


@app.on_event("startup")
async def startup():
    await redis_client.connect()
    logger.info("Trip service started")


@app.on_event("shutdown")
async def shutdown():
    await redis_client.disconnect()
    await engine.dispose()
    if deepseek_http_client:
        await deepseek_http_client.aclose()


# ============================================================================
# Health Endpoints
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
    return {"status": "healthy", "service": "trip-service", "timestamp": datetime.now(timezone.utc)}


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {"status": "healthy", "service": "trip-service", "timestamp": datetime.now(timezone.utc)}


# ============================================================================
# Trip Endpoints
# ============================================================================

@app.post("/trips")
async def create_trip(
    trip_data: TripCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session),
    current_user: dict = Depends(get_current_user),
):
    """Create a new trip and generate itinerary using DeepSeek."""
    trip_id = uuid.uuid4()
    user_id = current_user["user_id"]

    logger.info("Creating trip", extra={"trip_id": str(trip_id), "destination": trip_data.destination, "user_id": user_id})

    trip = TripORM(
        id=trip_id,
        user_id=uuid.UUID(user_id) if user_id else None,
        destination=trip_data.destination,
        start_date=trip_data.start_date,
        end_date=trip_data.end_date,
        num_travelers=trip_data.num_travelers,
        preferences=trip_data.preferences.model_dump() if trip_data.preferences else {},
        status="planning",
    )
    db.add(trip)
    await db.flush()

    # Generate itinerary in background
    background_tasks.add_task(generate_itinerary, str(trip_id), trip_data)

    metrics.trips_created.inc()
    logger.info("Trip created, itinerary generation queued", extra={"trip_id": str(trip_id)})

    return {
        "message": "Trip created successfully. Itinerary is being generated.",
        "trip_id": str(trip_id),
        "status": "planning",
        "destination": trip_data.destination,
        "start_date": str(trip_data.start_date),
        "end_date": str(trip_data.end_date),
    }


@app.get("/trips/{trip_id}")
async def get_trip(trip_id: str, db: AsyncSession = Depends(get_db_session)):
    """Get trip details by ID."""
    # Try cache first
    cached = await redis_client.get(f"trip:{trip_id}")
    if cached:
        metrics.cache_hits.labels(resource="trip").inc()
        return json.loads(cached)

    metrics.cache_misses.labels(resource="trip").inc()
    result = await db.execute(select(TripORM).where(TripORM.id == uuid.UUID(trip_id)))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    trip_data = {
        "id": str(trip.id),
        "user_id": str(trip.user_id) if trip.user_id else None,
        "destination": trip.destination,
        "start_date": str(trip.start_date),
        "end_date": str(trip.end_date),
        "num_travelers": trip.num_travelers,
        "preferences": trip.preferences,
        "itinerary": trip.itinerary,
        "status": trip.status,
        "created_at": trip.created_at.isoformat() if trip.created_at else None,
        "updated_at": trip.updated_at.isoformat() if trip.updated_at else None,
    }

    # Cache for 5 minutes
    await redis_client.set(f"trip:{trip_id}", json.dumps(trip_data), ex=300)
    return trip_data


@app.get("/trips")
async def list_trips(
    user_id: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session),
):
    """List trips, optionally filtered by user or status."""
    query = select(TripORM)
    if user_id:
        query = query.where(TripORM.user_id == uuid.UUID(user_id))
    if status:
        query = query.where(TripORM.status == status)
    query = query.order_by(TripORM.created_at.desc())

    result = await db.execute(query)
    trips = result.scalars().all()

    return [
        {
            "id": str(t.id),
            "user_id": str(t.user_id) if t.user_id else None,
            "destination": t.destination,
            "start_date": str(t.start_date),
            "end_date": str(t.end_date),
            "num_travelers": t.num_travelers,
            "preferences": t.preferences,
            "itinerary": t.itinerary,
            "status": t.status,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "updated_at": t.updated_at.isoformat() if t.updated_at else None,
        }
        for t in trips
    ]


@app.delete("/trips/{trip_id}")
async def delete_trip(trip_id: str, db: AsyncSession = Depends(get_db_session)):
    """Delete a trip by ID."""
    try:
        result = await db.execute(select(TripORM).where(TripORM.id == uuid.UUID(trip_id)))
        trip = result.scalar_one_or_none()
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")

        await db.delete(trip)
        await db.flush()

        # Invalidate cache
        await redis_client.delete(f"trip:{trip_id}")

        logger.info("Trip deleted", extra={"trip_id": trip_id})
        return {"message": "Trip deleted successfully"}

    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid trip ID")


# ============================================================================
# DeepSeek Integration
# ============================================================================

def build_itinerary_prompt(trip_data: TripCreate) -> str:
    """Build a detailed prompt for DeepSeek to generate a travel itinerary."""
    num_days = (trip_data.end_date - trip_data.start_date).days + 1
    prefs = trip_data.preferences

    prompt = f"""You are an expert travel concierge. Create a detailed {num_days}-day itinerary for a trip to {trip_data.destination}.

Trip Details:
- Destination: {trip_data.destination}
- Dates: {trip_data.start_date} to {trip_data.end_date} ({num_days} days)
- Number of travelers: {trip_data.num_travelers}
"""

    if prefs:
        if prefs.interests:
            prompt += f"- Interests: {', '.join(prefs.interests)}\n"
        if prefs.budget:
            prompt += f"- Budget level: {prefs.budget}\n"
        if prefs.dietary_restrictions:
            prompt += f"- Dietary restrictions: {', '.join(prefs.dietary_restrictions)}\n"
        if prefs.mobility:
            prompt += f"- Mobility needs: {prefs.mobility}\n"
        if prefs.pace:
            prompt += f"- Pace preference: {prefs.pace}\n"

    prompt += """
Return ONLY valid JSON (no markdown, no explanation) with this structure:
{
  "summary": "2-3 sentence vivid summary of the trip",
  "highlights": ["highlight1", "highlight2", "highlight3"],
  "days": [
    {
      "day_number": 1,
      "date": "YYYY-MM-DD",
      "title": "Evocative day title",
      "activities": [
        {
          "time": "09:00",
          "name": "Activity name",
          "description": "2-3 sentences: What you'll do, why it's special, what makes it memorable",
          "image_keywords": "3-4 keywords for finding beautiful images (e.g., 'mountain sunrise hiking landscape')",
          "location": "Full address or area name",
          "bookable": false,
          "estimated_cost": "$X"
        }
      ],
      "meals": [
        {
          "time": "12:00",
          "name": "Meal type",
          "cuisine": "Cuisine style",
          "restaurant": "Restaurant name (real, not generic)",
          "description": "2-3 sentences: What you'll eat, ambiance, why it's worth visiting",
          "image_keywords": "3-4 keywords for food images",
          "location": "Full address",
          "bookable": true,
          "phone": "+1-234-567-8900",
          "estimated_cost": "$X per person"
        }
      ],
      "notes": "2-3 sentences of insider tips and local advice"
    }
  ],
  "estimated_total_cost": "$X-$X per person",
  "packing_tips": ["specific tip with reason", "tip with reason"],
  "travel_tips": ["specific local knowledge or insider tip", "practical advice"]
}

CRITICAL REQUIREMENTS - MUST FOLLOW ALL:

DESCRIPTIONS: MUST be 2-3 full sentences per activity/meal. NO SHORT DESCRIPTIONS!
- GOOD: "Breathe in the salt air at Pike Place Market, where fishmongers toss salmon and vendors hawk fresh blooms. Wander through stalls brimming with local crafts, fresh produce, and artisan goods. This iconic Seattle landmark captures the city's vibrant soul."
- BAD: "Explore iconic market" (TOO SHORT - NOT ACCEPTABLE)
- Each description must include: what you'll experience AND why it matters

IMAGE KEYWORDS: Exactly 3-4 keywords separated by spaces. BE SPECIFIC & DESCRIPTIVE!
- For activities: Include location, activity type, and mood/aesthetic
  * GOOD: "seattle waterfront sunset scenic" or "tokyo temple autumn peaceful" or "paris cafe morning charming"
  * BAD: "market" or "city" (too generic)
- For meals: Include cuisine, dish style, and presentation
  * GOOD: "fresh sushi elegant plating japanese" or "wood fired pizza rustic italian" or "ramen steaming aromatic asian"
  * BAD: "food" or "lunch" (too vague)
- Keywords should evoke VISUAL imagery that would appear in a beautiful photograph
- DO NOT repeat the same keywords across different activities in the same day

NAMES: Must be REAL locations/restaurants, not generic like "Local Restaurant"
- GOOD: "Pike Place Chowder" or "Etta's Seafood"
- BAD: "Local Deli" or "Evening Dining"

TIPS: Each tip must be specific and actionable, not generic
- GOOD: "Purchase an ORCA card for transit to save 15% on bus fares"
- BAD: "Use public transportation"

VARIETY: Each activity/meal must have UNIQUE keywords - do NOT repeat the same keywords!
- For a 3-day trip with 6 activities, use 6 DIFFERENT keyword sets
- This ensures diverse, beautiful images throughout the itinerary

- Return ONLY the JSON object, nothing else
- Do not include ```json fences or any text outside the JSON
- Minimum 2-3 sentences per description, no exceptions
- Image keywords must be UNIQUE and SPECIFIC to avoid repetitive images
"""
    return prompt


def get_image_url(keywords: str) -> str:
    """Generate a beautiful image URL from keywords using Unsplash API with variation."""
    import random
    # Unsplash provides free, high-quality stock photos
    # Format: https://source.unsplash.com/{width}x{height}?{search_params}
    search_query = keywords.replace(" ", "+").strip()
    # Add randomization to prevent caching and ensure variety
    # Using orientation and content_filter for better results
    random_seed = random.randint(1000000, 9999999)
    # Use 800x500 aspect ratio for activity cards, with search keywords and random seed
    return f"https://source.unsplash.com/800x500/?{search_query}&sig={random_seed}"


def enrich_itinerary_with_images(itinerary: Dict[str, Any]) -> Dict[str, Any]:
    """Add image URLs to activities and meals based on keywords."""
    if not itinerary or "days" not in itinerary:
        return itinerary

    for day in itinerary.get("days", []):
        # Add images to activities
        for activity in day.get("activities", []):
            if "image_keywords" in activity:
                activity["image_url"] = get_image_url(activity["image_keywords"])
            else:
                # Fallback if no keywords provided
                activity["image_url"] = get_image_url(activity.get("name", "travel destination"))

        # Add images to meals
        for meal in day.get("meals", []):
            if "image_keywords" in meal:
                meal["image_url"] = get_image_url(meal["image_keywords"])
            else:
                # Fallback if no keywords provided
                meal["image_url"] = get_image_url(f"{meal.get('cuisine', 'food')}")

    return itinerary


async def call_deepseek(prompt: str) -> Optional[Dict[str, Any]]:
    """Call DeepSeek API via streaming and parse the JSON response."""
    if not deepseek_client:
        logger.warning("DeepSeek client not configured, using fallback itinerary")
        return None

    try:
        logger.info("Calling DeepSeek API (streaming)", extra={"model": DEEPSEEK_MODEL})
        content = ""
        total_tokens = 0

        with metrics.ai_latency.labels(provider="deepseek").time():
            stream = await deepseek_client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert travel planner. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content += chunk.choices[0].delta.content
                if hasattr(chunk, 'usage') and chunk.usage:
                    # usage can be a dict or object depending on the SDK version
                    if isinstance(chunk.usage, dict):
                        total_tokens = chunk.usage.get('total_tokens', 0)
                    else:
                        total_tokens = chunk.usage.total_tokens

        if total_tokens:
            metrics.ai_tokens_used.labels(provider="deepseek").inc(total_tokens)

        content = content.strip()
        logger.info("DeepSeek raw response", extra={"length": len(content), "first_100": content[:100], "last_100": content[-100:]})

        # Strip markdown code fences if present
        if content.startswith("```"):
            # Remove opening fence like ```json or just ```
            lines = content.split("\n", 1)
            if len(lines) > 1:
                content = lines[1]
            else:
                content = content[3:]  # Fallback: just remove first 3 chars

            # Remove closing fence
            if content.endswith("```"):
                content = content[:-3]

            content = content.strip()

        # Try to extract JSON object if there's any junk before/after it
        content = content.strip()
        if not (content.startswith("{") and content.endswith("}")):
            # Try to find the JSON object boundaries
            start_idx = content.find("{")
            end_idx = content.rfind("}")
            if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
                logger.warning("Extracting JSON from junk-surrounded response", extra={
                    "start": start_idx,
                    "end": end_idx,
                    "content_length": len(content),
                    "before_json": repr(content[:start_idx]),
                    "after_json": repr(content[end_idx+1:])
                })
                content = content[start_idx:end_idx + 1]
                logger.info("After extraction", extra={"length": len(content), "first_50": content[:50], "last_50": content[-50:]})

        # Try to parse JSON, and if it fails due to incomplete structures, fix it
        itinerary = None
        try:
            itinerary = json.loads(content)
            logger.info("JSON parsed successfully on first try")
        except json.JSONDecodeError as incomplete_error:
            logger.warning("Initial JSON parse failed", extra={
                "error": str(incomplete_error),
                "pos": incomplete_error.pos,
                "line": incomplete_error.lineno,
                "col": incomplete_error.colno,
                "last_100": repr(content[-100:]),
                "around_error": repr(content[max(0, incomplete_error.pos-50):min(len(content), incomplete_error.pos+50)])
            })

            content_fixed = content.rstrip()

            # Fix incomplete trailing values
            # If it ends with an incomplete field, close it
            if content_fixed.endswith(":"):
                # Ends with `:` - missing value
                content_fixed = content_fixed + ' ""'  # Add empty string value
            elif content_fixed.endswith(":\""):
                # Ends with `: "` - incomplete string value
                content_fixed = content_fixed + '"'  # Close the string
            elif content_fixed.endswith((",", "[")):
                # Ends with incomplete array or list
                content_fixed = content_fixed[:-1]  # Remove the trailing comma or bracket start

            # Count open/close brackets to determine what needs closing
            open_braces = content_fixed.count("{") - content_fixed.count("}")
            open_brackets = content_fixed.count("[") - content_fixed.count("]")

            # Close any unclosed structures (arrays first, then objects)
            if open_braces > 0 or open_brackets > 0:
                logger.warning("Closing unclosed structures", extra={"open_braces": open_braces, "open_brackets": open_brackets})
                content_fixed += "]" * open_brackets + "}" * open_braces

            logger.info("Attempting to parse fixed JSON", extra={"original_length": len(content), "fixed_length": len(content_fixed)})

            try:
                itinerary = json.loads(content_fixed)
                logger.info("✓ Successfully parsed fixed JSON!")
            except json.JSONDecodeError as e:
                logger.error("✗ Failed to parse even after fixing", extra={
                    "error": str(e),
                    "pos": e.pos,
                    "line": e.lineno,
                    "col": e.colno,
                    "around_error": repr(content_fixed[max(0, e.pos-50):min(len(content_fixed), e.pos+50)])
                })
                # Save the problematic response for inspection
                import time
                debug_dir = "/app/debug"
                import os
                os.makedirs(debug_dir, exist_ok=True)
                timestamp = int(time.time() * 1000)
                debug_file = f"{debug_dir}/response_{timestamp}.json"
                try:
                    with open(debug_file, 'w') as f:
                        f.write(f"ORIGINAL (length={len(content)}):\n{content}\n\n")
                        f.write(f"FIXED (length={len(content_fixed)}):\n{content_fixed}\n")
                    logger.info(f"Saved debug response to {debug_file}")
                except:
                    pass
                itinerary = None

        # Record metrics and return
        if itinerary is not None:
            metrics.ai_calls.labels(provider="deepseek", status="success").inc()
            logger.info("DeepSeek streaming response parsed successfully", extra={"tokens": total_tokens})
        return itinerary

    except json.JSONDecodeError as e:
        metrics.ai_calls.labels(provider="deepseek", status="failure").inc()
        # Log the problematic portion around the error
        start = max(0, e.pos - 50)
        end = min(len(content), e.pos + 50)
        error_context = content[start:end]

        # Save raw response to file for debugging
        import os
        debug_dir = "/tmp/deepseek_debug"
        os.makedirs(debug_dir, exist_ok=True)
        import time
        timestamp = int(time.time() * 1000)
        debug_file = f"{debug_dir}/response_{timestamp}.json"
        with open(debug_file, 'w') as f:
            f.write(content)

        logger.error(f"Failed to parse DeepSeek response as JSON. Length: {len(content)}, Error at char: {e.pos}. Context around error: {repr(error_context)}. Response saved to {debug_file}", extra={"error": str(e), "content_length": len(content), "error_pos": e.pos, "last_100_chars": repr(content[-100:]), "debug_file": debug_file})
        return None
    except Exception as e:
        metrics.ai_calls.labels(provider="deepseek", status="failure").inc()
        logger.error(f"DeepSeek API call failed: {type(e).__name__}: {str(e)}", extra={"error": str(e), "error_type": type(e).__name__})
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return None


def generate_fallback_itinerary(trip_data: TripCreate) -> Dict[str, Any]:
    """Generate a basic fallback itinerary when DeepSeek is unavailable."""
    num_days = (trip_data.end_date - trip_data.start_date).days + 1
    days = []

    for i in range(num_days):
        day_date = trip_data.start_date + timedelta(days=i)
        days.append({
            "day_number": i + 1,
            "date": str(day_date),
            "title": f"Day {i + 1} in {trip_data.destination}",
            "activities": [
                {
                    "time": "09:00",
                    "name": "Morning Exploration",
                    "description": f"Explore the highlights of {trip_data.destination}",
                    "location": f"{trip_data.destination} city center",
                    "bookable": False,
                    "estimated_cost": "Free - $20",
                },
                {
                    "time": "14:00",
                    "name": "Afternoon Activity",
                    "description": "Visit local attractions and cultural sites",
                    "location": f"{trip_data.destination}",
                    "bookable": False,
                    "estimated_cost": "$15 - $40",
                },
            ],
            "meals": [
                {
                    "time": "12:00",
                    "name": "Lunch",
                    "cuisine": "Local cuisine",
                    "restaurant": f"Local Restaurant - Day {i + 1}",
                    "location": f"{trip_data.destination}",
                    "bookable": True,
                    "phone": None,
                    "estimated_cost": "$15 - $30 per person",
                },
                {
                    "time": "19:00",
                    "name": "Dinner",
                    "cuisine": "Local cuisine",
                    "restaurant": f"Evening Dining - Day {i + 1}",
                    "location": f"{trip_data.destination}",
                    "bookable": True,
                    "phone": None,
                    "estimated_cost": "$25 - $50 per person",
                },
            ],
            "notes": "This is a placeholder itinerary. Configure your DeepSeek API key for AI-generated itineraries.",
        })

    return {
        "summary": f"A {num_days}-day trip to {trip_data.destination} for {trip_data.num_travelers} traveler(s).",
        "highlights": [
            f"Explore {trip_data.destination}",
            "Experience local cuisine",
            "Discover cultural attractions",
        ],
        "days": days,
        "estimated_total_cost": "$50 - $150 per person per day",
        "packing_tips": ["Comfortable walking shoes", "Weather-appropriate clothing", "Travel adapter"],
        "travel_tips": ["Learn basic local phrases", "Keep copies of important documents", "Stay hydrated"],
        "_generated_by": "fallback",
    }


async def generate_itinerary(trip_id: str, trip_data: TripCreate):
    """Background task: generate itinerary with DeepSeek and store in DB."""
    from shared.utils.database import get_db

    logger.info("Generating itinerary", extra={"trip_id": trip_id})

    try:
        prompt = build_itinerary_prompt(trip_data)
        itinerary = await call_deepseek(prompt)

        if not itinerary:
            itinerary = generate_fallback_itinerary(trip_data)

        async with get_db() as db:
            await db.execute(
                update(TripORM)
                .where(TripORM.id == uuid.UUID(trip_id))
                .values(itinerary=itinerary, status="booking")
            )

        # Invalidate cache
        await redis_client.delete(f"trip:{trip_id}")

        # Publish event for other services
        await redis_client.publish("trip_events", {
            "event": "itinerary_generated",
            "trip_id": trip_id,
        })

        source = itinerary.get("_generated_by", "deepseek")
        metrics.itineraries_generated.labels(source=source).inc()
        logger.info("Itinerary generated and stored", extra={"trip_id": trip_id, "generated_by": source})

    except Exception as e:
        metrics.itinerary_generation_failures.inc()
        logger.error("Failed to generate itinerary", extra={"trip_id": trip_id, "error": str(e)})
        try:
            async with get_db() as db:
                await db.execute(
                    update(TripORM)
                    .where(TripORM.id == uuid.UUID(trip_id))
                    .values(status="planning", itinerary={"error": "Failed to generate itinerary. Please try again."})
                )
        except Exception:
            pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
