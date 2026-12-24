"""
Visualisation module for the Singularity Analyser.

Generates portfolio performance, drawdown, daily-return and
strategy-comparison charts and saves them as PNG files.
"""

from pathlib import Path

import matplotlib
# Use a non-interactive backend so charts can be generated from scripts.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from analyser.metrics import calculate_daily_returns
from analyser.risk_analysis import calculate_drawdown_series


# Store all generated charts in the analyser reports directory.
DEFAULT_PLOT_DIR = Path("analyser/reports/plots")


def _prepare_output_directory(output_dir):
    """Create the chart output directory if it does not exist."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path


def plot_portfolio_performance(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot the POST_TRADE portfolio value of each strategy over time.

    Args:
        portfolios: Dictionary mapping strategy names to portfolio DataFrames.
        output_dir: Directory where the PNG chart will be saved.

    Returns:
        Path to the saved chart.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)
    fig, ax = plt.subplots(figsize=(12, 6))

    for strategy_name, portfolio_data in portfolios.items():
        # Keep only completed daily valuations.
        data = portfolio_data.loc[
            portfolio_data["Snapshot"] == "POST_TRADE",
            ["Date", "TotalValue"]
        ].copy()

        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        data["TotalValue"] = pd.to_numeric(
            data["TotalValue"], errors="coerce"
        )

        if data.empty or data.isna().any().any():
            raise ValueError(
                f"Invalid or empty portfolio data for {strategy_name}."
            )

        data = data.sort_values("Date")
        ax.plot(
            data["Date"],
            data["TotalValue"],
            label=strategy_name,
            linewidth=1.8
        )

    ax.set_title("Portfolio Value Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Value (INR)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "portfolio_performance.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path


def plot_drawdowns(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot the drawdown series for every strategy.

    Drawdown is shown as a percentage below the previous portfolio peak.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)
    fig, ax = plt.subplots(figsize=(12, 6))

    for strategy_name, portfolio_data in portfolios.items():
        drawdowns = calculate_drawdown_series(portfolio_data)

        ax.plot(
            drawdowns["Date"],
            drawdowns["Drawdown"] * 100,
            label=strategy_name,
            linewidth=1.5
        )

    ax.set_title("Portfolio Drawdown Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Drawdown (%)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "drawdown_comparison.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path


def plot_daily_returns(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot daily portfolio returns for every strategy.

    Returns are displayed as percentages rather than decimal fractions.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)
    fig, ax = plt.subplots(figsize=(12, 6))

    for strategy_name, portfolio_data in portfolios.items():
        daily_data = calculate_daily_returns(portfolio_data)

        ax.plot(
            daily_data["Date"],
            daily_data["DailyReturn"] * 100,
            label=strategy_name,
            linewidth=1.2
        )

    ax.axhline(0, linewidth=0.8)
    ax.set_title("Daily Portfolio Returns")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Return (%)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "daily_returns_comparison.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path


def plot_strategy_comparison(
    comparison_data,
    output_dir=DEFAULT_PLOT_DIR
):
    """
    Create a three-panel chart comparing strategy return, volatility,
    and Sharpe ratio.

    Args:
        comparison_data: DataFrame returned by compare_strategies().
        output_dir: Directory where the PNG chart will be saved.

    Returns:
        Path to the saved chart.
    """
    required_columns = {
        "Strategy",
        "total_return",
        "annualised_volatility",
        "sharpe_ratio"
    }

    if not isinstance(comparison_data, pd.DataFrame):
        raise TypeError("comparison_data must be a pandas DataFrame.")

    missing_columns = required_columns - set(comparison_data.columns)
    if missing_columns:
        raise ValueError(
            f"Missing comparison columns: {sorted(missing_columns)}"
        )

    if comparison_data.empty:
        raise ValueError("comparison_data cannot be empty.")

    output_path = _prepare_output_directory(output_dir)

    strategies = comparison_data["Strategy"].astype(str)
    positions = range(len(comparison_data))

    # Three panels keep the different metric scales separate.
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    chart_metrics = [
        ("total_return", "Total Return (%)"),
        ("annualised_volatility", "Annualised Volatility (%)"),
        ("sharpe_ratio", "Sharpe Ratio"),
    ]

    for ax, (column, title) in zip(axes, chart_metrics):
        values = pd.to_numeric(
            comparison_data[column], errors="coerce"
        )

        if values.isna().any():
            raise ValueError(f"Invalid numeric values in {column}.")

        # Convert return and volatility fractions into percentages.
        if column in {"total_return", "annualised_volatility"}:
            values = values * 100

        ax.bar(positions, values)
        ax.set_title(title)
        ax.set_xticks(list(positions))
        ax.set_xticklabels(strategies, rotation=20, ha="right")
        ax.grid(axis="y", alpha=0.3)

    fig.suptitle("Strategy Performance Comparison")
    fig.tight_layout()

    file_path = output_path / "strategy_comparison.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path
