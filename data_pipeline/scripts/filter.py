
import csv
import shutil
from pathlib import Path

# Configuration
INPUT_DIR = Path("data/stocks_aligned")
OUTPUT_DIR = Path("data/stocks_final")
REPORT_FILE = Path("data/stock_quality_report.csv")

MIN_AVAILABILITY = 0.80

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

stock_files = sorted(INPUT_DIR.glob("*.csv"))

if not stock_files:
    raise RuntimeError("No normalized stock files found.")

# All normalized files must have the same calendar length.
total_trading_days = None
master_dates = None

results = []

for index, file_path in enumerate(stock_files, start=1):

    available_days = 0
    current_dates = []

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            current_dates.append(row["Date"])

            if row["Status"] == "AVAILABLE":
                available_days += 1

    if total_trading_days is None:
        total_trading_days = len(current_dates)
        master_dates = current_dates

    elif current_dates != master_dates:
        raise ValueError(
            f"Calendar mismatch detected in {file_path.name}"
        )

    availability = (
        available_days / total_trading_days
        if total_trading_days else 0
    )

    selected = availability >= MIN_AVAILABILITY

    results.append({
        "Symbol": file_path.stem,
        "AvailableDays": available_days,
        "TotalTradingDays": total_trading_days,
        "AvailabilityPct": round(availability * 100, 2),
        "Selected": selected
    })

    if selected:
        shutil.copy2(
            file_path,
            OUTPUT_DIR / file_path.name
        )

    print(
        f"[{index}/{len(stock_files)}] "
        f"{file_path.stem}: "
        f"{availability * 100:.2f}% "
        f"{'KEEP' if selected else 'REJECT'}"
    )


# Save quality report
with open(REPORT_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "Symbol",
            "AvailableDays",
            "TotalTradingDays",
            "AvailabilityPct",
            "Selected"
        ]
    )

    writer.writeheader()
    writer.writerows(results)


selected_count = sum(r["Selected"] for r in results)

print("\n========== QUALITY FILTER ==========")
print(f"Candidates: {len(results)}")
print(f"Accepted: {selected_count}")
print(f"Rejected: {len(results) - selected_count}")
print(f"Threshold: {MIN_AVAILABILITY * 100:.0f}%")
print(f"Trading days: {total_trading_days}")
print(f"Final directory: {OUTPUT_DIR}")
print(f"Report: {REPORT_FILE}")
print("====================================")
