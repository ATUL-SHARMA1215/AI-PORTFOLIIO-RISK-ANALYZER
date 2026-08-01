import pandas as pd


def diversification_metrics(portfolio: pd.DataFrame):
    """
    Calculate diversification statistics for a portfolio.

    Required columns:
        - Symbol
        - Total Value
    """

    total_value = portfolio["Total Value"].sum()

    if total_value == 0:
        return {
            "score": 0,
            "largest_holding": 0,
            "hhi": 0,
            "risk": "Unknown"
        }

    weights = portfolio["Total Value"] / total_value

    # Largest holding (%)
    largest = round(weights.max() * 100, 2)

    # Herfindahl-Hirschman Index
    hhi = (weights ** 2).sum()

    # Diversification score (0-100)
    score = round((1 - hhi) * 100, 2)

    # Concentration classification
    if largest < 20:
        risk = "🟢 Excellent Diversification"
    elif largest < 35:
        risk = "🟡 Moderate Concentration"
    else:
        risk = "🔴 High Concentration"

    return {
        "score": score,
        "largest_holding": largest,
        "hhi": round(hhi, 3),
        "risk": risk
    }