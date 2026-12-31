#!/usr/bin/env python3
"""Generate deterministic branch-prediction traces for cpu-sim."""

import argparse
import random
from pathlib import Path


def write_trace(path: Path, records: list[tuple[int, str]]) -> None:
    with path.open("w", encoding="utf-8") as trace:
        for pc, outcome in records:
            trace.write(f"0x{pc:08X} {outcome}\n")


def make_loop(count: int) -> list[tuple[int, str]]:
    pc = 0x1000
    return [(pc, "T" if i % 100 != 99 else "N") for i in range(count)]


def make_random(count: int, rng: random.Random) -> list[tuple[int, str]]:
    pcs = [0x2000, 0x2004, 0x2008, 0x200C]
    return [
        (pcs[i % len(pcs)], "T" if rng.getrandbits(1) else "N")
        for i in range(count)
    ]


def make_mixed(count: int, rng: random.Random) -> list[tuple[int, str]]:
    pcs = [0x3000, 0x3004, 0x3008, 0x300C]
    records = []

    for i in range(count):
        pc = pcs[i % len(pcs)]
        occurrence = i // len(pcs)

        if pc == 0x3000:
            outcome = "T" if occurrence % 10 != 9 else "N"
        elif pc == 0x3004:
            outcome = "T" if occurrence % 2 == 0 else "N"
        elif pc == 0x3008:
            outcome = "T" if rng.getrandbits(1) else "N"
        else:
            outcome = "N" if occurrence % 5 != 4 else "T"

        records.append((pc, outcome))

    return records


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate loop, random, and mixed branch traces."
    )
    parser.add_argument(
        "--count", type=int, default=10000,
        help="number of branch records per trace (default: 10000)"
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="random seed for reproducible traces (default: 42)"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("traces/generated"),
        help="directory for generated traces (default: traces/generated)"
    )
    args = parser.parse_args()

    if args.count <= 0:
        parser.error("--count must be greater than zero")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    workloads = {
        "loop.trace": make_loop(args.count),
        "random.trace": make_random(args.count, rng),
        "mixed.trace": make_mixed(args.count, rng),
    }

    for filename, records in workloads.items():
        path = args.output_dir / filename
        write_trace(path, records)
        print(f"Wrote {len(records)} branches to {path}")


if __name__ == "__main__":
    main()
