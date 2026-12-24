"""
Historical Analysis Run Viewer.

Reads previously archived Analyser results without rerunning the
backtester or recalculating portfolio metrics.

Usage:
    python -m analyser.history --list
    python -m analyser.history --latest
    python -m analyser.history --run-id 20261224_183233_651674
"""

import argparse
import json
from pathlib import Path

import pandas as pd


# Resolve the archive directory relative to this module.
ANALYSER_DIR = Path(__file__).resolve().parent
RUNS_DIR = ANALYSER_DIR / "reports" / "runs"


def list_runs():
    """
    Return all valid historical run directories, newest first.

    A valid run directory must contain run_metadata.json.
    """
    if not RUNS_DIR.exists():
        return []

    run_directories = [
        path
        for path in RUNS_DIR.iterdir()
        if path.is_dir()
        and (path / "run_metadata.json").is_file()
    ]

    # Run IDs use timestamp-based names, so reverse alphabetical order
    # gives newest-first ordering.
    return sorted(
        run_directories,
        key=lambda path: path.name,
        reverse=True
    )


def load_run(run_id):
    """
    Load saved metadata and strategy comparison for a selected run.

    Args:
        run_id: Timestamp-based identifier of the archived run.

    Returns:
        Dictionary containing run metadata and comparison DataFrame.

    Raises:
        FileNotFoundError if the requested run does not exist.
        ValueError if the archive is incomplete or invalid.
    """
    # Restrict the identifier to a single folder name.
    if not run_id or Path(run_id).name != run_id:
        raise ValueError("Invalid run ID.")

    run_dir = RUNS_DIR / run_id

    if not run_dir.is_dir():
        raise FileNotFoundError(f"Analysis run not found: {run_id}")

    metadata_path = run_dir / "run_metadata.json"
    comparison_path = run_dir / "strategy_comparison.csv"

    if not metadata_path.is_file():
        raise ValueError("Run metadata file is missing.")

    if not comparison_path.is_file():
        raise ValueError("Strategy comparison report is missing.")

    # Read previously saved results from disk.
    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    comparison = pd.read_csv(comparison_path)

    return {
        "run_id": run_id,
        "run_directory": run_dir,
        "metadata": metadata,
        "comparison": comparison,
    }


def display_run(run):
    """
    Print a readable summary of a previously saved analysis run.

    The viewer only reads archived files; it does not run analysis again.
    """
    metadata = run["metadata"]
    comparison = run["comparison"]
    run_dir = run["run_directory"]

    print("\n" + "=" * 70)
    print("             SINGULARITY HISTORICAL ANALYSIS VIEWER")
    print("=" * 70)

    print(f"\nRun ID: {run['run_id']}")
    print(f"Run timestamp: {metadata.get('run_timestamp', 'Unknown')}")
    print(f"Number of bots: {metadata.get('number_of_bots', 'Unknown')}")
    print(f"Status: {metadata.get('status', 'Unknown')}")

    print("\nBOTS INCLUDED")
    print("-" * 70)

    for bot_name in metadata.get("bots_analysed", []):
        print(f"- {bot_name}")

    print("\nSAVED STRATEGY COMPARISON")
    print("-" * 70)
    print(comparison.to_string(index=False))

    print("\nARCHIVED FILES")
    print("-" * 70)

    for file_path in sorted(run_dir.rglob("*")):
        if file_path.is_file():
            print(file_path.relative_to(run_dir))

    print("\nCHART LOCATION")
    print("-" * 70)
    print(run_dir / "plots")

    print("\n" + "=" * 70)


def main():
    """Parse viewer commands and display the requested historical run."""
    parser = argparse.ArgumentParser(
        description="View previously saved Singularity analysis runs."
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List all archived analysis runs."
    )

    parser.add_argument(
        "--latest",
        action="store_true",
        help="Display the newest archived analysis run."
    )

    parser.add_argument(
        "--run-id",
        type=str,
        help="Display a specific archived analysis run."
    )

    args = parser.parse_args()

    # Require exactly one viewing operation.
    selected_actions = sum([
        args.list,
        args.latest,
        args.run_id is not None,
    ])

    if selected_actions != 1:
        parser.error("Choose exactly one of --list, --latest or --run-id.")

    if args.list:
        runs = list_runs()

        print("\nSAVED ANALYSIS RUNS")
        print("-" * 60)

        if not runs:
            print("No historical analysis runs found.")
            return

        for run_dir in runs:
            print(run_dir.name)

        print(f"\nTotal archived runs: {len(runs)}")
        return

    if args.latest:
        runs = list_runs()

        if not runs:
            print("No historical analysis runs found.")
            return

        selected_run_id = runs[0].name

    else:
        selected_run_id = args.run_id

    run = load_run(selected_run_id)
    display_run(run)


if __name__ == "__main__":
    main()
