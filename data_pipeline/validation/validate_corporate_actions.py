import pandas as pd

path = "data/processed/corporate_actions.csv"
data = pd.read_csv(path)

print("\nCORPORATE ACTION VALIDATION")
print("=" * 50)

print("Total records:", len(data))
print("Unique stocks:", data["symbol"].nunique())

print("\nMissing values:")
print(data.isna().sum())

print("\nDuplicate date-symbol records:")
duplicates = data.duplicated(
    subset=["date", "symbol"],
    keep=False
)
print(data[duplicates].to_string(index=False))

print("\nNegative dividends:")
print(data[data["dividend"] < 0].to_string(index=False))

print("\nInvalid split factors:")
print(
    data[
        (data["stock_split"] < 0) |
        ((data["stock_split"] > 0) &
         (data["stock_split"] <= 1))
    ].to_string(index=False)
)

print("\nEvents by type:")
print("Dividend events:", (data["dividend"] > 0).sum())
print("Split events:", (data["stock_split"] > 0).sum())