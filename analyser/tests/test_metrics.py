
"""
Tests for Singularity Analyser performance metrics.

These tests use small synthetic portfolio datasets to verify:
- POST_TRADE daily returns
- Cumulative compounded returns
- Performance and annualisation calculations
- Zero-volatility behaviour
- Invalid input handling

The expected values are calculated independently from the input data.
"""

import math

import pandas as pd
import pytest

from analyser.metrics import (
    calculate_daily_returns,
    calculate_performance_metrics,
)


def create_portfolio(values):
    """
    Build a synthetic portfolio with PRE_TRADE and POST_TRADE snapshots.

    Args:
        values: Total portfolio values, one value per trading date.

    Returns:
        DataFrame containing the required portfolio columns.
    """
    records = []

    dates = pd.date_range("2026-01-01", periods=len(values), freq="D")

    for date, value in zip(dates, values):
        # Both snapshots are included to verify that only POST_TRADE
        # valuations are used for daily performance calculations.
        records.append({
            "Date": date,
            "Snapshot": "PRE_TRADE",
            "TotalValue": value,
            "Cash": value,
            "Holdings": "{}",
        })

        records.append({
            "Date": date,
            "Snapshot": "POST_TRADE",
            "TotalValue": value,
            "Cash": value,
            "Holdings": "{}",
        })

    return pd.DataFrame(records)


def test_calculate_daily_returns():
    """Verify daily percentage returns from consecutive POST_TRADE values."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_daily_returns(portfolio)

    expected_returns = [0.10, -0.10, 0.04]

    assert len(result) == 3
    assert result["DailyReturn"].tolist() == pytest.approx(expected_returns)


def test_calculate_cumulative_returns():
    """Verify returns are compounded rather than simply added."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_daily_returns(portfolio)

    # (1.10 * 0.90 * 1.04) - 1 = 0.0296
    assert result["CumulativeReturn"].iloc[-1] == pytest.approx(0.0296)


def test_daily_returns_exclude_first_observation():
    """The first valuation has no previous day for comparison."""
    portfolio = create_portfolio([100, 105, 110])

    result = calculate_daily_returns(portfolio)

    assert len(result) == 2
    assert result["Date"].iloc[0] == pd.Timestamp("2026-01-02")


def test_performance_metrics_return_periods():
    """Verify observations and return intervals are counted separately."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(portfolio)

    assert result["trading_days"] == 4
    assert result["return_periods"] == 3


def test_performance_metrics_basic_returns():
    """Verify initial value, final value, profit and total return."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(portfolio)

    assert result["initial_value"] == pytest.approx(100)
    assert result["final_value"] == pytest.approx(102.96)
    assert result["profit_loss"] == pytest.approx(2.96)
    assert result["total_return"] == pytest.approx(0.0296)
    assert result["cumulative_return"] == pytest.approx(0.0296)


def test_average_best_and_worst_daily_returns():
    """Verify summary statistics from the daily return series."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(portfolio)

    expected_returns = [0.10, -0.10, 0.04]

    assert result["average_daily_return"] == pytest.approx(
        sum(expected_returns) / len(expected_returns)
    )
    assert result["best_daily_return"] == pytest.approx(0.10)
    assert result["worst_daily_return"] == pytest.approx(-0.10)


def test_annualised_return():
    """Verify annualised return uses the number of return intervals."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(
        portfolio,
        periods_per_year=252,
    )

    expected = (102.96 / 100) ** (252 / 3) - 1

    assert result["annualised_return"] == pytest.approx(expected)


def test_zero_volatility_returns_none_sharpe():
    """A constant portfolio has zero volatility and undefined Sharpe ratio."""
    portfolio = create_portfolio([100, 100, 100, 100])

    result = calculate_performance_metrics(portfolio)

    assert result["annualised_volatility"] == pytest.approx(0)
    assert result["sharpe_ratio"] is None
    assert result["annualised_return"] == pytest.approx(0)
    assert result["maximum_drawdown"] == pytest.approx(0)


