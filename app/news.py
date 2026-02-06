import feedparser
from urllib.parse import quote


def get_stock_news(ticker: str, company_name: str):
    """
    Fetch latest news headlines using Google News RSS
    """
    # 🔹 Build and URL-encode search query
    query = f"{company_name} stock"
    encoded_query = quote(query)

    url = f"https://news.google.com/rss/search?q={encoded_query}"

    feed = feedparser.parse(url)

    headlines = []
    for entry in feed.entries[:5]:
        headlines.append(entry.title)

    return headlines
