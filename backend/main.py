"""
FastAPI Main Application
Medical Appointment Scheduling Agent
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

from .api import chat
from .models.schemas import TimeSlot, AvailabilityResponse
from .tools.availability_tool import AvailabilityTool
from .tools.booking_tool import BookingTool

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Medical Appointment Scheduling Agent API",
    description="Intelligent conversational agent for scheduling medical appointments",
    version="1.0.0"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api", tags=["chat"])

# Initialize tools
availability_tool = AvailabilityTool()
booking_tool = BookingTool()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Medical Appointment Scheduling Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/availability/{date}", response_model=AvailabilityResponse)
async def get_availability(date: str, appointment_type: str = "general_consultation"):
    """
    Get available time slots for a specific date
    
    Args:
        date: Date in YYYY-MM-DD format
        appointment_type: Type of appointment
        
    Returns:
        Available time slots
    """
    result = availability_tool.check_availability(date, appointment_type)
    
    slots = [
        TimeSlot(
            start_time=slot["start_time"],
            end_time=slot["end_time"],
            available=slot["available"]
        )
        for slot in result["slots"]
    ]
    
    return AvailabilityResponse(
        date=date,
        available_slots=slots,
        message=result["message"]
    )


@app.get("/api/booking/{booking_id}")
async def get_booking(booking_id: str):
    """
    Get booking details
    
    Args:
        booking_id: Booking ID
        
    Returns:
        Booking details
    """
    booking = booking_tool.get_booking(booking_id)
    
    if not booking:
        return {"error": "Booking not found"}
    
    return booking


@app.post("/api/booking/{booking_id}/cancel")
async def cancel_booking(booking_id: str):
    """
    Cancel a booking
    
    Args:
        booking_id: Booking ID to cancel
        
    Returns:
        Cancellation confirmation
    """
    result = booking_tool.cancel_booking(booking_id)
    return result


# Development server runner
if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", 8000))
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    
    uvicorn.run(
        "backend.main:app",
        host=host,
        port=port,
        reload=True
    )