def test_invalid_periods_per_year_is_rejected():
    """Annualisation periods must be a positive integer, not a boolean."""
    portfolio = create_portfolio([100, 105, 110])

    with pytest.raises(ValueError):
        calculate_performance_metrics(portfolio, periods_per_year=0)

    with pytest.raises(ValueError):
        calculate_performance_metrics(portfolio, periods_per_year=True)


def test_single_observation_is_rejected_for_daily_returns():
    """At least two POST_TRADE valuations are needed to calculate returns."""
    portfolio = create_portfolio([100])

    with pytest.raises(ValueError):
        calculate_daily_returns(portfolio)


def test_non_positive_portfolio_value_is_rejected():
    """Portfolio values must be positive for percentage-return calculations."""
    portfolio = create_portfolio([100, 0, 110])

    with pytest.raises(ValueError):
        calculate_daily_returns(portfolio)


def test_downside_deviation_calculation():
    """Verify downside deviation using negative daily excess returns."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(
        portfolio,
        risk_free_rate=0.0,
        periods_per_year=252,
    )

    # Daily returns: 10%, -10%, 4%.
    # Only -10% contributes to downside deviation.
    expected_daily_downside = math.sqrt(
        (0.0 ** 2 + (-0.10) ** 2 + 0.0 ** 2) / 3
    )

    expected_annual_downside = (
        expected_daily_downside * math.sqrt(252)
    )

    assert result["daily_downside_deviation"] == pytest.approx(
        expected_daily_downside
    )
    assert result["annualised_downside_deviation"] == pytest.approx(
        expected_annual_downside
    )


def test_sortino_ratio_calculation():
    """Verify Sortino ratio using average excess return and downside risk."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(
        portfolio,
        risk_free_rate=0.0,
        periods_per_year=252,
    )

    daily_returns = [0.10, -0.10, 0.04]
    average_return = sum(daily_returns) / 3

    downside_deviation = math.sqrt(
        (0.10 ** 2) / 3
    )

    expected_sortino = (
        average_return / downside_deviation
    ) * math.sqrt(252)

    assert result["sortino_ratio"] == pytest.approx(expected_sortino)


def test_sortino_is_none_without_downside():
    """Sortino is undefined when there are no negative excess returns."""
    portfolio = create_portfolio([100, 105, 110, 115])

    result = calculate_performance_metrics(portfolio)

    assert result["daily_downside_deviation"] == pytest.approx(0)
    assert result["annualised_downside_deviation"] == pytest.approx(0)
    assert result["sortino_ratio"] is None


def test_calmar_ratio_calculation():
    """Verify Calmar ratio against annualised return and maximum drawdown."""
    portfolio = create_portfolio([100, 110, 99, 102.96])

    result = calculate_performance_metrics(
        portfolio,
        periods_per_year=252,
    )

    expected_annualised_return = (
        (102.96 / 100) ** (252 / 3)
    ) - 1

    expected_maximum_drawdown = (
        99 / 110
    ) - 1

    expected_calmar = (
        expected_annualised_return
        / abs(expected_maximum_drawdown)
    )

    assert result["maximum_drawdown"] == pytest.approx(
        expected_maximum_drawdown
    )
    assert result["calmar_ratio"] == pytest.approx(expected_calmar)


def test_calmar_is_none_without_drawdown():
    """Calmar is undefined when the portfolio never falls below its peak."""
    portfolio = create_portfolio([100, 105, 110, 115])

    result = calculate_performance_metrics(portfolio)

    assert result["maximum_drawdown"] == pytest.approx(0)
    assert result["calmar_ratio"] is None


def test_risk_free_rate_changes_excess_return_metrics():
    """A higher risk-free rate should reduce excess-return metrics."""
    portfolio = create_portfolio([100, 105, 102, 108])

    zero_rate = calculate_performance_metrics(
        portfolio,
        risk_free_rate=0.0,
    )

    higher_rate = calculate_performance_metrics(
        portfolio,
        risk_free_rate=0.05,
    )

    assert higher_rate["sharpe_ratio"] < zero_rate["sharpe_ratio"]
    assert higher_rate["sortino_ratio"] < zero_rate["sortino_ratio"]


