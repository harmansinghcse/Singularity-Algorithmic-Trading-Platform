
"""
Strategy comparison module.

Combines performance and risk metrics from individual bot portfolios
into a single table for evaluating backtest strategies.

Bot identity and strategy information are obtained from the metadata
stored in each portfolio DataFrame's attrs dictionary.
"""

import pandas as pd

from analyser.metrics import calculate_performance_metrics
from analyser.risk_analysis import (
    calculate_risk_metrics,
    calculate_drawdown_summary,
)

def compare_strategies(
    portfolios,
    risk_free_rate=0.0,
    periods_per_year=252,
    confidence_level=0.95
):
    """
    Compare multiple trading bots using their portfolio histories.

    Args:
        portfolios:
            Dictionary mapping unique bot identifiers to portfolio
            DataFrames. Metadata may be stored in
            portfolio_data.attrs["bot_metadata"].

        risk_free_rate:
            Annual risk-free rate expressed as a decimal.

        periods_per_year:
            Number of trading periods per year.

        confidence_level:
            Confidence level used for historical VaR and CVaR.

    Returns:
        DataFrame containing one row per bot, with its identity,
        strategy name, performance metrics and risk metrics.

    Notes:
        If metadata is unavailable, the dictionary key is used as
        the bot name and strategy label. Bot ID is recorded as None.
    """
    if not isinstance(portfolios, dict) or not portfolios:
        raise ValueError("portfolios must be a non-empty dictionary.")

    comparison_rows = []

    # Process each bot independently so one row represents one bot.
    for bot_key, portfolio_data in portfolios.items():

        if not isinstance(bot_key, str) or not bot_key.strip():
            raise ValueError("Every bot must have a non-empty name.")

        # Retrieve metadata attached during portfolio discovery.
        metadata = portfolio_data.attrs.get("bot_metadata", {})

        bot_id = metadata.get("bot_id")
        bot_name = metadata.get("bot_name", bot_key)
        strategy_name = metadata.get("strategy", bot_key)

        # Validate display fields before creating the report row.
        if not isinstance(bot_name, str) or not bot_name.strip():
            raise ValueError(
                f"Invalid bot name for portfolio: {bot_key}"
            )

        if not isinstance(strategy_name, str) or not strategy_name.strip():
            raise ValueError(
                f"Invalid strategy name for bot: {bot_name}"
            )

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

        # Calculate drawdown duration and recovery statistics.
        drawdown_summary = calculate_drawdown_summary(portfolio_data)

        # Combine bot identity, strategy and analytical results.
        comparison_row = {
            "Bot ID": bot_id,
            "Bot Name": bot_name.strip(),
            "Strategy": strategy_name.strip(),
            **performance,
            **drawdown_summary,
            "annualised_volatility": risk["annualised_volatility"],
            "maximum_drawdown": risk["maximum_drawdown"],
            "historical_var": risk["historical_var"],
            "historical_cvar": risk["historical_cvar"],
        }

        comparison_rows.append(comparison_row)

    comparison = pd.DataFrame(comparison_rows)

    # Sort by total return while preserving original order for ties.
    comparison = comparison.sort_values(
        by="total_return",
        ascending=False,
        kind="stable"
    ).reset_index(drop=True)

    return comparison
