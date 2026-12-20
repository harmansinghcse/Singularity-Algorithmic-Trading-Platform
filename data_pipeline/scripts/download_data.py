
import requests
import zipfile
import io
import time

from pathlib import Path
from datetime import date, timedelta


# Configuration
BASE_DIR = Path("data/bhavcopy")
UDIFF_START = date(2024, 7, 8)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}


def get_url(day: date) -> str:

    if day >= UDIFF_START:
        filename = (
            f"BhavCopy_NSE_CM_0_0_0_"
            f"{day.strftime('%Y%m%d')}_F_0000.csv.zip"
        )

        return (
            "https://nsearchives.nseindia.com/"
            f"content/cm/{filename}"
        )

    filename = f"cm{day.strftime('%d%b%Y').upper()}bhav.csv.zip"

    return (
        "https://archives.nseindia.com/"
        f"content/historical/EQUITIES/"
        f"{day.year}/{day.strftime('%b').upper()}/"
        f"{filename}"
    )


def download_bhavcopy(day: date, session: requests.Session):

    year_dir = BASE_DIR / str(day.year)
    year_dir.mkdir(parents=True, exist_ok=True)

    output_file = year_dir / f"bhav_{day.isoformat()}.csv"

    # Skip existing successful downloads
    if output_file.exists() and output_file.stat().st_size > 0:
        print(f"EXISTS: {day}")
        return True

    url = get_url(day)

    for attempt in range(3):

        try:
            response = session.get(url, timeout=30)

            if response.status_code == 404:
                print(f"NOT FOUND: {day}")
                return False

            response.raise_for_status()

            zip_data = io.BytesIO(response.content)

            if not zipfile.is_zipfile(zip_data):
                raise ValueError("Invalid ZIP file")

            with zipfile.ZipFile(zip_data) as archive:

                csv_files = [
                    name for name in archive.namelist()
                    if name.lower().endswith(".csv")
                    and not name.startswith("__MACOSX/")
                ]

                if not csv_files:
                    raise ValueError("No CSV inside ZIP")

                csv_data = archive.read(csv_files[0])

                if not csv_data:
                    raise ValueError("Empty CSV")

                output_file.write_bytes(csv_data)

            print(f"DOWNLOADED: {day}")
            return True

        except (
            requests.RequestException,
            ValueError,
            zipfile.BadZipFile,
            OSError
        ) as error:

            print(
                f"ERROR: {day} | "
                f"Attempt {attempt + 1}/3 | {error}"
            )

            if attempt < 2:
                time.sleep(2 ** attempt)

    return False


def download_year(year: int):

    start = date(year, 1, 1)
    end = min(date(year, 12, 31), date.today())

    session = requests.Session()
    session.headers.update(HEADERS)

    attention_dates = []

    current = start

    while current <= end:

        success = download_bhavcopy(current, session)

        if not success:
            attention_dates.append(current.isoformat())

        current += timedelta(days=1)

        time.sleep(0.5)

    session.close()

    # Save dates requiring attention
    report_dir = BASE_DIR / str(year)
    report_dir.mkdir(parents=True, exist_ok=True)

    report_file = report_dir / f"attention_{year}.txt"

    with open(report_file, "w", encoding="utf-8") as file:

        if attention_dates:
            file.write("\n".join(attention_dates))
        else:
            file.write("All dates downloaded or already existed.")

    print("\n========== SUMMARY ==========")
    print(f"Year: {year}")
    print(f"Dates checked: {(end - start).days + 1}")
    print(f"Attention required: {len(attention_dates)}")
    print(f"Report saved: {report_file}")

years = [2020, 2021, 2022, 2023, 2024]


if __name__ == "__main__":

    for year in years:
        download_year(year)

