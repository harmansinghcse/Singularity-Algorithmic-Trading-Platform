import pandas as pd
from pathlib import Path

DATA_FILE = Path("data/final/prices_2020_2025.csv")
CALENDAR_FILE = Path(
    "data/processed/market_calendar_corrected.csv"
)

OUTPUT = Path("reports/data_exceptions.csv")


def main():

    data = pd.read_csv(DATA_FILE)
    calendar = pd.read_csv(CALENDAR_FILE)

    data["date"] = pd.to_datetime(data["date"])
    calendar["date"] = pd.to_datetime(calendar["date"])

    trading_dates = set(
        calendar.loc[
            calendar["is_trading_day"].astype(bool),
            "date"
        ]
    )

    exceptions = []

    for symbol, stock in data.groupby("symbol"):

        actual_dates = set(stock["date"])
        first_date = min(actual_dates)

        expected_dates = {
            date for date in trading_dates
            if date >= first_date
        }

        missing_dates = sorted(
            expected_dates - actual_dates
        )

        for missing_date in missing_dates:

            if missing_date == pd.Timestamp("2023-11-12"):
                reason = (
                    "Official NSE Diwali Muhurat special trading "
                    "session. Yahoo Finance historical dataset "
                    "contains no record for this stock."
                )

            elif missing_date == pd.Timestamp("2024-03-15") and symbol == "BIRET":
                reason = (
                    "Regular NSE trading session. BIRET record "
                    "is absent from the Yahoo Finance dataset."
                )

            elif missing_date == pd.Timestamp("2025-02-01") and symbol == "IGIL":
                reason = (
                    "Official NSE Union Budget special trading "
                    "session. IGIL record is absent from the "
                    "Yahoo Finance dataset."
                )

            else:
                reason = (
                    "Expected NSE trading session with no "
                    "corresponding record in the Yahoo Finance "
                    "historical dataset. Requires investigation."
                )

            exceptions.append({
                "date": missing_date.strftime("%Y-%m-%d"),
                "symbol": symbol,
                "issue": "SOURCE_COVERAGE_GAP",
                "reason": reason,
                "action": "FLAGGED_NOT_IMPUTED"
            })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    report = pd.DataFrame(
        exceptions,
        columns=[
            "date",
            "symbol",
            "issue",
            "reason",
            "action"
        ]
    )

    if not report.empty:
        report = report.sort_values(
            ["date", "symbol"]
        )

    report.to_csv(OUTPUT, index=False)

    print("=" * 55)
    print("DATA SOURCE COVERAGE EXCEPTION REPORT")
    print("=" * 55)

    print("Total missing stock-session records:", len(report))
    print("Affected stocks:", report["symbol"].nunique())

    print("\nMissing records by date:")
    if not report.empty:
        print(report.groupby("date").size().to_string())

    print("\nIssue summary:")
    if not report.empty:
        print(report.groupby("issue").size().to_string())

    print("\nSaved:", OUTPUT)


if __name__ == "__main__":
    main()
