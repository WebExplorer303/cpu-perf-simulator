#!/usr/bin/env python3
"""Run branch-predictor experiments and save the results as CSV."""

import argparse
import csv
import re
import subprocess
from pathlib import Path


TABLE_SIZES = [8, 16, 32, 64, 128, 256]
PREDICTORS = ["bimodal", "gshare"]
WORKLOADS = ["loop", "random", "mixed"]


def read_metric(output: str, label: str) -> str:
    """Return the value printed after a metric label."""
    match = re.search(rf"^{re.escape(label)}:\\s*(.+)$", output, re.MULTILINE)
    if not match:
        raise ValueError(f"Could not find '{label}' in simulator output")
    return match.group(1).strip().rstrip("%")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run predictor experiments across workloads and table sizes."
    )
    parser.add_argument(
        "--binary",
        type=Path,
        default=Path("cpu-sim.exe"),
        help="path to the compiled simulator (default: cpu-sim.exe)",
    )
    parser.add_argument(
        "--trace-dir",
        type=Path,
        default=Path("traces/generated"),
        help="directory containing generated traces",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/predictor_results.csv"),
        help="CSV output path",
    )
    args = parser.parse_args()

    binary = args.binary.resolve()
    if not binary.is_file():
        parser.error(f"Simulator binary not found: {binary}")

    rows = []

    for workload in WORKLOADS:
        trace = args.trace_dir / f"{workload}.trace"
        if not trace.is_file():
            parser.error(f"Trace not found: {trace}")

        for predictor in PREDICTORS:
            for size in TABLE_SIZES:
                command = [str(binary), "predict", str(trace), predictor, str(size)]
                completed = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                output = completed.stdout

                rows.append({
                    "workload": workload,
                    "predictor": predictor,
                    "table_entries": size,
                    "branches": read_metric(output, "Branches"),
                    "correct": read_metric(output, "Correct"),
                    "mispredictions": read_metric(output, "Mispredictions"),
                    "accuracy_percent": read_metric(output, "Accuracy"),
                    "mispredictions_per_1k": read_metric(
                        output, "Mispredictions per 1K branches"
                    ),
                })

                print(f"Finished: {workload}, {predictor}, {size} entries")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "workload",
        "predictor",
        "table_entries",
        "branches",
        "correct",
        "mispredictions",
        "accuracy_percent",
        "mispredictions_per_1k",
    ]

    with args.output.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} experiment results to {args.output}")


if __name__ == "__main__":
    main()
