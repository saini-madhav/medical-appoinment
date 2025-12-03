# Complete Testing Guide

## Prerequisites

### 1. Start Backend
```bash
# Terminal 1
python -m venv .venv
./.venv/Scripts/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```
✅ Should see: `INFO: Uvicorn running on http://127.0.0.1:8000`

### 2. Start Frontend
```bash
# Terminal 2 
cd frontend
npm install
npm run dev
```
✅ Should see: `VITE v5.x.x ready in xxx ms`
✅ Open: http://localhost:3000

---

## Testing Requirements from Assessment

### ✅ **Requirement 1: Calendly Integration (Fetch Available & Booked Slots)**

#### Test Case 1.1: View Available Slots
```
User: "I need an appointment next week"
```
**Expected:**
- Bot shows 3-5 available time slots
- Slots are from `data/doctor_schedule.json`
- Each slot shows: Date, Time, Duration
- No double-booking (checks existing appointments)

#### Test Case 1.2: Morning Preference
```
User: "Show me morning slots for tomorrow"
```
**Expected:**
- Filters slots between 9:00 AM - 12:00 PM
- Shows only morning availability
- Explains why if no morning slots available

#### Test Case 1.3: Specific Date Request
```
User: "What's available on December 5th?"
```
**Expected:**
- Shows all slots for that specific date
- Grouped by morning/afternoon/evening
- Shows appointment types available

#### Visual Confirmation:
You'll see time slots displayed like:
```
🗓️ Available Slots:

1. Tomorrow, 10:00 AM - 10:30 AM (30 min)
2. Tomorrow, 2:30 PM - 3:00 PM (30 min)
3. December 5th, 9:00 AM - 9:30 AM (30 min)

Which time works best for you?
```

---

### ✅ **Requirement 2: Natural Conversation to Understand Patient Needs**

#### Test Case 2.1: Open-ended Request
```
User: "I'm not feeling well"
```
**Expected:**
- Bot asks clarifying questions
- "What symptoms are you experiencing?"
- "How long have you been feeling this way?"
- Determines appropriate appointment type

#### Test Case 2.2: Context Understanding
```
User: "I had a checkup last month and need to follow up"
```
**Expected:**
- Recognizes it's a follow-up appointment
- Automatically suggests "Follow-up" type
- Asks about previous visit concerns

#### Test Case 2.3: Multi-turn Conversation
```
User: "I want to see a doctor"
Bot: "What brings you in today?"
User: "I need a physical for work"
Bot: "I can schedule an annual physical. When would you like to come in?"
User: "As soon as possible"
Bot: [Shows earliest available slots]
```
**Expected:**
- Natural flow, no rigid templates
- Adapts based on user responses
- Remembers context throughout conversation

---

### ✅ **Requirement 3: Intelligently Suggest Available Time Slots Based on Preferences**

#### Test Case 3.1: Time Preference
```
User: "I prefer afternoon appointments"
```
**Expected:**
- Filters slots between 12:00 PM - 5:00 PM
- Shows top 3-5 afternoon slots
- Explains reasoning: "Based on your afternoon preference, here are the best options..."

#### Test Case 3.2: ASAP Request
```
User: "I need to see the doctor as soon as possible"
```
**Expected:**
- Shows earliest available slot first
- Considers appointment type (urgent → shorter consultation)
- Offers alternative if earliest doesn't work

#### Test Case 3.3: Specific Day Preference
```
User: "Do you have anything available on Friday morning?"
```
**Expected:**
- Filters by: Day = Friday, Time = Morning
- Shows all matching slots
- Suggests alternatives if none available

#### Test Case 3.4: Smart Recommendations
```
User: "I have a flexible schedule next week"
```
**Expected:**
- Suggests optimal times (less crowded hours)
- Offers multiple options throughout the week
- Groups by day for easy comparison

---

### ✅ **Requirement 4: Answer FAQs Using RAG**

#### Test Case 4.1: Clinic Hours
```
User: "What are your hours?"
```
**Expected:**
- Retrieves from `data/clinic_info.json`
- Shows: "Monday-Friday, 9:00 AM - 5:00 PM"
- Adds: "Would you like to schedule an appointment?"

#### Test Case 4.2: Insurance
```
User: "What insurance do you accept?"
```
**Expected:**
- Lists accepted insurance providers
- Mentions: Blue Cross, Aetna, UnitedHealthcare, etc.
- Asks if user wants to proceed with booking

#### Test Case 4.3: Location & Parking
```
User: "Where are you located and is parking available?"
```
**Expected:**
- Address: 123 Medical Plaza, Suite 100
- Parking: Free parking in building garage
- Directions if needed

#### Test Case 4.4: Visit Preparation
```
User: "What should I bring to my appointment?"
```
**Expected:**
- Photo ID
- Insurance card
- List of medications
- Previous medical records (if applicable)

#### Test Case 4.5: Cancellation Policy
```
User: "What's your cancellation policy?"
```
**Expected:**
- 24-hour notice required
- No-show fees may apply
- How to cancel or reschedule

