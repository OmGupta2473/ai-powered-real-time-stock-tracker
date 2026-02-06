from sqlalchemy import create_engine, text
import os

# Database URL (same as in database.py)
DATABASE_URL = "sqlite:///./stock_tracker.db"

def migrate():
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        print("Migrating database...")
        try:
            # Add last_alert_sent column
            conn.execute(text("ALTER TABLE watchlists ADD COLUMN last_alert_sent DATETIME"))
            print("Added 'last_alert_sent' column to watchlists table.")
        except Exception as e:
            print(f"Error (column might already exist): {e}")
            
if __name__ == "__main__":
    migrate()
