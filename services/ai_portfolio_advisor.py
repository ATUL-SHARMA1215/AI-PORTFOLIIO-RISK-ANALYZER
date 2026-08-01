import numpy as np


def portfolio_advisor(
    portfolio,
    sharpe_ratio,
    volatility,
    max_drawdown,
    var95,
    correlation_matrix
):
    """
    AI Portfolio Advisor

    Returns:
        score
        risk_level
        strengths
        weaknesses
        recommendations
    """

    score = 100

    strengths = []
    weaknesses = []
    recommendations = []

    # -----------------------------
    # Sharpe Ratio
    # -----------------------------
    if sharpe_ratio >= 1.5:
        strengths.append(
            "Excellent risk-adjusted return."
        )
    elif sharpe_ratio >= 1:
        strengths.append(
            "Good risk-adjusted performance."
        )
    else:
        score -= 15
        weaknesses.append(
            "Sharpe ratio is below ideal."
        )
        recommendations.append(
            "Improve return while reducing volatility."
        )

    # -----------------------------
    # Volatility
    # -----------------------------
    if volatility > 30:
        score -= 15
        weaknesses.append(
            "Portfolio volatility is high."
        )
        recommendations.append(
            "Consider lower-risk assets."
        )
    else:
        strengths.append(
            "Portfolio volatility is acceptable."
        )

    # -----------------------------
    # Drawdown
    # -----------------------------
    if max_drawdown < -20:
        score -= 15
        weaknesses.append(
            "Large historical drawdown."
        )
    else:
        strengths.append(
            "Historical drawdown is controlled."
        )

    # -----------------------------
    # Value at Risk
    # -----------------------------
    if var95 < -5:
        score -= 10
        weaknesses.append(
            "Potential daily losses are elevated."
        )

    # -----------------------------
    # Diversification
    # -----------------------------
    if len(portfolio) < 5:
        score -= 10
        weaknesses.append(
            "Portfolio contains too few holdings."
        )
        recommendations.append(
            "Increase diversification."
        )
    else:
        strengths.append(
            "Good number of holdings."
        )

    # -----------------------------
    # Concentration
    # -----------------------------
    allocation = (
        portfolio["Total Value"]
        / portfolio["Total Value"].sum()
    ) * 100

    max_allocation = allocation.max()

    if max_allocation > 40:
        score -= 15
        biggest = portfolio.loc[
            allocation.idxmax(),
            "Symbol"
        ]

        weaknesses.append(
            f"{biggest} dominates the portfolio."
        )

        recommendations.append(
            f"Reduce exposure to {biggest}."
        )

    # -----------------------------
    # Correlation
    # -----------------------------
    if correlation_matrix is not None and not correlation_matrix.empty:

        avg_corr = (
            correlation_matrix
            .where(
                ~np.eye(
                    correlation_matrix.shape[0],
                    dtype=bool
                )
            )
            .stack()
            .mean()
        )

        if avg_corr > 0.80:
            score -= 10
            weaknesses.append(
                "Holdings are highly correlated."
            )

            recommendations.append(
                "Add assets from different sectors."
            )

    score = max(0, min(100, round(score)))

    if score >= 85:
        risk = "Low"
    elif score >= 65:
        risk = "Medium"
    else:
        risk = "High"

    return {
        "score": score,
        "risk": risk,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations
    }