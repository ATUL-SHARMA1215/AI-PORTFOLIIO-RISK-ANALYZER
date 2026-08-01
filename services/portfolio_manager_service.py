import yfinance as yf


def refresh_prices(df):
    prices = []

    for symbol in df["Symbol"]:
        try:
            ticker = yf.Ticker(symbol)

            history = ticker.history(
                period="1d",
                interval="1m"
            )

            if history.empty:
                price = ticker.fast_info["lastPrice"]
            else:
                price = float(history["Close"].iloc[-1])

            print(
                f"LIVE PRICE DEBUG: {symbol} = {price}",
                flush=True
            )

        except Exception as e:
            print(
                f"PRICE ERROR: {symbol}: {e}",
                flush=True
            )
            price = 0.0

        prices.append(price)

    df["Current Price"] = prices
    df["Total Value"] = (
        df["Quantity"] * df["Current Price"]
    )

    return df