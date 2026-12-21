import pandas as pd
from pathlib import Path

DATA_FILE = Path("data/final/prices_2020_2025.csv")
CALENDAR_FILE = Path(
    "data/processed/market_calendar_corrected.csv"
)

REPORT_DIR = Path("reports")


def main():

    data = pd.read_csv(DATA_FILE)
    calendar = pd.read_csv(CALENDAR_FILE)

    calendar["date"] = pd.to_datetime(calendar["date"])
    data["date"] = pd.to_datetime(data["date"])

    # Official NSE trading sessions
    expected_dates = set(
        calendar.loc[
            calendar["is_trading_day"].astype(bool),
            "date"
        ]
    )

    results = []

    for symbol, stock in data.groupby("symbol"):

        actual_dates = set(stock["date"])

        # Start checking from the first available Yahoo record.
        first_date = min(actual_dates)

        expected_since_first_record = {
            d for d in expected_dates if d >= first_date
        }

        missing = sorted(
            expected_since_first_record - actual_dates
        )

        unexpected = sorted(
            actual_dates - expected_dates
        )

        results.append({
            "symbol": symbol,
            "first_available_date": first_date.strftime("%Y-%m-%d"),
            "last_available_date": max(actual_dates).strftime("%Y-%m-%d"),
            "actual_records": len(actual_dates),
            "expected_sessions_since_first_record": len(
                expected_since_first_record
            ),
            "missing_sessions": len(missing),
            "unexpected_dates": len(unexpected),
            "missing_dates": "; ".join(
                d.strftime("%Y-%m-%d") for d in missing
            ),
            "unexpected_date_list": "; ".join(
                d.strftime("%Y-%m-%d") for d in unexpected
            )
        })

    report = pd.DataFrame(results)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output = REPORT_DIR / "session_coverage_report.csv"

    report.to_csv(output, index=False)

    print("=" * 60)
    print("TRADING SESSION COVERAGE REPORT")
    print("=" * 60)

    print("Stocks checked:", len(report))

    print(
        "Stocks with missing sessions:",
        (report["missing_sessions"] > 0).sum()
    )

    print(
        "Stocks with unexpected dates:",
        (report["unexpected_dates"] > 0).sum()
    )

    print("\nCoverage summary:")

    print(
        report[
            [
                "symbol",
                "first_available_date",
                "actual_records",
                "expected_sessions_since_first_record",
                "missing_sessions",
                "unexpected_dates"
            ]
        ].sort_values(
            "missing_sessions",
            ascending=False
        ).to_string(index=False)
    )

    print("\nSaved:", output)


if __name__ == "__main__":
    main()
