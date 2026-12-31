# CPU Performance Simulator

A lightweight C++17 trace-driven simulator for exploring cache behaviour and branch-prediction accuracy.

## Features

### Cache simulator
- Configurable set-associative cache.
- Least Recently Used (LRU) replacement within each set.
- Read and write access traces.
- Reports total accesses, hits, misses, hit rate, and miss rate.

### Branch predictor
- Bimodal and gshare prediction modes.
- Configurable prediction table size.
- Two-bit saturating counters, initialized to weakly not taken.
- Uses branch program-counter (PC) addresses for table indexing.
- Reports total branches, correct predictions, mispredictions, prediction accuracy, and mispredictions per 1,000 branches.

## Project structure

```text
cpu-perf-simulator/
├── src/
│   └── main.cpp
├── scripts/
│   ├── generate_traces.py
│   ├── run_experiments.py
│   └── plot_results.py
├── traces/
│   ├── branches.trace
│   ├── branch_trace.txt
│   ├── branch_trace_compare.txt
│   ├── memory.trace
│   └── cache_trace.txt
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- A C++17-compatible compiler, such as GCC or Clang.
- Python 3.9 or later for generating traces and running experiments.
- Matplotlib for plotting experiment results (`pip install -r requirements.txt`).

## Build

From the project root:

```bash
g++ -std=c++17 -O2 -Wall -Wextra -pedantic src/main.cpp -o cpu-sim
```

On Windows PowerShell, run the compiled program as `.\cpu-sim.exe`. On Linux or macOS, run it as `./cpu-sim`.

## Usage

### Cache simulation

```bash
./cpu-sim cache traces/memory.trace 64 2 16
```

Arguments:

```text
cache <trace_file> <capacity_bytes> <ways> <block_bytes>
```

- `trace_file`: path to the memory-access trace.
- `capacity_bytes`: total cache capacity in bytes.
- `ways`: number of ways per set.
- `block_bytes`: size of each cache block in bytes.

The capacity must be divisible by `ways * block_bytes`.

Each memory trace record contains an operation and an address:

```text
R 0x1000
W 4096
```

Use `R` for a read and `W` for a write. Addresses can be decimal or hexadecimal (prefixed with `0x`).

### Branch prediction

Bimodal:

```bash
./cpu-sim predict traces/branches.trace bimodal 64
```

Gshare:

```bash
./cpu-sim predict traces/branches.trace gshare 64
```

Arguments:

```text
predict <trace_file> <bimodal|gshare> <table_entries>
```

- `trace_file`: path to the branch trace.
- `bimodal|gshare`: predictor mode.
- `table_entries`: number of prediction counters; must be a power of two and at least 2.

Each branch trace record contains a PC address followed by its actual outcome:

```text
0x1000 T
0x1004 N
0x1008 T
```

Use `T` for taken and `N` for not taken. Lowercase `t` and `n` are also accepted. Addresses can be decimal or hexadecimal.

### Generate larger branch traces

Run the Python generator from the project root:

```bash
python scripts/generate_traces.py
```

It creates three deterministic traces, each containing 10,000 branch records, in `traces/generated/`:

- `loop.trace`: one repeatedly executed branch that is taken 99 times and not taken once.
- `random.trace`: four branch PCs with random outcomes.
- `mixed.trace`: four PCs with mostly-taken, alternating, random, and mostly-not-taken patterns.

You can change the number of records and random seed:

```bash
python scripts/generate_traces.py --count 50000 --seed 7
```

For example, run both predictor types on a generated trace:

```bash
./cpu-sim predict traces/generated/mixed.trace bimodal 64
./cpu-sim predict traces/generated/mixed.trace gshare 64
```

Generated traces are reproducible for the same count and seed and are ignored by Git so they do not clutter the repository.


### Run predictor experiments and plot results

Install the Python plotting dependency:

```bash
python -m pip install -r requirements.txt
```

After generating the branch traces and building the C++ simulator, run all predictor experiments:

```bash
python scripts/run_experiments.py
```

The experiment runner tests the loop, random, and mixed workloads with both predictors and table sizes 8, 16, 32, 64, 128, and 256. It saves the collected metrics to `results/predictor_results.csv`.

Generate one accuracy-versus-table-size graph for each workload:

```bash
python scripts/plot_results.py
```

The graphs are saved as PNG files in `results/plots/`. You can change the input CSV or output directory with `--input` and `--output-dir`.

## Predictor indexing

The predictor uses the PC shifted right by two bits, which removes the two low alignment bits from a typical 4-byte-aligned instruction address.

- **Bimodal:** index = `(PC >> 2) & (table_entries - 1)`.
- **Gshare:** index = `((PC >> 2) XOR global_history) & (table_entries - 1)`.

Both predictors use two-bit saturating counters. Gshare updates its global history register after each branch outcome. The history width matches the number of index bits in the prediction table.

## Experimental results

The following results were collected using the generated 10,000-branch traces (default random seed: 42). Both predictors were tested with table sizes from 8 to 256 entries.

### Loop workload

| Table entries (counter count) | Bimodal accuracy (correct %) | Gshare accuracy (correct %) |
| ---: | ---: | ---: |
| 8 | 98.99% | 98.94% |
| 16 | 98.99% | 98.92% |
| 32 | 98.99% | 98.90% |
| 64 | 98.99% | 98.88% |
| 128 | 98.99% | 98.86% |
| 256 | 98.99% | 98.84% |

### Random workload

| Table entries (counter count) | Bimodal accuracy (correct %) | Gshare accuracy (correct %) |
| ---: | ---: | ---: |
| 8 | 49.11% | 50.21% |
| 16 | 49.11% | 50.01% |
| 32 | 49.11% | 50.13% |
| 64 | 49.11% | 48.76% |
| 128 | 49.11% | 49.95% |
| 256 | 49.11% | 50.02% |

### Mixed workload

| Table entries (counter count) | Bimodal accuracy (correct %) | Gshare accuracy (correct %) |
| ---: | ---: | ---: |
| 8 | 54.81% | 57.83% |
| 16 | 54.81% | 60.48% |
| 32 | 54.81% | 67.82% |
| 64 | 54.81% | 70.96% |
| 128 | 54.81% | 73.23% |
| 256 | 54.81% | 77.67% |

### Observations

- The loop workload is highly predictable, so both predictors achieve about 99% accuracy.
- The random workload is close to 50% accuracy, as expected when outcomes do not follow a predictable pattern.
- On the mixed workload, Gshare accuracy increases as the table size and corresponding global-history width increase. It reaches 77.67% at 256 entries, compared with Bimodal's 54.81%.
- In this implementation, increasing the Gshare table size also increases the global-history width. Therefore, this experiment changes both table capacity and history length; it does not isolate the effect of table capacity alone.
- These are results from synthetic traces, so they demonstrate behaviour on the designed patterns rather than proving that one predictor is universally better.

## Implementation notes and limitations

- This is a trace-driven performance model, not a cycle-accurate CPU simulator.
- The cache model tracks tags and replacement state; it does not model data values, write policies, cache latency, or multiple cache levels.
- Branch traces must provide the branch PC and outcome. The simulator does not yet collect traces automatically from a CPU or benchmark.
- The reported misprediction metric is mispredictions per 1,000 branches. It is not conventional MPKI (mispredictions per 1,000 instructions), because instruction counts are not part of the input trace.

## Possible extensions

- Generate larger memory traces from workloads.
- Add cache hit/miss latency and cycle accounting.
- Model multi-level cache hierarchies.
- Add trace collection from a RISC-V processor and evaluate predictors on real program traces.
