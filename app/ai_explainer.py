def explain_stock_move_with_news(
    ticker: str,
    percent_change: float,
    news: list[str]
) -> str:
    if not news:
        return "No major news found; movement likely driven by overall market sentiment."

    direction = "up" if percent_change > 0 else "down"

    explanation = (
        f"The stock moved {direction} today following recent developments such as: "
        f"{'; '.join(news[:2])}."
    )

    return explanation
