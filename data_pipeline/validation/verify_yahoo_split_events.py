import pandas as pd
import yfinance as yf

actions = pd.read_csv("data/processed/corporate_actions.csv")
splits = actions[actions["stock_split"] > 0]

results = []

for _, event in splits.iterrows():
    symbol = event["symbol"]
    split_date = pd.Timestamp(event["date"])

    try:
        data = yf.Ticker(f"{symbol}.NS").history(
            start=(split_date - pd.Timedelta(days=7)).strftime("%Y-%m-%d"),
            end=(split_date + pd.Timedelta(days=5)).strftime("%Y-%m-%d"),
            auto_adjust=False,
            actions=True
        )

        split_rows = data[data["Stock Splits"] > 0]

        results.append({
            "symbol": symbol,
            "expected_factor": event["stock_split"],
            "yahoo_split_events": len(split_rows),
            "yahoo_split_factor": (
                split_rows["Stock Splits"].iloc[0]
                if not split_rows.empty else 0
            ),
            "ohlc_available": not data.empty,
            "volume_available": (
                not data.empty and data["Volume"].notna().all()
            )
        })

    except Exception as error:
        results.append({
            "symbol": symbol,
            "expected_factor": event["stock_split"],
            "error": str(error)
        })

report = pd.DataFrame(results)
report.to_csv(
    "reports/yahoo_split_verification.csv",
    index=False
)

print(report.to_string(index=False))
print("\nSaved: reports/yahoo_split_verification.csv")