# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Browser                             │
│                    (React + Vite Frontend)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                     FastAPI Backend                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Chat API Endpoints                          │   │
│  │  • POST /api/chat                                        │   │
│  │  • POST /api/faq                                         │   │
│  │  • GET  /api/availability/{date}                        │   │
│  │  • GET  /api/booking/{id}                               │   │
│  └──────────────────────────────────────────────────────────┘   │
│                             │                                    │
│  ┌──────────────────────────▼────────────────────────────────┐  │
│  │         Scheduling Agent (Orchestrator)                   │  │
│  │  • Intent Detection                                       │  │
│  │  • Conversation State Management                          │  │
│  │  • Phase Tracking (Greeting → Understanding → Slots →    │  │
│  │    Confirmation)                                          │  │
│  │  • Context Switching (FAQ ↔ Booking)                     │  │
│  └─────┬─────────────────┬────────────────┬──────────────────┘  │
│        │                 │                │                      │
│   ┌────▼─────┐    ┌─────▼──────┐    ┌───▼──────────────┐      │
│   │   LLM    │    │  RAG       │    │  Scheduling      │       │
│   │ (OpenAI) │    │  System    │    │  Tools           │       │
│   │          │    │            │    │                  │       │
│   └──────────┘    └─────┬──────┘    └───┬──────────────┘      │
│                         │                │                      │
│              ┌──────────▼────────┐       │                      │
│              │  Vector Store     │       │                      │
│              │  (ChromaDB)       │       │                      │
│              │                   │       │                      │
│              │  • FAQ Embeddings │       │                      │
│              │  • Semantic Search│       │                      │
│              └───────────────────┘       │                      │
│                                          │                      │
│                           ┌──────────────▼──────────────────┐  │
│                           │  Availability Tool               │  │
│                           │  • Check doctor schedule         │  │
│                           │  • Generate time slots           │  │
│                           │  • Handle conflicts              │  │
│                           └──────────────┬──────────────────┘  │
│                                          │                      │
│                           ┌──────────────▼──────────────────┐  │
│                           │  Booking Tool                    │  │
│                           │  • Create bookings               │  │
│                           │  • Generate confirmation codes   │  │
│                           │  • Manage appointments           │  │
│                           └──────────────┬──────────────────┘  │
│                                          │                      │
└──────────────────────────────────────────┼──────────────────────┘
                                           │
                            ┌──────────────▼──────────────────┐
                            │  Calendly Integration           │
                            │  (Mock/Real API)                │
                            │                                 │
                            │  • GET /event_types             │
                            │  • GET /available_times         │
                            │  • POST /scheduled_events       │
                            └─────────────────────────────────┘
```

## Conversation Flow Architecture

```
User Input
    │
    ├─── Intent: FAQ Query
    │    │
    │    └─── RAG Pipeline
    │         │
    │         ├─ Query Embedding
    │         ├─ Semantic Search (ChromaDB)
    │         ├─ Retrieve Top-K Docs
    │         └─ LLM Generation → Response
    │
    └─── Intent: Booking
         │
         ├─ Phase 1: Greeting/Understanding
         │  │
         │  ├─ Extract: appointment_type
         │  ├─ Extract: preferred_date
         │  ├─ Extract: preferred_time
         │  └─ Extract: reason
         │
         ├─ Phase 2: Slot Recommendation
         │  │
         │  ├─ Check Availability Tool
         │  │  ├─ Load doctor_schedule.json
         │  │  ├─ Calculate working hours
         │  │  ├─ Filter existing appointments
         │  │  └─ Generate available slots
         │  │
         │  ├─ Apply Preferences Filter
         │  └─ LLM: Present Slots
         │
         └─ Phase 3: Booking Confirmation
            │
            ├─ Collect Patient Info
            │  ├─ name
            │  ├─ email
            │  ├─ phone
            │  └─ reason
            │
            ├─ Validate Data
            │
            ├─ Booking Tool: Create Appointment
            │  ├─ Generate booking_id (UUID)
            │  ├─ Generate confirmation_code
            │  └─ Store booking
            │
            └─ LLM: Confirmation Message
```

## Data Flow

### FAQ Query Flow
```
User: "What insurance do you accept?"
    ↓
ChatInterface → POST /api/chat
    ↓
SchedulingAgent.process_message()
    ↓
detect_intent() → "faq"
    ↓
FAQRAG.answer_faq()
    ↓
VectorStore.query() → ChromaDB
    ↓
Retrieve: "We accept Blue Cross, Aetna..."
    ↓
LLM: Format natural response
    ↓
Response → User
```

### Booking Flow
```
User: "I need an appointment tomorrow afternoon"
    ↓
ChatInterface → POST /api/chat
    ↓
SchedulingAgent.process_message()
    ↓
extract_preferences()
    ├─ appointment_type: "general_consultation"
    ├─ preferred_date: "2024-01-17"
    └─ preferred_time: "afternoon"
    ↓
