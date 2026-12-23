
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

INPUT_DIR = Path("data/stocks")
OUTPUT_DIR = Path("data/stocks_aligned")

DATE_COLUMN = "Date"
PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]

OUTPUT_HEADER = [
    "Date", "Open", "High", "Low", "Close", "Volume", "Status"
]


# --------------------------------------------------
# STEP 1: LOAD ALL STOCK FILES
# --------------------------------------------------

stock_files = sorted(
    file for file in INPUT_DIR.glob("*.csv")
    if file.name != "selected_stocks.csv"
)

if not stock_files:
    raise RuntimeError(f"No stock CSV files found in {INPUT_DIR}")

print(f"Found {len(stock_files)} stock files.")

# Store each stock's records indexed by date.
stock_data = {}

# Master calendar: union of all dates across all stocks.
master_dates = set()

for index, file_path in enumerate(stock_files, start=1):

    records = {}

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required_columns = [DATE_COLUMN] + PRICE_COLUMNS

        if not all(col in (reader.fieldnames or []) for col in required_columns):
            raise ValueError(f"Invalid CSV header in {file_path.name}")

        for row in reader:
            date_str = row[DATE_COLUMN].strip()
            current_date = datetime.strptime(date_str, "%Y-%m-%d").date()

            # Ignore weekends.
            if current_date.weekday() >= 5:
                continue

            if date_str in records:
                raise ValueError(
                    f"Duplicate date {date_str} in {file_path.name}"
                )

            records[date_str] = row
            master_dates.add(date_str)

    stock_data[file_path.stem] = records

    print(
        f"[{index}/{len(stock_files)}] "
        f"Loaded {file_path.stem}: {len(records)} records"
    )


# --------------------------------------------------
# STEP 2: CREATE MASTER TRADING CALENDAR
# --------------------------------------------------

master_dates = sorted(master_dates)

print("\nDataset information:")
print(f"Stocks: {len(stock_data)}")
print(f"Trading dates: {len(master_dates)}")

if not master_dates:
    raise RuntimeError("Master trading calendar is empty.")


# --------------------------------------------------
# STEP 3: ALIGN EVERY STOCK TO MASTER CALENDAR
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

total_missing = 0

for index, (symbol, records) in enumerate(stock_data.items(), start=1):

    output_path = OUTPUT_DIR / f"{symbol}.csv"
    temp_path = OUTPUT_DIR / f"{symbol}.tmp"

    missing_count = 0

    with open(temp_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_HEADER)
        writer.writeheader()

        for date_str in master_dates:

            if date_str in records:
                row = records[date_str]

                writer.writerow({
                    "Date": date_str,
                    "Open": row["Open"],
                    "High": row["High"],
                    "Low": row["Low"],
                    "Close": row["Close"],
                    "Volume": row["Volume"],
                    "Status": "AVAILABLE"
                })

            else:
                missing_count += 1

                writer.writerow({
                    "Date": date_str,
                    "Open": "",
                    "High": "",
                    "Low": "",
                    "Close": "",
                    "Volume": "",
                    "Status": "NO_RECORD"
                })

    # Replace the final output only after the temporary file is complete.
    temp_path.replace(output_path)

    total_missing += missing_count

    print(
        f"[{index}/{len(stock_data)}] "
        f"{symbol}: {len(records)} available, "
        f"{missing_count} missing"
    )


# --------------------------------------------------
# STEP 4: FINAL SUMMARY
# --------------------------------------------------

print("\n===================================")
print("DATASET ALIGNMENT COMPLETE")
print("===================================")
print(f"Stocks processed: {len(stock_data)}")
print(f"Trading dates per stock: {len(master_dates)}")
print(f"Total missing records: {total_missing}")
print(f"Output directory: {OUTPUT_DIR}")
print("===================================")
