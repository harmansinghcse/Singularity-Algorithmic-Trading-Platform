"""
Purpose:
    Calculate portfolio performance metrics from backtester output.

Input:
    A pandas DataFrame containing portfolio.csv records.

Important:
    Only POST_TRADE snapshots are used for daily performance.
    The original backtester CSV files are never modified.

Assumptions:
    - 252 trading days per year for annualisation.
    - Annual risk-free rate defaults to zero.
    - Portfolio values must be positive and finite.
"""

import math
import pandas as pd


# Required columns from the C++ backtester portfolio.csv.
REQUIRED_COLUMNS = ["Date", "Snapshot", "TotalValue"]


def _prepare_post_trade_data(portfolio_data):
    """
    Validate portfolio data and return chronological POST_TRADE records.

    Args:
        portfolio_data: DataFrame loaded from portfolio.csv.

    Returns:
        DataFrame containing one valid POST_TRADE record per date.
    """

    if not isinstance(portfolio_data, pd.DataFrame):
        raise TypeError("Portfolio data must be a pandas DataFrame.")

    missing_columns = set(REQUIRED_COLUMNS) - set(portfolio_data.columns)

    if missing_columns:
        raise ValueError(
            f"Portfolio data is missing columns: {sorted(missing_columns)}"
        )

    data = portfolio_data.copy()

    # Keep only end-of-day portfolio valuations.
    data = data[
        data["Snapshot"].astype(str).str.upper() == "POST_TRADE"
    ].copy()

    if data.empty:
        raise ValueError("No POST_TRADE snapshots found.")

    # Validate dates and portfolio values.
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["TotalValue"] = pd.to_numeric(
        data["TotalValue"], errors="coerce"
    )

    if data["Date"].isna().any():
        raise ValueError("Invalid dates found in portfolio data.")

    if data["TotalValue"].isna().any():
        raise ValueError("Invalid portfolio values found.")

    if not data["TotalValue"].map(math.isfinite).all():
        raise ValueError("Non-finite portfolio values found.")

    if (data["TotalValue"] <= 0).any():
        raise ValueError("Portfolio values must be positive.")

    # Each date must have exactly one POST_TRADE valuation.
    if data["Date"].duplicated().any():
        raise ValueError("Duplicate POST_TRADE dates found.")

    return data.sort_values("Date").reset_index(drop=True)


def calculate_daily_returns(portfolio_data):
    """
    Calculate daily percentage returns from POST_TRADE valuations.

    Formula:
        Daily Return = (Current Value / Previous Value) - 1

    Returns:
        DataFrame containing Date, TotalValue and DailyReturn.
        The first date has no daily return and is excluded.
    """

    data = _prepare_post_trade_data(portfolio_data)

    if len(data) < 2:
        raise ValueError("At least two trading days are required.")

    data["DailyReturn"] = data["TotalValue"].pct_change()

    return data.dropna(subset=["DailyReturn"]).reset_index(drop=True)


def calculate_performance_metrics(
    portfolio_data,
    risk_free_rate=0.0,
    periods_per_year=252
):
    """
    Calculate key performance and risk-adjusted return statistics.

    Args:
        portfolio_data:
            DataFrame containing portfolio.csv records.

        risk_free_rate:
            Annual risk-free rate as a decimal.
            Example: 0.05 represents 5 percent.

        periods_per_year:
            Number of trading periods used for annualisation.

    Returns:
        Dictionary containing portfolio performance statistics.
    """

    if not math.isfinite(risk_free_rate) or risk_free_rate <= -1:
        raise ValueError("Risk-free rate must be finite and greater than -1.")

    if not isinstance(periods_per_year, int) or periods_per_year <= 0:
        raise ValueError("periods_per_year must be a positive integer.")

    data = _prepare_post_trade_data(portfolio_data)

    if len(data) < 2:
        raise ValueError("At least two trading days are required.")

    daily_data = calculate_daily_returns(portfolio_data)
    daily_returns = daily_data["DailyReturn"]

    initial_value = float(data["TotalValue"].iloc[0])
    final_value = float(data["TotalValue"].iloc[-1])

    total_return = (final_value / initial_value) - 1

    # Annualise the observed return using the number of return intervals.
    return_periods = len(daily_returns)

    annualised_return = (
        (final_value / initial_value)
        ** (periods_per_year / return_periods)
    ) - 1

    # Sample standard deviation, annualised using the trading-day convention.
    daily_volatility = float(daily_returns.std(ddof=1))
    annualised_volatility = daily_volatility * math.sqrt(periods_per_year)

    # Convert annual risk-free rate into an equivalent daily rate.
    daily_risk_free_rate = (
        (1 + risk_free_rate) ** (1 / periods_per_year)
    ) - 1

    excess_returns = daily_returns - daily_risk_free_rate

    if daily_volatility == 0:
        sharpe_ratio = None
    else:
        sharpe_ratio = (
            float(excess_returns.mean())
            / daily_volatility
        ) * math.sqrt(periods_per_year)

    # Calculate drawdown relative to the running portfolio peak.
    running_peak = data["TotalValue"].cummax()
    drawdowns = (data["TotalValue"] / running_peak) - 1

    maximum_drawdown = float(drawdowns.min())

    winning_days = int((daily_returns > 0).sum())
    losing_days = int((daily_returns < 0).sum())
    unchanged_days = int((daily_returns == 0).sum())

    return {
        "start_date": data["Date"].iloc[0].strftime("%Y-%m-%d"),
        "end_date": data["Date"].iloc[-1].strftime("%Y-%m-%d"),
        "trading_days": len(data),
        "initial_value": initial_value,
        "final_value": final_value,
        "profit_loss": final_value - initial_value,
        "total_return": total_return,
        "annualised_return": annualised_return,
        "annualised_volatility": annualised_volatility,
        "sharpe_ratio": sharpe_ratio,
        "maximum_drawdown": maximum_drawdown,
        "winning_days": winning_days,
        "losing_days": losing_days,
        "unchanged_days": unchanged_days,
    }
