import pandas as pd
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

START_DATE = "2020-01-01"
END_DATE = "2025-12-31"

HOLIDAY_FILE = Path(
    "data/reference/nse_holidays.csv"
)

OUTPUT_FILE = Path(
    "data/processed/market_calendar.csv"
)

SUMMARY_FILE = Path(
    "reports/calendar_summary.txt"
)


# ==========================================
# BUILD CALENDAR
# ==========================================

def build_market_calendar():

    if not HOLIDAY_FILE.exists():
        raise FileNotFoundError(
            "NSE holiday reference not found. "
            "Run fetch_holidays.py first."
        )

    holidays = pd.read_csv(HOLIDAY_FILE)

    holidays["date"] = pd.to_datetime(
        holidays["date"],
        errors="raise"
    )

    if holidays["date"].duplicated().any():
        raise ValueError(
            "Duplicate dates in holiday reference."
        )

    holiday_lookup = holidays.set_index("date").to_dict(
        orient="index"
    )

    # Generate every calendar date
    all_dates = pd.date_range(
        start=START_DATE,
        end=END_DATE,
        freq="D"
    )

    records = []

    for date in all_dates:

        day_name = date.day_name()

        is_weekend = date.weekday() >= 5

        holiday = holiday_lookup.get(date, {})

        holiday_name = holiday.get(
            "holiday_name", ""
        )

        source = holiday.get(
            "source_circular", ""
        )

        special = (
            holiday.get("session_type")
            == "SPECIAL_SESSION"
        )

        # Determine market status
        if special:

            status = "SPECIAL_SESSION"
            reason = holiday_name
            is_trading_day = True

        elif is_weekend:

            status = "WEEKEND"

            reason = (
                holiday_name
                if holiday_name
                else "Saturday/Sunday"
            )

            is_trading_day = False

        elif holiday_name:

            status = "HOLIDAY"
            reason = holiday_name
            is_trading_day = False

        else:

            status = "OPEN"
            reason = "Scheduled weekday"
            is_trading_day = True

        records.append({

            "date": date.strftime("%Y-%m-%d"),

            "day": day_name,

            "year": date.year,

            "day_type": (
                "WEEKEND" if is_weekend else "WEEKDAY"
            ),

            "market_status": status,

            "is_trading_day": is_trading_day,

            "reason": reason,

            "holiday_name": holiday_name,

            "source_circular": source,

            "calendar_basis": (
                "ANNUAL_NSE_LIST_AND_WEEKEND_RULE"
            )

        })

    calendar = pd.DataFrame(records)

    return calendar


# ==========================================
# SAVE CALENDAR
# ==========================================

def save_calendar(calendar):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    SUMMARY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    calendar.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # Year-wise summary
    summary = calendar.groupby(
        ["year", "market_status"]
    ).size().unstack(fill_value=0)

    summary["TOTAL_DAYS"] = (
        calendar.groupby("year").size()
    )

    SUMMARY_FILE.write_text(
        "SINGULARITY - NSE MARKET CALENDAR\n"
        "=================================\n\n"
        f"Period: {START_DATE} to {END_DATE}\n"
        f"Total dates: {len(calendar)}\n\n"
        + summary.to_string()
        + "\n\n"
        "NOTE:\n"
        "OPEN means a scheduled weekday not listed "
        "in the annual holiday reference.\n"
        "The calendar must be reconciled against "
        "supplementary NSE notices and actual "
        "historical trading sessions before final use.\n",
        encoding="utf-8"
    )

    print("\nCalendar saved:", OUTPUT_FILE)
    print("Summary saved:", SUMMARY_FILE)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    try:

        print("Building NSE market calendar...")

        calendar = build_market_calendar()

        print("\n========== CALENDAR SUMMARY ==========")

        print("Total calendar dates:", len(calendar))

        print("\nMarket status distribution:")

        print(
            calendar["market_status"].value_counts()
        )

        print("\nYear-wise summary:")

        print(
            calendar.groupby(
                ["year", "market_status"]
            ).size().unstack(fill_value=0)
        )

        # Basic integrity checks
        assert len(calendar) == 2192

        assert calendar["date"].is_unique

        assert calendar["date"].is_monotonic_increasing

        assert calendar["is_trading_day"].sum() == (
            calendar["market_status"].isin(
                ["OPEN", "SPECIAL_SESSION"]
            ).sum()
        )

        save_calendar(calendar)

        print("\nMARKET CALENDAR GENERATED SUCCESSFULLY!")

    except Exception as error:

        print("\nCALENDAR GENERATION FAILED!")
        print("Reason:", error)
