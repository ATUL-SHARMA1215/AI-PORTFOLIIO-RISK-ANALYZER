import pandas as pd


def portfolio_rebalancer(portfolio, target=20):
    """
    Recommend how much to buy/sell
    to reach equal-weight allocation.
    """

    total_value = portfolio["Total Value"].sum()

    target_value = total_value * target / 100

    recommendations = []

    for _, row in portfolio.iterrows():

        current = row["Total Value"]

        difference = target_value - current

        if difference > 100:
            action = "🟢 Buy"

        elif difference < -100:
            action = "🔴 Sell"

        else:
            action = "🟡 Hold"

        recommendations.append({
            "Symbol": row["Symbol"],
            "Current Allocation %": round(
                current / total_value * 100,
                2
            ),
            "Target %": target,
            "Action": action,
            "Amount ($)": round(abs(difference), 2)
        })

    return pd.DataFrame(recommendations)