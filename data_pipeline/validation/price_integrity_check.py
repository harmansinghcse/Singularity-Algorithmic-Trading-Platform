import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/final/prices_2020_2025.csv")
REPORT_DIR = Path("reports")


def main():

    df = pd.read_csv(INPUT_FILE)

    price_columns = ["open", "high", "low", "close"]

    for col in price_columns + ["volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    issues = []

    def record(mask, check):
        for index in df.index[mask]:
            row = df.loc[index]

            issues.append({
                "date": row["date"],
                "symbol": row["symbol"],
                "check": check
            })

    # Missing or invalid values
    for col in price_columns + ["volume"]:
        record(df[col].isna(), f"MISSING_OR_INVALID_{col.upper()}")

    # Prices must be positive
    for col in price_columns:
        record(df[col] <= 0, f"NON_POSITIVE_{col.upper()}")

    # Volume cannot be negative
    record(df["volume"] < 0, "NEGATIVE_VOLUME")

    # OHLC relationships
    record(
        df["low"] > df["high"],
        "LOW_GREATER_THAN_HIGH"
    )

    record(
        df["low"] > df["open"],
        "LOW_GREATER_THAN_OPEN"
    )

    record(
        df["low"] > df["close"],
        "LOW_GREATER_THAN_CLOSE"
    )

    record(
        df["high"] < df["open"],
        "HIGH_LESS_THAN_OPEN"
    )

    record(
        df["high"] < df["close"],
        "HIGH_LESS_THAN_CLOSE"
    )

    # Duplicate stock/date combinations
    duplicates = df.duplicated(
        ["date", "symbol"],
        keep=False
    )

    record(duplicates, "DUPLICATE_DATE_SYMBOL")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_file = REPORT_DIR / "price_integrity_issues.csv"

    report = pd.DataFrame(
        issues,
        columns=["date", "symbol", "check"]
    )

    report.to_csv(report_file, index=False)

    print("=" * 45)
    print("PRICE INTEGRITY VALIDATION")
    print("=" * 45)

    print("Total rows:", len(df))
    print("Unique stocks:", df["symbol"].nunique())
    print("Total issues:", len(report))

    if report.empty:
        print("RESULT: No price integrity issues detected.")
    else:
        print("\nIssues by type:")
        print(report["check"].value_counts().to_string())

        print("\nFirst 20 issues:")
        print(report.head(20).to_string(index=False))

    print("\nReport saved:", report_file)


if __name__ == "__main__":
    main()
