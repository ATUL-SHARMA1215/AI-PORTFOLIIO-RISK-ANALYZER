import yfinance as yf
import pandas as pd


def calculate_portfolio_value(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fetch live prices and calculate portfolio value.
    """

    prices = []
    values = []

    for _, row in df.iterrows():

        symbol = row["Symbol"]
        quantity = row["Quantity"]

        stock = yf.Ticker(symbol)
        current_price = stock.info.get("currentPrice")

        prices.append(current_price)
        values.append(current_price * quantity)

    df["Current Price"] = prices
    df["Total Value"] = values

    return df


if __name__ == "__main__":

    portfolio = pd.read_csv("data/portfolio.csv")

    result = calculate_portfolio_value(portfolio)
    result.to_csv("data/portfolio_result.csv", index=False)

    print(result)

from summary_service import portfolio_summary
portfolio_summary(result)