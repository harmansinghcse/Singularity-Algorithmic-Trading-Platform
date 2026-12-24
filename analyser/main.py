"""
Main entry point for the Singularity Python Analyser.

Automatically discovers every bot portfolio exported by the C++
backtester, calculates performance and risk metrics, compares
strategies, generates visualisations, and permanently archives
each analysis run in a separate timestamped directory.

Run from the repository root:
    python -m analyser.main
"""

from datetime import datetime
from pathlib import Path
import json

import pandas as pd

from analyser.metrics import (
    calculate_daily_returns,
    calculate_performance_metrics,
)

from analyser.risk_analysis import (
    calculate_risk_metrics,
    calculate_drawdown_series,
)

from analyser.strategy_comparison import compare_strategies

from analyser.visualizations import (
    plot_portfolio_performance,
    plot_drawdowns,
    plot_daily_returns,
    plot_strategy_comparison,
)


# Resolve paths relative to this Python file.
ANALYSER_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ANALYSER_DIR.parent

# Current C++ backtester export location.
BACKTESTER_RESULTS_DIR = (
    PROJECT_ROOT.parent / "backtester" / "results"
)

# Each execution receives its own permanent archive directory.
RUNS_DIR = ANALYSER_DIR / "reports" / "runs"


def discover_portfolios():
    """
    Automatically discover all bot portfolio CSV exports.

    A bot is included when its folder contains portfolio.csv.

    Example:
        results/
            Bot_1/portfolio.csv
            Bot_2/portfolio.csv
            Bot_3/portfolio.csv

    Returns:
        Dictionary mapping bot folder names to portfolio DataFrames.
    """
    if not BACKTESTER_RESULTS_DIR.is_dir():
        raise FileNotFoundError(
            f"Backtester results directory not found: "
            f"{BACKTESTER_RESULTS_DIR}"
        )

    # Search every immediate bot folder for its portfolio export.
    portfolio_files = sorted(
        BACKTESTER_RESULTS_DIR.glob("*/portfolio.csv"),
        key=lambda path: path.parent.name
    )

    if not portfolio_files:
        raise FileNotFoundError(
            f"No portfolio.csv files found inside: "
            f"{BACKTESTER_RESULTS_DIR}"
        )

    portfolios = {}

    required_columns = {
        "Date",
        "Snapshot",
        "Cash",
        "TotalValue",
        "Holdings",
    }

    for file_path in portfolio_files:
        bot_name = file_path.parent.name

        portfolio_data = pd.read_csv(file_path)

        missing_columns = required_columns - set(
            portfolio_data.columns
        )

        if missing_columns:
            raise ValueError(
                f"{bot_name} is missing required columns: "
                f"{sorted(missing_columns)}"
            )

        portfolios[bot_name] = portfolio_data

        print(
            f"Discovered {bot_name}: "
            f"{len(portfolio_data)} portfolio records"
        )

    print(f"\nTotal bots discovered: {len(portfolios)}")

    return portfolios


