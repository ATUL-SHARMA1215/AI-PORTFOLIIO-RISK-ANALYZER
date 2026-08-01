import yfinance as yf


def get_stock_info(symbol: str) -> dict:
    """
    Fetch basic stock information from Yahoo Finance.
    """

    stock = yf.Ticker(symbol)
    info = stock.info

    return {
        "Company": info.get("longName"),
        "Current Price": info.get("currentPrice"),
        "Previous Close": info.get("previousClose"),
        "Market Cap": info.get("marketCap"),
        "Currency": info.get("currency"),
    }


if __name__ == "__main__":
    symbol = input("Enter Stock Symbol: ").strip().upper()

    data = get_stock_info(symbol)

    print("\n========== STOCK INFORMATION ==========\n")

    for key, value in data.items():
        print(f"{key}: {value}")