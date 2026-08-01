def ai_stock_rating(return_pct, allocation):
    """
    Simple AI stock rating based on
    return and portfolio concentration.
    """

    if return_pct >= 25 and allocation < 35:
        return "🟢 Strong Buy"

    if return_pct >= 10:
        return "🟢 Buy"

    if return_pct >= 0:
        return "🟡 Hold"

    if return_pct >= -10:
        return "🟠 Watch"

    return "🔴 Reduce"