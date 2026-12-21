import pandas as pd
from pathlib import Path

UNIVERSE_FILE = Path(
    "data/processed/nifty500_universe.csv"
)

SELECTED_FILE = Path(
    "data/processed/selected_50_companies.csv"
)

PROBE_FILE = Path(
    "reports/metals_candidate_probe.csv"
)

OUTPUT_FILE = Path(
    "reports/replacement_selection.csv"
)

SEED = 42


def select_replacement():

    selected = pd.read_csv(SELECTED_FILE)
    universe = pd.read_csv(UNIVERSE_FILE)
    probe = pd.read_csv(PROBE_FILE)

    # Only candidates with full-period coverage.
    eligible = probe[
        (probe["status"] == "ELIGIBLE_FOR_REVIEW")
        & (probe["records"] >= 1400)
        & (probe["first_date"] <= "2020-01-01")
        & (probe["last_date"] >= "2025-12-31")
    ].copy()

    # Ensure none is already selected.
    existing_symbols = set(
        selected["Symbol"].astype(str).str.upper()
    )

    eligible = eligible[
        ~eligible["symbol"].astype(str).str.upper().isin(
            existing_symbols
        )
    ]

    if eligible.empty:
        raise ValueError("No eligible replacement candidates.")

    # Deterministic random selection.
    replacement = eligible.sample(
        n=1,
        random_state=SEED
    ).iloc[0]

    company = universe[
        universe["Symbol"].astype(str).str.upper()
        == replacement["symbol"].upper()
    ].iloc[0]

    record = pd.DataFrame([{
        "excluded_symbol": "VISL",
        "excluded_company": "Vedanta Iron and Steel Ltd.",
        "replacement_symbol": replacement["symbol"],
        "replacement_company": company["Company Name"],
        "industry": company["Industry"],
        "random_seed": SEED,
        "selection_method": "Stratified replacement within same industry",
        "reason": "Original company listed after historical data window",
        "historical_records_screened": replacement["records"]
    }])

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    record.to_csv(OUTPUT_FILE, index=False)

    print("\nREPLACEMENT SELECTED")
    print("=" * 50)
    print(record.to_string(index=False))
    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    select_replacement()
