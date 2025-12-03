from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Literal
from datetime import datetime


class PatientInfo(BaseModel):
    """Patient information for booking"""
    name: str = Field(..., min_length=1, description="Patient's full name")
    email: EmailStr = Field(..., description="Patient's email address")
    phone: str = Field(..., pattern=r"^\+?1?\d{9,15}$", description="Patient's phone number")
    reason: str = Field(..., min_length=5, description="Reason for visit")


class AppointmentRequest(BaseModel):
    """Appointment booking request"""
    appointment_type: Literal["general_consultation", "followup", "physical", "specialist"] = Field(
        ..., description="Type of appointment"
    )
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Appointment date (YYYY-MM-DD)")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="Start time (HH:MM)")
    patient: PatientInfo
    

class TimeSlot(BaseModel):
    """Available time slot"""
    start_time: str = Field(..., description="Start time (HH:MM)")
    end_time: str = Field(..., description="End time (HH:MM)")
    available: bool = Field(default=True, description="Whether slot is available")


class AvailabilityResponse(BaseModel):
    """Response for availability check"""
    date: str
    available_slots: List[TimeSlot]
    message: str


class BookingResponse(BaseModel):
    """Response for booking confirmation"""
    booking_id: str
    status: Literal["confirmed", "pending", "failed"]
    confirmation_code: str
    details: dict
    message: str


class ChatMessage(BaseModel):
    """Chat message from user"""
    message: str = Field(..., min_length=1, description="User message")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    

class ChatResponse(BaseModel):
    """Response from chat agent"""
    response: str = Field(..., description="Agent's response message")
    conversation_id: str = Field(..., description="Conversation ID")
    context: dict = Field(default_factory=dict, description="Additional context")
    suggested_slots: Optional[List[TimeSlot]] = None
    requires_booking: bool = Field(default=False, description="Whether booking action is needed")


class ConversationState(BaseModel):
    """Tracks the state of conversation"""
    conversation_id: str
    phase: Literal["greeting", "understanding_needs", "slot_recommendation", "booking_confirmation", "faq"] = "greeting"
    collected_info: dict = Field(default_factory=dict)
    appointment_preferences: dict = Field(default_factory=dict)
    messages_history: List[dict] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


class FAQQuery(BaseModel):
    """FAQ query request"""
    query: str = Field(..., min_length=3, description="User's question")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of relevant answers to return")


class FAQResponse(BaseModel):
    """FAQ response"""
    query: str
    answers: List[dict]
    relevance_scores: List[float]
