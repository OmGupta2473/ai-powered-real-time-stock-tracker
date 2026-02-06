import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"


def explain_stock_move_llm(
    ticker: str,
    percent_change: float,
    news: list[str]
) -> str:
    if not news:
        return "No major news found; movement likely driven by overall market sentiment."

    direction = "up" if percent_change > 0 else "down"

    prompt = f"""
You are a financial analyst.

Stock: {ticker}
Price movement: {percent_change}% ({direction})

Recent news headlines:
{chr(10).join(news[:2])}

Task:
Explain in 1–2 short sentences WHY the stock moved today.
Be concise.
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 80
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )
    response.raise_for_status()

    result = response.json()
    return result["response"].strip()
