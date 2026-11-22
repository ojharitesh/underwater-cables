# Empirical Evaluation

## Overview

We implemented two algorithms to solve the Underwater Cables problem. Both return a Minimum Spanning Tree (MST) of cable routes and its total cost, or report that no spanning tree exists when some island cannot be reached.

1. **Baseline Algorithm:** A simple version of Prim's algorithm that starts at one island and, on every iteration, scans all cable routes to find the cheapest one connecting the connected group to a new island.
2. **Proposed Algorithm:** A greedy approach based on Kruskal's algorithm that sorts the routes once by cost and uses a Disjoint Set Union (DSU) with path compression and union by rank to skip routes that would form a cycle.

The 38 unit tests in [`tests.py`](../src/tests.py) check both algorithms on empty graphs, single islands, two islands, parallel routes, equal costs, zero and negative costs, graphs that are already trees, cycles, and disconnected graphs. They also check that every result is a valid spanning tree whose cost equals the sum of its edges, that the input is not modified, and that the DSU's `find`, `union`, union by rank, and path compression behave correctly. Both algorithms are compared with a brute-force search over every edge subset on 40 random graphs of two to six islands, and with each other on graphs of 50 and 200 islands. The remaining tests cover graph generation, input validation, the benchmark functions, and the CSV, notebook, and chart outputs. All 38 tests pass. For the four-island example from [`planning.md`](planning.md), both algorithms select the routes A–B, B–C, and C–D with a minimum total cost of **6**.

## Benchmarking Results

The benchmark generates connected graphs by building a random spanning tree and then adding random extra routes, with integer costs from 1 to 1,000. Each graph is generated from the seed `202` before timing begins, so both algorithms run on identical graphs. Each algorithm runs once as an untimed warm-up and then five timed runs on the same graph, with execution time measured using `perf_counter_ns()`. The timed section also includes an O(|V| + |E|) check of the input and of the returned tree, which is small compared with both algorithms' running times. CSV and chart writing occur outside the timed section.

We ran two experiments so that the results are not specific to one edge density:

1. **Sparse graphs:** Each graph has 10 extra routes, so `|E| = |V| + 9`. The density falls from 42% at 10 islands to 0.2% at 1,000 islands.
2. **Dense graphs:** Each graph is complete, so every pair of islands has a route and `|E| = |V|(|V| - 1) / 2`.

The commands are:

```text
python src/benchmark.py --algorithm both --extra-edges 10
python src/benchmark.py --algorithm both --sizes 10 20 50 100 200 300 500 --extra-edges 1000000 --output assets/empirical_results_dense.csv --chart assets/benchmark_chart_dense.png
```

Both experiments were run on an Apple M4 (10 cores, 16 GB RAM) running macOS 15.6.1 with Python 3.14.7.

### Sparse Graphs

The table below reports the mean and median of the five recorded runtimes in [`empirical_results.csv`](../assets/empirical_results.csv).

