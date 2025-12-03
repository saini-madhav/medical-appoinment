# Quick Start Guide

Get the Medical Appointment Scheduling Agent running in 5 minutes!

## Prerequisites

- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ OpenAI API key (get one at https://platform.openai.com/)

## Step 1: Automated Setup (Windows)

Simply run the setup script:

```bash
setup.bat
```

This will:
- Create Python virtual environment
- Install all Python dependencies
- Install all Node.js dependencies
- Create `.env` file

## Step 2: Configure API Key

Open the `.env` file and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Step 3: Start Backend

Open a terminal and run:

```bash
start_backend.bat
```

Wait for: `Application startup complete`

Backend will be running at: http://localhost:8000

## Step 4: Start Frontend

Open a **NEW** terminal and run:

```bash
start_frontend.bat
```

Frontend will be running at: http://localhost:3000

## Step 5: Test the Application

1. Open http://localhost:3000 in your browser
2. Type: "I need to see the doctor"
3. Follow the conversation to book an appointment!

## Example Conversation

```
You: Hi, I need to see the doctor

Agent: I'd be happy to help you schedule an appointment! 
       What brings you in today?

You: I've been having headaches

Agent: I understand. For persistent headaches, I'd recommend a 
       general consultation (30 minutes). When would you like 
       to come in?

You: Tomorrow afternoon if possible

Agent: Let me check our afternoon availability for tomorrow...
       I have these slots available:
       - Tomorrow (Jan 16) at 2:00 PM
       - Tomorrow (Jan 16) at 3:30 PM
       - Tomorrow (Jan 16) at 4:00 PM
       Which works best for you?

You: 3:30

Agent: Excellent! Wednesday, January 17th at 3:30 PM for a 
       30-minute consultation. Before I confirm, I'll need 
       a few details. What's your full name?

You: John Doe

Agent: Thanks! And your phone number?

You: 555-123-4567

Agent: Great! And your email address?

You: john@example.com

Agent: Perfect! Let me confirm:
       📅 Date: 2024-01-17
       🕐 Time: 3:30 PM
       👤 Name: John Doe
       📞 Phone: 555-123-4567
       📧 Email: john@example.com
       
       Is this correct?

You: Yes

Agent: All set! Your appointment is confirmed!
       Confirmation code: APPT-2024-1234ABC
```

## Testing FAQ Feature

```
You: What insurance do you accept?

Agent: We accept most major insurance providers including:
       - Blue Cross Blue Shield
       - Aetna
       - Cigna
       - UnitedHealthcare
       - Medicare
       - Medicaid
       
       We also accept self-pay patients. Would you like to 
       schedule an appointment?
```

## Common Issues

### Backend won't start
**Error**: "Virtual environment not found"
**Solution**: Run `setup.bat` first

**Error**: "ModuleNotFoundError"
**Solution**: 
```bash
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend won't start
**Error**: "node_modules not found"
**Solution**: 
```bash
cd frontend
npm install
```

### API Error 401
**Error**: "Invalid API key"
**Solution**: Check your `.env` file and ensure OpenAI API key is correct

### No response from agent
**Error**: Connection timeout
**Solution**: 
1. Check backend is running (http://localhost:8000/docs should load)
2. Check your API key has credits
3. Check internet connection

## Manual Setup (Alternative)

If you prefer manual setup or are not on Windows:

### Backend
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your API key

# Run server
python -m uvicorn backend.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

## Next Steps

- 📖 Read the full [README.md](README.md) for detailed documentation
- 🏗️ Check [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system design
- 🧪 Run tests: `pytest tests/test_agent.py -v`
- 🔧 Customize clinic info in `data/clinic_info.json`
- 📅 Modify schedule in `data/doctor_schedule.json`

## Quick Testing Checklist

- [ ] Successful booking flow
- [ ] FAQ questions (insurance, location, hours)
- [ ] Context switching (ask FAQ during booking)
- [ ] No available slots scenario
- [ ] Invalid date handling
- [ ] Appointment confirmation display

## Support

If you encounter issues:
1. Check the [README.md](README.md) troubleshooting section
2. Verify all prerequisites are installed
3. Check terminal output for error messages
4. Ensure `.env` file is configured correctly

## API Documentation

Once backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development Tips

### Hot Reload
Both servers support hot reload:
- Backend: Changes to Python files auto-reload
- Frontend: Changes to React files auto-refresh browser

### Debugging
- Backend logs: Check terminal where `start_backend.bat` is running
- Frontend errors: Check browser console (F12)
- API requests: Use browser Network tab or Swagger UI

### Custom Configuration
Edit `.env` to change:
- LLM model: `LLM_MODEL=gpt-3.5-turbo` (cheaper for testing)
- Ports: `BACKEND_PORT=8000`, `FRONTEND_PORT=3000`
- CORS: Add additional origins if needed

---

**Ready to go!** 🚀 Start chatting at http://localhost:3000
