"""
Automated tests for the main Analyser workflow.

These tests verify:
1. Automatic discovery of arbitrary bot counts.
2. Correct loading of discovered portfolio files.
3. Permanent storage of analysis results.
4. Preservation of previous analysis runs.

All test portfolios are temporary and do not modify real backtester data.
"""

import json

import pandas as pd
import pytest

import analyser.main as analyser_main


def create_sample_bot(results_dir, bot_name, starting_capital=100000):
    """
    Create a temporary bot folder and a small valid portfolio CSV.

    Each portfolio contains three trading dates with PRE_TRADE and
    POST_TRADE snapshots, matching the C++ backtester export format.
    """
    bot_dir = results_dir / bot_name
    bot_dir.mkdir(parents=True)

    records = []

    # Slightly different portfolio values make each bot distinguishable.
    values = [
        starting_capital,
        starting_capital + 100,
        starting_capital + 50,
    ]

    for date, value in zip(
        ["2020-06-01", "2020-06-02", "2020-06-03"],
        values
    ):
        # Both snapshots are included to match the real export structure.
        for snapshot in ["PRE_TRADE", "POST_TRADE"]:
            records.append({
                "Date": date,
                "Snapshot": snapshot,
                "Cash": value,
                "TotalValue": value,
                "Holdings": "",
            })

    portfolio = pd.DataFrame(records)
    portfolio.to_csv(bot_dir / "portfolio.csv", index=False)


@pytest.mark.parametrize("bot_count", [3, 5, 10])
def test_discover_arbitrary_number_of_bots(
    tmp_path,
    monkeypatch,
    bot_count
):
    """
    Verify that discovery finds 3, 5 and 10 bots automatically.

    No changes to main.py should be required when the bot count changes.
    """
    results_dir = tmp_path / "backtester_results"
    results_dir.mkdir()

    # Create the requested number of temporary bot portfolios.
    for index in range(1, bot_count + 1):
        create_sample_bot(
            results_dir,
            f"Bot_{index}",
            starting_capital=100000 + (index * 1000)
        )

    # Redirect discovery to the temporary test directory.
    monkeypatch.setattr(
        analyser_main,
        "BACKTESTER_RESULTS_DIR",
        results_dir
    )

    portfolios = analyser_main.discover_portfolios()

    assert len(portfolios) == bot_count

    # Verify that every expected bot was discovered.
    for index in range(1, bot_count + 1):
        assert f"Bot_{index}" in portfolios


def test_analysis_runs_are_saved_separately(
    tmp_path,
    monkeypatch
):
    """
    Verify that two analysis executions create separate archives.

    The first run must remain available after the second run completes.
    """
    results_dir = tmp_path / "backtester_results"
    results_dir.mkdir()

    # Create three sample bots for the integrated workflow test.
    for index in range(1, 4):
        create_sample_bot(
            results_dir,
            f"Bot_{index}",
            starting_capital=100000 + (index * 1000)
        )

    # Store test outputs outside the real project reports directory.
    runs_dir = tmp_path / "analysis_runs"

    monkeypatch.setattr(
        analyser_main,
        "BACKTESTER_RESULTS_DIR",
        results_dir
    )

    monkeypatch.setattr(
        analyser_main,
        "RUNS_DIR",
        runs_dir
    )

    # Execute the complete analysis twice.
    analyser_main.main()
    analyser_main.main()

    run_directories = sorted(
        path for path in runs_dir.iterdir()
        if path.is_dir()
    )

    # Both executions must have their own archive.
    assert len(run_directories) == 2

    for run_dir in run_directories:
        # Check that the important permanent files exist.
        assert (run_dir / "individual_performance_reports.csv").is_file()
        assert (run_dir / "strategy_comparison.csv").is_file()
        assert (run_dir / "daily_returns.csv").is_file()
        assert (run_dir / "drawdowns.csv").is_file()
        assert (run_dir / "run_metadata.json").is_file()

        # Check that all four charts were saved.
        plots_dir = run_dir / "plots"

        expected_charts = [
            "portfolio_performance.png",
            "drawdown_comparison.png",
            "daily_returns_comparison.png",
            "strategy_comparison.png",
        ]

        for chart_name in expected_charts:
            assert (plots_dir / chart_name).is_file()

        # Verify that the archive metadata records all three bots.
        with (run_dir / "run_metadata.json").open(
            "r", encoding="utf-8"
        ) as file:
            metadata = json.load(file)

        assert metadata["number_of_bots"] == 3
        assert len(metadata["bots_analysed"]) == 3
        assert metadata["status"] == "completed"

        # Verify that the comparison report contains all three bots.
        comparison = pd.read_csv(
            run_dir / "strategy_comparison.csv"
        )

        assert len(comparison) == 3