#### Visual: FAQ Answers
The RAG system retrieves semantic matches from the knowledge base and provides contextual answers with sources.

---

### ✅ **Requirement 5: Book Appointments Through Calendly API**

#### Test Case 5.1: Complete Booking Flow
```
Step 1:
User: "I want to book an appointment"
Bot: "What type of visit do you need?"

Step 2:
User: "General consultation"
Bot: "When would you prefer to come in?"

Step 3:
User: "Tomorrow morning"
Bot: [Shows available morning slots]

Step 4:
User: "10:00 AM works for me"
Bot: "Great! I need some information to complete the booking..."

Step 5:
User: "John Doe, john@email.com, 555-1234, annual checkup"
Bot: [Displays confirmation]
```

**Expected Confirmation Display:**
```
✅ Appointment Confirmed!

╔════════════════════════════════════╗
║ 📅 Date: December 4, 2024         ║
║ 🕐 Time: 10:00 AM                 ║
║ 👤 Patient: John Doe              ║
║ 📞 Phone: 555-1234                ║
║ ✉️ Email: john@email.com          ║
║                                    ║
║ Confirmation Code: APPT-A7B9C2    ║
╚════════════════════════════════════╝

A confirmation email has been sent.
```

#### Test Case 5.2: Different Appointment Types
```
Test each type:
- General Consultation (30 min)
- Follow-up Visit (15 min)
- Annual Physical (60 min)
- Specialist Referral (45 min)
```
**Expected:**
- Each type has correct duration
- Slots adjusted based on appointment length
- Visual indicator of appointment type in confirmation

---

### ✅ **Requirement 6: Handle Rescheduling & Cancellation Requests**

#### Test Case 6.1: Cancel Appointment
```
User: "I need to cancel my appointment"
Bot: "I can help with that. What's your confirmation code?"
User: "APPT-A7B9C2"
Bot: [Cancels appointment, confirms cancellation]
```
**Expected:**
- Verifies confirmation code
- Removes booking from system
- Sends cancellation confirmation
- Offers to rebook

#### Test Case 6.2: Reschedule Appointment
```
User: "Can I reschedule my appointment for next week?"
Bot: "Of course! What's your current confirmation code?"
User: "APPT-A7B9C2"
Bot: [Shows available slots for next week]
User: "Monday at 2 PM"
Bot: [Updates booking, provides new confirmation code]
```
**Expected:**
- Finds existing appointment
- Shows new available slots
- Updates booking seamlessly
- New confirmation code issued

#### Test Case 6.3: Change Within 24 Hours
```
User: "I need to change my appointment tomorrow"
```
**Expected:**
- Warns about 24-hour policy
- Still allows reschedule
- May mention policy reminder

---

### ✅ **Requirement 7: Seamlessly Switch Between Scheduling and FAQ**

#### Test Case 7.1: FAQ During Booking
```
User: "I want to book an appointment"
Bot: "What type of visit do you need?"
User: "Wait, do you accept my insurance?"
Bot: [Answers insurance question]
User: "Great, let's continue with the appointment"
Bot: "What type of visit do you need?" [Resumes booking]
```
**Expected:**
- Conversation state preserved
- Returns to exact point in booking flow
- No need to restart

#### Test Case 7.2: Booking After FAQ
```
User: "What are your hours?"
Bot: [Provides hours]
User: "Okay, I'd like to schedule an appointment"
Bot: [Starts booking flow]
```
**Expected:**
- Smooth transition to booking
- No confusion or errors
- Context carried forward

#### Test Case 7.3: Multiple Context Switches
```
User: "Book appointment"
Bot: "What type?"
User: "What's your cancellation policy?"
Bot: [Answers]
User: "Do you have parking?"
Bot: [Answers]
User: "Okay, general consultation"
Bot: [Continues from where booking left off]
```
**Expected:**
- Handles multiple interruptions
- Always returns to correct point
- Natural conversation flow

---

## Frontend Visual Features to Verify

### 1. **Chat Interface**
✅ Messages display in chronological order
✅ User messages aligned right (blue background)
✅ Bot messages aligned left (white background)
✅ Timestamps visible
✅ Smooth scrolling to latest message
✅ Loading indicator when bot is typing
✅ Icons: Bot icon 🤖, User icon 👤

### 2. **Appointment Confirmation Card**
When booking is confirmed, verify:
✅ Green success banner appears
✅ Shows all details:
   - 📅 Date
   - 🕐 Time
   - 👤 Patient Name
   - 📞 Phone Number
   - ✉️ Email Address
   - 🎫 Confirmation Code (large, bold)
✅ Visual icons for each field
✅ Confirmation email notice at bottom

### 3. **Responsive Design**
✅ Works on desktop (full width)
✅ Works on tablet (adjusted layout)
✅ Works on mobile (stacked layout)
✅ Text remains readable at all sizes

### 4. **Error Handling**
✅ Network errors show friendly message
✅ Invalid inputs are caught and explained
✅ System gracefully handles unexpected responses

---

## Backend Endpoints to Test

### Direct API Testing (Optional)

