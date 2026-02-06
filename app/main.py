from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import jwt, JWTError
import yfinance as yf
from apscheduler.schedulers.background import BackgroundScheduler
from app.scheduler import run_daily_watchlist_check
from fastapi.middleware.cors import CORSMiddleware



# ---- external logic ----
from app.stocks import get_stock_change
from app.news import get_stock_news
from app.sms import send_sms
from app.llm_explainer import explain_stock_move_llm
from app.cache import get_cached_reason, set_cached_reason

# ---- database & models ----
from app.database import engine, get_db
from app.models import Base, User, Watchlist, Stock

# ---- auth helpers ----
from app.auth import (
    create_user,
    get_user_by_email,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)

# ---- create tables ----
Base.metadata.create_all(bind=engine)

# ---- app init ----
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


scheduler = BackgroundScheduler()
scheduler.add_job(
    run_daily_watchlist_check,
    "interval",
    minutes=15,  # Check every 15 mins for alerts
    id="watchlist_alert_check",
    replace_existing=True
)
scheduler.start()


# ---- admin email whitelist ----
ADMIN_EMAILS = {
    "omgupta111k@gmail.com",
    "omgupta2473@gmail.com"
}

# ---- OAuth2 config ----
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# ---------------- DEPENDENCIES ----------------

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload  # {user_id, email, role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def get_user_id(payload: dict) -> int:
    return payload["user_id"]


# ---------------- BASIC ROUTE ----------------

@app.get("/")
def home(background_tasks: BackgroundTasks):
    # Optional: trigger check immediately on startup/access for testing
    background_tasks.add_task(run_daily_watchlist_check)
    return {"status": "Stock Tracker Agent is running"}


# ---------------- AUTH ROUTES ----------------

@app.post("/signup")
def signup(
    email: str,
    password: str,
    db: Session = Depends(get_db)
):
    if get_user_by_email(db, email):
        raise HTTPException(status_code=400, detail="Email already registered")

    role = "ADMIN" if email in ADMIN_EMAILS else "DEMO"
    user = create_user(db, email, password, role)

    return {
        "message": "User created successfully",
        "role": user.role
    }


@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = get_user_by_email(db, form_data.username)

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({
        "user_id": user.id,
        "email": user.email,
        "role": user.role
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role
    }


# ---------------- BACKGROUND LLM TASK ----------------

def generate_and_cache_reason(
    ticker: str,
    change: float,
    news: list[str]
):
    try:
        reason = explain_stock_move_llm(ticker, change, news)
        set_cached_reason(ticker, reason)
    except Exception:
        pass


# ---------------- STOCK CHECK ----------------

@app.get("/check/{ticker}")
def check_stock(
    ticker: str,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user)
):
    data = get_stock_change(ticker)

    if not data:
        return {"error": "Not enough data"}

    change = data["percent_change"]
    company_name = ticker.replace(".NS", "")
    news = get_stock_news(ticker, company_name)

    cached_reason = get_cached_reason(ticker)

    if cached_reason:
        reason = cached_reason
    else:
        reason = "Analyzing latest news for explanation..."
        background_tasks.add_task(
            generate_and_cache_reason,
            data["ticker"],
            change,
            news
        )

    alert_sent = False
    message = None
    sms_allowed = current_user["role"] == "ADMIN"
    print(f"DEBUG: Ticker={ticker}, Change={change}%, Role={current_user['role']}, SMS Allowed={sms_allowed}")

    if abs(change) >= 1:
        emoji = "📈" if change > 0 else "📉"

        message = (
            f"{emoji} {data['ticker']} moved {change}% today\n"
            f"Price: ₹{data['current_price']}\n"
            f"Reason: {reason}"
        )

        if sms_allowed:
            try:
                send_sms(message)
                alert_sent = True
            except Exception as e:
                print(f"Error sending SMS: {e}")
                alert_sent = False

    return {
        "alert_sent": alert_sent,
        "sms_allowed": sms_allowed,
        "message": message,
        "data": data,
        "news": news
    }


# ---------------- WATCHLIST ROUTES ----------------

