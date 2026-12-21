import pandas as pd
from pathlib import Path

actions = pd.read_csv("data/processed/corporate_actions.csv")
splits = actions[actions["stock_split"] > 0]

print("\nSPLIT PRICE INSPECTION")
print("-" * 105)

for _, event in splits.iterrows():
    symbol = event["symbol"]
    split_date = pd.Timestamp(event["date"])

    path = Path("data/raw/prices") / f"{symbol}.csv"

    if not path.exists():
        print(symbol, "RAW FILE NOT FOUND")
        continue

    data = pd.read_csv(path)
    data["date"] = pd.to_datetime(data["date"])

    previous = data[data["date"] < split_date].tail(1)
    current = data[data["date"] == split_date]

    if previous.empty or current.empty:
        print(symbol, "MISSING PREVIOUS OR SPLIT-DATE DATA")
        continue

    p = previous.iloc[0]
    q = current.iloc[0]

    print(
        f"{symbol:12} "
        f"Factor={event['stock_split']:<8.3f} "
        f"Previous Close={p['close']:<12.2f} "
        f"Split Close={q['close']:<12.2f} "
        f"Close Ratio={q['close'] / p['close']:<10.3f} "
        f"Previous Volume={p['volume']:<12.0f} "
        f"Split Volume={q['volume']:.0f}"
    )