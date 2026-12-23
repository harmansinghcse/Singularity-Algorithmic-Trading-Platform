import zipfile
from pathlib import Path

zip_dir = Path("data/raw/bhavcopy")

zip_files = list(zip_dir.glob("*.zip"))

if not zip_files:
    raise FileNotFoundError("No ZIP files found!")

for zip_path in zip_files:
    extract_dir = zip_dir / zip_path.stem
    extract_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(extract_dir)

    print(f"Extracted: {zip_path.name}")

print("Done!")