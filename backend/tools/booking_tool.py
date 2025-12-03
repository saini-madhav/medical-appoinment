"""
Tool for booking appointments
"""
import json
import uuid
import random
import string
from datetime import datetime
from typing import Dict
from ..models.schemas import AppointmentRequest, BookingResponse


class BookingTool:
    """Manages appointment bookings"""
    
    def __init__(self, schedule_path: str = "./data/doctor_schedule.json"):
        """
        Initialize booking tool
        
        Args:
            schedule_path: Path to doctor schedule JSON file
        """
        self.schedule_path = schedule_path
        self.bookings = {}  # In-memory storage for demo purposes
    
    def _generate_confirmation_code(self) -> str:
        """Generate a random confirmation code"""
        prefix = "APPT"
        random_part = ''.join(random.choices(string.digits, k=4))
        suffix = ''.join(random.choices(string.ascii_uppercase, k=3))
        return f"{prefix}-{datetime.now().year}-{random_part}{suffix}"
    
    def _calculate_end_time(self, start_time: str, duration: int) -> str:
        """Calculate end time based on start time and duration"""
        start_dt = datetime.strptime(start_time, "%H:%M")
        end_dt = start_dt.replace(hour=start_dt.hour, minute=start_dt.minute + duration)
        
        # Handle hour overflow
        total_minutes = start_dt.hour * 60 + start_dt.minute + duration
        end_hour = total_minutes // 60
        end_minute = total_minutes % 60
        
        return f"{end_hour:02d}:{end_minute:02d}"
    
    def book_appointment(self, appointment_request: AppointmentRequest) -> BookingResponse:
        """
        Book an appointment
        
        Args:
            appointment_request: Appointment booking request
            
        Returns:
            BookingResponse with booking confirmation
        """
        try:
            # Generate booking ID and confirmation code
            booking_id = str(uuid.uuid4())
            confirmation_code = self._generate_confirmation_code()
            
            # Get appointment duration
            with open(self.schedule_path, 'r') as f:
                schedule_data = json.load(f)
            
            duration = schedule_data.get("appointment_durations", {}).get(
                appointment_request.appointment_type, 30
            )
            
            # Calculate end time
            end_time = self._calculate_end_time(appointment_request.start_time, duration)
            
            # Create booking record
            booking_details = {
                "booking_id": booking_id,
                "confirmation_code": confirmation_code,
                "appointment_type": appointment_request.appointment_type,
                "date": appointment_request.date,
                "start_time": appointment_request.start_time,
                "end_time": end_time,
                "duration": duration,
                "patient": {
                    "name": appointment_request.patient.name,
                    "email": appointment_request.patient.email,
                    "phone": appointment_request.patient.phone,
                    "reason": appointment_request.patient.reason
                },
                "status": "confirmed",
                "booked_at": datetime.now().isoformat(),
                "doctor": "Dr. Sarah Johnson"
            }
            
            # Store booking (in real app, this would go to a database)
            self.bookings[booking_id] = booking_details
            
            # In a real application, you would also:
            # 1. Update the doctor's schedule
            # 2. Send confirmation email
            # 3. Create calendar event via Calendly API
            # 4. Send SMS notification
            
            return BookingResponse(
                booking_id=booking_id,
                status="confirmed",
                confirmation_code=confirmation_code,
                details=booking_details,
                message="Appointment successfully booked!"
            )
            
        except Exception as e:
            return BookingResponse(
                booking_id="",
                status="failed",
                confirmation_code="",
                details={},
                message=f"Booking failed: {str(e)}"
            )
    
    def get_booking(self, booking_id: str) -> Dict:
        """
        Retrieve booking details
        
        Args:
            booking_id: Booking ID
            
        Returns:
            Booking details dictionary
        """
        return self.bookings.get(booking_id, {})
    
    def cancel_booking(self, booking_id: str) -> Dict:
        """
        Cancel a booking
        
        Args:
            booking_id: Booking ID to cancel
            
        Returns:
            Cancellation confirmation
        """
        if booking_id in self.bookings:
            booking = self.bookings[booking_id]
            booking["status"] = "cancelled"
            booking["cancelled_at"] = datetime.now().isoformat()
            
            return {
                "success": True,
                "message": "Appointment cancelled successfully",
                "booking": booking
            }
        
        return {
            "success": False,
            "message": "Booking not found"
        }
    
    def reschedule_booking(
        self,
        booking_id: str,
        new_date: str,
        new_start_time: str
    ) -> Dict:
        """
        Reschedule a booking
        
        Args:
            booking_id: Booking ID to reschedule
            new_date: New date (YYYY-MM-DD)
            new_start_time: New start time (HH:MM)
            
        Returns:
            Rescheduling confirmation
        """
        if booking_id in self.bookings:
            booking = self.bookings[booking_id]
            
            # Store old details
            old_date = booking["date"]
            old_time = booking["start_time"]
            
            # Update booking
            booking["date"] = new_date
            booking["start_time"] = new_start_time
            booking["end_time"] = self._calculate_end_time(
                new_start_time,
                booking["duration"]
            )
            booking["rescheduled_at"] = datetime.now().isoformat()
            booking["previous_booking"] = {
                "date": old_date,
                "start_time": old_time
            }
            
            return {
                "success": True,
                "message": "Appointment rescheduled successfully",
                "booking": booking
            }
        
        return {
            "success": False,
            "message": "Booking not found"
        }