AvailabilityTool.check_availability()
    ├─ Load doctor_schedule.json
    ├─ Check working hours for 2024-01-17
    ├─ Get existing appointments
    ├─ Generate slots (15-min intervals)
    ├─ Filter afternoon slots (12:00-17:00)
    └─ Return available slots
    ↓
LLM: Present slots conversationally
    "I have these afternoon slots available:
     - 2:00 PM
     - 3:30 PM
     - 4:00 PM"
    ↓
User: "3:30 works"
    ↓
Store selected_slot
    ↓
LLM: "Great! I need your name..."
    ↓
[Collect name, email, phone]
    ↓
User: "Yes, confirm"
    ↓
BookingTool.book_appointment()
    ├─ Generate booking_id
    ├─ Generate confirmation_code
    ├─ Calculate end_time
    └─ Store booking
    ↓
LLM: Confirmation message with details
    ↓
Response → User
```

## Component Interactions

### Scheduling Agent
**Responsibilities:**
- Manage conversation state
- Route between FAQ and booking flows
- Extract information from user messages
- Coordinate between tools and LLM
- Handle phase transitions

**Key Methods:**
- `process_message()`: Main entry point
- `_detect_intent()`: FAQ vs Booking
- `_extract_appointment_preferences()`: Parse date/time
- `_extract_patient_info()`: Parse contact details
- `_handle_booking_flow()`: Orchestrate booking phases

### RAG System
**Components:**
1. **EmbeddingModel**: Sentence Transformers
2. **VectorStore**: ChromaDB for semantic search
3. **FAQRAG**: Orchestration layer

**Process:**
1. Index clinic_info.json at startup
2. Generate embeddings for each FAQ document
3. Store in ChromaDB with metadata
4. Query: Generate embedding → Search → Return top-K
5. LLM uses retrieved context for response

### Availability Tool
**Inputs:**
- date (YYYY-MM-DD)
- appointment_type
- preferred_time (optional)

**Process:**
1. Validate date (not past, not too far ahead)
2. Get working hours from schedule
3. Get existing appointments
4. Generate 15-minute slots
5. Filter out:
   - Break times
   - Existing appointments
   - Outside working hours
6. Apply time preference filter
7. Return available slots

**Outputs:**
- List of {start_time, end_time, available}

### Booking Tool
**Create Booking:**
1. Validate appointment request
2. Generate unique booking_id (UUID)
3. Generate confirmation_code (APPT-YYYY-####)
4. Calculate end_time from duration
5. Store booking record

**Data Structure:**
```json
{
  "booking_id": "uuid",
  "confirmation_code": "APPT-2024-1234ABC",
  "appointment_type": "general_consultation",
  "date": "2024-01-17",
  "start_time": "15:30",
  "end_time": "16:00",
  "duration": 30,
  "patient": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "5551234567",
    "reason": "Headaches"
  },
  "status": "confirmed",
  "booked_at": "2024-01-15T10:30:00"
}
```

## Error Handling Strategy

### API Level
- Try-catch blocks around all endpoints
- Return appropriate HTTP status codes
- Log errors for debugging
- Return user-friendly error messages

### Agent Level
- Handle LLM API failures gracefully
- Validate user inputs
- Check availability before booking
- Confirm data before committing

### Frontend Level
- Display error messages in chat
- Allow retry on failures
- Show loading states
- Provide fallback contact information

## Security Considerations

### Current Implementation (Demo)
- In-memory storage for conversations
- No authentication/authorization
- CORS enabled for localhost

### Production Requirements
- User authentication (OAuth/JWT)
- HIPAA-compliant data storage
- Encrypted patient information
- Audit logging
- Rate limiting
- Input sanitization
- API key rotation
- Database with proper access controls

## Performance Optimizations

### Implemented
- Async/await in FastAPI
- LLM caching potential
- Vector database indexing
- Frontend lazy loading

### Future Enhancements
- Redis for conversation caching
- Database connection pooling
- CDN for frontend assets
- Background job queue for emails
- Load balancing for multiple agents
- Horizontal scaling capability

## Scalability

### Current Capacity
- Single-threaded conversation handling
- In-memory state storage
- Suitable for demo/prototype

### Scale-Up Path
1. **Database**: PostgreSQL for bookings
2. **Cache**: Redis for conversation state
3. **Queue**: Celery for background tasks
4. **Load Balancer**: NGINX
5. **Containerization**: Docker + Kubernetes
6. **Monitoring**: Prometheus + Grafana
7. **Logging**: ELK Stack

## Technology Choices Rationale

### FastAPI
- Modern, fast async framework
- Automatic API documentation
- Type checking with Pydantic
- Easy integration with Python ecosystem

### React + Vite
- Fast development with HMR
- Modern build tooling
- Component-based architecture
- Large ecosystem

### ChromaDB
- Simple vector database
- No external dependencies
- Good for development/prototyping
- Easy to upgrade to production DB

### Sentence Transformers
- High-quality embeddings
- Open source
- Works offline
- Fast inference

### Tailwind CSS
- Utility-first approach
- Rapid UI development
- Consistent design
- Small production bundle
