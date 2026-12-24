"""
Strategy comparison module.

Combines performance and risk metrics from individual bot portfolios
into a single table for evaluating backtest strategies.
"""

import pandas as pd

from analyser.metrics import calculate_performance_metrics
from analyser.risk_analysis import calculate_risk_metrics


def compare_strategies(
    portfolios,
    risk_free_rate=0.0,
    periods_per_year=252,
    confidence_level=0.95
):
    """
    Compare multiple trading strategies using their portfolio histories.

    Args:
        portfolios: Dictionary mapping strategy names to portfolio DataFrames.
        risk_free_rate: Annual risk-free rate as a decimal.
        periods_per_year: Number of trading periods per year.
        confidence_level: Confidence level used for historical VaR and CVaR.

    Returns:
        DataFrame with one row per strategy and performance/risk metrics.

    Example:
        {
            "Bot 1": bot1_dataframe,
            "Bot 2": bot2_dataframe
        }
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    comparison_rows = []

    # Process each strategy independently so one row represents one bot.
    for strategy_name, portfolio_data in portfolios.items():

        if not isinstance(strategy_name, str) or not strategy_name.strip():
            raise ValueError("Every strategy must have a non-empty name.")

        # Calculate the standard performance indicators.
        performance = calculate_performance_metrics(
            portfolio_data,
            risk_free_rate=risk_free_rate,
            periods_per_year=periods_per_year
        )

        # Calculate additional downside-risk indicators.
        risk = calculate_risk_metrics(
            portfolio_data,
            confidence_level=confidence_level,
            periods_per_year=periods_per_year
        )

        # Combine both dictionaries into one comparison row.
        comparison_row = {
            "Strategy": strategy_name,
            **performance,
            "annualised_volatility": risk["annualised_volatility"],
            "maximum_drawdown": risk["maximum_drawdown"],
            "historical_var": risk["historical_var"],
            "historical_cvar": risk["historical_cvar"],
        }

        comparison_rows.append(comparison_row)

    comparison = pd.DataFrame(comparison_rows)

    # Highest total return appears first. Stable sorting preserves the
    # original order when two strategies have identical total returns.
    comparison = comparison.sort_values(
        by="total_return",
        ascending=False,
        kind="stable"
    ).reset_index(drop=True)

    return comparison
