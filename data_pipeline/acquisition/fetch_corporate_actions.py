import time
from pathlib import Path

import pandas as pd
import yfinance as yf


# ==========================================
# SINGULARITY CORPORATE ACTION ACQUISITION
# ==========================================

START_DATE = "2020-01-01"
END_DATE = "2026-01-01"

UNIVERSE_FILE = Path(
    "data/processed/selected_50_companies.csv"
)

OUTPUT_DIR = Path("data/processed")

ACTIONS_FILE = OUTPUT_DIR / "corporate_actions.csv"
STATUS_FILE = OUTPUT_DIR / "corporate_action_status.csv"


def fetch_corporate_actions():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    companies = pd.read_csv(UNIVERSE_FILE)

    all_actions = []
    status_records = []

    total = len(companies)

    print("=" * 55)
    print("SINGULARITY CORPORATE ACTION ACQUISITION")
    print("=" * 55)

    for index, row in companies.iterrows():

        symbol = str(row["Symbol"]).strip()
        company_name = row["Company Name"]

        yahoo_symbol = symbol + ".NS"

        print(f"\n[{index + 1}/{total}] {symbol}")

        try:

            stock = yf.Ticker(yahoo_symbol)

            history = stock.history(
                start=START_DATE,
                end=END_DATE,
                auto_adjust=False,
                actions=True
            )

            if history.empty:
                raise ValueError("No historical data returned")

            history.index = pd.to_datetime(
                history.index
            )

            event_count = 0

            for date, record in history.iterrows():

                dividend = float(
                    record.get("Dividends", 0) or 0
                )

                split = float(
                    record.get("Stock Splits", 0) or 0
                )

                if dividend != 0 or split != 0:

                    all_actions.append({
                        "date": date.date().isoformat(),
                        "symbol": symbol,
                        "company_name": company_name,
                        "dividend": dividend,
                        "stock_split": split
                    })

                    event_count += 1

            status_records.append({
                "symbol": symbol,
                "status": "SUCCESS",
                "events_found": event_count,
                "error": ""
            })

            print(f"Events found: {event_count}")

        except Exception as error:

            status_records.append({
                "symbol": symbol,
                "status": "FAILED",
                "events_found": 0,
                "error": str(error)
            })

            print("ERROR:", error)

        # Avoid sending requests too quickly.
        time.sleep(1.5)

    # Save corporate action events.
    columns = [
        "date",
        "symbol",
        "company_name",
        "dividend",
        "stock_split"
    ]

    actions_df = pd.DataFrame(
        all_actions,
        columns=columns
    )

    if not actions_df.empty:

        actions_df = actions_df.sort_values(
            ["symbol", "date"]
        )

    actions_df.to_csv(
        ACTIONS_FILE,
        index=False
    )

    # Save status for all 50 companies.
    status_df = pd.DataFrame(status_records)

    status_df.to_csv(
        STATUS_FILE,
        index=False
    )

    print("\n" + "=" * 55)
    print("CORPORATE ACTION SUMMARY")
    print("=" * 55)

    print("Companies processed:", total)

    print(
        "Successful:",
        (status_df["status"] == "SUCCESS").sum()
    )

    print(
        "Failed:",
        (status_df["status"] == "FAILED").sum()
    )

    print("Total corporate actions:", len(actions_df))

    print("\nCorporate actions saved:", ACTIONS_FILE)
    print("Status report saved:", STATUS_FILE)

    print("\nCORPORATE ACTION ACQUISITION FINISHED!")


if __name__ == "__main__":
    fetch_corporate_actions()
