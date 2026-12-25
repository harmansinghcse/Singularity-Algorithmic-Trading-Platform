
"""
Tests for Singularity portfolio composition analysis.

Verifies:
- Cash and invested value calculations.
- Cash and invested allocation.
- Distinct holdings count.
- Daily holdings quantity changes.
- Empty holdings handling.
- Invalid input rejection.
"""

import pandas as pd
import pytest

from analyser.portfolio_analysis import (
    calculate_portfolio_series,
    calculate_holdings_changes,
)


def create_portfolio():
    """
    Create synthetic PRE_TRADE and POST_TRADE portfolio records.

    Returns:
        DataFrame containing three trading dates.
    """

    records = [
        {
            "Date": "2026-01-01",
            "Snapshot": "PRE_TRADE",
            "Cash": 100000,
            "TotalValue": 100000,
            "Holdings": "",
        },
        {
            "Date": "2026-01-01",
            "Snapshot": "POST_TRADE",
            "Cash": 90000,
            "TotalValue": 100000,
            "Holdings": "CAMLINFINE:1",
        },
        {
            "Date": "2026-01-02",
            "Snapshot": "PRE_TRADE",
            "Cash": 90000,
            "TotalValue": 100000,
            "Holdings": "CAMLINFINE:1",
        },
        {
            "Date": "2026-01-02",
            "Snapshot": "POST_TRADE",
            "Cash": 80000,
            "TotalValue": 102000,
            "Holdings": "CAMLINFINE:1;BALRAMCHIN:2",
        },
        {
            "Date": "2026-01-03",
            "Snapshot": "PRE_TRADE",
            "Cash": 80000,
            "TotalValue": 102000,
            "Holdings": "CAMLINFINE:1;BALRAMCHIN:2",
        },
        {
            "Date": "2026-01-03",
            "Snapshot": "POST_TRADE",
            "Cash": 85000,
            "TotalValue": 103000,
            "Holdings": "BALRAMCHIN:2",
        },
    ]

    return pd.DataFrame(records)


def test_portfolio_series_uses_post_trade_only():
    """Only one completed valuation per date should be returned."""
    result = calculate_portfolio_series(create_portfolio())

    assert len(result) == 3
    assert result["Date"].is_monotonic_increasing


def test_invested_value_calculation():
    """Invested value should equal total value minus cash."""
    result = calculate_portfolio_series(create_portfolio())

    expected = [10000, 22000, 18000]

    assert result["InvestedValue"].tolist() == pytest.approx(expected)


def test_cash_allocation_calculation():
    """Verify cash allocation is expressed as a fraction."""
    result = calculate_portfolio_series(create_portfolio())

    expected = [
        90000 / 100000,
        80000 / 102000,
        85000 / 103000,
    ]

    assert result["CashAllocation"].tolist() == pytest.approx(expected)


def test_invested_allocation_calculation():
    """Verify invested allocation is expressed as a fraction."""
    result = calculate_portfolio_series(create_portfolio())

    expected = [
        10000 / 100000,
        22000 / 102000,
        18000 / 103000,
    ]

    assert result["InvestedAllocation"].tolist() == pytest.approx(expected)


def test_holdings_count():
    """Count distinct tickers with positive quantities."""
    result = calculate_portfolio_series(create_portfolio())

    assert result["HoldingsCount"].tolist() == [1, 2, 1]


def test_empty_holdings_count_is_zero():
    """An empty holdings field represents no open holdings."""
    portfolio = create_portfolio()

    portfolio.loc[
        portfolio["Snapshot"] == "POST_TRADE",
        "Holdings",
    ] = ""

    result = calculate_portfolio_series(portfolio)

    assert result["HoldingsCount"].tolist() == [0, 0, 0]


def test_holdings_quantity_changes():
    """Identify purchases and reductions in ticker quantities."""
    result = calculate_holdings_changes(create_portfolio())

    # First date: CAMLINFINE increases from zero to one.
    first_change = result.iloc[0]

    assert first_change["Date"] == pd.Timestamp("2026-01-01")
    assert first_change["Ticker"] == "CAMLINFINE"
    assert first_change["PreviousQuantity"] == pytest.approx(0)
    assert first_change["CurrentQuantity"] == pytest.approx(1)
    assert first_change["QuantityChange"] == pytest.approx(1)

    # Second date: BALRAMCHIN increases from zero to two.
    second_date_changes = result[
        result["Date"] == pd.Timestamp("2026-01-02")
    ]

    assert len(second_date_changes) == 1
    assert second_date_changes.iloc[0]["Ticker"] == "BALRAMCHIN"
    assert second_date_changes.iloc[0]["QuantityChange"] == pytest.approx(2)

    # Third date: CAMLINFINE decreases from one to zero.
    third_date_changes = result[
        result["Date"] == pd.Timestamp("2026-01-03")
    ]

    assert len(third_date_changes) == 1
    assert third_date_changes.iloc[0]["Ticker"] == "CAMLINFINE"
    assert third_date_changes.iloc[0]["QuantityChange"] == pytest.approx(-1)


def test_invalid_holdings_format_is_rejected():
    """Malformed ticker and quantity entries must not be accepted."""
    portfolio = create_portfolio()

    portfolio.loc[
        portfolio["Snapshot"] == "POST_TRADE",
        "Holdings",
    ] = "CAMLINFINE"

    with pytest.raises(ValueError):
        calculate_portfolio_series(portfolio)


def test_negative_holding_quantity_is_rejected():
    """Negative quantities are invalid under the current holdings contract."""
    portfolio = create_portfolio()

    portfolio.loc[
        portfolio["Snapshot"] == "POST_TRADE",
        "Holdings",
    ] = "CAMLINFINE:-1"

    with pytest.raises(ValueError):
        calculate_portfolio_series(portfolio)


def test_duplicate_post_trade_dates_are_rejected():
    """There must be exactly one POST_TRADE valuation per date."""
    portfolio = create_portfolio()

    duplicate = portfolio.iloc[[1]].copy()
    portfolio = pd.concat(
        [portfolio, duplicate],
        ignore_index=True,
    )

    with pytest.raises(ValueError):
        calculate_portfolio_series(portfolio)
