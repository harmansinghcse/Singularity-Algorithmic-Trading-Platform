import pandas as pd
import requests
from io import StringIO
from pathlib import Path
from datetime import datetime, timezone


# Official Nifty Indices constituent CSV
NIFTY500_URL = (
    "https://www.niftyindices.com/"
    "IndexConstituent/ind_nifty500list.csv"
)

# Request headers
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "text/csv,*/*"
}


def fetch_nifty500_universe():
    """
    Download the official NIFTY 500 constituent list.
    """

    print("Connecting to Nifty Indices...")

    response = requests.get(
        NIFTY500_URL,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    print("Download successful!")

    # Read downloaded CSV into Pandas
    df = pd.read_csv(StringIO(response.text))

    # Standardise column names
    df.columns = df.columns.str.strip()

    required_columns = [
        "Company Name",
        "Industry",
        "Symbol"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Keep only required fields
    df = df[required_columns].copy()

    # Remove unwanted spaces
    for col in required_columns:
        df[col] = df[col].astype("string").str.strip()

    # Check missing values
    if df[required_columns].isna().any().any():
        raise ValueError("Missing values found in source data.")

    if (df[required_columns] == "").any().any():
        raise ValueError("Empty values found in source data.")

    # Check duplicate stock symbols
    if df["Symbol"].duplicated().any():
        duplicates = df.loc[
            df["Symbol"].duplicated(),
            "Symbol"
        ].tolist()

        raise ValueError(
            f"Duplicate stock symbols found: {duplicates}"
        )

    # Sort for consistent presentation
    df = df.sort_values(
        by="Symbol"
    ).reset_index(drop=True)

    return df


def save_universe(df):
    """
    Save the original and processed universe datasets.
    """

    raw_dir = Path("data/raw")
    processed_dir = Path("data/processed")

    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    raw_file = raw_dir / "nifty500_universe_raw.csv"
    processed_file = (
        processed_dir / "nifty500_universe.csv"
    )

    # Save standardised universe
    df.to_csv(processed_file, index=False)

    print(f"\nSaved dataset: {processed_file}")

    # Save retrieval metadata
    metadata_file = (
        processed_dir / "universe_metadata.txt"
    )

    metadata_file.write_text(
        f"Source: {NIFTY500_URL}\n"
        f"Retrieved UTC: "
        f"{datetime.now(timezone.utc).isoformat()}\n"
        f"Company count: {len(df)}\n"
        f"Classification field: Industry\n"
        f"Random sampling: Not yet performed\n",
        encoding="utf-8"
    )

    print(f"Metadata saved: {metadata_file}")


if __name__ == "__main__":

    try:
        universe = fetch_nifty500_universe()

        print("\n========== DATA SUMMARY ==========")

        print("Total companies:", len(universe))

        print(
            "Unique industries:",
            universe["Industry"].nunique()
        )

        print(
            "Unique symbols:",
            universe["Symbol"].nunique()
        )

        print("\nIndustry distribution:")

        print(
            universe["Industry"].value_counts()
        )

        print("\nFirst five companies:")

        print(universe.head().to_string(index=False))

        save_universe(universe)

        print("\nUNIVERSE ACQUISITION COMPLETED!")

    except Exception as error:

        print("\nDATA ACQUISITION FAILED!")
        print("Reason:", error)
