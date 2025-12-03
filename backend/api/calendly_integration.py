"""
Calendly API Integration (Mock Implementation)
For production, integrate with real Calendly API
"""
import os
import httpx
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


class CalendlyIntegration:
    """Mock Calendly API integration"""
    
    def __init__(self):
        """Initialize Calendly integration"""
        self.api_key = os.getenv("CALENDLY_API_KEY", "mock_api_key")
        self.user_uri = os.getenv("CALENDLY_USER_URI", "https://calendly.com/mock-user")
        self.base_url = "https://api.calendly.com"
        self.use_mock = self.api_key == "mock_api_key"
    
    async def get_event_types(self) -> List[Dict]:
        """
        Get available event types from Calendly
        
        In production, this would call:
        GET https://api.calendly.com/event_types?user={user_uri}
        """
        if self.use_mock:
            return self._mock_get_event_types()
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                response = await client.get(
                    f"{self.base_url}/event_types",
                    headers=headers,
                    params={"user": self.user_uri}
                )
                
                response.raise_for_status()
                return response.json().get("collection", [])
        
        except Exception as e:
            print(f"Error fetching event types: {e}")
            return self._mock_get_event_types()
    
    async def get_availability(
        self,
        event_type_uri: str,
        start_date: str,
        end_date: str
    ) -> Dict:
        """
        Get availability for an event type
        
        In production, this would call:
        GET https://api.calendly.com/event_type_available_times
        """
        if self.use_mock:
            return self._mock_get_availability(start_date)
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                params = {
                    "event_type": event_type_uri,
                    "start_time": start_date,
                    "end_time": end_date
                }
                
                response = await client.get(
                    f"{self.base_url}/event_type_available_times",
                    headers=headers,
                    params=params
                )
                
                response.raise_for_status()
                return response.json()
        
        except Exception as e:
            print(f"Error fetching availability: {e}")
            return self._mock_get_availability(start_date)
    
    async def schedule_event(
        self,
        event_type_uri: str,
        start_time: str,
        invitee_name: str,
        invitee_email: str,
        invitee_phone: Optional[str] = None,
        additional_info: Optional[Dict] = None
    ) -> Dict:
        """
        Schedule an event via Calendly
        
        In production, this would call:
        POST https://api.calendly.com/scheduled_events
        """
        if self.use_mock:
            return self._mock_schedule_event(
                start_time, invitee_name, invitee_email
            )
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "event_type": event_type_uri,
                    "start_time": start_time,
                    "invitee": {
                        "name": invitee_name,
                        "email": invitee_email,
                        "phone": invitee_phone,
                        "custom_answers": additional_info or {}
                    }
                }
                
                response = await client.post(
                    f"{self.base_url}/scheduled_events",
                    headers=headers,
                    json=payload
                )
                
                response.raise_for_status()
                return response.json()
        
        except Exception as e:
            print(f"Error scheduling event: {e}")
            return self._mock_schedule_event(
                start_time, invitee_name, invitee_email
            )
    
    async def cancel_event(self, event_uri: str, reason: Optional[str] = None) -> Dict:
        """
        Cancel a scheduled event
        
        In production, this would call:
        POST https://api.calendly.com/scheduled_events/{uuid}/cancellation
        """
        if self.use_mock:
            return self._mock_cancel_event(event_uri, reason)
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {"reason": reason} if reason else {}
                
                response = await client.post(
                    f"{event_uri}/cancellation",
                    headers=headers,
                    json=payload
                )
                
                response.raise_for_status()
                return response.json()
        
        except Exception as e:
            print(f"Error cancelling event: {e}")
            return self._mock_cancel_event(event_uri, reason)
    
    # Mock implementations for development/testing
    
    def _mock_get_event_types(self) -> List[Dict]:
        """Mock event types response"""
        return [
            {
                "uri": "https://api.calendly.com/event_types/consultation",
                "name": "General Consultation",
                "duration": 30,
                "description": "30-minute general consultation",
                "active": True
            },
            {
                "uri": "https://api.calendly.com/event_types/followup",
                "name": "Follow-up Visit",
                "duration": 15,
                "description": "15-minute follow-up appointment",
                "active": True
            },
            {
                "uri": "https://api.calendly.com/event_types/physical",
                "name": "Physical Examination",
                "duration": 45,
                "description": "45-minute physical exam",
                "active": True
            },
            {
                "uri": "https://api.calendly.com/event_types/specialist",
                "name": "Specialist Consultation",
                "duration": 60,
                "description": "60-minute specialist consultation",
                "active": True
            }
        ]
    
    def _mock_get_availability(self, date: str) -> Dict:
        """Mock availability response"""
        date_obj = datetime.strptime(date, "%Y-%m-%d")
        
        available_slots = []
        start_hour = 9
        end_hour = 17
        
        for hour in range(start_hour, end_hour):
            for minute in [0, 30]:
                slot_time = date_obj.replace(hour=hour, minute=minute)
                available_slots.append({
                    "start_time": slot_time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "end_time": (slot_time + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%S"),
                    "available": True
                })
        
        return {
            "date": date,
            "available_slots": available_slots[:10]  # Return first 10 slots
        }
    
    def _mock_schedule_event(
        self,
        start_time: str,
        invitee_name: str,
        invitee_email: str
    ) -> Dict:
        """Mock scheduled event response"""
        import uuid
        
        event_id = str(uuid.uuid4())
        
        return {
            "uri": f"https://api.calendly.com/scheduled_events/{event_id}",
            "name": "Scheduled Event",
            "status": "active",
            "start_time": start_time,
            "invitee": {
                "name": invitee_name,
                "email": invitee_email
            },
            "created_at": datetime.now().isoformat(),
            "confirmation_code": f"MOCK-{event_id[:8].upper()}"
        }
    
    def _mock_cancel_event(self, event_uri: str, reason: Optional[str]) -> Dict:
        """Mock cancellation response"""
        return {
            "resource": {
                "uri": event_uri,
                "cancellation": {
                    "canceled_by": "system",
                    "reason": reason or "User requested cancellation",
                    "canceled_at": datetime.now().isoformat()
                }
            }
        }
