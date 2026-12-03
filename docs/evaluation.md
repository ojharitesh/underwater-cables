# Empirical Evaluation

## Algorithms and correctness

We compare three minimum-spanning-tree algorithms:

1. **Baseline:** Enumerates every possible set of $|V|-1$ edges and uses DFS to check whether the set connects all vertices.
2. **Prim:** Grows one tree, scanning all input edges on each step to find its cheapest crossing edge.
3. **Kruskal (DFS):** Sorts edges by cost and uses depth-first search through the current tree to reject edges that would form a cycle. This is the project's DFS-based implementation; it does **not** use a Disjoint Set Union (DSU).

The 37 tests in [`tests.py`](../src/tests.py) cover empty and single-vertex graphs, parallel and equal-cost edges, zero and negative costs, trees, cycles, and disconnected graphs. They verify spanning-tree validity and cost, input immutability, graph generation and validation, benchmark behavior, and CSV/notebook/chart output. All three algorithms are checked against brute force on 40 random small graphs; Prim and Kruskal are also checked against each other on larger graphs. The test command is:

```text
python -m unittest discover -s src -p tests.py
```

For the four-island example in [`planning.md`](planning.md), all three algorithms return an MST with total cost **6**.

## Benchmark method

The benchmark uses connected, reproducible weighted graphs with integer costs from 1 to 1,000. Each algorithm receives the same graph for a given size (seed `202`). Each measurement is preceded by one untimed warm-up and averages five timed runs. The timed interval includes graph/result validation; CSV and chart writing are outside it.

We ran two graph families:

- **Sparse:** 10, 20, 50, 100, and 200 vertices, with two extra edges beyond the generated spanning tree. Thus $|E|=|V|+1$.
- **Dense:** Complete graphs of 4, 5, 6, and 7 vertices. The generator caps `--extra-edges` at the number of missing edges, so a large value requests a complete graph.

Reproduce the measurements from the repository root:

```text
python src/benchmark.py --algorithm all --sizes 10 20 50 100 200 --extra-edges 2 --trials 5 --warmups 1 --output assets/empirical_results.csv --chart assets/benchmark_chart.png --log-chart assets/benchmark_runtime_log.png
python src/benchmark.py --algorithm all --sizes 4 5 6 7 --extra-edges 1000000 --trials 5 --warmups 1 --output assets/empirical_results_dense.csv --chart assets/benchmark_chart_dense.png
```

The measurements below were collected with Python 3.12.14 on Windows 11 on an Intel 64-bit system. Times are averages in milliseconds; the CSV files include medians, trial values, and additional summary statistics.

## Sparse graphs

| Vertices | Edges | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 11 | 24.44% | 3,643 | 1.130880 | 0.026800 | 0.048680 |
| 20 | 21 | 11.05% | 9,837 | 8.852160 | 0.079060 | 0.148880 |
| 50 | 51 | 4.16% | 25,938 | 101.534260 | 0.443480 | 0.510720 |
| 100 | 101 | 2.04% | 52,517 | 838.435260 | 1.432560 | 3.336160 |
| 200 | 201 | 1.01% | 100,790 | 6,597.339080 | 6.229480 | 10.892460 |

![Benchmark results for sparse graphs](../assets/benchmark_chart.png)

The separate log-scale runtime chart compares Prim and Kruskal without the
baseline, whose much larger runtimes obscure their difference:

![Log-scale runtime comparison for Prim and Kruskal](../assets/benchmark_runtime_log.png)

## Dense graphs

| Vertices | Edges | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 6 | 100.00% | 865 | 0.157840 | 0.010980 | 0.011900 |
| 5 | 10 | 100.00% | 546 | 2.028440 | 0.015120 | 0.015520 |
| 6 | 15 | 100.00% | 2,094 | 28.571180 | 0.023440 | 0.017680 |
| 7 | 21 | 100.00% | 1,550 | 586.306080 | 0.035520 | 0.039580 |

For these complete-graph results, the chart shows only runtime and runtime
scaling; the MST cost and edge-density panels are omitted because they are
misleading for this dense comparison.

![Benchmark results for dense graphs](../assets/benchmark_chart_dense.png)

## Analysis

- **Correctness:** All three algorithms returned the same MST cost on every benchmark graph.
- **Baseline:** The brute-force baseline tests up to $\binom{|E|}{|V|-1}$ candidate trees; each connectivity check takes $O(|V|)$ for a candidate tree. Its combinatorial growth is clear even in the smaller dense experiment: at seven vertices it averages about **586 ms**, versus **0.036 ms** for Prim and **0.040 ms** for DFS Kruskal.
- **Prim:** The implementation scans all $|E|$ edges for each of $|V|-1$ additions, giving $O(|V||E|)$ time. It is the fastest of the two scalable algorithms on the larger sparse cases measured here.
- **Kruskal with DFS:** Sorting costs $O(|E|\log|E|)$. Its DFS cycle checks scan the current tree's edge list as vertices are visited, so a conservative worst-case bound is $O(|E||V|^2 + |E|\log|E|)$; it does not have the near-constant DSU cycle-check cost of standard DSU-based Kruskal. It is slower than Prim at 100 and 200 sparse vertices in these runs.
- **Scale of comparison:** At 200 sparse vertices, brute force is about **1,060×** slower than Prim and **606×** slower than DFS Kruskal. The dense benchmark stops at seven vertices because exhaustive enumeration becomes impractical as the number of edges grows; the dense figures should not be read as a large-graph benchmark.
- **Measurement limits:** The results are specific to this machine, Python runtime, and random inputs. Very short timings are affected by Python and timer overhead, and the five-trial mean can vary with system load.
