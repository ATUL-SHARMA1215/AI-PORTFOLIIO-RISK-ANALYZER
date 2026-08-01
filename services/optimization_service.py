import numpy as np
import pandas as pd
import yfinance as yf


def optimize_portfolio(symbols):

    df = pd.DataFrame()
    for symbol in symbols:
        print("Downloading:", symbol)
        data = yf.download(
            symbol,
            period="2y",
            auto_adjust=True,
            progress=False
            )["Close"]
        df[symbol] = data
        prices = df.dropna()
        print("\nColumns:", prices.columns)
        print("\nShape:", prices.shape)
        print("\nHead:")
        print(prices.head())
        print("\nTail:")
        print(prices.tail())

    if isinstance(prices, pd.Series):
        prices = prices.to_frame()

    returns = prices.pct_change(fill_method=None).dropna()
    print("\nDownloaded Prices:")
    print(prices.tail())
    print("\nReturns:")
    print(returns.tail())


    mean_returns = returns.mean() * 252
    cov_matrix = returns.cov() * 252
    print("\nMean Returns:")
    print(mean_returns)
    print("\nCovariance Matrix:")
    print(cov_matrix)

    n = len(symbols)

    best_sharpe = -np.inf
    best_weights = None

    for _ in range(5000):

        weights = np.random.random(n)
        weights /= weights.sum()

        portfolio_return = np.dot(weights, mean_returns)

        portfolio_vol = np.sqrt(
            np.dot(weights.T,
            np.dot(cov_matrix, weights))
        )

        if portfolio_vol <= 0 or np.isnan(portfolio_vol):
            continue

        sharpe = portfolio_return / portfolio_vol

        if np.isnan(sharpe):
            continue

        if sharpe > best_sharpe:
            best_sharpe = sharpe
            best_weights = weights

    if best_weights is None:
        raise ValueError(
            "Optimization failed. Check historical data."
        )

    allocation = pd.DataFrame({
        "Symbol": symbols,
        "Weight": np.round(best_weights * 100, 2)
    })

    return allocation, float(best_sharpe)