import pandas as pd


def portfolio_summary(df: pd.DataFrame):

    total_value = df["Total Value"].sum()

    total_stocks = len(df)

    highest_stock = df.loc[df["Total Value"].idxmax()]

    average_price = df["Current Price"].mean()

    print("\n========== PORTFOLIO SUMMARY ==========\n")

    print(f"Total Portfolio Value : ${total_value:.2f}")

    print(f"Number of Stocks      : {total_stocks}")

    print(f"Largest Holding       : {highest_stock['Symbol']}")

    print(f"Holding Value         : ${highest_stock['Total Value']:.2f}")

    print(f"Average Stock Price   : ${average_price:.2f}")