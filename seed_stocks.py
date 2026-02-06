from app.database import SessionLocal, engine
from app.models import Base, Stock

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# List of stocks (Nifty 50 + Major US Tech)
stocks_data = [
    # US Tech
    {"ticker": "AAPL", "name": "Apple Inc.", "sector": "Technology"},
    {"ticker": "MSFT", "name": "Microsoft Corporation", "sector": "Technology"},
    {"ticker": "GOOGL", "name": "Alphabet Inc.", "sector": "Technology"},
    {"ticker": "AMZN", "name": "Amazon.com Inc.", "sector": "Consumer Cyclical"},
    {"ticker": "NVDA", "name": "NVIDIA Corporation", "sector": "Technology"},
    {"ticker": "TSLA", "name": "Tesla Inc.", "sector": "Consumer Cyclical"},
    {"ticker": "META", "name": "Meta Platforms Inc.", "sector": "Technology"},
    
    # Indian Benchmark (Nifty 50 - partial list for demo)
    {"ticker": "RELIANCE.NS", "name": "Reliance Industries Ltd", "sector": "Energy"},
    {"ticker": "TCS.NS", "name": "Tata Consultancy Services Ltd", "sector": "Technology"},
    {"ticker": "HDFCBANK.NS", "name": "HDFC Bank Ltd", "sector": "Financial Services"},
    {"ticker": "INFY.NS", "name": "Infosys Ltd", "sector": "Technology"},
    {"ticker": "ICICIBANK.NS", "name": "ICICI Bank Ltd", "sector": "Financial Services"},
    {"ticker": "HINDUNILVR.NS", "name": "Hindustan Unilever Ltd", "sector": "Consumer Defensive"},
    {"ticker": "ITC.NS", "name": "ITC Ltd", "sector": "Consumer Defensive"},
    {"ticker": "SBIN.NS", "name": "State Bank of India", "sector": "Financial Services"},
    {"ticker": "BHARTIARTL.NS", "name": "Bharti Airtel Ltd", "sector": "Communication Services"},
    {"ticker": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank Ltd", "sector": "Financial Services"},
    {"ticker": "LT.NS", "name": "Larsen & Toubro Ltd", "sector": "Industrials"},
    {"ticker": "AXISBANK.NS", "name": "Axis Bank Ltd", "sector": "Financial Services"},
    {"ticker": "TATAMOTORS.NS", "name": "Tata Motors Ltd", "sector": "Consumer Cyclical"},
    {"ticker": "MARUTI.NS", "name": "Maruti Suzuki India Ltd", "sector": "Consumer Cyclical"},
    {"ticker": "ULTRACEMCO.NS", "name": "UltraTech Cement Ltd", "sector": "Basic Materials"},
    {"ticker": "ASIANPAINT.NS", "name": "Asian Paints Ltd", "sector": "Consumer Cyclical"},
    {"ticker": "SUNPHARMA.NS", "name": "Sun Pharmaceutical Industries Ltd", "sector": "Healthcare"},
    {"ticker": "TITAN.NS", "name": "Titan Company Ltd", "sector": "Consumer Cyclical"},
    {"ticker": "BAJFINANCE.NS", "name": "Bajaj Finance Ltd", "sector": "Financial Services"},
    {"ticker": "WIPRO.NS", "name": "Wipro Ltd", "sector": "Technology"},
]

print(f"Seeding {len(stocks_data)} stocks...")

for s in stocks_data:
    existing = db.query(Stock).filter(Stock.ticker == s["ticker"]).first()
    if not existing:
        stock = Stock(ticker=s["ticker"], name=s["name"], sector=s["sector"])
        db.add(stock)
    else:
        # Update name/sector if needed
        existing.name = s["name"]
        existing.sector = s["sector"]

db.commit()
print("Seeding complete!")
db.close()
