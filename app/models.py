from app.database import Base
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="DEMO")  # ADMIN or DEMO

class Watchlist(Base):
    __tablename__ = "watchlists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    ticker = Column(String, index=True)
    
    # Alert settings
    alert_enabled = Column(Boolean, default=False)
    # Frequency: 'hours' or 'days'
    alert_frequency_type = Column(String, default="hours")
    alert_frequency_value = Column(Integer, default=24)
    # Threshold: Percentage change to trigger alert (e.g. 5.0 for 5%)
    alert_threshold = Column(Float, default=5.0)
    
    # Track the last alert timestamp to respect frequency
    from sqlalchemy import DateTime
    last_alert_sent = Column(DateTime, nullable=True)

    user = relationship("User", backref="watchlist")

class Stock(Base):
    __tablename__ = "stocks"

    ticker = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    sector = Column(String, nullable=True)