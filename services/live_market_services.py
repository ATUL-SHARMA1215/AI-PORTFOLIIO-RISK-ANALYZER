import yfinance as yf
import pandas as pd


def live_market_data(symbols):
    """
    Fetch live market data for portfolio stocks.
    """

    records = []

    for symbol in symbols:

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            current = info.get("currentPrice")
            previous = info.get("previousClose")

            if current and previous:
                change = ((current - previous) / previous) * 100
            else:
                change = 0

            records.append({
                "Symbol": symbol,
                "Current Price": current,
                "Previous Close": previous,
                "Daily Change %": round(change, 2),
                "Day High": info.get("dayHigh"),
                "Day Low": info.get("dayLow"),
                "52W High": info.get("fiftyTwoWeekHigh"),
                "52W Low": info.get("fiftyTwoWeekLow"),
                "Market Cap": info.get("marketCap"),
                "Volume": info.get("volume")
            })

        except Exception:

            records.append({
                "Symbol": symbol,
                "Current Price": None,
                "Previous Close": None,
                "Daily Change %": None,
                "Day High": None,
                "Day Low": None,
                "52W High": None,
                "52W Low": None,
                "Market Cap": None,
                "Volume": None
            })

    return pd.DataFrame(records)