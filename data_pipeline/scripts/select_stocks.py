
import csv
import random
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import time


# CONFIGURATION
BHAVCOPY_DIR = Path("data/bhavcopy")
OUTPUT_DIR = Path("data/stocks")

YEARS = [2020, 2021, 2022, 2023, 2024]
STOCK_COUNT = 100

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def get_field(row, *names):
    normalized = {
        key.strip().lstrip("\ufeff").upper(): value
        for key, value in row.items()
        if key is not None
    }

    for name in names:
        value = normalized.get(name.upper())
        if value is not None and value.strip():
            return value.strip()

    return None


def get_date(row):
    value = get_field(row, "TradDt", "TIMESTAMP", "DATE")

    if not value:
        return None

    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None


def is_equity(row):
    segment = get_field(row, "Sgmt", "SEGMENT")
    source = get_field(row, "Src", "SOURCE")
    instrument = get_field(row, "FinInstrmTp", "INSTRUMENT")
    series = get_field(row, "SctySrs", "SERIES")

    if segment and segment.upper() != "CM":
        return False

    if source and source.upper() != "NSE":
        return False

    if instrument and instrument.upper() != "STK":
        return False

    return series is not None and series.upper() == "EQ"


def get_files():
    files = []

    print("\n[1/3] SCANNING BHAVCOPY FOLDERS")

    for year in YEARS:
        year_dir = BHAVCOPY_DIR / str(year)

        if not year_dir.exists():
            print(f"  [MISSING] {year_dir}")
            continue

        year_files = sorted(year_dir.glob("*.csv"))
        files.extend(year_files)

        print(f"  [FOUND] {year}: {len(year_files)} files")

    return files


# ==================================================
# PASS 1: COLLECT SYMBOLS
# ==================================================

start_time = time.time()

files = get_files()

if not files:
    raise RuntimeError("No Bhavcopy files found. Check BHAVCOPY_DIR.")

print(f"\nTotal Bhavcopy files: {len(files)}")
print("\n[2/3] COLLECTING ELIGIBLE STOCK SYMBOLS")

all_symbols = set()

for index, file_path in enumerate(files, 1):

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if not is_equity(row):
                continue

            symbol = get_field(row, "TckrSymb", "SYMBOL")

            if symbol:
                all_symbols.add(symbol)

    if index % 50 == 0 or index == len(files):
        print(
            f"  Scanned {index}/{len(files)} files | "
            f"Unique stocks: {len(all_symbols)}"
        )

print(f"\nTotal unique eligible stocks: {len(all_symbols)}")

if len(all_symbols) < STOCK_COUNT:
    raise RuntimeError("Not enough eligible stocks for random selection!")


# ==================================================
# RANDOM SELECTION
# ==================================================

print(f"\nSelecting {STOCK_COUNT} random stocks...")

# selected_stocks = random.SystemRandom().sample(
#     sorted(all_symbols),
#     STOCK_COUNT
# )

