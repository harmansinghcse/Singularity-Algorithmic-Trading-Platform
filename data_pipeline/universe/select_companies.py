import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# SAMPLING CONFIGURATION
# ==========================================

SAMPLE_SIZE = 50
RANDOM_SEED = 42

INPUT_FILE = Path(
    "data/processed/nifty500_universe.csv"
)

OUTPUT_DIR = Path("data/processed")


# ==========================================
# LOAD UNIVERSE
# ==========================================

def load_universe():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Universe file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Company Name",
        "Industry",
        "Symbol"
    ]

    if not all(col in df.columns for col in required_columns):
        raise ValueError("Required columns are missing.")

    if df[required_columns].isna().any().any():
        raise ValueError("Missing values found.")

    if df["Symbol"].duplicated().any():
        raise ValueError("Duplicate symbols found.")

    if len(df) < SAMPLE_SIZE:
        raise ValueError("Universe is smaller than sample size.")

    return df


# ==========================================
# CALCULATE INDUSTRY ALLOCATION
# ==========================================

def calculate_allocation(df):

    industry_counts = (
        df["Industry"]
        .value_counts()
        .sort_index()
    )

    exact_quotas = (
        industry_counts / len(df) * SAMPLE_SIZE
    )

    # Initial allocation: floor of exact quota
    allocation = np.floor(exact_quotas).astype(int)

    # Companies still to be allocated
    remaining = SAMPLE_SIZE - allocation.sum()

    # Fractional remainders
    remainders = exact_quotas - allocation

    # Give remaining seats to largest remainders.
    # Industry name provides deterministic tie-breaking.
    ranked_industries = sorted(
        remainders.index,
        key=lambda industry: (
            -remainders.loc[industry],
            industry
        )
    )

    for industry in ranked_industries[:remaining]:
        allocation.loc[industry] += 1

    return allocation


# ==========================================
# STRATIFIED RANDOM SAMPLING
# ==========================================

def select_companies(df, allocation):

    rng = np.random.default_rng(RANDOM_SEED)

    selected_groups = []

    for industry in sorted(allocation.index):

        required_count = int(allocation.loc[industry])

        if required_count == 0:
            continue

        group = df[df["Industry"] == industry]

        if required_count > len(group):
            raise ValueError(
                f"Insufficient companies in {industry}"
            )

        selected = group.sample(
            n=required_count,
            random_state=int(
                rng.integers(0, 2**32)
            )
        )

        selected_groups.append(selected)

    result = pd.concat(
        selected_groups,
        ignore_index=True
    )

    result = result.sort_values(
        "Symbol"
    ).reset_index(drop=True)

    return result


# ==========================================
# GENERATE ALLOCATION REPORT
# ==========================================

def generate_allocation_report(df, selected, allocation):

    report = pd.DataFrame({
        "industry": allocation.index,
        "universe_count": [
            int(df["Industry"].value_counts().loc[x])
            for x in allocation.index
        ],
        "allocated_count": allocation.values
    })

    report["universe_percentage"] = (
        report["universe_count"] / len(df) * 100
    )

    report["selected_percentage"] = (
        report["allocated_count"] / SAMPLE_SIZE * 100
    )

    report["actual_selected"] = (
        selected["Industry"].value_counts()
        .reindex(allocation.index, fill_value=0)
        .values
    )

    return report


# ==========================================
# SAVE RESULTS
# ==========================================

def save_results(selected, report):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    selected_path = (
        OUTPUT_DIR / "selected_50_companies.csv"
    )

    report_path = (
        OUTPUT_DIR / "industry_allocation.csv"
    )

    metadata_path = (
        OUTPUT_DIR / "sampling_metadata.txt"
    )

    selected.to_csv(selected_path, index=False)

    report.to_csv(report_path, index=False)

    metadata_path.write_text(
        "SINGULARITY - COMPANY SAMPLING\n"
        "================================\n"
        f"Universe: NIFTY 500\n"
        f"Sample size: {SAMPLE_SIZE}\n"
        f"Random seed: {RANDOM_SEED}\n"
        f"Method: Stratified Random Sampling\n"
        f"Allocation: Largest Remainder Method\n"
        f"Classification: Industry\n"
        f"Generated UTC: "
        f"{datetime.now(timezone.utc).isoformat()}\n",
        encoding="utf-8"
    )

    print("\nFiles saved successfully:")
    print(selected_path)
    print(report_path)
    print(metadata_path)


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    try:

        print("Loading NIFTY 500 universe...")

        universe = load_universe()

        print("Calculating industry allocation...")

        allocation = calculate_allocation(universe)

        print("Selecting 50 companies...")

        selected = select_companies(
            universe,
            allocation
        )

        # Final checks
        assert len(selected) == SAMPLE_SIZE
        assert selected["Symbol"].nunique() == SAMPLE_SIZE

        report = generate_allocation_report(
            universe,
            selected,
            allocation
        )

        save_results(selected, report)

        print("\n========== SAMPLING SUMMARY ==========")

        print("Universe size:", len(universe))
        print("Selected companies:", len(selected))
        print("Industries represented:",
              selected["Industry"].nunique())

        print("\nIndustry allocation:")
        print(report.to_string(index=False))

        print("\nSelected companies:")
        print(
            selected[
                ["Company Name", "Industry", "Symbol"]
            ].to_string(index=False)
        )

        print("\nSTRATIFIED SAMPLING COMPLETED!")

    except Exception as error:

        print("\nSAMPLING FAILED!")
        print("Reason:", error)
