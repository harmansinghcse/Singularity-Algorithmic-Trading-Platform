import time
import pandas as pd
import yfinance as yf

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# CONFIGURATION
# ==========================================

START_DATE = "2020-01-01"
END_DATE = "2026-01-01"  # Exclusive

SELECTED_FILE = Path(
    "data/processed/selected_50_companies.csv"
)

RAW_DIR = Path("data/raw/prices")

PROCESSED_DIR = Path("data/processed")

FINAL_DIR = Path("data/final")


# ==========================================
# LOAD SELECTED COMPANIES
# ==========================================

def load_selected_companies():

    if not SELECTED_FILE.exists():
        raise FileNotFoundError(
            f"Selected company file not found: {SELECTED_FILE}"
        )

    companies = pd.read_csv(SELECTED_FILE)

    if "Symbol" not in companies.columns:
        raise ValueError("Symbol column is missing.")

    if companies["Symbol"].isna().any():
        raise ValueError("Missing stock symbols found.")

    companies["Symbol"] = (
        companies["Symbol"].astype(str).str.strip()
    )

    if companies["Symbol"].duplicated().any():
        raise ValueError("Duplicate stock symbols found.")

    if len(companies) != 50:
        raise ValueError(
            f"Expected 50 companies, found {len(companies)}."
        )

    return companies


# ==========================================
# DOWNLOAD ONE STOCK
# ==========================================

def download_stock(symbol):

    ticker = (
        symbol if symbol.endswith(".NS")
        else f"{symbol}.NS"
    )

    print(f"Downloading {ticker}...")

    data = yf.download(
        ticker,
        start=START_DATE,
        end=END_DATE,
        interval="1d",
        auto_adjust=False,
        actions=True,
        progress=False,
        threads=False
    )

    if data.empty:
        raise ValueError("No historical data returned.")

    # Handle yfinance MultiIndex columns
    if isinstance(data.columns, pd.MultiIndex):

        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    # Standardise date column
    if "Date" in data.columns:
        data.rename(
            columns={"Date": "date"},
            inplace=True
        )

    elif "Datetime" in data.columns:
        data.rename(
            columns={"Datetime": "date"},
            inplace=True
        )

    else:
        raise ValueError("Date column not found.")

    data["date"] = pd.to_datetime(
        data["date"],
        errors="raise"
    ).dt.tz_localize(None).dt.normalize()

    # Standardise columns
    data.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in data.columns
    ]

    required = [
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    missing = [
        column for column in required
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    data["symbol"] = symbol

    # Preserve adjusted close if available
    if "adj_close" not in data.columns:
        data["adj_close"] = pd.NA

    output_columns = [
        "date",
        "symbol",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume"
    ]

    data = data[output_columns].copy()

    data = data.sort_values("date")

    if data["date"].duplicated().any():
        raise ValueError("Duplicate trading dates found.")

    return data


# ==========================================
# SAVE INDIVIDUAL STOCK DATA
# ==========================================

def save_individual_data(data, symbol):

    RAW_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = RAW_DIR / f"{symbol}.csv"

    data.to_csv(
        output_file,
        index=False
    )


# ==========================================
# DOWNLOAD ALL 50 STOCKS
# ==========================================

def download_all_stocks(companies):

    successful_data = []

    failures = []

    total = len(companies)

    for index, row in companies.iterrows():

        symbol = row["Symbol"]

        print(
            f"\n[{index + 1}/{total}] Processing {symbol}"
        )

        try:

            stock_data = download_stock(symbol)

            save_individual_data(
                stock_data,
                symbol
            )

            successful_data.append(stock_data)

            print(
                f"SUCCESS: {symbol} | "
                f"Records: {len(stock_data)}"
            )

        except Exception as error:

            print(
                f"FAILED: {symbol} | {error}"
            )

            failures.append({
                "symbol": symbol,
                "error": str(error)
            })

        # Avoid making requests too rapidly
        time.sleep(0.5)

    return successful_data, failures


# ==========================================
# COMBINE DATA
# ==========================================

def combine_and_save(successful_data):

    if not successful_data:
        raise ValueError(
            "No stock data was downloaded successfully."
        )

    combined = pd.concat(
        successful_data,
        ignore_index=True
    )

    combined = combined.sort_values(
        ["date", "symbol"]
    ).reset_index(drop=True)

    FINAL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = FINAL_DIR / "prices_2020_2025.csv"

    combined.to_csv(
        output_file,
        index=False
    )

    return combined, output_file


# ==========================================
# SAVE DOWNLOAD REPORT
# ==========================================

def save_download_report(failures, successful_count):

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    failure_file = (
        PROCESSED_DIR / "download_failures.csv"
    )

    pd.DataFrame(
        failures,
        columns=["symbol", "error"]
    ).to_csv(
        failure_file,
        index=False
    )

    metadata_file = (
        PROCESSED_DIR / "download_metadata.txt"
    )

    metadata_file.write_text(
        "SINGULARITY HISTORICAL DATA DOWNLOAD\n"
        "====================================\n"
        f"Start date: {START_DATE}\n"
        f"End date (exclusive): {END_DATE}\n"
        f"Frequency: Daily\n"
        f"Successful companies: {successful_count}\n"
        f"Failed companies: {len(failures)}\n"
        f"Source: Yahoo Finance via yfinance\n"
        f"Retrieved UTC: "
        f"{datetime.now(timezone.utc).isoformat()}\n",
        encoding="utf-8"
    )

    print("\nDownload report saved:", failure_file)


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    try:

        print("=" * 50)
        print("SINGULARITY HISTORICAL DATA ACQUISITION")
        print("=" * 50)

        companies = load_selected_companies()

        print(
            f"\nSelected companies loaded: {len(companies)}"
        )

        print(
            f"Historical period: {START_DATE} to 2025-12-31"
        )

        successful_data, failures = (
            download_all_stocks(companies)
        )

        successful_count = len(successful_data)

        if successful_count:

            combined, output_file = combine_and_save(
                successful_data
            )

            print("\n========== DOWNLOAD SUMMARY ==========")

            print("Selected companies:", len(companies))

            print("Successful downloads:", successful_count)

            print("Failed downloads:", len(failures))

            print("Total price records:", len(combined))

            print(
                "Unique stocks:",
                combined["symbol"].nunique()
            )

            print(
                "Date range:",
                combined["date"].min(),
                "to",
                combined["date"].max()
            )

            print("Final dataset:", output_file)

        else:

            print("\nNo successful downloads.")

        save_download_report(
            failures,
            successful_count
        )

        print("\nHISTORICAL DATA ACQUISITION FINISHED!")

    except Exception as error:

        print("\nACQUISITION PROCESS FAILED!")
        print("Reason:", error)
