"""
Main Scheduling Agent with conversational AI
"""
import os
import uuid
import re
from datetime import datetime
from typing import Dict, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

from ..models.schemas import (
    ChatMessage, ChatResponse, ConversationState,
    AppointmentRequest, PatientInfo
)
from ..rag.faq_rag import FAQRAG
from ..tools.availability_tool import AvailabilityTool
from ..tools.booking_tool import BookingTool
from .prompts import (
    SYSTEM_PROMPT, UNDERSTANDING_NEEDS_PROMPT,
    SLOT_RECOMMENDATION_PROMPT, BOOKING_CONFIRMATION_PROMPT,
    FAQ_CONTEXT_PROMPT, CONFIRMATION_MESSAGE_TEMPLATE
)

load_dotenv()


class SchedulingAgent:
    """Intelligent conversational agent for appointment scheduling"""
    
    def __init__(self):
        """Initialize the scheduling agent"""
        # Initialize LLM client
        self.llm_provider = os.getenv("LLM_PROVIDER", "openai")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        
        if self.llm_provider == "openai":
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Initialize tools
        self.faq_rag = FAQRAG()
        self.availability_tool = AvailabilityTool()
        self.booking_tool = BookingTool()
        
        # Store conversation states
        self.conversations: Dict[str, ConversationState] = {}
    
    def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """Call the LLM with messages"""
        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"I apologize, I'm having trouble processing that. Error: {str(e)}"
    
    def _detect_intent(self, message: str) -> str:
        """Detect user intent from message"""
        message_lower = message.lower()
        
        # FAQ intent patterns
        faq_keywords = [
            "where", "location", "address", "parking", "hours", "open",
            "insurance", "accept", "payment", "cost", "price",
            "what to bring", "documents", "policy", "cancel", "late"
        ]
        
        if any(keyword in message_lower for keyword in faq_keywords):
            return "faq"
        
        # Booking intent patterns
        booking_keywords = [
            "appointment", "schedule", "book", "see doctor", "visit",
            "available", "slot", "time", "date"
        ]
        
        if any(keyword in message_lower for keyword in booking_keywords):
            return "booking"
        
        return "general"
    
    def _extract_appointment_preferences(self, message: str, conversation_state: ConversationState) -> Dict:
        """Extract appointment preferences from user message"""
        preferences = conversation_state.appointment_preferences.copy()
        message_lower = message.lower()
        
        # Extract appointment type
        if "general" in message_lower or "consultation" in message_lower:
            preferences["appointment_type"] = "general_consultation"
        elif "follow" in message_lower and "up" in message_lower:
            preferences["appointment_type"] = "followup"
        elif "physical" in message_lower or "checkup" in message_lower:
            preferences["appointment_type"] = "physical"
        elif "specialist" in message_lower:
            preferences["appointment_type"] = "specialist"
        
        # Extract time preference
        if "morning" in message_lower:
            preferences["preferred_time"] = "morning"
        elif "afternoon" in message_lower:
            preferences["preferred_time"] = "afternoon"
        elif "evening" in message_lower:
            preferences["preferred_time"] = "evening"
        
        # Extract date patterns (simple extraction)
        # In production, use a library like dateparser for robust date extraction
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{1,2}/\d{1,2}/\d{4}',  # MM/DD/YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, message)
            if match:
                try:
                    date_str = match.group(0)
                    if '/' in date_str:
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    else:
                        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                    preferences["preferred_date"] = date_obj.strftime("%Y-%m-%d")
                except:
                    pass
        
        # Handle relative dates
        if "today" in message_lower:
            preferences["preferred_date"] = datetime.now().strftime("%Y-%m-%d")
        elif "tomorrow" in message_lower:
            from datetime import timedelta
            tomorrow = datetime.now() + timedelta(days=1)
            preferences["preferred_date"] = tomorrow.strftime("%Y-%m-%d")
        elif "next week" in message_lower:
            from datetime import timedelta
            next_week = datetime.now() + timedelta(days=7)
            preferences["preferred_date"] = next_week.strftime("%Y-%m-%d")
        
        return preferences
    
    def _extract_patient_info(self, message: str, existing_info: Dict) -> Dict:
        """Extract patient information from message"""
        info = existing_info.copy()
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, message)
        if email_match:
            info["email"] = email_match.group(0)
        
        # Extract phone (basic pattern)
        phone_pattern = r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b'
        phone_match = re.search(phone_pattern, message)
        if phone_match:
            info["phone"] = ''.join(phone_match.groups())
        
        return info
    
    def process_message(self, chat_message: ChatMessage) -> ChatResponse:
        """
        Process user message and generate response
        
        Args:
            chat_message: User's chat message
            
        Returns:
            Agent's response
        """
        # Get or create conversation state
        conversation_id = chat_message.conversation_id or str(uuid.uuid4())
        
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = ConversationState(
                conversation_id=conversation_id,
                phase="greeting"
            )
        
        conversation_state = self.conversations[conversation_id]
        user_message = chat_message.message
        
        # Add message to history
        conversation_state.messages_history.append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Detect intent
        intent = self._detect_intent(user_message)
        
        # Handle FAQ
        if intent == "faq" and conversation_state.phase != "booking_confirmation":
            return self._handle_faq(user_message, conversation_state)
        
        # Handle booking flow
        return self._handle_booking_flow(user_message, conversation_state)
    
    def _handle_faq(self, message: str, conversation_state: ConversationState) -> ChatResponse:
        """Handle FAQ questions"""
        # Retrieve relevant information
        faq_result = self.faq_rag.answer_faq(message, top_k=3)
        
        # Generate response using LLM
        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT.format(current_datetime=datetime.now().strftime("%Y-%m-%d %H:%M"))
        }
        
        faq_prompt = FAQ_CONTEXT_PROMPT.format(
            faq_context=faq_result["answer"],
            user_question=message
        )
        
        messages = [
            system_message,
            {"role": "user", "content": faq_prompt}
        ]
        
        response_text = self._call_llm(messages)
        
        # Add response to history
        conversation_state.messages_history.append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat()
        })
        
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_state.conversation_id,
            context={"intent": "faq", "sources": faq_result["sources"][:2]}
        )
    
    def _handle_booking_flow(self, message: str, conversation_state: ConversationState) -> ChatResponse:
        """Handle appointment booking conversation flow"""
        # Extract preferences and patient info
        preferences = self._extract_appointment_preferences(message, conversation_state)
        conversation_state.appointment_preferences.update(preferences)
        
        patient_info = self._extract_patient_info(
            message,
            conversation_state.collected_info.get("patient_info", {})
        )
        conversation_state.collected_info["patient_info"] = patient_info
        
        # Determine phase and generate appropriate response
        if conversation_state.phase == "greeting":
            response_text = self._handle_greeting_phase(message, conversation_state)
        
        elif conversation_state.phase == "understanding_needs":
            response_text = self._handle_understanding_phase(message, conversation_state)
        
        elif conversation_state.phase == "slot_recommendation":
            response_text = self._handle_slot_recommendation_phase(message, conversation_state)
        
        elif conversation_state.phase == "booking_confirmation":
            response_text = self._handle_booking_confirmation_phase(message, conversation_state)
        
        else:
            response_text = "I'm here to help you schedule an appointment. What brings you in today?"
            conversation_state.phase = "understanding_needs"
        
        # Add response to history
        conversation_state.messages_history.append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat()
        })
        
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_state.conversation_id,
            context={
                "phase": conversation_state.phase,
                "preferences": conversation_state.appointment_preferences
            }
        )
    
    def _handle_greeting_phase(self, message: str, conversation_state: ConversationState) -> str:
        """Handle initial greeting phase"""
        conversation_state.phase = "understanding_needs"
        
        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT.format(current_datetime=datetime.now().strftime("%Y-%m-%d %H:%M"))
        }
        
        messages = [
            system_message,
            {"role": "user", "content": message}
        ]
        
        return self._call_llm(messages)
    
    def _handle_understanding_phase(self, message: str, conversation_state: ConversationState) -> str:
        """Handle understanding patient needs phase"""
        preferences = conversation_state.appointment_preferences
        
        # Check if we have enough information to suggest slots
        if preferences.get("appointment_type") and preferences.get("preferred_date"):
            conversation_state.phase = "slot_recommendation"
            return self._handle_slot_recommendation_phase(message, conversation_state)
        
        # Ask for missing information
        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT.format(current_datetime=datetime.now().strftime("%Y-%m-%d %H:%M"))
        }
        
        prompt = UNDERSTANDING_NEEDS_PROMPT.format(user_message=message)
        
        messages = [
            system_message,
            {"role": "user", "content": prompt}
        ]
        
        return self._call_llm(messages)
    
    def _handle_slot_recommendation_phase(self, message: str, conversation_state: ConversationState) -> str:
        """Handle slot recommendation phase"""
        preferences = conversation_state.appointment_preferences
        
        # Check availability
        date = preferences.get("preferred_date", datetime.now().strftime("%Y-%m-%d"))
        appointment_type = preferences.get("appointment_type", "general_consultation")
        preferred_time = preferences.get("preferred_time")
        
        availability = self.availability_tool.check_availability(
            date,
            appointment_type,
            preferred_time
        )
        
        if not availability["available"]:
            # Suggest alternative dates
            alternative_dates = self.availability_tool.get_alternative_dates(date, days_ahead=7)
            
            response = f"I don't have any available {appointment_type.replace('_', ' ')} slots on {date}. "
            
            if alternative_dates:
                response += f"However, I have availability on these dates: {', '.join(alternative_dates[:3])}. "
                response += "Would any of these work for you?"
            else:
                response += "Please call our office at (555) 123-4567 to check for cancellations."
            
            return response
        
        # Store available slots
        conversation_state.collected_info["available_slots"] = availability["slots"][:5]
        
        # Generate slot recommendation
        slots_text = "\n".join([
            f"- {slot['start_time']}"
            for slot in availability["slots"][:5]
        ])
        
        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT.format(current_datetime=datetime.now().strftime("%Y-%m-%d %H:%M"))
        }
        
        prompt = SLOT_RECOMMENDATION_PROMPT.format(
            appointment_type=appointment_type.replace('_', ' '),
            preferences=preferences,
            available_slots=slots_text
        )
        
        messages = [
            system_message,
            {"role": "user", "content": prompt}
        ]
        
        response = self._call_llm(messages)
        
        # Move to booking confirmation phase if user selected a time
        if any(slot["start_time"] in message for slot in availability["slots"]):
            conversation_state.phase = "booking_confirmation"
            
            # Extract selected time
            for slot in availability["slots"]:
                if slot["start_time"] in message:
                    conversation_state.collected_info["selected_slot"] = slot
                    break
        
        return response
    
    def _handle_booking_confirmation_phase(self, message: str, conversation_state: ConversationState) -> str:
        """Handle booking confirmation phase"""
        patient_info = conversation_state.collected_info.get("patient_info", {})
        
        # Check what information is missing
        missing_fields = []
        if not patient_info.get("name"):
            missing_fields.append("name")
        if not patient_info.get("email"):
            missing_fields.append("email")
        if not patient_info.get("phone"):
            missing_fields.append("phone")
        if not conversation_state.appointment_preferences.get("reason"):
            missing_fields.append("reason for visit")
        
        # Extract name if present
        if "name" in missing_fields and len(message.split()) <= 5:
            # Assume short message is the name
            patient_info["name"] = message.strip()
            missing_fields.remove("name")
        
        # Extract reason if asking about it
        if "reason" in missing_fields:
            reason_keywords = ["headache", "checkup", "pain", "fever", "cough", "injury"]
            if any(keyword in message.lower() for keyword in reason_keywords):
                conversation_state.appointment_preferences["reason"] = message.strip()
                missing_fields.remove("reason for visit")
        
        conversation_state.collected_info["patient_info"] = patient_info
        
        # If still missing information, ask for it
        if missing_fields:
            if len(missing_fields) == 1:
                return f"Great! I just need your {missing_fields[0]} to complete the booking."
            else:
                return f"To complete your booking, I need: {', '.join(missing_fields)}. Let's start with your {missing_fields[0]}."
        
        # Check for confirmation keywords
        confirmation_keywords = ["yes", "confirm", "correct", "looks good", "proceed", "book it"]
        if not any(keyword in message.lower() for keyword in confirmation_keywords):
            # Show summary and ask for confirmation
            selected_slot = conversation_state.collected_info.get("selected_slot", {})
            preferences = conversation_state.appointment_preferences
            
            summary = f"""Let me confirm your appointment details:

📅 Date: {preferences.get('preferred_date')}
🕐 Time: {selected_slot.get('start_time')}
👤 Name: {patient_info.get('name')}
📞 Phone: {patient_info.get('phone')}
📧 Email: {patient_info.get('email')}
🏥 Type: {preferences.get('appointment_type', 'general_consultation').replace('_', ' ').title()}
📝 Reason: {preferences.get('reason', 'General consultation')}

Is this correct? Please reply 'yes' to confirm the booking."""
            
            return summary
        
        # All information collected and confirmed - book the appointment
        selected_slot = conversation_state.collected_info.get("selected_slot", {})
        preferences = conversation_state.appointment_preferences
        
        try:
            appointment_request = AppointmentRequest(
                appointment_type=preferences.get("appointment_type", "general_consultation"),
                date=preferences.get("preferred_date"),
                start_time=selected_slot.get("start_time"),
                patient=PatientInfo(
                    name=patient_info.get("name"),
                    email=patient_info.get("email"),
                    phone=patient_info.get("phone"),
                    reason=preferences.get("reason", "General consultation")
                )
            )
            
            booking_response = self.booking_tool.book_appointment(appointment_request)
            
            if booking_response.status == "confirmed":
                # Generate confirmation message
                confirmation_message = CONFIRMATION_MESSAGE_TEMPLATE.format(
                    date=preferences.get("preferred_date"),
                    time=selected_slot.get("start_time"),
                    name=patient_info.get("name"),
                    phone=patient_info.get("phone"),
                    email=patient_info.get("email"),
                    appointment_type=preferences.get("appointment_type", "general_consultation").replace('_', ' ').title(),
                    reason=preferences.get("reason", "General consultation"),
                    confirmation_code=booking_response.confirmation_code
                )
                
                # Reset conversation state
                conversation_state.phase = "greeting"
                conversation_state.collected_info = {}
                conversation_state.appointment_preferences = {}
                
                return confirmation_message
            else:
                return f"I apologize, but there was an issue booking your appointment: {booking_response.message}. Please try again or call us at (555) 123-4567."
        
        except Exception as e:
            return f"I apologize, but there was an error processing your booking: {str(e)}. Please call us at (555) 123-4567 for assistance."
