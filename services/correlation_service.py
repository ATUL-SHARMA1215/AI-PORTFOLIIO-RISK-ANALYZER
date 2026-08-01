import yfinance as yf
import pandas as pd


def correlation_matrix(symbols):
    """
    Generate a correlation matrix for portfolio stocks.
    """

    try:
        data = yf.download(
            symbols,
            period="1y",
            auto_adjust=True,
            progress=False
        )["Close"]

        if isinstance(data, pd.Series):
            data = data.to_frame()

        data = data.dropna(axis=1, how="all")

        if data.empty:
            return pd.DataFrame()

        returns = data.pct_change(fill_method=None).dropna()

        return returns.corr()

    except Exception:
        return pd.DataFrame()