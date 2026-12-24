
"""
Purpose:
    Calculate portfolio performance and risk metrics from backtester output.

Input:
    A pandas DataFrame containing portfolio.csv records.

Important:
    - Only POST_TRADE snapshots are used for daily performance.
    - Original backtester CSV files are never modified.

Assumptions:
    - 252 trading periods per year by default.
    - Annual risk-free rate defaults to zero.
    - Portfolio values must be positive and finite.
    - Daily volatility uses sample standard deviation.
    - Downside deviation uses the root mean square of negative
      daily excess returns, with all return periods in the denominator.
    - Sortino uses annualised average excess return divided by
      annualised downside deviation.
    - Calmar uses annualised return divided by absolute maximum drawdown.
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
    Calculate daily and cumulative returns from POST_TRADE valuations.

    Formulas:
        Daily Return = (Current Value / Previous Value) - 1

        Cumulative Return = Product(1 + daily returns) - 1

    Returns:
        DataFrame containing Date, TotalValue, DailyReturn
        and CumulativeReturn. The first valuation is excluded
        because it has no previous valuation for comparison.
    """

    data = _prepare_post_trade_data(portfolio_data)

    if len(data) < 2:
        raise ValueError("At least two trading days are required.")

    # Calculate each day's return relative to the previous valuation.
    data["DailyReturn"] = data["TotalValue"].pct_change()

    # Compound daily returns. The first value remains NaN because
    # the first valuation has no corresponding daily return.
    data["CumulativeReturn"] = (
        (1 + data["DailyReturn"]).cumprod() - 1
    )

    return data.dropna(
        subset=["DailyReturn"]
    ).reset_index(drop=True)


def calculate_performance_metrics(
    portfolio_data,
    risk_free_rate=0.0,
    periods_per_year=252
):
    """
    Calculate portfolio performance and risk statistics.

    Args:
        portfolio_data:
            DataFrame containing portfolio.csv records.

        risk_free_rate:
            Annual risk-free rate as a decimal.
            Example: 0.05 represents 5 percent.

        periods_per_year:
            Number of trading periods used for annualisation.

    Returns:
        Dictionary containing return, volatility, drawdown,
        Sharpe, Sortino and Calmar statistics.

    Notes:
        - Annualised return uses compounded portfolio growth.
        - Sharpe uses average daily excess return divided by
          sample daily volatility, annualised by sqrt(periods).
        - Downside deviation measures negative excess returns.
        - Sortino is undefined when downside deviation is zero.
        - Calmar is undefined when maximum drawdown is zero.
    """

    # Validate the risk-free rate.
    if (
        isinstance(risk_free_rate, bool)
        or not isinstance(risk_free_rate, (int, float))
        or not math.isfinite(risk_free_rate)
        or risk_free_rate <= -1
    ):
        raise ValueError(
            "Risk-free rate must be finite and greater than -1."
        )

    # Validate annualisation periods.
    if (
        not isinstance(periods_per_year, int)
        or isinstance(periods_per_year, bool)
        or periods_per_year <= 0
    ):
        raise ValueError(
            "periods_per_year must be a positive integer."
        )

    data = _prepare_post_trade_data(portfolio_data)

    if len(data) < 2:
        raise ValueError("At least two trading days are required.")

    daily_data = calculate_daily_returns(portfolio_data)
    daily_returns = daily_data["DailyReturn"]

    initial_value = float(data["TotalValue"].iloc[0])
    final_value = float(data["TotalValue"].iloc[-1])

    # Overall portfolio return over the observed period.
    total_return = (final_value / initial_value) - 1

    # Number of actual return intervals, excluding the initial valuation.
    return_periods = len(daily_returns)

    # Annualise compounded portfolio growth.
    annualised_return = (
        (final_value / initial_value)
        ** (periods_per_year / return_periods)
    ) - 1

    # Calculate daily and annualised volatility.
    daily_volatility = float(daily_returns.std(ddof=1))

    annualised_volatility = (
        daily_volatility * math.sqrt(periods_per_year)
    )

    # Convert annual risk-free rate into an equivalent daily rate.
    daily_risk_free_rate = (
        (1 + risk_free_rate) ** (1 / periods_per_year)
    ) - 1

    # Daily excess returns are used for Sharpe and Sortino.
    excess_returns = daily_returns - daily_risk_free_rate

    # Sharpe Ratio:
    # Annualised average excess return / annualised volatility.
    if daily_volatility == 0:
        sharpe_ratio = None
    else:
        sharpe_ratio = (
            float(excess_returns.mean())
            / daily_volatility
        ) * math.sqrt(periods_per_year)

    # Downside Deviation:
    # Only negative excess returns contribute to downside risk.
    # Zero and positive excess returns contribute zero.
    negative_excess_returns = excess_returns.clip(upper=0)

    daily_downside_deviation = math.sqrt(
        float((negative_excess_returns ** 2).mean())
    )

    annualised_downside_deviation = (
        daily_downside_deviation * math.sqrt(periods_per_year)
    )

    # Sortino Ratio:
    # Annualised average excess return / annualised downside deviation.
    if daily_downside_deviation == 0:
        sortino_ratio = None
    else:
        sortino_ratio = (
            float(excess_returns.mean())
            / daily_downside_deviation
        ) * math.sqrt(periods_per_year)

    # Calculate drawdown relative to the running portfolio peak.
    running_peak = data["TotalValue"].cummax()

    drawdowns = (
        data["TotalValue"] / running_peak
    ) - 1

    maximum_drawdown = float(drawdowns.min())

    # Calmar Ratio:
    # Annualised return divided by absolute maximum drawdown.
    if maximum_drawdown == 0:
        calmar_ratio = None
    else:
        calmar_ratio = (
            annualised_return / abs(maximum_drawdown)
        )

    # Calculate daily consistency statistics.
    winning_days = int((daily_returns > 0).sum())
    losing_days = int((daily_returns < 0).sum())
    unchanged_days = int((daily_returns == 0).sum())

    best_daily_return = float(daily_returns.max())
    worst_daily_return = float(daily_returns.min())
    average_daily_return = float(daily_returns.mean())

    cumulative_return = float(
        daily_data["CumulativeReturn"].iloc[-1]
    )

    return {
        "start_date": data["Date"].iloc[0].strftime("%Y-%m-%d"),
        "end_date": data["Date"].iloc[-1].strftime("%Y-%m-%d"),

        "trading_days": len(data),
        "return_periods": return_periods,

        "initial_value": initial_value,
        "final_value": final_value,
        "profit_loss": final_value - initial_value,

        "total_return": total_return,
        "cumulative_return": cumulative_return,
        "average_daily_return": average_daily_return,
        "best_daily_return": best_daily_return,
        "worst_daily_return": worst_daily_return,

        "annualised_return": annualised_return,
        "annualised_volatility": annualised_volatility,
        "sharpe_ratio": sharpe_ratio,

        "daily_downside_deviation": daily_downside_deviation,
        "annualised_downside_deviation": annualised_downside_deviation,
        "sortino_ratio": sortino_ratio,

        "maximum_drawdown": maximum_drawdown,
        "calmar_ratio": calmar_ratio,

        "winning_days": winning_days,
        "losing_days": losing_days,
        "unchanged_days": unchanged_days,
    }