| Algorithm | Vertices | Edges | Edge Density | MST Cost | Average (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 10 | 19 | 42.22% | 2,173 | 0.008983 | 0.008500 |
| Baseline | 20 | 29 | 15.26% | 6,313 | 0.022800 | 0.022709 |
| Baseline | 50 | 59 | 4.82% | 23,338 | 0.099608 | 0.099167 |
| Baseline | 100 | 109 | 2.20% | 50,694 | 0.360850 | 0.353458 |
| Baseline | 200 | 209 | 1.05% | 101,794 | 1.297450 | 1.304541 |
| Baseline | 500 | 509 | 0.41% | 244,548 | 8.261250 | 8.327208 |
| Baseline | 1,000 | 1,009 | 0.20% | 515,579 | 35.018917 | 34.985583 |
| Greedy | 10 | 19 | 42.22% | 2,173 | 0.008775 | 0.007458 |
| Greedy | 20 | 29 | 15.26% | 6,313 | 0.013292 | 0.012000 |
| Greedy | 50 | 59 | 4.82% | 23,338 | 0.031783 | 0.031125 |
| Greedy | 100 | 109 | 2.20% | 50,694 | 0.064958 | 0.065125 |
| Greedy | 200 | 209 | 1.05% | 101,794 | 0.117992 | 0.113916 |
| Greedy | 500 | 509 | 0.41% | 244,548 | 0.338691 | 0.343917 |
| Greedy | 1,000 | 1,009 | 0.20% | 515,579 | 0.736650 | 0.738042 |

![Benchmark results for sparse graphs](../assets/benchmark_chart.png)

### Dense Graphs

The table below reports the mean and median of the five recorded runtimes in [`empirical_results_dense.csv`](../assets/empirical_results_dense.csv).

| Algorithm | Vertices | Edges | Edge Density | MST Cost | Average (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 10 | 45 | 100.00% | 1,213 | 0.018900 | 0.018291 |
| Baseline | 20 | 190 | 100.00% | 1,253 | 0.145867 | 0.140959 |
| Baseline | 50 | 1,225 | 100.00% | 1,049 | 2.371633 | 2.380500 |
| Baseline | 100 | 4,950 | 100.00% | 1,177 | 18.053500 | 17.967166 |
| Baseline | 200 | 19,900 | 100.00% | 1,478 | 149.919200 | 150.480834 |
| Baseline | 300 | 44,850 | 100.00% | 1,398 | 546.577867 | 540.107041 |
| Baseline | 500 | 124,750 | 100.00% | 1,460 | 2,566.836500 | 2,567.934333 |
| Greedy | 10 | 45 | 100.00% | 1,213 | 0.011592 | 0.011083 |
| Greedy | 20 | 190 | 100.00% | 1,253 | 0.031458 | 0.030833 |
| Greedy | 50 | 1,225 | 100.00% | 1,049 | 0.175266 | 0.171000 |
| Greedy | 100 | 4,950 | 100.00% | 1,177 | 0.659767 | 0.658250 |
| Greedy | 200 | 19,900 | 100.00% | 1,478 | 2.851508 | 2.860666 |
| Greedy | 300 | 44,850 | 100.00% | 1,398 | 6.772233 | 6.753958 |
| Greedy | 500 | 124,750 | 100.00% | 1,460 | 19.502758 | 19.471458 |

![Benchmark results for dense graphs](../assets/benchmark_chart_dense.png)

## Analysis

- **Correctness:** Both algorithms return the same MST cost for every graph in both experiments, and both match the brute-force optimum on every small test graph. On sparse graphs the cost grows roughly linearly with the number of islands because most routes are required tree edges. On dense graphs it stays between about 1,000 and 1,500 because a complete graph offers many cheap routes to choose from.
- **Baseline cost:** As explained in `planning.md`, the baseline has time complexity **O(|V| × |E|)** because it scans all `|E|` routes on each of its `|V| - 1` iterations. This is O(|V|²) on the sparse graphs and O(|V|³) on the dense graphs. Using the actual graph sizes, going from 500 to 1,000 sparse islands predicts a 4.0× increase and the measured increase is **4.2×**, while going from 100 to 200 dense islands predicts 8.0× and the measured increase is **8.3×**. At 500 dense islands, the baseline takes approximately **2.57 seconds** on average.
- **Greedy efficiency:** The proposed algorithm has time complexity **O(|E| log |E|)**, dominated by sorting, with near-constant-time DSU operations. This is O(|V| log |V|) on the sparse graphs and O(|V|² log |V|) on the dense graphs. The same size changes predict increases of 2.2× and 4.7×, and the measured increases are **2.2×** and **4.3×**. The greedy algorithm processes 124,750 routes in approximately **19.5 milliseconds** on average.
- **Comparison at the same input size:** Dividing the mean baseline runtime by the mean greedy runtime gives a speedup of approximately **48 times** at 1,000 sparse islands and **132 times** at 500 dense islands. The speedup grows with the graph size and is larger on dense graphs, because the baseline pays for every route on every iteration while the greedy algorithm sorts the routes only once.
- **Timing noise:** Runtimes below about 0.1 milliseconds are dominated by measurement noise and Python overhead. At 10 sparse islands the two means are nearly equal (0.0090 ms for the baseline and 0.0088 ms for greedy), and the five greedy trials range from 0.0068 ms to 0.0133 ms, so the difference at that size is within the noise. The ratios above describe the recorded measurements and support the complexity analysis, but they are sensitive to hardware and background system activity.
