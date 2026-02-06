import os
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER") or os.getenv("TWILIO_PHONE")
TO_PHONE_NUMBER = os.getenv("TO_PHONE_NUMBER") or os.getenv("MY_PHONE")

def send_sms(message: str):
    msg = client.messages.create(
        body=message,
        from_=TWILIO_PHONE_NUMBER,
        to=TO_PHONE_NUMBER
    )

    print("TWILIO SID:", msg.sid)
    print("TWILIO STATUS:", msg.status)

