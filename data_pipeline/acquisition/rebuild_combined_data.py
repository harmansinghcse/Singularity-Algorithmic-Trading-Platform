import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw/prices")
FINAL_DIR = Path("data/final")

SELECTED_FILE = Path(
    "data/processed/selected_50_companies.csv"
)


def main():

    companies = pd.read_csv(SELECTED_FILE)

    symbols = companies["Symbol"].astype(str).str.strip().tolist()

    all_data = []
    missing_files = []

    print("REBUILDING COMBINED HISTORICAL DATA")
    print("=" * 45)

    for symbol in symbols:

        file_path = RAW_DIR / f"{symbol}.csv"

        if not file_path.exists():
            missing_files.append(symbol)
            print(f"MISSING: {symbol}")
            continue

        data = pd.read_csv(file_path)

        required = [
            "date", "symbol", "open",
            "high", "low", "close",
            "adj_close", "volume"
        ]

        missing_columns = [
            col for col in required
            if col not in data.columns
        ]

        if missing_columns:
            print(
                f"INVALID FILE: {symbol} "
                f"Missing columns: {missing_columns}"
            )
            continue

        data = data[required].copy()
        data["symbol"] = symbol
        all_data.append(data)

        print(f"LOADED: {symbol} | {len(data)} records")

    if missing_files:
        print("\nMissing raw files:", missing_files)

    if not all_data:
        raise ValueError("No valid stock files found.")

    combined = pd.concat(all_data, ignore_index=True)

    combined["date"] = pd.to_datetime(
        combined["date"], errors="raise"
    ).dt.tz_localize(None).dt.normalize()

    combined = combined.sort_values(
        ["date", "symbol"]
    ).reset_index(drop=True)

    FINAL_DIR.mkdir(parents=True, exist_ok=True)

    output_file = FINAL_DIR / "prices_2020_2025.csv"

    combined.to_csv(output_file, index=False)

    print("\n" + "=" * 45)
    print("REBUILD SUMMARY")
    print("=" * 45)

    print("Selected companies:", len(symbols))
    print("Stocks in dataset:", combined["symbol"].nunique())
    print("Total records:", len(combined))
    print("Duplicate date-symbol pairs:",
          combined.duplicated(["date", "symbol"]).sum())
    print("Missing values:", combined.isna().sum().sum())
    print("Date range:",
          combined["date"].min(),
          "to",
          combined["date"].max())
    print("Saved:", output_file)


if __name__ == "__main__":
    main()
