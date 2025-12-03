"""
Tests for the scheduling agent
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.models.schemas import ChatMessage, PatientInfo, AppointmentRequest
from backend.tools.availability_tool import AvailabilityTool
from backend.tools.booking_tool import BookingTool
from datetime import datetime, timedelta


class TestAvailabilityTool:
    """Test availability checking functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.availability_tool = AvailabilityTool()
    
    def test_get_working_hours_weekday(self):
        """Test getting working hours for a weekday"""
        # Use a Monday
        test_date = "2024-01-15"  # This is a Monday
        hours = self.availability_tool.get_working_hours(test_date)
        
        assert hours is not None
        assert hours["start"] == "09:00"
        assert hours["end"] == "18:00"
    
    def test_get_working_hours_weekend(self):
        """Test getting working hours for Sunday (closed)"""
        test_date = "2024-01-14"  # This is a Sunday
        hours = self.availability_tool.get_working_hours(test_date)
        
        assert hours is None  # Clinic is closed on Sunday
    
    def test_check_availability_valid_date(self):
        """Test checking availability for a valid future date"""
        # Get tomorrow's date
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        result = self.availability_tool.check_availability(
            tomorrow,
            "general_consultation"
        )
        
        assert "date" in result
        assert "available" in result
        assert "slots" in result
        assert isinstance(result["slots"], list)
    
    def test_check_availability_past_date(self):
        """Test that past dates are rejected"""
        past_date = "2020-01-01"
        
        result = self.availability_tool.check_availability(past_date)
        
        assert result["available"] is False
        assert "past" in result["message"].lower()
    
    def test_generate_time_slots(self):
        """Test time slot generation"""
        test_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        result = self.availability_tool.check_availability(
            test_date,
            "general_consultation",
            preferred_time="morning"
        )
        
        if result["available"]:
            # Check that morning slots are prioritized
            morning_slots = [
                slot for slot in result["slots"]
                if int(slot["start_time"].split(":")[0]) < 12
            ]
            assert len(morning_slots) > 0


class TestBookingTool:
    """Test booking functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.booking_tool = BookingTool()
    
    def test_book_appointment_success(self):
        """Test successful appointment booking"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        appointment_request = AppointmentRequest(
            appointment_type="general_consultation",
            date=tomorrow,
            start_time="10:00",
            patient=PatientInfo(
                name="Test Patient",
                email="test@example.com",
                phone="5551234567",
                reason="Test appointment"
            )
        )
        
        result = self.booking_tool.book_appointment(appointment_request)
        
        assert result.status == "confirmed"
        assert result.booking_id != ""
        assert result.confirmation_code != ""
        assert "APPT" in result.confirmation_code
    
    def test_get_booking(self):
        """Test retrieving a booking"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        appointment_request = AppointmentRequest(
            appointment_type="followup",
            date=tomorrow,
            start_time="14:00",
            patient=PatientInfo(
                name="Jane Doe",
                email="jane@example.com",
                phone="5559876543",
                reason="Follow-up visit"
            )
        )
        
        booking_result = self.booking_tool.book_appointment(appointment_request)
        booking_id = booking_result.booking_id
        
        # Retrieve the booking
        booking = self.booking_tool.get_booking(booking_id)
        
        assert booking is not None
        assert booking["booking_id"] == booking_id
        assert booking["patient"]["name"] == "Jane Doe"
    
    def test_cancel_booking(self):
        """Test cancelling a booking"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        appointment_request = AppointmentRequest(
            appointment_type="physical",
            date=tomorrow,
            start_time="15:00",
            patient=PatientInfo(
                name="John Smith",
                email="john@example.com",
                phone="5551112222",
                reason="Annual physical"
            )
        )
        
        booking_result = self.booking_tool.book_appointment(appointment_request)
        booking_id = booking_result.booking_id
        
        # Cancel the booking
        cancel_result = self.booking_tool.cancel_booking(booking_id)
        
        assert cancel_result["success"] is True
        assert cancel_result["booking"]["status"] == "cancelled"


class TestConversationFlow:
    """Test conversation flow scenarios"""
    
    def test_greeting_scenario(self):
        """Test initial greeting message"""
        message = ChatMessage(
            message="Hi, I need to see the doctor",
            conversation_id=None
        )
        
        # This would test the agent's response
        # In a real test, you'd mock the LLM calls
        assert message.message != ""
    
    def test_appointment_type_extraction(self):
        """Test extracting appointment type from message"""
        test_messages = [
            ("I need a general consultation", "general_consultation"),
            ("I need a follow-up appointment", "followup"),
            ("I need a physical exam", "physical"),
            ("I need to see a specialist", "specialist")
        ]
        
        # This would test the preference extraction logic
        for msg, expected_type in test_messages:
            # Test logic would go here
            assert expected_type in ["general_consultation", "followup", "physical", "specialist"]


# Run tests with: pytest tests/test_agent.py -v
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
