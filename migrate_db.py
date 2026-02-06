from app.database import engine
from sqlalchemy import text

def run_migration():
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE watchlists ADD COLUMN alert_enabled BOOLEAN DEFAULT 0"))
            conn.execute(text("ALTER TABLE watchlists ADD COLUMN alert_frequency_type VARCHAR DEFAULT 'hours'"))
            conn.execute(text("ALTER TABLE watchlists ADD COLUMN alert_frequency_value INTEGER DEFAULT 24"))
            conn.execute(text("ALTER TABLE watchlists ADD COLUMN alert_threshold FLOAT DEFAULT 5.0"))
            print("Migration successful: Added alert columns.")
        except Exception as e:
            print(f"Migration skipped or failed (columns might exist): {e}")

if __name__ == "__main__":
    run_migration()