selected_stocks = [
    "RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK",
    "SBIN", "BHARTIARTL", "LT", "AXISBANK", "KOTAKBANK",
    "BAJFINANCE", "ITC", "HINDUNILVR", "ASIANPAINT", "TITAN",
    "MARUTI", "TATAMOTORS", "M&M", "SUNPHARMA", "CIPLA",
    "DRREDDY", "DIVISLAB", "APOLLOHOSP", "NESTLEIND", "BRITANNIA",
    "EICHERMOT", "HEROMOTOCO", "BAJAJ-AUTO", "TATASTEEL", "JSWSTEEL",
    "HINDALCO", "ULTRACEMCO", "GRASIM", "NTPC", "POWERGRID",
    "ONGC", "COALINDIA", "ADANIENT", "ADANIPORTS", "WIPRO",
    "HCLTECH", "TECHM", "INDUSINDBK", "BANKBARODA", "PNB",
    "CANBK", "DLF", "DMART", "PIDILITIND", "TRENT", 
     "NAVA", "IOLCP", "HDFCQUAL", "PSB", "HIKAL",
    "ZUARI", "HIMATSEIDE", "GMRAIRPORT", "TMRVL", "STYLEBAAZA",
    "SIYSIL", "SURANAT&P", "TIRUPATIFL", "STINDIA", "VRLLOG",
    "MANBA", "KOKUYOCMLN", "ECLERX", "LICNETFSEN", "FCL",
    "NRBBEARING", "MFML", "MANAKSIA", "MOTOGENFIN", "IOC",
    "STYLAMIND", "SADHNANIQ", "IRFC", "SYNGENE", "TATAELXSI",
    "RPEL", "UMAEXPORTS", "AGI", "HBLPOWER", "UJAAS",
    "IPCALAB", "CHOLAFIN", "TOLINS", "GRMOVER", "GOODYEAR",
    "PTL", "RATNAMANI", "IBULHSGFIN", "MOTILALOFS", "NILKAMAL",
    "SHIRPUR-G", "GOYALALUM", "KBCGLOBAL", "CONSUMIETF", "CARRARO"
]


selected_set = set(selected_stocks)

with open(OUTPUT_DIR / "selected_stocks.txt", "w") as file:
    file.write("\n".join(selected_stocks))

print("Selection complete!")
print("Selected symbols:")
print(", ".join(selected_stocks))


# ==================================================
# PASS 2: EXTRACT OHLCV
# ==================================================

print("\n[3/3] EXTRACTING OHLCV DATA")

stock_data = defaultdict(list)

total_records = 0

for index, file_path in enumerate(files, 1):

    file_records = 0

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:

            if not is_equity(row):
                continue

            symbol = get_field(row, "TckrSymb", "SYMBOL")

            if symbol not in selected_set:
                continue

            trading_date = get_date(row)

            open_price = get_field(row, "OpnPric", "OPEN")
            high_price = get_field(row, "HghPric", "HIGH")
            low_price = get_field(row, "LwPric", "LOW")
            close_price = get_field(row, "ClsPric", "CLOSE")
            volume = get_field(row, "TtlTradgVol", "TOTTRDQTY")

            values = [
                trading_date,
                open_price,
                high_price,
                low_price,
                close_price,
                volume
            ]

            if not all(values):
                continue

            stock_data[symbol].append(values)

            file_records += 1
            total_records += 1

    if index % 25 == 0 or index == len(files):
        print(
            f"  Processed {index}/{len(files)} files | "
            f"Records extracted: {total_records}"
        )


# ==================================================
# WRITE STOCK FILES
# ==================================================

print("\nWRITING INDIVIDUAL STOCK FILES")

copied_stocks = 0

for index, symbol in enumerate(selected_stocks, 1):

    records = stock_data[symbol]
    records.sort(key=lambda record: record[0])

    output_file = OUTPUT_DIR / f"{symbol}.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Date", "Open", "High", "Low", "Close", "Volume"
        ])

        writer.writerows(records)

    if records:
        copied_stocks += 1

    print(
        f"  [{index:03d}/{STOCK_COUNT}] "
        f"{symbol:<20} | {len(records):>5} records"
    )


# ==================================================
# FINAL SUMMARY
# ==================================================

elapsed = time.time() - start_time

print("\n" + "=" * 55)
print("             EXTRACTION COMPLETE")
print("=" * 55)

print(f"Bhavcopy files scanned : {len(files)}")
print(f"Unique stocks found    : {len(all_symbols)}")
print(f"Stocks randomly chosen : {STOCK_COUNT}")
print(f"Stock files created    : {STOCK_COUNT}")
print(f"Stocks with data       : {copied_stocks}")
print(f"Stocks without data    : {STOCK_COUNT - copied_stocks}")
print(f"Total records extracted: {total_records}")
print(f"Output directory       : {OUTPUT_DIR.resolve()}")
print(f"Time taken             : {elapsed:.2f} seconds")

print("=" * 55)
