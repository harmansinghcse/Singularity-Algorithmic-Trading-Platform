import pandas as pd
from pathlib import Path

INPUT_FILE = Path(
    "data/processed/download_failures.csv"
)

OUTPUT_FILE = Path(
    "data/processed/company_availability.csv"
)


def generate_availability_report():

    failures = pd.read_csv(INPUT_FILE)

    records = []

    for _, row in failures.iterrows():

        symbol = row["symbol"]

        if symbol == "VISL":

            records.append({
                "symbol": symbol,
                "availability_status": "NOT_LISTED",
                "listing_date": "2026-06-15",
                "reason": "Listed after required historical period"
            })

        else:

            records.append({
                "symbol": symbol,
                "availability_status": "INVESTIGATION_REQUIRED",
                "listing_date": "",
                "reason": row["error"]
            })

    report = pd.DataFrame(records)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nCOMPANY AVAILABILITY REPORT")
    print(report.to_string(index=False))

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_availability_report()
