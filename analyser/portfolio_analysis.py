
"""
Portfolio composition and cash analysis for Singularity.

Input:
    Portfolio DataFrame exported by the C++ backtester.

Holdings format:
    TICKER:QUANTITY;TICKER:QUANTITY

Example:
    CAMLINFINE:1;BALRAMCHIN:2

Assumptions:
    - Only POST_TRADE snapshots are used.
    - TotalValue includes cash and the market value of holdings.
    - InvestedValue is derived as TotalValue minus Cash.
    - Individual stock market-value weights cannot be calculated
      from quantities alone.
"""

import math
import pandas as pd


def _parse_holdings(holdings_text):
    """
    Convert the C++ holdings string into a ticker-to-quantity dictionary.

    Args:
        holdings_text:
            Semicolon-separated TICKER:QUANTITY entries.

    Returns:
        Dictionary such as {"CAMLINFINE": 1.0, "BALRAMCHIN": 2.0}.

    Raises:
        ValueError if the holdings string contains invalid entries.
    """

    if pd.isna(holdings_text) or str(holdings_text).strip() == "":
        return {}

    holdings = {}

    entries = str(holdings_text).split(";")

    for entry in entries:
        entry = entry.strip()

        if not entry or ":" not in entry:
            raise ValueError(f"Invalid holdings entry: {entry}")

        ticker, quantity_text = entry.rsplit(":", 1)

        ticker = ticker.strip()
        quantity_text = quantity_text.strip()

        if not ticker:
            raise ValueError("Holdings ticker cannot be empty.")

        if ticker in holdings:
            raise ValueError(f"Duplicate ticker found: {ticker}")

        try:
            quantity = float(quantity_text)
        except ValueError as error:
            raise ValueError(
                f"Invalid quantity for {ticker}: {quantity_text}"
            ) from error

        if not math.isfinite(quantity) or quantity < 0:
            raise ValueError(
                f"Invalid quantity for {ticker}: {quantity_text}"
            )

        holdings[ticker] = quantity

    return holdings


def calculate_portfolio_series(portfolio_data):
    """
    Calculate daily cash, invested value and holdings statistics.

    Args:
        portfolio_data:
            DataFrame containing Date, Snapshot, Cash,
            TotalValue and Holdings.

    Returns:
        Chronologically sorted DataFrame containing:
            Date
            Cash
            TotalValue
            InvestedValue
            CashAllocation
            InvestedAllocation
            HoldingsCount

        Allocation values are expressed as fractions, not percentages.
    """

    if not isinstance(portfolio_data, pd.DataFrame):
        raise TypeError("portfolio_data must be a pandas DataFrame.")

    required_columns = {
        "Date",
        "Snapshot",
        "Cash",
        "TotalValue",
        "Holdings",
    }

    missing_columns = required_columns - set(portfolio_data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # Work only with completed daily valuations.
    data = portfolio_data.loc[
        portfolio_data["Snapshot"].astype(str).str.upper() == "POST_TRADE",
        ["Date", "Cash", "TotalValue", "Holdings"],
    ].copy()

    if data.empty:
        raise ValueError("No POST_TRADE records found.")

    # Validate and standardise dates and numeric fields.
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Cash"] = pd.to_numeric(data["Cash"], errors="coerce")
    data["TotalValue"] = pd.to_numeric(
        data["TotalValue"], errors="coerce"
    )

    if data["Date"].isna().any():
        raise ValueError("Invalid portfolio dates found.")

    if data[["Cash", "TotalValue"]].isna().any().any():
        raise ValueError("Invalid cash or portfolio values found.")

    if not data["Cash"].map(math.isfinite).all():
        raise ValueError("Cash values must be finite.")

    if not data["TotalValue"].map(math.isfinite).all():
        raise ValueError("Portfolio values must be finite.")

    if (data["TotalValue"] <= 0).any():
        raise ValueError("TotalValue must be positive.")

    if data["Date"].duplicated().any():
        raise ValueError("Duplicate POST_TRADE dates found.")

    data = data.sort_values("Date").reset_index(drop=True)

    # Parse holdings into dictionaries for accurate ticker counting.
    parsed_holdings = data["Holdings"].apply(_parse_holdings)

    data["InvestedValue"] = data["TotalValue"] - data["Cash"]

    data["CashAllocation"] = (
        data["Cash"] / data["TotalValue"]
    )

    data["InvestedAllocation"] = (
        data["InvestedValue"] / data["TotalValue"]
    )

    data["HoldingsCount"] = parsed_holdings.apply(
        lambda holdings: len([
            ticker
            for ticker, quantity in holdings.items()
            if quantity > 0
        ])
    )

    return data.reset_index(drop=True)


def calculate_holdings_changes(portfolio_data):
    """
    Identify daily changes in ticker quantities.

    Returns:
        DataFrame with Date, Ticker, PreviousQuantity,
        CurrentQuantity and QuantityChange.

    Only tickers whose quantities changed are included.
    """

    series = calculate_portfolio_series(portfolio_data)

    previous_holdings = {}
    change_records = []

    for _, row in series.iterrows():

        current_holdings = _parse_holdings(row["Holdings"])

        all_tickers = (
            set(previous_holdings) | set(current_holdings)
        )

        for ticker in sorted(all_tickers):

            previous_quantity = previous_holdings.get(ticker, 0.0)
            current_quantity = current_holdings.get(ticker, 0.0)

            if not math.isclose(
                previous_quantity,
                current_quantity,
                rel_tol=0.0,
                abs_tol=1e-12,
            ):
                change_records.append({
                    "Date": row["Date"],
                    "Ticker": ticker,
                    "PreviousQuantity": previous_quantity,
                    "CurrentQuantity": current_quantity,
                    "QuantityChange": (
                        current_quantity - previous_quantity
                    ),
                })

        previous_holdings = current_holdings

    return pd.DataFrame(
        change_records,
        columns=[
            "Date",
            "Ticker",
            "PreviousQuantity",
            "CurrentQuantity",
            "QuantityChange",
        ],
    )
