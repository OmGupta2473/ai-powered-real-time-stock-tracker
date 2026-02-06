from datetime import date

# simple in-memory cache (MVP safe)
_llm_cache = {}

def get_cache_key(ticker: str):
    today = date.today().isoformat()
    return f"{ticker}:{today}"

def get_cached_reason(ticker: str):
    key = get_cache_key(ticker)
    return _llm_cache.get(key)

def set_cached_reason(ticker: str, reason: str):
    key = get_cache_key(ticker)
    _llm_cache[key] = reason
