import pandas as pd
from pathlib import Path
import shutil

SOURCE = Path("data/processed/market_calendar.csv")
HOLIDAYS = Path("data/reference/nse_holidays.csv")

BACKUP = Path("data/processed/market_calendar_original_backup.csv")
OUTPUT = Path("data/processed/market_calendar_corrected.csv")


def main():

    if not BACKUP.exists():
        shutil.copy2(SOURCE, BACKUP)

    calendar = pd.read_csv(SOURCE)
    holidays = pd.read_csv(HOLIDAYS)

    # Correct 2023 Bakri Id date
    corrections = {
        "2023-06-28": ("OPEN", True, "Scheduled weekday"),
        "2023-06-29": ("HOLIDAY", False, "Bakri Id"),
        "2024-01-22": ("HOLIDAY", False, "Public holiday"),
        "2024-05-20": ("HOLIDAY", False, "Maharashtra elections"),
        "2024-11-20": ("HOLIDAY", False, "Maharashtra elections"),
        "2025-02-01": ("SPECIAL_SESSION", True, "Union Budget special trading session"),
    }

    for date, (status, trading, reason) in corrections.items():

        mask = calendar["date"] == date

        if not mask.any():
            print("Date not found:", date)
            continue

        calendar.loc[mask, "market_status"] = status
        calendar.loc[mask, "is_trading_day"] = trading
        calendar.loc[mask, "reason"] = reason
        calendar.loc[mask, "holiday_name"] = (
            reason if status == "HOLIDAY" else None
        )

    # Preserve the official NSE Diwali Muhurat trading session.
    # Yahoo Finance historical data does not contain this session.
    calendar.loc[
        calendar["date"] == "2023-11-12",
        "reason"
    ] = "Official NSE Diwali Muhurat special trading session"

    calendar.to_csv(OUTPUT, index=False)

    print("Original calendar preserved:", BACKUP)
    print("Corrected calendar saved:", OUTPUT)
    print("\nUpdated classifications:")

    dates = list(corrections.keys()) + ["2023-11-12"]

    print(
        calendar[calendar["date"].isin(dates)][
            ["date", "market_status", "is_trading_day", "reason"]
        ].to_string(index=False)
    )

    print("\nTrading sessions:", calendar["is_trading_day"].sum())


if __name__ == "__main__":
    main()