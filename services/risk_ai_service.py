def ai_risk_analysis(
    sharpe,
    drawdown,
    var95,
    diversification_score
):
    """
    Generate AI-style portfolio risk analysis.
    """

    messages = []

    # Sharpe Ratio
    if sharpe >= 1.5:
        messages.append("✅ Excellent risk-adjusted returns.")
    elif sharpe >= 1:
        messages.append("🟢 Good risk-adjusted performance.")
    elif sharpe >= 0.5:
        messages.append("🟡 Moderate risk-adjusted performance.")
    else:
        messages.append("🔴 Weak risk-adjusted performance.")

    # Maximum Drawdown
    if drawdown > -10:
        messages.append("✅ Portfolio has low historical drawdown.")
    elif drawdown > -20:
        messages.append("🟡 Portfolio experienced moderate drawdowns.")
    else:
        messages.append("🔴 Portfolio suffered significant drawdowns.")

    # Value at Risk
    if abs(var95) < 2:
        messages.append("✅ Daily downside risk is relatively low.")
    elif abs(var95) < 4:
        messages.append("🟡 Daily downside risk is moderate.")
    else:
        messages.append("🔴 Daily downside risk is high.")

    # Diversification
    if diversification_score >= 80:
        messages.append("✅ Portfolio is well diversified.")
    elif diversification_score >= 60:
        messages.append("🟡 Portfolio diversification is acceptable.")
    else:
        messages.append("🔴 Portfolio needs better diversification.")

    return messages