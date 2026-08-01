import yfinance as yf
import pandas as pd
import numpy as np


def _portfolio_returns(symbols, quantities):
    data = yf.download(
        symbols,
        period="1y",
        auto_adjust=True,
        progress=False
    )["Close"]

    if isinstance(data, pd.Series):
        data = data.to_frame()

    returns = (
    data
    .pct_change(fill_method=None)
    .replace([np.inf, -np.inf], np.nan)
    .dropna()
    )

    weights = np.array(quantities) / np.sum(quantities)

    portfolio_returns = (returns * weights).sum(axis=1)
    print("\n===== Portfolio Returns =====")
    print(portfolio_returns.head())
    print(portfolio_returns.tail())
    print("Length:", len(portfolio_returns))
    print("NaN Count:", portfolio_returns.isna().sum())
    print("=============================\n")
    print("Columns:", returns.columns.tolist())
    print("Weights:", weights)
    print("Shape:", returns.shape)
    return portfolio_returns


def sharpe_ratio(symbols, quantities):
    """
    Calculate annualized Sharpe Ratio safely.
    """

    try:
        returns = _portfolio_returns(symbols, quantities)

        # No data
        if returns.empty:
            return 0.0

        mean_return = returns.mean()
        std_return = returns.std()

        # Invalid values
        if pd.isna(mean_return) or pd.isna(std_return):
            return 0.0

        # Prevent divide by zero
        if std_return <= 0:
            return 0.0

        sharpe = (mean_return / std_return) * np.sqrt(252)

        if pd.isna(sharpe) or np.isinf(sharpe):
            return 0.0
        print("Mean:", mean_return)
        print("Std:", std_return)
        print("Sharpe:", sharpe)
        return round(float(sharpe), 2)

    except Exception:
        return 0.0

def max_drawdown(symbols, quantities):
    try:
        returns = _portfolio_returns(symbols, quantities)

        if returns.empty:
            return 0.0

        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.cummax()
        drawdown = (cumulative - rolling_max) / rolling_max

        return round(float(drawdown.min() * 100), 2)

    except Exception:
        return 0.0

def value_at_risk(symbols, quantities, confidence=0.95):
    try:
        returns = _portfolio_returns(symbols, quantities)

        # Convert to clean NumPy array
        returns = pd.Series(returns).dropna().to_numpy()

        if returns.size == 0:
            return 0.0

        var = np.percentile(
            returns,
            (1 - confidence) * 100
        )

        return round(float(var * 100), 2)

    except Exception as e:
        print("VaR Error:", e)
        return 0.0