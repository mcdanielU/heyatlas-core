"""
DeepSeek LLM Client for itinerary generation.
"""

import os
from typing import Dict, Any, List
from openai import OpenAI

class DeepSeekClient:
    """Client for interacting with DeepSeek API."""
    
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        # DeepSeek API is OpenAI-compatible
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def generate_itinerary(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        num_travelers: int,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a detailed trip itinerary using DeepSeek.
        
        Args:
            destination: Where the user is traveling
            start_date: Trip start date (YYYY-MM-DD)
            end_date: Trip end date (YYYY-MM-DD)
            num_travelers: Number of people traveling
            preferences: User preferences (interests, budget, dietary restrictions, etc.)
        
        Returns:
            Structured itinerary as a dictionary
        """
        prompt = self._build_itinerary_prompt(
            destination, start_date, end_date, num_travelers, preferences
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert travel planner. Generate detailed, practical itineraries in JSON format."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=4000,
            response_format={"type": "json_object"}  # Force JSON response
        )
        
        # Parse the response
        import json
        itinerary_json = response.choices[0].message.content
        itinerary = json.loads(itinerary_json)
        
        return itinerary
    
    def _build_itinerary_prompt(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        num_travelers: int,
        preferences: Dict[str, Any]
    ) -> str:
        """Build the prompt for DeepSeek."""
        
        # Extract preferences
        interests = preferences.get("interests", [])
        budget = preferences.get("budget", "moderate")
        dietary_restrictions = preferences.get("dietary_restrictions", [])
        pace = preferences.get("pace", "moderate")
        
        prompt = f"""Create a detailed {destination} itinerary from {start_date} to {end_date} for {num_travelers} traveler(s).

**Preferences:**
- Interests: {', '.join(interests) if interests else 'general sightseeing'}
- Budget: {budget}
- Dietary restrictions: {', '.join(dietary_restrictions) if dietary_restrictions else 'none'}
- Pace: {pace}

**Requirements:**
1. Provide a day-by-day breakdown
2. Include 3 meals per day with restaurant names and phone numbers for booking
3. Suggest 2-3 activities per day based on interests
4. Include approximate timing for each activity
5. Add transportation notes between locations
6. Include insider tips and local recommendations

**Format as JSON:**
{{
  "overview": {{
    "destination": "{destination}",
    "duration_days": <number>,
    "best_for": "<who this itinerary is perfect for>",
    "total_estimated_cost": "<range in USD>"
  }},
  "days": [
    {{
      "day_number": 1,
      "date": "{start_date}",
      "theme": "<day theme>",
      "activities": [
        {{
          "time": "9:00 AM",
          "type": "activity",
          "name": "<activity name>",
          "description": "<brief description>",
          "duration_minutes": <number>,
          "location": "<address>",
          "cost_usd": "<estimated cost>",
          "booking_required": <true/false>,
          "insider_tip": "<local tip>"
        }}
      ],
      "meals": [
        {{
          "time": "12:30 PM",
          "type": "lunch",
          "restaurant_name": "<name>",
          "cuisine": "<type>",
          "phone": "<phone number with country code>",
          "address": "<full address>",
          "why_visit": "<what makes it special>",
          "must_try_dish": "<signature dish>",
          "avg_cost_per_person": "<USD>",
          "booking_required": <true/false>
        }}
      ],
      "transportation_notes": "<how to get around this day>",
      "evening_suggestion": "<optional evening activity>"
    }}
  ],
  "bookable_venues": [
    {{
      "name": "<venue name>",
      "type": "restaurant|activity|tour",
      "phone": "<phone with country code>",
      "recommended_date": "<YYYY-MM-DD>",
      "recommended_time": "<HH:MM>",
      "party_size": {num_travelers},
      "priority": "high|medium|low"
    }}
  ],
  "packing_tips": ["<tip 1>", "<tip 2>"],
  "local_customs": ["<custom 1>", "<custom 2>"],
  "emergency_contacts": {{
    "embassy": "<phone>",
    "police": "<number>",
    "medical": "<number>"
  }}
}}

Make it detailed, practical, and exciting!"""
        
        return prompt


# Singleton instance
deepseek_client = DeepSeekClient()