def create_run_directory():
    """
    Create a unique timestamped directory for this analysis run.

    Microseconds are included to avoid directory-name collisions
    when multiple runs happen within the same second.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    run_dir = RUNS_DIR / timestamp
    run_dir.mkdir(parents=True, exist_ok=False)

    return run_dir, timestamp


def save_analysis_reports(portfolios, run_dir):
    """
    Calculate and persist individual and combined analysis results.

    Saves:
        - Individual performance and risk metrics.
        - Combined strategy comparison.
        - Daily returns for every bot.
        - Drawdown history for every bot.

    Returns:
        DataFrame containing the strategy comparison.
    """
    individual_results = []
    daily_return_records = []
    drawdown_records = []

    for bot_name, portfolio_data in portfolios.items():

        # Calculate performance and risk indicators.
        performance = calculate_performance_metrics(
            portfolio_data
        )

        risk = calculate_risk_metrics(
            portfolio_data
        )

        individual_results.append({
            "Strategy": bot_name,
            **performance,
            "historical_var": risk["historical_var"],
            "historical_cvar": risk["historical_cvar"],
        })

        # Preserve daily return history for later inspection.
        daily_data = calculate_daily_returns(portfolio_data)
        daily_data = daily_data[["Date", "DailyReturn"]].copy()
        daily_data.insert(0, "Strategy", bot_name)
        daily_return_records.append(daily_data)

        # Preserve the complete drawdown history.
        drawdown_data = calculate_drawdown_series(portfolio_data)
        drawdown_data.insert(0, "Strategy", bot_name)
        drawdown_records.append(drawdown_data)

    # Save individual performance and risk metrics.
    individual_report = pd.DataFrame(individual_results)

    individual_report.to_csv(
        run_dir / "individual_performance_reports.csv",
        index=False
    )

    # Save combined comparison of every discovered bot.
    comparison = compare_strategies(portfolios)

    comparison.to_csv(
        run_dir / "strategy_comparison.csv",
        index=False
    )

    # Combine individual histories into two long-format datasets.
    all_daily_returns = pd.concat(
        daily_return_records,
        ignore_index=True
    )

    all_drawdowns = pd.concat(
        drawdown_records,
        ignore_index=True
    )

    all_daily_returns.to_csv(
        run_dir / "daily_returns.csv",
        index=False
    )

    all_drawdowns.to_csv(
        run_dir / "drawdowns.csv",
        index=False
    )

    return comparison


def generate_charts(portfolios, comparison, run_dir):
    """
    Generate all visualisations inside the current run archive.

    Returns:
        List of generated chart paths.
    """
    plots_dir = run_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    chart_paths = [
        plot_portfolio_performance(portfolios, plots_dir),
        plot_drawdowns(portfolios, plots_dir),
        plot_daily_returns(portfolios, plots_dir),
        plot_strategy_comparison(comparison, plots_dir),
    ]

    return chart_paths


def save_run_metadata(portfolios, run_dir, timestamp):
    """
    Save information about the analysis run for future reference.

    Metadata records the run timestamp, bot names, source directory,
    and number of discovered bots.
    """
    metadata = {
        "run_timestamp": timestamp,
        "backtester_results_directory": str(
            BACKTESTER_RESULTS_DIR
        ),
        "number_of_bots": len(portfolios),
        "bots_analysed": list(portfolios.keys()),
        "status": "completed",
    }

    metadata_path = run_dir / "run_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)


def main():
    """Execute and archive the complete Analyser workflow."""
    print("\n" + "=" * 65)
    print("       SINGULARITY ALGORITHMIC TRADING ANALYSER")
    print("=" * 65)

    # Stage 1: Discover and load every available bot.
    print("\n[1/5] Discovering bot portfolios...")
    portfolios = discover_portfolios()

    # Create a separate archive for this execution.
    run_dir, timestamp = create_run_directory()

    # Stage 2: Calculate and save analysis results.
    print("\n[2/5] Calculating and saving analysis reports...")
    comparison = save_analysis_reports(portfolios, run_dir)

    # Stage 3: Generate charts for all discovered bots.
    print("\n[3/5] Generating visualisations...")
    chart_paths = generate_charts(
        portfolios,
        comparison,
        run_dir
    )

    # Stage 4: Save information about this run.
    print("\n[4/5] Saving run metadata...")
    save_run_metadata(portfolios, run_dir, timestamp)

    # Stage 5: Display the results and archive location.
    print("\n[5/5] Analysis completed.")

    print("\nSTRATEGY COMPARISON")
    print("-" * 65)
    print(comparison.to_string(index=False))

    print("\nPERMANENTLY SAVED ANALYSIS")
    print("-" * 65)
    print(f"Run ID: {timestamp}")
    print(f"Bots analysed: {len(portfolios)}")
    print(f"Archive location: {run_dir}")

    print("\nSAVED FILES")
    print("-" * 65)

    for file_path in sorted(run_dir.rglob("*")):
        if file_path.is_file():
            print(file_path.relative_to(run_dir))

    print("\n" + "=" * 65)
    print("       ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 65)


if __name__ == "__main__":
    main()
