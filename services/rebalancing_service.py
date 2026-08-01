def rebalance_suggestions(
    largest_holding,
    diversification_score,
    risk_level
):
    suggestions = []

    if largest_holding > 30:
        suggestions.append(
            f"Reduce the largest holding ({largest_holding:.2f}%) to improve diversification."
        )

    if diversification_score < 80:
        suggestions.append(
            "Increase diversification by adding assets from different sectors."
        )

    if risk_level == "High Concentration":
        suggestions.append(
            "Reduce portfolio concentration by distributing capital across more holdings."
        )

    if not suggestions:
        suggestions.append(
            "Portfolio allocation looks balanced. Continue periodic rebalancing."
        )

    return suggestions