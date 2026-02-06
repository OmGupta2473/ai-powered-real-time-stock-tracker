# AI-Powered Real-Time Stock Tracker (Backend)

Analysis agent that tracks stock movements, generates explanations using a local LLM, and sends SMS alerts.

## Tech Stack
- **Framework**: FastAPI (Python)
- **AI/LLM**: Ollama (local inference)
- **Notifications**: Twilio API (SMS)
- **Data**: yfinance (Stock data), Google News RSS

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Config**
   Create a `.env` file:
   ```env
   # Database
   DATABASE_URL="sqlite:///./stock_tracker.db"

   # Auth
   SECRET_KEY="your-secret-key"
   ALGORITHM="HS256"

   # Twilio (SMS)
   TWILIO_ACCOUNT_SID="your_sid"
   TWILIO_AUTH_TOKEN="your_token"
   TWILIO_PHONE_NUMBER="+1234567890"  # or TWILIO_PHONE
   TO_PHONE_NUMBER="+1987654321"      # or MY_PHONE
   ```

3. **Run Migrations**
   ```bash
   python migrate_db.py
   python migrate_db_alerts.py
   ```

## Running the Server

Start the API server:
```bash
python -m uvicorn app.main:app --reload
```

## API Docs
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
