from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.database import SessionLocal
from app.models import User, Watchlist
from app.stocks import get_stock_change
from app.news import get_stock_news
from app.llm_explainer import explain_stock_move_llm
from app.cache import get_cached_reason, set_cached_reason
from app.sms import send_sms


def run_daily_watchlist_check():
    print("🔁 Running watchlist alert check:", datetime.now())

    db: Session = SessionLocal()

    try:
        users = db.query(User).all()

        for user in users:
            # We iterate by user to check ROLE
            if user.role != "ADMIN":
                continue

            watchlist = (
                db.query(Watchlist)
                .filter(Watchlist.user_id == user.id)
                .all()
            )

            for item in watchlist:
                # 1. Check if allowed/enabled
                if not item.alert_enabled:
                    continue

                ticker = item.ticker
                
                # 2. Check Timing Frequency
                now = datetime.now()
                last_sent = item.last_alert_sent
                
                should_check_time = True
                if last_sent:
                    # Calculate if enough time has passed
                    freq_val = item.alert_frequency_value or 24
                    delta = timedelta(hours=freq_val) if item.alert_frequency_type == 'hours' else timedelta(days=freq_val)
                    
                    if now - last_sent < delta:
                        should_check_time = False
                
                if not should_check_time:
                    continue

                # 3. Fetch Data
                data = get_stock_change(ticker)
                if not data:
                    continue

                change = data["percent_change"]
                threshold = item.alert_threshold or 5.0
                
                # 4. Check Threshold
                # User configures e.g. 5%, meaning |change| >= 5%
                if abs(change) < threshold:
                    continue

                # ---------------- PREPARE MSG ----------------
                company_name = ticker.replace(".NS", "")
                news = get_stock_news(ticker, company_name)

                cached_reason = get_cached_reason(ticker)

                if cached_reason:
                    reason = cached_reason
                else:
                    try:
                        reason = explain_stock_move_llm(
                            ticker,
                            change,
                            news
                        )
                        set_cached_reason(ticker, reason)
                    except Exception:
                        reason = "Price movement influenced by recent news and market sentiment."

                emoji = "📈" if change > 0 else "📉"

                message = (
                    f"{emoji} {ticker} Alert!\n"
                    f"Moved {change}% (Threshold: {threshold}%)\n"
                    f"Price: ₹{data['current_price']}\n"
                    f"Reason: {reason}"
                )

                # 5. Send SMS & Update DB
                try:
                    send_sms(message)
                    print(f"✅ SMS sent for {ticker} to {user.email}")
                    
                    # Update last_alert_sent
                    item.last_alert_sent = now
                    db.commit()
                except Exception as e:
                    print(f"❌ Failed to send SMS for {ticker}: {e}")

    finally:
        db.close()
