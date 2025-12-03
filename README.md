# Medical Appointment Scheduling Agent

An intelligent conversational AI agent that helps patients schedule medical appointments through natural language interaction. The system integrates with Calendly API, uses RAG for FAQ answering, and provides a seamless booking experience.

## 🎯 Overview

This project implements a complete appointment scheduling system with:

- **Conversational AI Agent**: Natural language understanding for appointment booking
- **Calendly Integration**: Real-time availability checking and booking
- **RAG System**: Retrieval Augmented Generation for FAQ answering
- **Modern UI**: React-based chat interface with Tailwind CSS
- **FastAPI Backend**: High-performance Python backend with async support

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Running the Application](#running-the-application)
- [System Design](#system-design)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Evaluation Focus Areas](#evaluation-focus-areas)

## ✨ Features

### 1. Calendly Integration

- Fetch doctor's schedule (working hours, existing appointments)
- Get available time slots dynamically
- Create new appointments
- Handle different appointment types with durations:
  - General Consultation: 30 minutes
  - Follow-up: 15 minutes
  - Physical Exam: 45 minutes
  - Specialist Consultation: 60 minutes

### 2. Intelligent Conversation Flow

#### Phase 1: Understanding Needs
- Greet patient warmly
- Understand reason for visit
- Determine appointment type
- Ask about preferred date/time

#### Phase 2: Slot Recommendation
- Show 3-5 available slots based on preferences
- Explain why slots are suggested
- Handle "none of these work" gracefully
- Offer alternative dates/times

#### Phase 3: Booking Confirmation
- Collect patient information:
  - Full name
  - Phone number
  - Email address
  - Reason for visit
- Confirm all details before booking
- Provide confirmation code

### 3. FAQ Knowledge Base (RAG)

**Clinic Details:**
- Location and directions
- Parking information
- Hours of operation

**Insurance & Billing:**
- Accepted insurance providers
- Payment methods
- Billing policies

**Visit Preparation:**
- Required documents
- First visit procedures
- What to bring

**Policies:**
- Cancellation policy
- Late arrival policy
- COVID-19 protocols

### 4. Smart Scheduling Logic

- **Time Preferences**: Morning/afternoon/evening availability
- **Date Flexibility**: ASAP vs specific date
- **Appointment Duration**: Match type with time slot
- **Buffer Time**: Account for travel and preparation
- **Conflict Handling**: No double-booking
- **Timezone Awareness**: Handle if applicable

### 5. Edge Cases & Error Handling

- **No Available Slots**: Offer waitlist or alternative dates
- **User Changes Mind**: Allow restart without confusion
- **Ambiguous Time References**: Clarify "tomorrow morning" → specific time
- **Invalid Input**: Handle non-existent dates, past dates, outside business hours
- **API Failures**: Graceful degradation with helpful messages

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **LLM**: OpenAI GPT-4 Turbo (configurable)
- **Vector Database**: ChromaDB
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Calendar API**: Calendly API (with mock implementation)

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **HTTP Client**: Axios

## 📁 Project Structure

```
appointment-scheduling-agent/
├── README.md
├── .env.example
├── requirements.txt
├── backend/
│   ├── __init__.py
│   ├── main.py                          # FastAPI application
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── scheduling_agent.py         # Main agent orchestration
│   │   └── prompts.py                   # LLM prompts
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── faq_rag.py                   # RAG system
│   │   ├── embeddings.py                # Embedding generation
│   │   └── vector_store.py              # ChromaDB integration
│   ├── api/
│   │   ├── __init__.py
│   │   ├── chat.py                      # Chat endpoints
│   │   └── calendly_integration.py      # Calendly API wrapper
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── availability_tool.py         # Availability checking
│   │   └── booking_tool.py              # Booking management
│   └── models/
│       ├── __init__.py
│       └── schemas.py                   # Pydantic models
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── index.css
│       └── components/
│           ├── ChatInterface.jsx         # Main chat UI
│           └── AppointmentConfirmation.jsx
├── data/
│   ├── clinic_info.json                 # Clinic FAQ data
│   └── doctor_schedule.json             # Doctor schedule
└── tests/
    └── test_agent.py                    # Unit tests
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.11+ (You mentioned Python version 11)
- Node.js 18+ and npm
- OpenAI API key (or other LLM provider)

### Backend Setup

1. **Clone and navigate to the project:**
   ```bash
   cd c:/Users/Admin/Desktop/assisment
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```bash
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` file and add your credentials:
   ```env
   # LLM Configuration
   LLM_PROVIDER=openai
   LLM_MODEL=gpt-4-turbo-preview
   OPENAI_API_KEY=your_actual_api_key_here
   
   # Calendly (optional - uses mock by default)
   CALENDLY_API_KEY=your_calendly_key
   CALENDLY_USER_URI=https://calendly.com/your-username
   
   # Vector Database
   VECTOR_DB=chromadb
   VECTOR_DB_PATH=./data/vectordb
   
   # Server Configuration
   BACKEND_PORT=8000
   FRONTEND_PORT=3000
   CORS_ORIGINS=http://localhost:3000
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

## 🏃 Running the Application

### Start Backend Server

From the project root directory:

```bash
# Activate virtual environment first
.\venv\Scripts\activate

# Run backend
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Start Frontend Server

In a new terminal, from the frontend directory:

```bash
cd frontend
npm run dev
```

Frontend will be available at: `http://localhost:3000`

### Access the Application

1. Open your browser and navigate to `http://localhost:3000`
2. Start chatting with the appointment scheduling agent
3. The agent will guide you through the booking process

## 🏗️ System Design

### Agent Conversation Flow

```
User Message
    ↓
Intent Detection
    ↓
├─ FAQ Query → RAG System → LLM Response
│
└─ Booking Intent
    ↓
    Phase Detection
    ↓
    ├─ Greeting/Understanding
    │   ├─ Extract preferences
    │   └─ Ask clarifying questions
    │
    ├─ Slot Recommendation
    │   ├─ Check availability
    │   ├─ Filter by preferences
    │   └─ Present options
    │
    └─ Booking Confirmation
        ├─ Collect patient info
        ├─ Validate data
        ├─ Confirm booking
        └─ Generate confirmation code
```

### Calendly Integration Approach

```
Agent Request
    ↓
Calendly Integration Layer
    ↓
├─ Real API Mode
│   ├─ GET /event_types
│   ├─ GET /event_type_available_times
│   └─ POST /scheduled_events
│
└─ Mock Mode (Development)
    ├─ Load doctor_schedule.json
    ├─ Generate available slots
    └─ Simulate booking
```

### RAG Pipeline for FAQs

```
Clinic Information (JSON)
    ↓
Document Chunking
    ↓
Generate Embeddings (Sentence Transformers)
    ↓
Store in ChromaDB
    ↓
User Query → Query Embedding
    ↓
Semantic Search (Top-K)
    ↓
Retrieved Context → LLM → Response
```

### Context Switching Mechanism

The agent seamlessly switches between scheduling and FAQ answering:

1. **During Booking**: User asks FAQ → Answer → Return to booking
2. **FAQ to Booking**: User wants to book → Extract preferences → Start flow
3. **State Preservation**: Conversation state maintained throughout

## 📡 API Documentation

### Chat Endpoints

#### POST `/api/chat`
Main conversational endpoint

**Request:**
```json
{
  "message": "I need to see the doctor",
  "conversation_id": "uuid-or-null"
}
```

**Response:**
```json
{
  "response": "I'd be happy to help...",
  "conversation_id": "generated-uuid",
  "context": {
    "phase": "understanding_needs",
    "preferences": {}
  }
}
```

#### POST `/api/faq`
Direct FAQ query

**Request:**
```json
{
  "query": "What insurance do you accept?",
  "top_k": 3
}
```

#### GET `/api/availability/{date}`
Check availability for a date

**Parameters:**
- `date`: YYYY-MM-DD format
- `appointment_type`: Type of appointment

**Response:**
```json
{
  "date": "2024-01-16",
  "available_slots": [
    {"start_time": "09:00", "end_time": "09:30", "available": true}
  ],
  "message": "Found 10 available slots"
}
```

#### GET `/api/booking/{booking_id}`
Get booking details

#### POST `/api/booking/{booking_id}/cancel`
Cancel a booking

#### GET `/api/health`
Health check endpoint

## 🧪 Testing

### Run Backend Tests

```bash
# From project root
pytest tests/test_agent.py -v
```

### Test Coverage

The test suite includes:
- Availability checking logic
- Booking creation and management
- Time slot generation
- Edge case handling
- Conversation flow scenarios

### Manual Testing Scenarios

#### Scenario 1: Successful Booking
```
User: "I need to see the doctor"
Agent: "I'd be happy to help... What brings you in today?"
User: "I've been having headaches"
Agent: "For persistent headaches, I'd recommend a general consultation..."
User: "Afternoon if possible, sometime this week"
Agent: "Let me check... [shows slots]"
User: "Wednesday at 3:30"
Agent: "Excellent! I need a few details..."
User: "John Doe"
Agent: "Phone number?"
User: "555-123-4567"
Agent: "Email?"
User: "john@example.com"
Agent: "Confirm details..."
User: "Yes"
Agent: "All set! Confirmation code: APPT-2024-001"
```

#### Scenario 2: FAQ During Booking
```
User: "I want to book an appointment"
Agent: "What brings you in?"
User: "Actually, what insurance do you accept?"
Agent: "We accept Blue Cross, Aetna... Now, back to your appointment..."
```

#### Scenario 3: No Available Slots
```
User: "Can I see the doctor today?"
Agent: "Unfortunately, we don't have slots today. Tomorrow available: 9:00 AM, 11:30 AM..."
```

## 📊 Evaluation Focus Areas

### 1. Conversational Quality (30%)
- ✅ Natural, empathetic conversation
- ✅ Appropriate questions at right time
- ✅ Smooth transitions between topics
- ✅ Context awareness throughout

### 2. RAG Quality (30%)
- ✅ Accurate FAQ retrieval
- ✅ Relevant answers with sources
- ✅ No hallucinated information
- ✅ Seamless context switching

### 3. Scheduling Intelligence (25%)
- ✅ Understands preferences (time, type)
- ✅ Smart slot recommendations
- ✅ Handles appointment types correctly
- ✅ Validates bookings

### 4. Edge Case Handling (15%)
- ✅ No slots available
- ✅ API failures
- ✅ Ambiguous inputs
- ✅ User changes mind

## 🔧 Configuration

### Using Different LLM Providers

Edit `.env`:

```env
# OpenAI
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo-preview
OPENAI_API_KEY=your_key

# Anthropic
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-opus-20240229
ANTHROPIC_API_KEY=your_key
```

### Using Real Calendly API

1. Sign up for Calendly account
2. Generate API token
3. Create event types
4. Update `.env`:

```env
CALENDLY_API_KEY=your_real_api_key
CALENDLY_USER_URI=https://calendly.com/your-username
```

### Changing Vector Database

The system uses ChromaDB by default. To use another:

1. Implement the vector store interface in `backend/rag/vector_store.py`
2. Update `.env` with new configuration

## 🐛 Troubleshooting

### Backend won't start
- Ensure Python 3.11+ is installed
- Check virtual environment is activated
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check `.env` file exists with required variables

### Frontend build errors
- Delete `node_modules` and reinstall: `npm install`
- Clear npm cache: `npm cache clean --force`
- Ensure Node.js 18+ is installed

### RAG system not working
- Check if `data/clinic_info.json` exists
- Ensure ChromaDB can create `data/vectordb/` directory
- First request may be slow as it indexes documents

### LLM errors
- Verify API key is correct in `.env`
- Check API quota/billing
- Test API key with direct API call

## 📝 License

This project is created for assessment purposes.

## 👥 Contact

For questions or support regarding this assessment project, please contact the development team.

---

**Note**: This is a demonstration project. For production use, implement proper:
- Database persistence
- User authentication
- Email/SMS notifications
- Payment processing
- HIPAA compliance measures
- Comprehensive error logging
- Rate limiting
- Security best practices
