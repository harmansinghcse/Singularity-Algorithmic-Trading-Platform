"""
Risk analysis for portfolio backtest results.

The functions in this module use POST_TRADE portfolio values and
daily returns to measure portfolio volatility and downside risk.
"""

import math
import pandas as pd

from analyser.metrics import calculate_daily_returns


def _validate_confidence_level(confidence_level):
    """Ensure the requested VaR confidence level is between 0 and 1."""
    if not isinstance(confidence_level, (int, float)):
        raise TypeError("confidence_level must be numeric.")

    if not 0 < confidence_level < 1:
        raise ValueError("confidence_level must be between 0 and 1.")


def calculate_drawdown_series(portfolio_data):
    """
    Calculate the portfolio drawdown for each POST_TRADE date.

    Args:
        portfolio_data: DataFrame containing Date, Snapshot and TotalValue.

    Returns:
        DataFrame containing Date, TotalValue, RunningPeak and Drawdown.
        Drawdown is expressed as a negative fraction or zero.
    """
    required_columns = {"Date", "Snapshot", "TotalValue"}

    if not isinstance(portfolio_data, pd.DataFrame):
        raise TypeError("portfolio_data must be a pandas DataFrame.")

    missing_columns = required_columns - set(portfolio_data.columns)
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # Only use completed daily portfolio valuations.
    data = portfolio_data.loc[
        portfolio_data["Snapshot"] == "POST_TRADE",
        ["Date", "TotalValue"]
    ].copy()

    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["TotalValue"] = pd.to_numeric(
        data["TotalValue"], errors="coerce"
    )

    # Reject invalid values rather than silently ignoring bad records.
    if data["Date"].isna().any() or data["TotalValue"].isna().any():
        raise ValueError("Portfolio data contains invalid dates or values.")

    if not data["TotalValue"].map(math.isfinite).all():
        raise ValueError("Portfolio values must be finite.")

    if (data["TotalValue"] <= 0).any():
        raise ValueError("Portfolio values must be positive.")

    if data["Date"].duplicated().any():
        raise ValueError("Duplicate POST_TRADE dates were found.")

    data = data.sort_values("Date").reset_index(drop=True)

    if data.empty:
        raise ValueError("No POST_TRADE records were found.")

    # RunningPeak tracks the highest portfolio value reached so far.
    data["RunningPeak"] = data["TotalValue"].cummax()

    # A drawdown is the percentage decline from the running peak.
    data["Drawdown"] = (
        data["TotalValue"] / data["RunningPeak"]
    ) - 1

    return data


def calculate_risk_metrics(
    portfolio_data,
    confidence_level=0.95,
    periods_per_year=252
):
    """
    Calculate portfolio risk indicators using historical daily returns.

    Args:
        portfolio_data: Backtester portfolio DataFrame.
        confidence_level: Confidence level for historical VaR and CVaR.
        periods_per_year: Number of trading periods used for annualisation.

    Returns:
        Dictionary containing volatility, maximum drawdown,
        historical VaR and historical CVaR.

    VaR and CVaR are returned as positive loss fractions.
    For example, 0.01 represents a 1% loss.
    """
    _validate_confidence_level(confidence_level)

    if not isinstance(periods_per_year, int) or periods_per_year <= 0:
        raise ValueError("periods_per_year must be a positive integer.")

    # Reuse the validated daily-return calculation from metrics.py.
    daily_data = calculate_daily_returns(portfolio_data)
    returns = daily_data["DailyReturn"].dropna()

    if len(returns) < 2:
        raise ValueError("At least two daily returns are required.")

    if not returns.map(math.isfinite).all():
        raise ValueError("Daily returns must contain finite values.")

    # Annualised volatility measures the dispersion of daily returns.
    daily_volatility = returns.std(ddof=1)
    annualised_volatility = daily_volatility * math.sqrt(periods_per_year)

    # Calculate the largest observed decline from a previous portfolio peak.
    drawdowns = calculate_drawdown_series(portfolio_data)
    maximum_drawdown = float(drawdowns["Drawdown"].min())

    # Historical VaR uses the lower-tail return percentile.
    # Negating the percentile expresses the result as a positive loss.
    tail_probability = 1 - confidence_level
    return_threshold = returns.quantile(tail_probability)
    historical_var = max(0.0, -float(return_threshold))

    # CVaR is the average loss among observations at or below the VaR
    # return threshold. It measures the severity of the worst tail days.
    worst_returns = returns[returns <= return_threshold]
    historical_cvar = max(0.0, -float(worst_returns.mean()))

    return {
        "observations": int(len(returns)),
        "confidence_level": float(confidence_level),
        "annualised_volatility": float(annualised_volatility),
        "maximum_drawdown": maximum_drawdown,
        "historical_var": historical_var,
        "historical_cvar": historical_cvar,
    }


