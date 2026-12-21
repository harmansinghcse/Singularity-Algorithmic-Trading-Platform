import pandas as pd
from pathlib import Path

SOURCE = Path("data/final/prices_2020_2025.csv")
OUTPUT = Path("data/final/prices.csv")

REQUIRED_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume"
]


def main():

    data = pd.read_csv(SOURCE)

    # Rename symbol to ticker and remove adj_close
    export = data.rename(
        columns={"symbol": "ticker"}
    )[REQUIRED_COLUMNS].copy()

    # Sort records consistently
    export = export.sort_values(
        ["date", "ticker"]
    ).reset_index(drop=True)

    # Validate output
    assert export.columns.tolist() == REQUIRED_COLUMNS
    assert not export.duplicated(
        subset=["date", "ticker"]
    ).any()

    assert export[
        ["open", "high", "low", "close", "volume"]
    ].notna().all().all()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    export.to_csv(OUTPUT, index=False)

    print("=" * 50)
    print("CONTRACT 1 EXPORT")
    print("=" * 50)
    print("Records:", len(export))
    print("Stocks:", export["ticker"].nunique())
    print("Columns:", export.columns.tolist())
    print("Duplicates:", export.duplicated(
        ["date", "ticker"]
    ).sum())
    print("\nSaved:", OUTPUT)


if __name__ == "__main__":
    main()
