import pandas as pd
import yfinance as yf
import time
from pathlib import Path

UNIVERSE_FILE = Path(
    "data/processed/nifty500_universe.csv"
)

SELECTED_FILE = Path(
    "data/processed/selected_50_companies.csv"
)

REPORT_FILE = Path(
    "reports/metals_candidate_probe.csv"
)

START_DATE = "2020-01-01"
END_DATE = "2026-01-01"

# Initial screening threshold, not a competition rule.
MIN_RECORDS = 100


def check_replacements():

    universe = pd.read_csv(UNIVERSE_FILE)
    selected = pd.read_csv(SELECTED_FILE)

    # Keep candidates from the same industry.
    candidates = universe[
        universe["Industry"].str.contains(
            "Metals & Mining",
            case=False,
            na=False
        )
    ].copy()

    # Exclude all currently selected companies.
    selected_symbols = set(
        selected["Symbol"].astype(str).str.upper()
    )

    candidates = candidates[
        ~candidates["Symbol"].astype(str).str.upper().isin(
            selected_symbols
        )
    ]

    results = []

    print("=" * 65)
    print("SINGULARITY REPLACEMENT ELIGIBILITY CHECK")
    print("=" * 65)

    for _, company in candidates.iterrows():

        symbol = str(company["Symbol"]).strip().upper()

        print(f"\nChecking {symbol}...")

        try:

            ticker = yf.Ticker(symbol + ".NS")

            data = ticker.history(
                start=START_DATE,
                end=END_DATE,
                auto_adjust=False,
                actions=True
            )

            if data.empty:

                results.append({
                    "symbol": symbol,
                    "company": company["Company Name"],
                    "records": 0,
                    "first_date": None,
                    "last_date": None,
                    "status": "NO_DATA"
                })

            else:

                results.append({
                    "symbol": symbol,
                    "company": company["Company Name"],
                    "records": len(data),
                    "first_date": data.index.min().date(),
                    "last_date": data.index.max().date(),
                    "status": (
                        "ELIGIBLE_FOR_REVIEW"
                        if len(data) >= MIN_RECORDS
                        else "INSUFFICIENT_RECORDS"
                    )
                })

                print("Records:", len(data))
                print("First:", data.index.min().date())
                print("Last:", data.index.max().date())

        except Exception as error:

            results.append({
                "symbol": symbol,
                "company": company["Company Name"],
                "records": 0,
                "first_date": None,
                "last_date": None,
                "status": "DOWNLOAD_ERROR"
            })

            print("Error:", error)

        # Avoid aggressive requests.
        time.sleep(1.5)

    report = pd.DataFrame(results)

    REPORT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(REPORT_FILE, index=False)

    print("\n" + "=" * 65)
    print("REPLACEMENT SCREENING SUMMARY")
    print("=" * 65)

    print(report.to_string(index=False))

    print("\nEligible candidates:",
          len(report[
              report["status"] == "ELIGIBLE_FOR_REVIEW"
          ]))

    print("\nReport saved:", REPORT_FILE)


if __name__ == "__main__":
    check_replacements()
