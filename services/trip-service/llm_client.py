"""
DeepSeek LLM Client for itinerary generation.
"""

import os
import json
import re
from typing import Dict, Any
from openai import OpenAI

class DeepSeekClient:
    """Client for interacting with DeepSeek API."""
    
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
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
        """Generate a detailed trip itinerary using DeepSeek."""
        
        prompt = self._build_itinerary_prompt(
            destination, start_date, end_date, num_travelers, preferences
        )
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert travel planner. Generate detailed, practical itineraries in valid JSON format. Ensure all strings are properly escaped and JSON is valid."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=4000
                )
                
                # Get response content
                itinerary_text = response.choices[0].message.content
                
                # Try to extract JSON if wrapped in markdown
                if "```json" in itinerary_text:
                    json_match = re.search(r'```json\s*(\{.*?\})\s*```', itinerary_text, re.DOTALL)
                    if json_match:
                        itinerary_text = json_match.group(1)
                elif "```" in itinerary_text:
                    json_match = re.search(r'```\s*(\{.*?\})\s*```', itinerary_text, re.DOTALL)
                    if json_match:
                        itinerary_text = json_match.group(1)
                
                # Parse JSON
                itinerary = json.loads(itinerary_text)
                
                print(f"✅ Successfully parsed itinerary with {len(itinerary.get('days', []))} days")
                return itinerary
                
            except json.JSONDecodeError as e:
                print(f"⚠️ JSON parse error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt == max_retries - 1:
                    # Last attempt failed, return a basic itinerary
                    print("❌ All attempts failed, returning basic itinerary")
                    return self._create_fallback_itinerary(destination, start_date, end_date, num_travelers)
                continue
            
            except Exception as e:
                print(f"❌ Error generating itinerary: {str(e)}")
                raise
        
        return self._create_fallback_itinerary(destination, start_date, end_date, num_travelers)
    
    def _create_fallback_itinerary(self, destination: str, start_date: str, end_date: str, num_travelers: int) -> Dict[str, Any]:
        """Create a basic fallback itinerary when JSON parsing fails."""
        from datetime import datetime, timedelta
        
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        num_days = (end - start).days + 1
        
        return {
            "overview": {
                "destination": destination,
                "duration_days": num_days,
                "best_for": f"{num_travelers} travelers exploring {destination}",
                "total_estimated_cost": "$1000-1500 per person"
            },
            "days": [
                {
                    "day_number": i,
                    "date": (start + timedelta(days=i-1)).strftime("%Y-%m-%d"),
                    "theme": f"Day {i} in {destination}",
                    "meals": [
                        {
                            "time": "12:00 PM",
                            "type": "lunch",
                            "restaurant_name": f"Local Restaurant {i}",
                            "phone": "+1-555-0100",
                            "booking_required": True
                        },
                        {
                            "time": "7:00 PM",
                            "type": "dinner",
                            "restaurant_name": f"Evening Dining {i}",
                            "phone": "+1-555-0200",
                            "booking_required": True
                        }
                    ]
                }
                for i in range(1, num_days + 1)
            ],
            "bookable_venues": [],
            "note": "This is a basic itinerary. AI generation encountered an error. Please try again."
        }
    
    def _build_itinerary_prompt(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        num_travelers: int,
        preferences: Dict[str, Any]
    ) -> str:
        """Build the prompt for DeepSeek."""
        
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

**CRITICAL: Return ONLY valid JSON. No markdown, no code blocks, no explanations. Just pure JSON.**

**Format:**
{{
  "overview": {{
    "destination": "{destination}",
    "duration_days": <number>,
    "best_for": "<description>",
    "total_estimated_cost": "<range>"
  }},
  "days": [
    {{
      "day_number": 1,
      "date": "{start_date}",
      "theme": "<theme>",
      "activities": [
        {{
          "time": "9:00 AM",
          "type": "activity",
          "name": "<name>",
          "description": "<description>",
          "duration_minutes": 120,
          "location": "<address>",
          "cost_usd": "$20",
          "booking_required": false,
          "insider_tip": "<tip>"
        }}
      ],
      "meals": [
        {{
          "time": "12:30 PM",
          "type": "lunch",
          "restaurant_name": "<name>",
          "cuisine": "<type>",
          "phone": "<phone with country code>",
          "address": "<address>",
          "why_visit": "<reason>",
          "must_try_dish": "<dish>",
          "avg_cost_per_person": "$30",
          "booking_required": true
        }}
      ],
      "transportation_notes": "<notes>",
      "evening_suggestion": "<suggestion>"
    }}
  ],
  "bookable_venues": [
    {{
      "name": "<venue>",
      "type": "restaurant",
      "phone": "<phone>",
      "recommended_date": "{start_date}",
      "recommended_time": "19:00",
      "party_size": {num_travelers},
      "priority": "high"
    }}
  ],
  "packing_tips": ["<tip>"],
  "local_customs": ["<custom>"],
  "emergency_contacts": {{
    "embassy": "<phone>",
    "police": "<number>",
    "medical": "<number>"
  }}
}}

Include 2-3 activities and 2-3 meals per day. Make it detailed and practical!"""
        
        return prompt


deepseek_client = DeepSeekClient()