@app.post("/watchlist/add")
def add_to_watchlist(
    ticker: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user_id = get_user_id(current_user)

    exists = (
        db.query(Watchlist)
        .filter(
            Watchlist.user_id == user_id,
            Watchlist.ticker == ticker
        )
        .first()
    )

    if exists:
        return {"message": "Stock already in watchlist"}

    item = Watchlist(user_id=user_id, ticker=ticker)
    db.add(item)
    db.commit()

    return {"message": f"{ticker} added to watchlist"}


@app.get("/watchlist")
def get_watchlist(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user_id = get_user_id(current_user)

    stocks = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == user_id)
        .all()
    )

    return {
        "watchlist": [
            {
                "ticker": s.ticker,
                "alert_enabled": s.alert_enabled,
                "alert_frequency_type": s.alert_frequency_type,
                "alert_frequency_value": s.alert_frequency_value,
                "alert_threshold": s.alert_threshold
            } 
            for s in stocks
        ]
    }


@app.post("/watchlist/remove")
def remove_from_watchlist(
    ticker: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user_id = get_user_id(current_user)

    item = (
        db.query(Watchlist)
        .filter(
            Watchlist.user_id == user_id,
            Watchlist.ticker == ticker
        )
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Stock not found in watchlist")

    db.delete(item)
    db.commit()

    return {"message": f"{ticker} removed from watchlist"}


from pydantic import BaseModel

class AlertUpdate(BaseModel):
    ticker: str
    enabled: bool
    frequency_type: str  # 'hours' or 'days'
    frequency_value: int
    threshold: float

@app.put("/watchlist/alerts")
def update_watchlist_alerts(
    alert_data: AlertUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    user_id = get_user_id(current_user)
    
    item = (
        db.query(Watchlist)
        .filter(
            Watchlist.user_id == user_id,
            Watchlist.ticker == alert_data.ticker
        )
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Stock not found in watchlist")

    item.alert_enabled = alert_data.enabled
    item.alert_frequency_type = alert_data.frequency_type
    item.alert_frequency_value = alert_data.frequency_value
    item.alert_threshold = alert_data.threshold
    
    db.commit()

    return {"message": f"Alerts updated for {alert_data.ticker}"}



# ---------------- SEARCH ROUTES ----------------

@app.get("/stocks/search")
def search_stocks(
    q: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if not q:
        return []
    
    results = (
        db.query(Stock)
        .filter(
            (Stock.name.ilike(f"%{q}%")) | 
            (Stock.ticker.ilike(f"%{q}%"))
        )
        .limit(10)
        .all()
    )
    
    return [
        {"ticker": s.ticker, "name": s.name, "sector": s.sector}
        for s in results
    ]

# Simple in-memory cache: { "ticker_period_interval": (timestamp, data) }
history_cache = {}
CACHE_DURATION = 300  # 5 minutes

@app.get("/stocks/{ticker}/history")
def get_stock_history(ticker: str, period: str = "1mo", interval: str = "1d"):
    import time
    
    cache_key = f"{ticker}_{period}_{interval}"
    now = time.time()
    
    # Check cache
    if cache_key in history_cache:
        timestamp, cached_data = history_cache[cache_key]
        if now - timestamp < CACHE_DURATION:
            print(f"Returning cached history for {ticker}")
            return cached_data

    print(f"Fetching history for {ticker}, period={period}, interval={interval}")
    try:
        stock = yf.Ticker(ticker)
        # Valid periods: 1d,5d,1mo,3mo,6mo,1y,2y,5y,10y,ytd,max
        hist = stock.history(period=period, interval=interval)
        
        if hist.empty:
            print(f"No history found for {ticker}")
            return []

        data = []
        for index, row in hist.iterrows():
            # Handle timezone-aware datetimes if present
            date_str = index.isoformat()
            data.append({
                "date": date_str,
                "price": row["Close"]
            })
        
        print(f"Found {len(data)} data points")
        
        # Save to cache
        history_cache[cache_key] = (now, data)
        
        return data
    except Exception as e:
        print(f"History error for {ticker}: {e}")
        # Return empty list instead of 500 to prevent UI crash, 
        # but normally we want to know it failed.
        # Let's keep throwing but with more info.
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")
