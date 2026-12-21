import pandas as pd
from pathlib import Path


OUTPUT_FILE = Path("data/reference/nse_holidays.csv")

# Official annual NSE Capital Market holiday circulars.
# Includes holidays falling on weekdays and weekends.
# Muhurat dates are separately marked as special sessions.

HOLIDAY_DATA = [
    # 2020
    ("2020-01-26", "Republic Day", "NSE/CMTR/42877"),
    ("2020-02-21", "Mahashivratri", "NSE/CMTR/42877"),
    ("2020-03-10", "Holi", "NSE/CMTR/42877"),
    ("2020-04-02", "Ram Navami", "NSE/CMTR/42877"),
    ("2020-04-06", "Mahavir Jayanti", "NSE/CMTR/42877"),
    ("2020-04-10", "Good Friday", "NSE/CMTR/42877"),
    ("2020-04-14", "Ambedkar Jayanti", "NSE/CMTR/42877"),
    ("2020-05-01", "Maharashtra Day", "NSE/CMTR/42877"),
    ("2020-05-25", "Id-Ul-Fitr", "NSE/CMTR/42877"),
    ("2020-08-01", "Bakri Id", "NSE/CMTR/42877"),
    ("2020-08-15", "Independence Day", "NSE/CMTR/42877"),
    ("2020-08-22", "Ganesh Chaturthi", "NSE/CMTR/42877"),
    ("2020-08-30", "Moharram", "NSE/CMTR/42877"),
    ("2020-10-02", "Gandhi Jayanti", "NSE/CMTR/42877"),
    ("2020-10-25", "Dussehra", "NSE/CMTR/42877"),
    ("2020-11-14", "Diwali Laxmi Pujan", "NSE/CMTR/42877"),
    ("2020-11-16", "Diwali Balipratipada", "NSE/CMTR/42877"),
    ("2020-11-30", "Guru Nanak Jayanti", "NSE/CMTR/42877"),
    ("2020-12-25", "Christmas", "NSE/CMTR/42877"),

    # 2021
    ("2021-01-26", "Republic Day", "NSE/CMTR/46623"),
    ("2021-03-11", "Mahashivratri", "NSE/CMTR/46623"),
    ("2021-03-29", "Holi", "NSE/CMTR/46623"),
    ("2021-04-02", "Good Friday", "NSE/CMTR/46623"),
    ("2021-04-14", "Ambedkar Jayanti", "NSE/CMTR/46623"),
    ("2021-04-21", "Ram Navami", "NSE/CMTR/46623"),
    ("2021-04-25", "Mahavir Jayanti", "NSE/CMTR/46623"),
    ("2021-05-01", "Maharashtra Day", "NSE/CMTR/46623"),
    ("2021-05-13", "Id-Ul-Fitr", "NSE/CMTR/46623"),
    ("2021-07-21", "Bakri Id", "NSE/CMTR/46623"),
    ("2021-08-15", "Independence Day", "NSE/CMTR/46623"),
    ("2021-08-19", "Moharram", "NSE/CMTR/46623"),
    ("2021-09-10", "Ganesh Chaturthi", "NSE/CMTR/46623"),
    ("2021-10-02", "Gandhi Jayanti", "NSE/CMTR/46623"),
    ("2021-10-15", "Dussehra", "NSE/CMTR/46623"),
    ("2021-11-04", "Diwali Laxmi Pujan", "NSE/CMTR/46623"),
    ("2021-11-05", "Diwali Balipratipada", "NSE/CMTR/46623"),
    ("2021-11-19", "Guru Nanak Jayanti", "NSE/CMTR/46623"),
    ("2021-12-25", "Christmas", "NSE/CMTR/46623"),

    # 2022
    ("2022-01-26", "Republic Day", "NSE/CMTR/50560"),
    ("2022-03-01", "Mahashivratri", "NSE/CMTR/50560"),
    ("2022-03-18", "Holi", "NSE/CMTR/50560"),
    ("2022-04-10", "Ram Navami", "NSE/CMTR/50560"),
    ("2022-04-14", "Ambedkar Jayanti and Mahavir Jayanti", "NSE/CMTR/50560"),
    ("2022-04-15", "Good Friday", "NSE/CMTR/50560"),
    ("2022-05-01", "Maharashtra Day", "NSE/CMTR/50560"),
    ("2022-05-03", "Id-Ul-Fitr", "NSE/CMTR/50560"),
    ("2022-07-10", "Bakri Id", "NSE/CMTR/50560"),
    ("2022-08-09", "Moharram", "NSE/CMTR/50560"),
    ("2022-08-15", "Independence Day", "NSE/CMTR/50560"),
    ("2022-08-31", "Ganesh Chaturthi", "NSE/CMTR/50560"),
    ("2022-10-02", "Gandhi Jayanti", "NSE/CMTR/50560"),
    ("2022-10-05", "Dussehra", "NSE/CMTR/50560"),
    ("2022-10-24", "Diwali Laxmi Pujan", "NSE/CMTR/50560"),
    ("2022-10-26", "Diwali Balipratipada", "NSE/CMTR/50560"),
    ("2022-11-08", "Guru Nanak Jayanti", "NSE/CMTR/50560"),
    ("2022-12-25", "Christmas", "NSE/CMTR/50560"),

    # 2023
    ("2023-01-26", "Republic Day", "NSE/CMTR/54757"),
    ("2023-02-18", "Mahashivratri", "NSE/CMTR/54757"),
    ("2023-03-07", "Holi", "NSE/CMTR/54757"),
    ("2023-03-30", "Ram Navami", "NSE/CMTR/54757"),
    ("2023-04-04", "Mahavir Jayanti", "NSE/CMTR/54757"),
    ("2023-04-07", "Good Friday", "NSE/CMTR/54757"),
    ("2023-04-14", "Ambedkar Jayanti", "NSE/CMTR/54757"),
    ("2023-04-22", "Id-Ul-Fitr", "NSE/CMTR/54757"),
    ("2023-05-01", "Maharashtra Day", "NSE/CMTR/54757"),
    ("2023-06-28", "Bakri Id", "NSE/CMTR/54757"),
    ("2023-07-29", "Moharram", "NSE/CMTR/54757"),
    ("2023-08-15", "Independence Day", "NSE/CMTR/54757"),
    ("2023-09-19", "Ganesh Chaturthi", "NSE/CMTR/54757"),
    ("2023-10-02", "Gandhi Jayanti", "NSE/CMTR/54757"),
    ("2023-10-24", "Dussehra", "NSE/CMTR/54757"),
    ("2023-11-12", "Diwali Laxmi Pujan", "NSE/CMTR/54757"),
    ("2023-11-14", "Diwali Balipratipada", "NSE/CMTR/54757"),
    ("2023-11-27", "Guru Nanak Jayanti", "NSE/CMTR/54757"),
    ("2023-12-25", "Christmas", "NSE/CMTR/54757"),

    # 2024
    ("2024-01-26", "Republic Day", "NSE/CMTR/59722"),
    ("2024-03-08", "Mahashivratri", "NSE/CMTR/59722"),
    ("2024-03-25", "Holi", "NSE/CMTR/59722"),
    ("2024-03-29", "Good Friday", "NSE/CMTR/59722"),
    ("2024-04-11", "Id-Ul-Fitr", "NSE/CMTR/59722"),
    ("2024-04-14", "Ambedkar Jayanti", "NSE/CMTR/59722"),
    ("2024-04-17", "Ram Navami", "NSE/CMTR/59722"),
    ("2024-04-21", "Mahavir Jayanti", "NSE/CMTR/59722"),
    ("2024-05-01", "Maharashtra Day", "NSE/CMTR/59722"),
    ("2024-06-17", "Bakri Id", "NSE/CMTR/59722"),
    ("2024-07-17", "Moharram", "NSE/CMTR/59722"),
    ("2024-08-15", "Independence Day and Parsi New Year", "NSE/CMTR/59722"),
    ("2024-09-07", "Ganesh Chaturthi", "NSE/CMTR/59722"),
    ("2024-10-02", "Gandhi Jayanti", "NSE/CMTR/59722"),
    ("2024-10-12", "Dussehra", "NSE/CMTR/59722"),
    ("2024-11-01", "Diwali Laxmi Pujan", "NSE/CMTR/59722"),
    ("2024-11-02", "Diwali Balipratipada", "NSE/CMTR/59722"),
    ("2024-11-15", "Guru Nanak Jayanti", "NSE/CMTR/59722"),
    ("2024-12-25", "Christmas", "NSE/CMTR/59722"),

    # 2025
    ("2025-01-26", "Republic Day", "NSE/CMTR/65587"),
    ("2025-02-26", "Mahashivratri", "NSE/CMTR/65587"),
    ("2025-03-14", "Holi", "NSE/CMTR/65587"),
    ("2025-03-31", "Id-Ul-Fitr", "NSE/CMTR/65587"),
    ("2025-04-06", "Ram Navami", "NSE/CMTR/65587"),
    ("2025-04-10", "Mahavir Jayanti", "NSE/CMTR/65587"),
    ("2025-04-14", "Ambedkar Jayanti", "NSE/CMTR/65587"),
    ("2025-04-18", "Good Friday", "NSE/CMTR/65587"),
    ("2025-05-01", "Maharashtra Day", "NSE/CMTR/65587"),
    ("2025-06-07", "Bakri Id", "NSE/CMTR/65587"),
    ("2025-07-06", "Muharram", "NSE/CMTR/65587"),
    ("2025-08-15", "Independence Day", "NSE/CMTR/65587"),
    ("2025-08-27", "Ganesh Chaturthi", "NSE/CMTR/65587"),
    ("2025-10-02", "Gandhi Jayanti and Dussehra", "NSE/CMTR/65587"),
    ("2025-10-21", "Diwali Laxmi Pujan", "NSE/CMTR/65587"),
    ("2025-10-22", "Diwali Balipratipada", "NSE/CMTR/65587"),
    ("2025-11-05", "Guru Nanak Jayanti", "NSE/CMTR/65587"),
    ("2025-12-25", "Christmas", "NSE/CMTR/65587"),
]


SPECIAL_SESSIONS = {
    "2020-11-14",
    "2021-11-04",
    "2022-10-24",
    "2023-11-12",
    "2024-11-01",
    "2025-10-21",
}


def create_holiday_reference():

    records = []

    for date, name, circular in HOLIDAY_DATA:

        session_type = (
            "SPECIAL_SESSION"
            if date in SPECIAL_SESSIONS
            else "HOLIDAY"
        )

        records.append({
            "date": date,
            "holiday_name": name,
            "session_type": session_type,
            "source_circular": circular
        })

    df = pd.DataFrame(records)

    df["date"] = pd.to_datetime(df["date"])

    if df["date"].duplicated().any():
        raise ValueError("Duplicate holiday dates found.")

    df = df.sort_values("date")

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print("NSE holiday reference created.")
    print("Total listed dates:", len(df))
    print("Special sessions:", len(SPECIAL_SESSIONS))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    create_holiday_reference()
