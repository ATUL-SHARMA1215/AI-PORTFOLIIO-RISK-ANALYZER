import yfinance as yf
import pandas as pd
import numpy as np


def monte_carlo_simulation(
    symbols,
    quantities,
    days=252,
    simulations=200
):
    df = pd.DataFrame()
    for symbol in symbols:
        symbol = symbol.strip().upper().replace("$", "")
        print("Downloading:", symbol)

        stock = yf.download(
            symbol,
            period="2y",
            auto_adjust=True,
            progress=False
            )["Close"]
        df[symbol] = stock


    data = df.dropna()
    print("\nColumns:", data.columns)
    print("\nShape:", data.shape)
    print("\nHead:")
    print(data.head())
    print("\nTail:")
    print(data.tail())

    if isinstance(data, pd.Series):
        data = data.to_frame()

    # Remove columns with no price history
    data = data.dropna(axis=1, how="all")

    returns = data.pct_change(fill_method=None).dropna()
    
    print("\nDownloaded data:")
    print(data.tail())
    print("\nReturns:")
    print(returns.tail())
    print("Returns shape:", returns.shape)

    if returns.empty:
        raise ValueError("No historical returns available.")
    print("Returns columns:", returns.columns.tolist())
    print("Number of columns:", len(returns.columns))
    print("Quantities:", quantities)
    print("Number of quantities:", len(quantities))
    weights = np.array(quantities, dtype=float)
    print("Quantities:", quantities)
    print("Weights before:", weights)
    print("Sum:", weights.sum())
    weights = weights / weights.sum()
    print("Weights after:", weights)

    weights = weights/weights.sum()  # Normalize weights to sum to 1
    portfolio_returns = returns.dot(weights)
    
    print(type(portfolio_returns))
    print(portfolio_returns.head())

    mean = portfolio_returns.mean()
    std = portfolio_returns.std()

    if np.isnan(mean) or np.isnan(std):
        raise ValueError("Invalid return statistics.")

    simulation = np.zeros((days, simulations))
    simulation[0, :] = 100

    for i in range(simulations):
        for j in range(1, days):
            random_return = np.random.normal(mean, std)
            simulation[j, i] = simulation[j - 1, i] * (1 + random_return)

    return pd.DataFrame(simulation)