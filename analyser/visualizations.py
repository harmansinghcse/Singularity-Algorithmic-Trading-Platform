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

from analyser.portfolio_analysis import (
    calculate_portfolio_series,
    calculate_holdings_changes,
)


# Store all generated charts in the analyser reports directory.
DEFAULT_PLOT_DIR = Path("analyser/reports/plots")


def _prepare_output_directory(output_dir):
    """Create the chart output directory if it does not exist."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path



def plot_portfolio_performance(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot normalised portfolio performance for every strategy.

    Each portfolio starts at an index value of 100, allowing
    strategies with different initial capital amounts to be
    compared on the same scale.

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

        # Reject invalid portfolio values before normalisation.
        if (
            not data["TotalValue"].map(
                lambda value: pd.notna(value) and value > 0
            ).all()
        ):
            raise ValueError(
                f"Portfolio values must be positive for {strategy_name}."
            )

        initial_value = data["TotalValue"].iloc[0]

        # Convert each portfolio into an index starting at 100.
        data["NormalisedValue"] = (
            data["TotalValue"] / initial_value
        ) * 100

        ax.plot(
            data["Date"],
            data["NormalisedValue"],
            label=strategy_name,
            linewidth=1.8
        )

    # Reference line representing the initial portfolio value.
    ax.axhline(
        100,
        color="grey",
        linestyle="--",
        linewidth=1,
        alpha=0.7
    )

    ax.set_title("Normalised Portfolio Performance Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Portfolio Index (Start = 100)")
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



def plot_cash_vs_invested(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot cash and invested market value in separate panels.

    Separate panels make smaller invested values visible without
    distorting the actual INR values.

    Args:
        portfolios: Dictionary mapping bot names to portfolio DataFrames.
        output_dir: Directory where the PNG chart will be saved.

    Returns:
        Path to the saved chart.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)

    # Separate panels prevent the cash scale from hiding invested value.
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(12, 9),
        sharex=True
    )

    cash_ax, invested_ax = axes

    for bot_name, portfolio_data in portfolios.items():
        data = calculate_portfolio_series(portfolio_data)

        # Cash balance panel.
        cash_ax.plot(
            data["Date"],
            data["Cash"],
            label=bot_name,
            linewidth=1.6
        )

        # Invested market value panel.
        invested_ax.plot(
            data["Date"],
            data["InvestedValue"],
            label=bot_name,
            linewidth=1.6
        )

    cash_ax.set_title("Cash Balance Over Time")
    cash_ax.set_ylabel("Cash Value (INR)")
    cash_ax.legend()
    cash_ax.grid(True, alpha=0.3)

    invested_ax.set_title("Invested Market Value Over Time")
    invested_ax.set_xlabel("Date")
    invested_ax.set_ylabel("Invested Value (INR)")
    invested_ax.legend()
    invested_ax.grid(True, alpha=0.3)

    fig.suptitle("Portfolio Cash and Investment Composition", fontsize=14)

    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "cash_vs_invested.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path



def plot_cash_allocation(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot cash and invested allocation percentages over time.

    Both allocation series are shown in separate panels to make
    portfolio capital utilisation easier to understand.

    Args:
        portfolios: Dictionary mapping bot names to portfolio DataFrames.
        output_dir: Directory where the PNG chart will be saved.

    Returns:
        Path to the saved chart.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(12, 9),
        sharex=True
    )

    cash_ax, invested_ax = axes

    for bot_name, portfolio_data in portfolios.items():
        data = calculate_portfolio_series(portfolio_data)

        cash_percentage = data["CashAllocation"] * 100
        invested_percentage = data["InvestedAllocation"] * 100

        cash_ax.plot(
            data["Date"],
            cash_percentage,
            label=bot_name,
            linewidth=1.6
        )

        invested_ax.plot(
            data["Date"],
            invested_percentage,
            label=bot_name,
            linewidth=1.6
        )

    cash_ax.set_title("Cash Allocation Over Time")
    cash_ax.set_ylabel("Cash Allocation (%)")
    cash_ax.legend()
    cash_ax.grid(True, alpha=0.3)

    invested_ax.set_title("Invested Allocation Over Time")
    invested_ax.set_xlabel("Date")
    invested_ax.set_ylabel("Invested Allocation (%)")
    invested_ax.legend()
    invested_ax.grid(True, alpha=0.3)

    fig.suptitle("Portfolio Capital Allocation", fontsize=14)

    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "cash_allocation.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path



def plot_holdings_count(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot the number of active stock holdings over time for each bot.

    A holding is counted when its parsed quantity is greater than zero.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)
    fig, ax = plt.subplots(figsize=(12, 6))

    for bot_name, portfolio_data in portfolios.items():
        data = calculate_portfolio_series(portfolio_data)

        ax.plot(
            data["Date"],
            data["HoldingsCount"],
            label=bot_name,
            linewidth=1.6,
            marker=".",
            markersize=3
        )

    ax.set_title("Number of Active Holdings Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of Holdings")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()

    file_path = output_path / "holdings_count.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path



def plot_holdings_activity(portfolios, output_dir=DEFAULT_PLOT_DIR):
    """
    Plot daily holdings additions and reductions using grouped bars.

    Each bar represents the number of stock positions whose quantities
    increased or decreased on a given date.

    This measures changed positions, not individual share transactions.

    Args:
        portfolios: Dictionary mapping bot names to portfolio DataFrames.
        output_dir: Directory where the PNG chart will be saved.

    Returns:
        Path to the saved chart.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    output_path = _prepare_output_directory(output_dir)

    # Store daily activity for every bot.
    activity_data = {}

    for bot_name, portfolio_data in portfolios.items():
        changes = calculate_holdings_changes(portfolio_data)

        if changes.empty:
            continue

        changes["Date"] = pd.to_datetime(changes["Date"])

        # Count changed positions, not the number of shares.
        daily_activity = changes.assign(
            Additions=(changes["QuantityChange"] > 0).astype(int),
            Reductions=(changes["QuantityChange"] < 0).astype(int)
        ).groupby("Date")[["Additions", "Reductions"]].sum()

        activity_data[bot_name] = daily_activity

    fig, ax = plt.subplots(figsize=(14, 6))

    if activity_data:
        # Use a shared date index so all bots are compared consistently.
        all_dates = sorted(
            set().union(
                *(set(data.index) for data in activity_data.values())
            )
        )

        date_positions = range(len(all_dates))
        total_series = len(activity_data) * 2
        bar_width = 0.8 / total_series

        series_index = 0

        for bot_name, daily_activity in activity_data.items():

            aligned_data = daily_activity.reindex(
                all_dates,
                fill_value=0
            )

            for column, label_suffix in [
                ("Additions", "Additions"),
                ("Reductions", "Reductions/Exits")
            ]:
                offsets = [
                    position + (series_index - (total_series - 1) / 2)
                    * bar_width
                    for position in date_positions
                ]

                ax.bar(
                    offsets,
                    aligned_data[column].values,
                    width=bar_width,
                    label=f"{bot_name} - {label_suffix}"
                )

                series_index += 1

        # Display fewer date labels to keep the chart readable.
        tick_step = max(1, len(all_dates) // 12)

        tick_positions = list(range(0, len(all_dates), tick_step))

        ax.set_xticks(tick_positions)
        ax.set_xticklabels(
            [all_dates[position].strftime("%Y-%m-%d")
             for position in tick_positions],
            rotation=30,
            ha="right"
        )

        ax.legend()

    else:
        ax.text(
            0.5,
            0.5,
            "No holdings activity during this period",
            ha="center",
            va="center",
            transform=ax.transAxes
        )

    ax.set_title("Daily Holdings Activity")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of Changed Positions")
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

    file_path = output_path / "holdings_activity.png"
    fig.savefig(file_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return file_path

