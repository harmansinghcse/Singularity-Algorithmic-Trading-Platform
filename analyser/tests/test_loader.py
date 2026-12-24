"""
Purpose:
    Automated tests for the Analyser market-data loader.

Responsibilities:
    1. Test master calendar validation.
    2. Test stock CSV loading and validation.
    3. Test missing numerical observation detection.
    4. Test consecutive missing-period identification.
    5. Test data-quality report generation.

Important:
    All test files are created inside temporary directories.
    The original project market data is never modified.
"""

import pandas as pd
import pytest

from analyser import loader


# ---------------------------------------------------------
# 1. TEST MASTER TRADING CALENDAR
# ---------------------------------------------------------

def test_load_market_calendar_valid_data(tmp_path, monkeypatch):
    """Verify that valid calendar dates are loaded chronologically."""

    calendar_file = tmp_path / "dates.csv"

    pd.DataFrame({
        "date": ["2020-01-02", "2020-01-01"]
    }).to_csv(calendar_file, index=False)

    monkeypatch.setattr(loader, "DATES_FILE", calendar_file)

    dates = loader.load_market_calendar()

    assert len(dates) == 2
    assert dates.iloc[0] == pd.Timestamp("2020-01-01")


def test_load_market_calendar_rejects_duplicate_dates(
    tmp_path, monkeypatch
):
    """Verify that duplicate trading dates are rejected."""

    calendar_file = tmp_path / "dates.csv"

    pd.DataFrame({
        "date": ["2020-01-01", "2020-01-01"]
    }).to_csv(calendar_file, index=False)

    monkeypatch.setattr(loader, "DATES_FILE", calendar_file)

    with pytest.raises(ValueError, match="Duplicate"):
        loader.load_market_calendar()


# ---------------------------------------------------------
# 2. TEST STOCK DATA LOADING
# ---------------------------------------------------------

def test_load_market_data_valid_stock(tmp_path, monkeypatch):
    """Verify that a valid stock CSV is loaded correctly."""

    stock_dir = tmp_path / "selected_stocks"
    stock_dir.mkdir()

    stock_file = stock_dir / "TESTSTOCK.csv"

    pd.DataFrame({
        "date": ["2020-01-01", "2020-01-02"],
        "symbol": ["TESTSTOCK", "TESTSTOCK"],
        "open": [100, 102],
        "high": [105, 107],
        "low": [98, 101],
        "close": [103, 106],
        "volume": [1000, 1200],
    }).to_csv(stock_file, index=False)

    monkeypatch.setattr(loader, "STOCK_DIR", stock_dir)

    market_data = loader.load_market_data()

    assert len(market_data) == 2
    assert market_data["symbol"].unique().tolist() == ["TESTSTOCK"]
    assert market_data["close"].iloc[0] == 103


def test_load_market_data_rejects_duplicate_dates(
    tmp_path, monkeypatch
):
    """Verify that duplicate dates in a stock file are rejected."""

    stock_dir = tmp_path / "selected_stocks"
    stock_dir.mkdir()

    stock_file = stock_dir / "TESTSTOCK.csv"

    pd.DataFrame({
        "date": ["2020-01-01", "2020-01-01"],
        "symbol": ["TESTSTOCK", "TESTSTOCK"],
        "open": [100, 101],
        "high": [105, 106],
        "low": [98, 99],
        "close": [103, 104],
        "volume": [1000, 1100],
    }).to_csv(stock_file, index=False)

    monkeypatch.setattr(loader, "STOCK_DIR", stock_dir)

    with pytest.raises(ValueError, match="Duplicate dates"):
        loader.load_market_data()


# ---------------------------------------------------------
# 3. TEST MARKET DATA VALIDATION
# ---------------------------------------------------------

def test_validate_market_data_detects_missing_values():
    """Verify that missing numerical values are counted correctly."""

    market_data = pd.DataFrame({
        "date": pd.to_datetime([
            "2020-01-01",
            "2020-01-02",
        ]),
        "symbol": ["TESTSTOCK", "TESTSTOCK"],
        "open": [100, None],
        "high": [105, None],
        "low": [98, None],
        "close": [103, None],
        "volume": [1000, None],
    })

    trading_dates = pd.Series(pd.to_datetime([
        "2020-01-01",
        "2020-01-02",
    ]))

    report = loader.validate_market_data(
        market_data,
        trading_dates
    )

    assert report.iloc[0]["rows_with_missing_values"] == 1
    assert report.iloc[0]["missing_close"] == 1
    assert report.iloc[0]["missing_dates"] == 0


# ---------------------------------------------------------
# 4. TEST MISSING-PERIOD IDENTIFICATION
# ---------------------------------------------------------

def test_identify_missing_periods():
    """Verify that consecutive missing observations form one period."""

    market_data = pd.DataFrame({
        "date": pd.to_datetime([
            "2020-01-01",
            "2020-01-02",
            "2020-01-03",
            "2020-01-06",
        ]),
        "symbol": ["TESTSTOCK"] * 4,
        "open": [100, None, None, 106],
        "high": [105, None, None, 107],
        "low": [98, None, None, 101],
        "close": [103, None, None, 106],
        "volume": [1000, None, None, 1200],
    })

    periods = loader.identify_missing_periods(market_data)

    assert len(periods) == 1
    assert periods.iloc[0]["missing_records"] == 2
    assert periods.iloc[0]["symbol"] == "TESTSTOCK"


# ---------------------------------------------------------
# 5. TEST REPORT GENERATION
# ---------------------------------------------------------

def test_save_data_quality_reports(tmp_path, monkeypatch):
    """Verify that both data-quality reports are created."""

    monkeypatch.setattr(
        loader,
        "__file__",
        str(tmp_path / "loader.py")
    )

    validation = pd.DataFrame({
        "symbol": ["TESTSTOCK"],
        "rows_with_missing_values": [1],
    })

    periods = pd.DataFrame({
        "symbol": ["TESTSTOCK"],
        "missing_records": [1],
    })

    loader.save_data_quality_reports(validation, periods)

    reports_dir = tmp_path / "reports"

    assert (reports_dir / "data_quality_report.csv").exists()
    assert (reports_dir / "missing_data_periods.csv").exists()
