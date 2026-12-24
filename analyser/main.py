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
    calculate_drawdown_periods,
    calculate_drawdown_summary,
)

from analyser.strategy_comparison import compare_strategies

from analyser.visualizations import (
    plot_portfolio_performance,
    plot_drawdowns,
    plot_daily_returns,
    plot_strategy_comparison,
    plot_cash_vs_invested,
    plot_cash_allocation,
    plot_holdings_count,
    plot_holdings_activity,
)

from analyser.portfolio_analysis import (
    calculate_portfolio_series,
    calculate_holdings_changes,
)


# Resolve paths relative to this Python file.
ANALYSER_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ANALYSER_DIR.parent

# Independent input directory.
# The backtester results must be manually copied into this folder.
RESULTS_DIR = ANALYSER_DIR / "results"

# Each execution receives its own permanent archive directory.
RUNS_DIR = ANALYSER_DIR / "reports" / "runs"



def discover_portfolios():
    """
    Automatically discover and load all bot portfolio exports.

    Each bot folder must contain:
        - metadata.json
        - portfolio.csv

    The metadata file must contain:
        - bot_id: A unique integer identifier.
        - bot_name: A non-empty bot name.
        - strategy: A non-empty strategy name.

    Returns:
        Dictionary mapping bot folder names to portfolio DataFrames.

        Each DataFrame stores its validated bot metadata in:
            portfolio_data.attrs["bot_metadata"]
    """
    if not RESULTS_DIR.is_dir():
        raise FileNotFoundError(
            f"Analyser results directory not found: {RESULTS_DIR}"
        )

    # Discover every bot portfolio automatically.
    portfolio_files = sorted(
        RESULTS_DIR.glob("*/portfolio.csv"),
        key=lambda path: path.parent.name
    )

    if not portfolio_files:
        raise FileNotFoundError(
            f"No portfolio.csv files found inside: {RESULTS_DIR}"
        )

    portfolios = {}

    # Track identifiers to prevent duplicate bot identities.
    used_bot_ids = set()
    used_bot_names = set()

    required_columns = {
        "Date",
        "Snapshot",
        "Cash",
        "TotalValue",
        "Holdings",
    }

    required_metadata_fields = {
        "bot_id",
        "bot_name",
        "strategy",
    }

    for file_path in portfolio_files:
        folder_name = file_path.parent.name

        # Every bot must provide its metadata file.
        metadata_path = file_path.parent / "metadata.json"

        if not metadata_path.is_file():
            raise FileNotFoundError(
                f"{folder_name} is missing metadata.json"
            )

        # Read and validate the JSON metadata.
        try:
            with metadata_path.open(
                "r",
                encoding="utf-8"
            ) as metadata_file:
                bot_metadata = json.load(metadata_file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"{folder_name} contains invalid metadata.json: {error}"
            ) from error

        if not isinstance(bot_metadata, dict):
            raise ValueError(
                f"{folder_name} metadata must be a JSON object."
            )

        missing_metadata = (
            required_metadata_fields - set(bot_metadata.keys())
        )

        if missing_metadata:
            raise ValueError(
                f"{folder_name} metadata is missing fields: "
                f"{sorted(missing_metadata)}"
            )

        bot_id = bot_metadata["bot_id"]
        bot_name = bot_metadata["bot_name"]
        strategy = bot_metadata["strategy"]

        # Reject booleans because bool is a subclass of int in Python.
        if not isinstance(bot_id, int) or isinstance(bot_id, bool):
            raise ValueError(
                f"{folder_name}: bot_id must be an integer."
            )

        if not isinstance(bot_name, str) or not bot_name.strip():
            raise ValueError(
                f"{folder_name}: bot_name must be a non-empty string."
            )

        if not isinstance(strategy, str) or not strategy.strip():
            raise ValueError(
                f"{folder_name}: strategy must be a non-empty string."
            )

        # Enforce unique bot IDs and names across the input directory.
        if bot_id in used_bot_ids:
            raise ValueError(
                f"Duplicate bot_id found: {bot_id}"
            )

        if bot_name in used_bot_names:
            raise ValueError(
                f"Duplicate bot_name found: {bot_name}"
            )

        used_bot_ids.add(bot_id)
        used_bot_names.add(bot_name)

        # Read the portfolio CSV.
        portfolio_data = pd.read_csv(file_path)

        missing_columns = (
            required_columns - set(portfolio_data.columns)
        )

        if missing_columns:
            raise ValueError(
                f"{folder_name} is missing required columns: "
                f"{sorted(missing_columns)}"
            )

        # Attach metadata without changing the existing return structure.
        portfolio_data.attrs["bot_metadata"] = {
            "bot_id": bot_id,
            "bot_name": bot_name.strip(),
            "strategy": strategy.strip(),
        }

        portfolios[folder_name] = portfolio_data

        print(
            f"Discovered {bot_name} | "
            f"ID: {bot_id} | "
            f"Strategy: {strategy} | "
            f"Records: {len(portfolio_data)}"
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
        - Drawdown history and drawdown episodes.
        - Daily portfolio composition and cash allocation.
        - Daily changes in holdings quantities.

    Returns:
        DataFrame containing the strategy comparison.
    """
    individual_results = []
    daily_return_records = []
    drawdown_records = []
    drawdown_episode_records = []
    portfolio_history_records = []
    holdings_change_records = []

    # Process each discovered bot independently.
    for bot_key, portfolio_data in portfolios.items():

        # Retrieve validated identity information attached during discovery.
        metadata = portfolio_data.attrs.get("bot_metadata", {})

        bot_id = metadata.get("bot_id")
        bot_name = metadata.get("bot_name", bot_key)
        strategy_name = metadata.get("strategy", bot_key)

        # Calculate performance, risk and drawdown statistics.
        performance = calculate_performance_metrics(portfolio_data)
        risk = calculate_risk_metrics(portfolio_data)
        drawdown_summary = calculate_drawdown_summary(portfolio_data)

        individual_results.append({
            "Bot ID": bot_id,
            "Bot Name": bot_name,
            "Strategy": strategy_name,
            **performance,
            **drawdown_summary,
            "historical_var": risk["historical_var"],
            "historical_cvar": risk["historical_cvar"],
        })

        # Preserve daily returns with bot identity.
        daily_data = calculate_daily_returns(portfolio_data)
        daily_data = daily_data[["Date", "DailyReturn"]].copy()

        daily_data.insert(0, "Strategy", strategy_name)
        daily_data.insert(0, "Bot Name", bot_name)
        daily_data.insert(0, "Bot ID", bot_id)

        daily_return_records.append(daily_data)

        # Preserve the complete drawdown history.
        drawdown_data = calculate_drawdown_series(portfolio_data)

        drawdown_data.insert(0, "Strategy", strategy_name)
        drawdown_data.insert(0, "Bot Name", bot_name)
        drawdown_data.insert(0, "Bot ID", bot_id)

        drawdown_records.append(drawdown_data)

        # Preserve individual drawdown episodes.
        episode_data = calculate_drawdown_periods(portfolio_data)

        if not episode_data.empty:
            episode_data.insert(0, "Strategy", strategy_name)
            episode_data.insert(0, "Bot Name", bot_name)
            episode_data.insert(0, "Bot ID", bot_id)

            drawdown_episode_records.append(episode_data)

        # Calculate daily cash, investment and holdings information.
        portfolio_series = calculate_portfolio_series(portfolio_data)

        # Add bot identity so multiple bots can share one report.
        portfolio_series.insert(0, "Strategy", strategy_name)
        portfolio_series.insert(0, "Bot Name", bot_name)
        portfolio_series.insert(0, "Bot ID", bot_id)

        portfolio_history_records.append(portfolio_series)

        # Identify changes in ticker quantities between POST_TRADE days.
        holdings_changes = calculate_holdings_changes(portfolio_data)

        if not holdings_changes.empty:
            holdings_changes.insert(0, "Strategy", strategy_name)
            holdings_changes.insert(0, "Bot Name", bot_name)
            holdings_changes.insert(0, "Bot ID", bot_id)

            holdings_change_records.append(holdings_changes)

    # Save individual performance and risk metrics.
    individual_report = pd.DataFrame(individual_results)

    individual_report.to_csv(
        run_dir / "individual_performance_reports.csv",
        index=False
    )

    # Save the combined strategy comparison.
    comparison = compare_strategies(portfolios)

    comparison.to_csv(
        run_dir / "strategy_comparison.csv",
        index=False
    )

    # Combine daily return histories from all bots.
    all_daily_returns = pd.concat(
        daily_return_records,
        ignore_index=True
    )

    all_daily_returns.to_csv(
        run_dir / "daily_returns.csv",
        index=False
    )

    # Combine drawdown histories from all bots.
    all_drawdowns = pd.concat(
        drawdown_records,
        ignore_index=True
    )

    all_drawdowns.to_csv(
        run_dir / "drawdowns.csv",
        index=False
    )

    # Save drawdown episodes, even if no episodes were detected.
    if drawdown_episode_records:
        all_drawdown_episodes = pd.concat(
            drawdown_episode_records,
            ignore_index=True
        )
    else:
        all_drawdown_episodes = pd.DataFrame(
            columns=[
                "Bot ID",
                "Bot Name",
                "Strategy",
                "PeakDate",
                "DrawdownStartDate",
                "TroughDate",
                "RecoveryDate",
                "PeakValue",
                "TroughValue",
                "MaximumDrawdown",
                "DurationTradingDays",
                "RecoveryDuration",
            ]
        )

    all_drawdown_episodes.to_csv(
        run_dir / "drawdown_episodes.csv",
        index=False
    )

    # Combine and save daily portfolio composition for every bot.
    all_portfolio_history = pd.concat(
        portfolio_history_records,
        ignore_index=True
    )

    all_portfolio_history.to_csv(
        run_dir / "portfolio_history.csv",
        index=False
    )

    # Combine holdings changes. Keep a predictable schema when no
    # bot has any holdings changes during the analysed period.
    if holdings_change_records:
        all_holdings_changes = pd.concat(
            holdings_change_records,
            ignore_index=True
        )
    else:
        all_holdings_changes = pd.DataFrame(
            columns=[
                "Bot ID",
                "Bot Name",
                "Strategy",
                "Date",
                "Ticker",
                "PreviousQuantity",
                "CurrentQuantity",
                "QuantityChange",
            ]
        )

    all_holdings_changes.to_csv(
        run_dir / "holdings_changes.csv",
        index=False
    )

    return comparison



def generate_charts(portfolios, comparison, run_dir):
    """
    Generate all performance, risk and portfolio visualisations.

    All charts are saved in the current timestamped run archive.

    Returns:
        List of generated chart paths.
    """
    plots_dir = run_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    chart_paths = [
        # Existing performance and risk charts.
        plot_portfolio_performance(portfolios, plots_dir),
        plot_drawdowns(portfolios, plots_dir),
        plot_daily_returns(portfolios, plots_dir),
        plot_strategy_comparison(comparison, plots_dir),

        # New portfolio composition and holdings charts.
        plot_cash_vs_invested(portfolios, plots_dir),
        plot_cash_allocation(portfolios, plots_dir),
        plot_holdings_count(portfolios, plots_dir),
        plot_holdings_activity(portfolios, plots_dir),
    ]

    return chart_paths




def save_run_metadata(portfolios, run_dir, timestamp):
    """
    Save complete information about an analysis execution.

    Records:
        - Run timestamp and input directory.
        - Number of bots analysed.
        - Bot ID, bot name and strategy for every bot.
        - Analysis completion status.

    This file allows an archived run to be identified and audited
    without reopening the original input metadata files.
    """

    # Build a complete identity record for every analysed bot.
    bot_details = []

    for bot_key, portfolio_data in portfolios.items():

        # Retrieve metadata attached during portfolio discovery.
        metadata = portfolio_data.attrs.get("bot_metadata", {})

        bot_details.append({
            "bot_id": metadata.get("bot_id"),
            "bot_name": metadata.get("bot_name", bot_key),
            "strategy": metadata.get("strategy", bot_key),
        })

    # Assemble the complete analysis run metadata.
    metadata = {
        "run_timestamp": timestamp,
        "input_results_directory": str(RESULTS_DIR),
        "number_of_bots": len(portfolios),
        "bots_analysed": [
            bot["bot_name"] for bot in bot_details
        ],
        "bot_details": bot_details,
        "status": "completed",
    }

    # Persist metadata inside the permanent run archive.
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
