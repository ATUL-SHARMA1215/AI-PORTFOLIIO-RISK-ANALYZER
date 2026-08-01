import yfinance as yf
import pandas as pd


def portfolio_volatility(symbols):

    prices = pd.DataFrame()

    for symbol in symbols:
        symbol = symbol.strip().upper().replace("$", "")
        data = yf.download(
            symbol,
            period="6mo",
            auto_adjust=True,
            progress=False
            )["Close"]
        prices[symbol] = data
    prices = prices.dropna(axis=1, how="all")
    print("Prices shape:", prices.shape)
    print(prices.tail())

    returns = prices.pct_change().dropna()

    volatility = returns.std().mean() * 100

    return round(volatility, 2)