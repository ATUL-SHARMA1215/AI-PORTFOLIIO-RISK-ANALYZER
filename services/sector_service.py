import yfinance as yf
import pandas as pd


def sector_allocation(portfolio):
    """
    Returns sector allocation for the portfolio.
    """

    sectors = []

    for symbol in portfolio["Symbol"]:

        try:
            info = yf.Ticker(symbol).info
            sector = info.get("sector", "Unknown")

        except Exception:
            sector = "Unknown"

        sectors.append(sector)

    df = portfolio.copy()

    df["Sector"] = sectors

    allocation = (
        df.groupby("Sector")["Total Value"]
        .sum()
        .reset_index()
    )

    total = allocation["Total Value"].sum()

    allocation["Allocation %"] = (
        allocation["Total Value"] / total * 100
    ).round(2)

    allocation = allocation.sort_values(
        "Allocation %",
        ascending=False
    )

    return allocation