"""
Automated tests for the historical analysis viewer.

Tests cover:
- Listing archived analysis runs.
- Loading a selected run.
- Handling missing run IDs.
- Rejecting invalid run IDs.
"""

import json

import pandas as pd
import pytest

from analyser import history


def create_archived_run(runs_dir, run_id, bot_names):
    """
    Create a minimal archived analysis run for testing.

    The temporary archive follows the same file structure as a real run.
    """
    run_dir = runs_dir / run_id
    run_dir.mkdir(parents=True)

    metadata = {
        "run_timestamp": run_id,
        "number_of_bots": len(bot_names),
        "bots_analysed": bot_names,
        "status": "completed",
    }

    with (run_dir / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file)

    # Create a small comparison report that the viewer can read.
    comparison = pd.DataFrame({
        "Strategy": bot_names,
        "total_return": [0.01] * len(bot_names),
    })

    comparison.to_csv(
        run_dir / "strategy_comparison.csv",
        index=False
    )

    return run_dir


def test_list_runs_returns_newest_first(tmp_path, monkeypatch):
    """Verify that archived runs are listed newest first."""
    runs_dir = tmp_path / "runs"

    create_archived_run(
        runs_dir,
        "20261224_100000_000000",
        ["Bot_1"]
    )

    create_archived_run(
        runs_dir,
        "20261224_120000_000000",
        ["Bot_1", "Bot_2"]
    )

    monkeypatch.setattr(history, "RUNS_DIR", runs_dir)

    runs = history.list_runs()

    assert len(runs) == 2
    assert runs[0].name == "20261224_120000_000000"
    assert runs[1].name == "20261224_100000_000000"


def test_load_run_reads_saved_results(tmp_path, monkeypatch):
    """Verify that metadata and comparison CSV load correctly."""
    runs_dir = tmp_path / "runs"

    create_archived_run(
        runs_dir,
        "20261224_120000_000000",
        ["Bot_1", "Bot_2", "Bot_3"]
    )

    monkeypatch.setattr(history, "RUNS_DIR", runs_dir)

    result = history.load_run("20261224_120000_000000")

    assert result["metadata"]["number_of_bots"] == 3
    assert len(result["comparison"]) == 3
    assert result["comparison"]["Strategy"].tolist() == [
        "Bot_1", "Bot_2", "Bot_3"
    ]


def test_load_run_rejects_missing_run(tmp_path, monkeypatch):
    """Verify that a nonexistent run produces FileNotFoundError."""
    runs_dir = tmp_path / "runs"
    runs_dir.mkdir()

    monkeypatch.setattr(history, "RUNS_DIR", runs_dir)

    with pytest.raises(FileNotFoundError):
        history.load_run("nonexistent_run")


def test_load_run_rejects_invalid_run_id(tmp_path, monkeypatch):
    """Verify that path traversal identifiers are rejected."""
    runs_dir = tmp_path / "runs"
    runs_dir.mkdir()

    monkeypatch.setattr(history, "RUNS_DIR", runs_dir)

    with pytest.raises(ValueError):
        history.load_run("../outside_directory")


def test_load_run_rejects_incomplete_archive(tmp_path, monkeypatch):
    """Verify that an archive without its comparison report is rejected."""
    runs_dir = tmp_path / "runs"

    run_dir = runs_dir / "incomplete_run"
    run_dir.mkdir(parents=True)

    with (run_dir / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump({"status": "completed"}, file)

    monkeypatch.setattr(history, "RUNS_DIR", runs_dir)

    with pytest.raises(ValueError, match="comparison report is missing"):
        history.load_run("incomplete_run")
