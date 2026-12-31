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
├── traces/
│   ├── branches.trace
│   ├── branch_trace.txt
│   ├── branch_trace_compare.txt
│   ├── memory.trace
│   └── cache_trace.txt
├── .gitignore
└── README.md
```

## Requirements

- A C++17-compatible compiler, such as GCC or Clang.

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

### Predictor indexing

The predictor uses the PC shifted right by two bits, which removes the two low alignment bits from a typical 4-byte-aligned instruction address.

- **Bimodal:** index = `(PC >> 2) & (table_entries - 1)`.
- **Gshare:** index = `((PC >> 2) XOR global_history) & (table_entries - 1)`.

Both predictors use two-bit saturating counters. Gshare updates its global history register after each branch outcome. The history width matches the number of index bits in the prediction table.

## Implementation notes and limitations

- This is a trace-driven performance model, not a cycle-accurate CPU simulator.
- The cache model tracks tags and replacement state; it does not model data values, write policies, cache latency, or multiple cache levels.
- Branch traces must provide the branch PC and outcome. The simulator does not yet collect traces automatically from a CPU or benchmark.
- The reported misprediction metric is mispredictions per 1,000 branches. It is not conventional MPKI (mispredictions per 1,000 instructions), because instruction counts are not part of the input trace.

## Possible extensions

- Generate larger branch and memory traces from workloads.
- Add cache hit/miss latency and cycle accounting.
- Model multi-level cache hierarchies.
- Add trace collection from a RISC-V processor and automated parameter-sweep reports.
