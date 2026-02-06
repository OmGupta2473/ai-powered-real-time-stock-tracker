from app.database import SessionLocal
from app.auth import create_user
from app.models import User

db = SessionLocal()
email = "admin@example.com"
password = "admin"
role = "ADMIN"

# Check if exists
user = db.query(User).filter(User.email == email).first()
if not user:
    create_user(db, email, password, role)
    print(f"Created user: {email} / {password}")
else:
    print(f"User already exists: {email}")

db.close()
