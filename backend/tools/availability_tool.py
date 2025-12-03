"""
Tool for checking appointment availability
"""
import json
from datetime import datetime, timedelta, time
from typing import List, Dict, Optional
import os


class AvailabilityTool:
    """Manages appointment availability checking"""
    
    def __init__(self, schedule_path: str = "./data/doctor_schedule.json"):
        """
        Initialize availability tool
        
        Args:
            schedule_path: Path to doctor schedule JSON file
        """
        self.schedule_path = schedule_path
        self.schedule_data = self._load_schedule()
    
    def _load_schedule(self) -> Dict:
        """Load doctor schedule from JSON file"""
        with open(self.schedule_path, 'r') as f:
            return json.load(f)
    
    def _parse_time(self, time_str: str) -> time:
        """Parse time string to time object"""
        return datetime.strptime(time_str, "%H:%M").time()
    
    def _time_to_minutes(self, t: time) -> int:
        """Convert time to minutes since midnight"""
        return t.hour * 60 + t.minute
    
    def _minutes_to_time(self, minutes: int) -> time:
        """Convert minutes since midnight to time object"""
        return time(hour=minutes // 60, minute=minutes % 60)
    
    def get_working_hours(self, date_str: str) -> Optional[Dict]:
        """
        Get working hours for a specific date
        
        Args:
            date_str: Date in YYYY-MM-DD format
            
        Returns:
            Dictionary with start, end, and break times, or None if not working
        """
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        day_name = date_obj.strftime("%A").lower()
        
        working_hours = self.schedule_data.get("working_hours", {}).get(day_name)
        
        if not working_hours:
            return None
        
        return working_hours
    
    def get_existing_appointments(self, date_str: str) -> List[Dict]:
        """
        Get existing appointments for a specific date
        
        Args:
            date_str: Date in YYYY-MM-DD format
            
        Returns:
            List of existing appointments
        """
        existing = self.schedule_data.get("existing_appointments", [])
        return [apt for apt in existing if apt["date"] == date_str]
    
    def check_availability(
        self,
        date_str: str,
        appointment_type: str = "general_consultation",
        preferred_time: Optional[str] = None
    ) -> Dict:
        """
        Check availability for a specific date and appointment type
        
        Args:
            date_str: Date in YYYY-MM-DD format
            appointment_type: Type of appointment
            preferred_time: Optional preferred time (morning/afternoon/evening)
            
        Returns:
            Dictionary with available slots
        """
        # Check if date is in the past
        today = datetime.now().date()
        check_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        if check_date < today:
            return {
                "date": date_str,
                "available": False,
                "slots": [],
                "message": "Cannot book appointments in the past"
            }
        
        # Check if too far in advance
        advance_booking_days = self.schedule_data.get("advance_booking_days", 90)
        if (check_date - today).days > advance_booking_days:
            return {
                "date": date_str,
                "available": False,
                "slots": [],
                "message": f"Cannot book more than {advance_booking_days} days in advance"
            }
        
        # Get working hours
        working_hours = self.get_working_hours(date_str)
        if not working_hours:
            return {
                "date": date_str,
                "available": False,
                "slots": [],
                "message": "Doctor is not available on this date"
            }
        
        # Get appointment duration
        duration = self.schedule_data.get("appointment_durations", {}).get(
            appointment_type, 30
        )
        
        # Get existing appointments
        existing_appointments = self.get_existing_appointments(date_str)
        
        # Generate all possible slots
        available_slots = self._generate_available_slots(
            working_hours,
            existing_appointments,
            duration,
            preferred_time
        )
        
        # Check same-day booking cutoff
        if check_date == today:
            cutoff_time = self._parse_time(
                self.schedule_data.get("same_day_booking_cutoff", "16:00")
            )
            current_time = datetime.now().time()
            
            if current_time >= cutoff_time:
                return {
                    "date": date_str,
                    "available": False,
                    "slots": [],
                    "message": f"Same-day booking cutoff has passed. Please call (555) 123-4567 for urgent appointments."
                }
            
            # Filter out slots that have already passed
            available_slots = [
                slot for slot in available_slots
                if self._parse_time(slot["start_time"]) > current_time
            ]
        
        return {
            "date": date_str,
            "available": len(available_slots) > 0,
            "slots": available_slots,
            "message": f"Found {len(available_slots)} available slots" if available_slots else "No available slots for this date"
        }
    
    def _generate_available_slots(
        self,
        working_hours: Dict,
        existing_appointments: List[Dict],
        duration: int,
        preferred_time: Optional[str] = None
    ) -> List[Dict]:
        """Generate list of available time slots"""
        slots = []
        
        # Parse working hours
        start_time = self._parse_time(working_hours["start"])
        end_time = self._parse_time(working_hours["end"])
        
        # Handle break time
        break_start = None
        break_end = None
        if working_hours.get("break"):
            break_start = self._parse_time(working_hours["break"]["start"])
            break_end = self._parse_time(working_hours["break"]["end"])
        
        # Convert to minutes
        current_minutes = self._time_to_minutes(start_time)
        end_minutes = self._time_to_minutes(end_time)
        
        # Create list of blocked times from existing appointments
        blocked_times = []
        for apt in existing_appointments:
            apt_start = self._time_to_minutes(self._parse_time(apt["start_time"]))
            apt_end = self._time_to_minutes(self._parse_time(apt["end_time"]))
            blocked_times.append((apt_start, apt_end))
        
        # Generate slots
        while current_minutes + duration <= end_minutes:
            slot_end = current_minutes + duration
            
            # Check if slot overlaps with break
            if break_start and break_end:
                break_start_min = self._time_to_minutes(break_start)
                break_end_min = self._time_to_minutes(break_end)
                
                if not (slot_end <= break_start_min or current_minutes >= break_end_min):
                    current_minutes += 15  # Move to next 15-minute interval
                    continue
            
            # Check if slot overlaps with existing appointments
            is_blocked = False
            for blocked_start, blocked_end in blocked_times:
                if not (slot_end <= blocked_start or current_minutes >= blocked_end):
                    is_blocked = True
                    break
            
            if not is_blocked:
                slot_start_time = self._minutes_to_time(current_minutes)
                slot_end_time = self._minutes_to_time(slot_end)
                
                # Filter by preferred time if specified
                if self._matches_preferred_time(slot_start_time, preferred_time):
                    slots.append({
                        "start_time": slot_start_time.strftime("%H:%M"),
                        "end_time": slot_end_time.strftime("%H:%M"),
                        "available": True
                    })
            
            current_minutes += 15  # Move to next 15-minute interval
        
        return slots
    
    def _matches_preferred_time(self, slot_time: time, preferred: Optional[str]) -> bool:
        """Check if slot matches preferred time of day"""
        if not preferred:
            return True
        
        hour = slot_time.hour
        preferred_lower = preferred.lower()
        
        if "morning" in preferred_lower:
            return 6 <= hour < 12
        elif "afternoon" in preferred_lower:
            return 12 <= hour < 17
        elif "evening" in preferred_lower:
            return 17 <= hour < 21
        
        return True
    
    def get_alternative_dates(self, start_date: str, days_ahead: int = 7) -> List[str]:
        """
        Get list of alternative dates with availability
        
        Args:
            start_date: Starting date in YYYY-MM-DD format
            days_ahead: Number of days to check ahead
            
        Returns:
            List of dates with available slots
        """
        start = datetime.strptime(start_date, "%Y-%m-%d")
        alternative_dates = []
        
        for i in range(1, days_ahead + 1):
            check_date = start + timedelta(days=i)
            date_str = check_date.strftime("%Y-%m-%d")
            
            availability = self.check_availability(date_str)
            if availability["available"]:
                alternative_dates.append(date_str)
        
        return alternative_dates