#### 1. Health Check
```bash
curl http://localhost:8000/
```
**Expected:** `{"message": "Medical Appointment Scheduling Agent API"}`

#### 2. Get Availability
```bash
curl "http://localhost:8000/api/availability/2024-12-05?appointment_type=general_consultation"
```
**Expected:** JSON with available time slots

#### 3. Chat Endpoint
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I need an appointment"}'
```
**Expected:** JSON with bot response and conversation ID

#### 4. Interactive API Docs
Open: http://localhost:8000/docs
✅ Try all endpoints interactively
✅ See request/response schemas
✅ Test authentication if added

---

## Success Criteria Checklist

### Core Functionality
- [ ] Backend starts without errors
- [ ] Frontend loads at localhost:3000
- [ ] Chat interface displays and accepts input
- [ ] Bot responds to messages
- [ ] Available slots are shown correctly
- [ ] Booking flow completes successfully
- [ ] Confirmation card displays all details
- [ ] FAQ questions are answered from RAG
- [ ] Context switching works seamlessly

### User Experience
- [ ] Conversation feels natural
- [ ] Responses are relevant and helpful
- [ ] Loading states are clear
- [ ] Errors are handled gracefully
- [ ] UI is visually appealing
- [ ] Mobile responsive design works

### Data Accuracy
- [ ] Slots match doctor_schedule.json
- [ ] No double-booking occurs
- [ ] Appointment types have correct durations
- [ ] FAQ answers match clinic_info.json
- [ ] Confirmation codes are unique

---

## Troubleshooting

### Backend Won't Start
```bash
# Check if dependencies are installed
pip list | grep fastapi

# Reinstall if needed
pip install -r requirements.txt
```

### Frontend Won't Start
```bash
# Check if node_modules exists
cd frontend
npm install

# Start again
npm run dev
```

### Bot Responses Are Errors
- Check if OpenAI API key is valid
- Verify .env file exists (not .env.example)
- Check API key has credits
- Look at backend terminal for error details

### Slots Not Showing
- Verify data/doctor_schedule.json exists
- Check file permissions
- Look for backend errors in terminal

---

## Sample Test Conversation (Complete Flow)

```
👤 You: Hi
🤖 Bot: Hello! I'm here to help you schedule an appointment with Dr. Sarah Johnson. What brings you in today?

👤 You: What are your hours?
🤖 Bot: We're open Monday to Friday, 9:00 AM to 5:00 PM, and Saturday 9:00 AM to 1:00 PM. Would you like to schedule an appointment?

👤 You: Yes, I need a general checkup
🤖 Bot: I'd be happy to help you schedule a general consultation. When would you prefer to come in?

👤 You: Tomorrow morning if possible
🤖 Bot: Great! I found these morning slots for tomorrow:

1. 9:00 AM - 9:30 AM (30 min)
2. 10:00 AM - 10:30 AM (30 min)
3. 11:30 AM - 12:00 PM (30 min)

Which time works best for you?

👤 You: The 10 AM slot
🤖 Bot: Perfect! I've selected December 4th at 10:00 AM. To complete your booking, I'll need:
- Full name
- Phone number
- Email address
- Brief reason for visit

👤 You: John Doe, 555-1234, john@email.com, annual checkup
🤖 Bot: Thank you! Let me confirm your appointment:

[GREEN CONFIRMATION CARD APPEARS]
✅ Appointment Confirmed!

📅 Date: December 4, 2024
🕐 Time: 10:00 AM
👤 Patient: John Doe
📞 Phone: 555-1234
✉️ Email: john@email.com

Confirmation Code: APPT-A7B9C2

A confirmation email has been sent to john@email.com
[END OF CARD]

Is there anything else I can help you with?

👤 You: No, thank you!
🤖 Bot: You're welcome! Please arrive 10 minutes early. We look forward to seeing you!
```

---

## Quick Test Commands

```bash
# Test 1: Start Everything
# Terminal 1
uvicorn backend.main:app --reload

# Terminal 2
cd frontend && npm run dev

# Test 2: Verify Backend
curl http://localhost:8000/

# Test 3: Verify Frontend
# Open browser: http://localhost:3000

# Test 4: Check Logs
# Watch Terminal 1 for backend logs
# Watch Terminal 2 for frontend logs
# Check browser console (F12) for errors
```

---

## Test Coverage Summary

| Requirement | Test Cases | Status |
|-------------|-----------|--------|
| 1. Calendly Integration | 3 test cases | ✅ Ready |
| 2. Natural Conversation | 3 test cases | ✅ Ready |
| 3. Intelligent Suggestions | 4 test cases | ✅ Ready |
| 4. FAQ with RAG | 5 test cases | ✅ Ready |
| 5. Booking Appointments | 2 test cases | ✅ Ready |
| 6. Reschedule/Cancel | 3 test cases | ✅ Ready |
| 7. Context Switching | 3 test cases | ✅ Ready |

**Total: 23 comprehensive test cases covering all requirements**

---

## Done! 🎉

You now have a complete testing guide for all 7 requirements from your assessment image. Follow the test cases sequentially to verify each feature works as expected.
