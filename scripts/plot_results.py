#!/usr/bin/env python3
"""Plot branch-predictor accuracy against prediction-table size."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


def load_results(csv_path: Path):
    """Load CSV rows grouped by workload and predictor."""
    results = defaultdict(lambda: defaultdict(list))

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        required = {"workload", "predictor", "table_entries", "accuracy_percent"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                "CSV must contain workload, predictor, table_entries, "
                "and accuracy_percent columns."
            )

        for row in reader:
            workload = row["workload"]
            predictor = row["predictor"]
            size = int(row["table_entries"])
            accuracy = float(row["accuracy_percent"])
            results[workload][predictor].append((size, accuracy))

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create predictor-accuracy plots from experiment results."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("results/predictor_results.csv"),
        help="experiment CSV file",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results/plots"),
        help="directory for generated plot images",
    )
    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(f"Results CSV not found: {args.input}")

    try:
        results = load_results(args.input)
    except (ValueError, OSError) as error:
        parser.error(str(error))

    if not results:
        parser.error("The results CSV contains no experiment rows.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    for workload, predictors in sorted(results.items()):
        plt.figure(figsize=(8, 5))

        for predictor, points in sorted(predictors.items()):
            points.sort(key=lambda point: point[0])
            sizes = [point[0] for point in points]
            accuracies = [point[1] for point in points]
            plt.plot(sizes, accuracies, marker="o", label=predictor)

        plt.title(f"Branch Predictor Accuracy - {workload.title()} Workload")
        plt.xlabel("Prediction table entries")
        plt.ylabel("Prediction accuracy (%)")
        plt.xticks(sorted({
            size
            for points in predictors.values()
            for size, _ in points
        }))
        plt.ylim(0, 100)
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()

        output_path = args.output_dir / f"{workload}_accuracy.png"
        plt.savefig(output_path, dpi=150)
        plt.close()
        print(f"Saved plot: {output_path}")


if __name__ == "__main__":
    main()
