import yfinance as yf


def get_stock_change(ticker: str):
    try:
        stock = yf.Ticker(ticker)

        # 1️⃣ Try historical data first (best)
        hist = stock.history(period="5d", interval="1d")

        if hist is not None and not hist.empty and len(hist) >= 2:
            prev_close = hist["Close"].iloc[-2]
            current_price = hist["Close"].iloc[-1]

            percent_change = round(
                ((current_price - prev_close) / prev_close) * 100,
                2
            )

            return {
                "ticker": ticker,
                "current_price": round(float(current_price), 2),
                "percent_change": percent_change
            }

        # 2️⃣ FALLBACK: fast_info (NSE-safe)
        info = stock.fast_info

        if info and "lastPrice" in info and "previousClose" in info:
            current_price = info["lastPrice"]
            prev_close = info["previousClose"]

            percent_change = round(
                ((current_price - prev_close) / prev_close) * 100,
                2
            )

            return {
                "ticker": ticker,
                "current_price": round(float(current_price), 2),
                "percent_change": percent_change
            }

        # 3️⃣ If both fail
        return None

    except Exception as e:
        print("Stock fetch error:", e)
        return None
