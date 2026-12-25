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



def create_sample_bot(results_dir, bot_name, starting_capital):
    """
    Create a temporary bot export for automated testing.

    Each sample bot receives:
        - metadata.json with a unique bot ID and strategy name.
        - portfolio.csv with PRE_TRADE and POST_TRADE snapshots.

    This mirrors the input structure exported by the C++ backtester.
    """
    bot_dir = results_dir / bot_name
    bot_dir.mkdir(parents=True, exist_ok=True)

    # Extract the numeric suffix to create a unique test bot ID.
    bot_id = int(bot_name.split("_")[-1])

    # Create metadata matching the production backtester contract.
    metadata = {
        "bot_id": bot_id,
        "bot_name": bot_name,
        "strategy": f"Test Strategy {bot_id}",
    }

    with (bot_dir / "metadata.json").open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=4)

    # Create representative portfolio snapshots.
    portfolio_data = pd.DataFrame({
        "Date": [
            "2026-01-01",
            "2026-01-01",
            "2026-01-02",
            "2026-01-02",
            "2026-01-03",
            "2026-01-03",
        ],
        "Snapshot": [
            "PRE_TRADE",
            "POST_TRADE",
            "PRE_TRADE",
            "POST_TRADE",
            "PRE_TRADE",
            "POST_TRADE",
        ],
        "Cash": [
            starting_capital,
            starting_capital,
            starting_capital,
            starting_capital + 100,
            starting_capital + 100,
            starting_capital + 200,
        ],
        "TotalValue": [
            starting_capital,
            starting_capital,
            starting_capital,
            starting_capital + 100,
            starting_capital + 100,
            starting_capital + 200,
        ],
        "Holdings": [
            "",
            "",
            "",
            "",
            "",
            "",
        ],
    })

    # Save the portfolio CSV inside the bot's directory.
    portfolio_data.to_csv(
        bot_dir / "portfolio.csv",
        index=False
    )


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
        "RESULTS_DIR",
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
        "RESULTS_DIR",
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
        assert (run_dir / "portfolio_history.csv").is_file()
        assert (run_dir / "holdings_changes.csv").is_file()

        # Check that all four charts were saved.
        plots_dir = run_dir / "plots"

        expected_charts = [
            "portfolio_performance.png",
            "drawdown_comparison.png",
            "daily_returns_comparison.png",
            "strategy_comparison.png",
            "cash_vs_invested.png",
            "cash_allocation.png",
            "holdings_count.png",
            "holdings_activity.png",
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

        # Verify that complete bot metadata is preserved in the archive.
        assert len(metadata["bot_details"]) == 3

        for bot in metadata["bot_details"]:
            assert "bot_id" in bot
            assert "bot_name" in bot
            assert "strategy" in bot

        # Verify that the expected bot strategies were archived.
        strategies = {
            bot["strategy"] for bot in metadata["bot_details"]
        }

        assert strategies == {
            "Test Strategy 1",
            "Test Strategy 2",
            "Test Strategy 3",
        }


        # Verify that the comparison report contains all three bots.
        comparison = pd.read_csv(
            run_dir / "strategy_comparison.csv"
        )

        assert len(comparison) == 3

        # Verify that daily portfolio history was saved for all bots.
        portfolio_history = pd.read_csv(
            run_dir / "portfolio_history.csv"
        )

        assert len(portfolio_history) == 9
        assert "InvestedValue" in portfolio_history.columns
        assert "CashAllocation" in portfolio_history.columns
        assert "InvestedAllocation" in portfolio_history.columns
        assert "HoldingsCount" in portfolio_history.columns

        # The sample bots have no holdings, so this report should be empty
        # but must still exist with its expected columns.
        holdings_changes = pd.read_csv(
            run_dir / "holdings_changes.csv"
        )

        assert holdings_changes.empty
        assert "Ticker" in holdings_changes.columns
        assert "QuantityChange" in holdings_changes.columns


def test_discovery_rejects_missing_metadata(tmp_path, monkeypatch):
    """
    Verify that a bot without metadata.json is rejected.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)

    # Remove metadata to simulate an incomplete bot export.
    (results_dir / "Bot_1" / "metadata.json").unlink()

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(
        FileNotFoundError,
        match="missing metadata.json"
    ):
        analyser_main.discover_portfolios()


def test_discovery_rejects_invalid_json(tmp_path, monkeypatch):
    """
    Verify that malformed metadata JSON is rejected.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)

    # Replace valid metadata with deliberately invalid JSON.
    metadata_path = results_dir / "Bot_1" / "metadata.json"
    metadata_path.write_text(
        '{"bot_id": 1, "bot_name": ',
        encoding="utf-8"
    )

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(ValueError, match="invalid metadata.json"):
        analyser_main.discover_portfolios()


def test_discovery_rejects_missing_metadata_fields(
    tmp_path,
    monkeypatch
):
    """
    Verify that all mandatory metadata fields are required.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)

    metadata_path = results_dir / "Bot_1" / "metadata.json"

    # Remove the strategy field from otherwise valid metadata.
    metadata = {
        "bot_id": 1,
        "bot_name": "Bot_1",
    }

    metadata_path.write_text(
        json.dumps(metadata),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(
        ValueError,
        match="missing fields"
    ):
        analyser_main.discover_portfolios()


def test_discovery_rejects_duplicate_bot_ids(
    tmp_path,
    monkeypatch
):
    """
    Verify that two bots cannot share the same bot ID.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)
    create_sample_bot(results_dir, "Bot_2", 200000)

    # Assign Bot_1's ID to Bot_2 to create a duplicate.
    metadata_path = results_dir / "Bot_2" / "metadata.json"

    duplicate_metadata = {
        "bot_id": 1,
        "bot_name": "Bot_2",
        "strategy": "Test Strategy 2",
    }

    metadata_path.write_text(
        json.dumps(duplicate_metadata),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(
        ValueError,
        match="Duplicate bot_id"
    ):
        analyser_main.discover_portfolios()


def test_discovery_rejects_invalid_bot_id(
    tmp_path,
    monkeypatch
):
    """
    Verify that boolean values cannot be used as bot IDs.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)

    metadata_path = results_dir / "Bot_1" / "metadata.json"

    invalid_metadata = {
        "bot_id": True,
        "bot_name": "Bot_1",
        "strategy": "Test Strategy 1",
    }

    metadata_path.write_text(
        json.dumps(invalid_metadata),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(
        ValueError,
        match="bot_id must be an integer"
    ):
        analyser_main.discover_portfolios()


def test_discovery_rejects_empty_strategy(
    tmp_path,
    monkeypatch
):
    """
    Verify that a strategy name cannot be empty.
    """
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    create_sample_bot(results_dir, "Bot_1", 100000)

    metadata_path = results_dir / "Bot_1" / "metadata.json"

    invalid_metadata = {
        "bot_id": 1,
        "bot_name": "Bot_1",
        "strategy": "   ",
    }

    metadata_path.write_text(
        json.dumps(invalid_metadata),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        analyser_main,
        "RESULTS_DIR",
        results_dir
    )

    with pytest.raises(
        ValueError,
        match="strategy must be a non-empty string"
    ):
        analyser_main.discover_portfolios()
