import pandas as pd


def load_portfolio(file_path: str) -> pd.DataFrame:
    """
    Load portfolio CSV into a DataFrame.
    """

    try:
        df = pd.read_csv(file_path)

        required_columns = ["Symbol", "Quantity"]

        if not all(col in df.columns for col in required_columns):
            raise ValueError(
                "CSV must contain Symbol and Quantity columns."
            )

        return df

    except Exception as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":

    portfolio = load_portfolio("data/portfolio.csv")

    if portfolio is not None:
        print(portfolio)