def test_drawdown_periods_identifies_recovery():
    """
    Verify that a drawdown episode records its peak, trough and recovery.
    """
    from analyser.risk_analysis import calculate_drawdown_periods

    portfolio = create_portfolio([100, 110, 105, 99, 110, 115])

    result = calculate_drawdown_periods(portfolio)

    assert len(result) == 1

    episode = result.iloc[0]

    assert episode["PeakDate"] == pd.Timestamp("2026-01-02")
    assert episode["DrawdownStartDate"] == pd.Timestamp("2026-01-03")
    assert episode["TroughDate"] == pd.Timestamp("2026-01-04")
    assert episode["RecoveryDate"] == pd.Timestamp("2026-01-05")

    assert episode["PeakValue"] == pytest.approx(110)
    assert episode["TroughValue"] == pytest.approx(99)
    assert episode["MaximumDrawdown"] == pytest.approx((99 / 110) - 1)

    assert episode["DurationTradingDays"] == 2
    assert episode["RecoveryDuration"] == 3


def test_unrecovered_drawdown_is_preserved():
    """Verify that an ongoing drawdown has no recovery date."""
    from analyser.risk_analysis import calculate_drawdown_periods

    portfolio = create_portfolio([100, 110, 105, 99, 102])

    result = calculate_drawdown_periods(portfolio)

    assert len(result) == 1

    episode = result.iloc[0]

    assert pd.isna(episode["RecoveryDate"])
    assert episode["RecoveryDuration"] is None
    assert episode["DurationTradingDays"] == 3


def test_multiple_drawdown_episodes():
    """Verify that separate recovered drawdowns are counted independently."""
    from analyser.risk_analysis import calculate_drawdown_periods

    portfolio = create_portfolio([
        100, 110, 105, 110, 115, 108, 115
    ])

    result = calculate_drawdown_periods(portfolio)

    assert len(result) == 2

    assert result.iloc[0]["DurationTradingDays"] == 1
    assert result.iloc[1]["DurationTradingDays"] == 1


def test_no_drawdown_returns_empty_dataframe():
    """An always-rising portfolio has no drawdown episodes."""
    from analyser.risk_analysis import calculate_drawdown_periods

    portfolio = create_portfolio([100, 105, 110, 115])

    result = calculate_drawdown_periods(portfolio)

    assert result.empty


def test_drawdown_summary_statistics():
    """Verify summary statistics for recovered drawdown episodes."""
    from analyser.risk_analysis import calculate_drawdown_summary

    portfolio = create_portfolio([
        100, 110, 105, 110, 115, 108, 115
    ])

    result = calculate_drawdown_summary(portfolio)

    assert result["drawdown_episodes"] == 2
    assert result["longest_drawdown_days"] == 1
    assert result["average_drawdown_days"] == pytest.approx(1.0)
    assert result["average_recovery_periods"] == pytest.approx(2.0)
    assert result["unrecovered_drawdowns"] == 0


def test_drawdown_summary_with_unrecovered_episode():
    """Verify unrecovered episodes are counted separately."""
    from analyser.risk_analysis import calculate_drawdown_summary

    portfolio = create_portfolio([100, 110, 105, 99, 102])

    result = calculate_drawdown_summary(portfolio)

    assert result["drawdown_episodes"] == 1
    assert result["longest_drawdown_days"] == 3
    assert result["average_drawdown_days"] == pytest.approx(3.0)
    assert result["average_recovery_periods"] is None
    assert result["unrecovered_drawdowns"] == 1


def test_drawdown_summary_without_drawdowns():
    """Verify zero drawdown statistics for an always-rising portfolio."""
    from analyser.risk_analysis import calculate_drawdown_summary

    portfolio = create_portfolio([100, 105, 110, 115])

    result = calculate_drawdown_summary(portfolio)

    assert result["drawdown_episodes"] == 0
    assert result["longest_drawdown_days"] == 0
    assert result["average_drawdown_days"] == 0.0
    assert result["average_recovery_periods"] is None
    assert result["unrecovered_drawdowns"] == 0