def calculate_drawdown_periods(portfolio_data):
    """
    Identify individual drawdown episodes and their recovery periods.

    A drawdown episode begins when portfolio value falls below its
    previous running peak. It ends when the portfolio recovers that peak.

    Args:
        portfolio_data:
            DataFrame containing Date, Snapshot and TotalValue.

    Returns:
        DataFrame with one row per drawdown episode containing:
            PeakDate
            DrawdownStartDate
            TroughDate
            RecoveryDate
            PeakValue
            TroughValue
            MaximumDrawdown
            DurationTradingDays
            RecoveryDuration

        RecoveryDate and RecoveryDuration are None for an episode
        that remains unrecovered at the end of the available data.

    DurationTradingDays counts observations strictly below the peak.
    RecoveryDuration counts periods from the peak observation to
    the recovery observation, inclusive of neither endpoint.
    """

    # Reuse the validated drawdown series.
    data = calculate_drawdown_series(portfolio_data)

    episodes = []

    # Track the currently active drawdown episode.
    active_episode = None

    # Store the index and date of the latest running peak.
    peak_index = None
    peak_date = None
    peak_value = None

    for index, row in data.iterrows():

        current_date = row["Date"]
        current_value = float(row["TotalValue"])
        current_drawdown = float(row["Drawdown"])

        # A zero drawdown means the portfolio is at its running peak.
        if current_drawdown == 0:

            # If an episode was active, the previous peak has recovered.
            if active_episode is not None:

                active_episode["RecoveryDate"] = current_date

                active_episode["RecoveryDuration"] = (
                    index - active_episode["PeakIndex"]
                )

                episodes.append(active_episode)

                active_episode = None

            # Update the latest peak information.
            peak_index = index
            peak_date = current_date
            peak_value = current_value

        else:

            # Start a new episode when the portfolio first falls
            # below its previous running peak.
            if active_episode is None:

                active_episode = {
                    "PeakDate": peak_date,
                    "DrawdownStartDate": current_date,
                    "TroughDate": current_date,
                    "PeakValue": peak_value,
                    "TroughValue": current_value,
                    "MaximumDrawdown": current_drawdown,
                    "DurationTradingDays": 0,
                    "PeakIndex": peak_index,
                    "RecoveryDate": None,
                    "RecoveryDuration": None,
                }

            # Count every observation spent below the previous peak.
            active_episode["DurationTradingDays"] += 1

            # Update the deepest point reached during this episode.
            if current_drawdown < active_episode["MaximumDrawdown"]:

                active_episode["MaximumDrawdown"] = current_drawdown
                active_episode["TroughDate"] = current_date
                active_episode["TroughValue"] = current_value

    # Preserve any drawdown that has not recovered by the final date.
    if active_episode is not None:
        episodes.append(active_episode)

    # Internal index is useful during calculations but not in the report.
    for episode in episodes:
        episode.pop("PeakIndex")

    return pd.DataFrame(episodes)


def calculate_drawdown_summary(portfolio_data):
    """
    Summarise the duration and recovery characteristics of drawdowns.

    Args:
        portfolio_data:
            DataFrame containing POST_TRADE portfolio valuations.

    Returns:
        Dictionary containing:
            drawdown_episodes:
                Total number of drawdown episodes.

            longest_drawdown_days:
                Largest number of observations spent below a peak.

            average_drawdown_days:
                Average number of observations spent below a peak.

            average_recovery_periods:
                Average number of periods from peak to recovery,
                calculated only for recovered episodes.

            unrecovered_drawdowns:
                Number of episodes still below their previous peak
                at the end of the available data.

    Notes:
        Duration counts underwater observations.
        Recovery periods count intervals from peak to recovery.
        If there are no episodes, duration statistics are zero.
        If no episode has recovered, average recovery is None.
    """

    episodes = calculate_drawdown_periods(portfolio_data)

    # Handle portfolios that never experience a drawdown.
    if episodes.empty:
        return {
            "drawdown_episodes": 0,
            "longest_drawdown_days": 0,
            "average_drawdown_days": 0.0,
            "average_recovery_periods": None,
            "unrecovered_drawdowns": 0,
        }

    # Count all drawdown episodes, including unrecovered episodes.
    drawdown_episodes = len(episodes)

    # Calculate the longest and average underwater durations.
    longest_drawdown_days = int(
        episodes["DurationTradingDays"].max()
    )

    average_drawdown_days = float(
        episodes["DurationTradingDays"].mean()
    )

    # Only recovered episodes have a measurable recovery duration.
    recovered_episodes = episodes[
        episodes["RecoveryDuration"].notna()
    ]

    if recovered_episodes.empty:
        average_recovery_periods = None
    else:
        average_recovery_periods = float(
            recovered_episodes["RecoveryDuration"].mean()
        )

    # Count episodes that remain unrecovered.
    unrecovered_drawdowns = int(
        episodes["RecoveryDate"].isna().sum()
    )

    return {
        "drawdown_episodes": drawdown_episodes,
        "longest_drawdown_days": longest_drawdown_days,
        "average_drawdown_days": average_drawdown_days,
        "average_recovery_periods": average_recovery_periods,
        "unrecovered_drawdowns": unrecovered_drawdowns,
    }
