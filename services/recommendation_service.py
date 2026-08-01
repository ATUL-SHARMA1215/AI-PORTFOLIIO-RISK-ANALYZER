def portfolio_recommendation(
    sharpe,
    drawdown,
    var95,
    diversification_score
):

    score = 0

    # Sharpe Ratio
    if sharpe >= 1.5:
        score += 3
    elif sharpe >= 1:
        score += 2
    elif sharpe >= 0.5:
        score += 1

    # Drawdown
    if drawdown > -10:
        score += 3
    elif drawdown > -20:
        score += 2
    else:
        score += 1

    # VaR
    if abs(var95) < 2:
        score += 3
    elif abs(var95) < 4:
        score += 2
    else:
        score += 1

    # Diversification
    if diversification_score >= 80:
        score += 3
    elif diversification_score >= 60:
        score += 2
    else:
        score += 1

    if score >= 11:
        return (
            "🟢 BUY",
            "Portfolio fundamentals are strong. Current risk profile is healthy."
        )

    elif score >= 8:
        return (
            "🟡 HOLD",
            "Portfolio is stable. Continue monitoring performance and rebalance periodically."
        )

    else:
        return (
            "🔴 REDUCE RISK",
            "Consider improving diversification and reducing exposure to concentrated positions."
        )