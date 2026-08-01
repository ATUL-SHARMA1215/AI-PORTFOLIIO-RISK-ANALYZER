import yfinance as yf
import pandas as pd

def portfolio_history(symbols, quantities):
    df = pd.DataFrame()

    for symbol, qty in zip(symbols, quantities):
        data = yf.download(symbol, period="6mo")["Close"]
        df[symbol] = data * qty

    total = df.sum(axis=1)

    history = pd.DataFrame({
        "Date": total.index,
        "Portfolio Value": total.values
    })

    return history