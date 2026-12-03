# Underwater Cables

## Complexity Analysis

Let $n$ be the number of islands and $m$ the number of possible cable routes.

- **Brute-force baseline:** It examines every subset of $n-1$ routes, of which
  there are $\binom{m}{n-1}$. Each candidate takes $O(n)$ time to check
  connectivity and calculate its cost, giving
  $O\!\left(n\binom{m}{n-1}\right)$ time.
- **Prim:** It scans all $m$ routes in each of up to $n-1$ rounds. Reached-set
  membership checks are $O(1)$ on average, giving expected time $O(nm)$.
- **Kruskal (DFS):** Sorting takes $O(m\log m)$. A cycle check can visit up to
  $n$ vertices and scan up to $n-1$ current-tree edges for each, for
  $O(n^2)$ per candidate edge. A conservative total bound is
  $O(mn^2 + m\log m)$. This is the project's DFS-based implementation, not a
  disjoint-set implementation of Kruskal.

## Empirical Evaluation

The benchmark generated connected graphs with integer route costs from 1 to
1,000. For each size, all algorithms received the same graph using seed
`202`. Each reported timing is the mean of five trials following one untimed
warm-up. Result validation is included in the timed interval.

- **Sparse graphs:** 10, 20, 50, 100, and 200 islands, with two extra routes
  beyond the generated spanning tree ($m=n+1$).
- **Dense graphs:** Complete graphs of 4, 5, 6, and 7 islands.

The measurements were collected with Python 3.12.14 on Windows 11 on an
Intel 64-bit system. The unit test suite checks all three algorithms against
brute force on 40 random small graphs and compares Prim with Kruskal on
larger graphs. Run it from the repository root with:

```text
python -m unittest discover -s src -p tests.py
```

To reproduce the benchmarks and charts:

```text
python src/benchmark.py --algorithm all --sizes 10 20 50 100 200 --extra-edges 2 --trials 5 --warmups 1 --output assets/empirical_results.csv --chart assets/benchmark_chart.png --log-chart assets/benchmark_runtime_log.png
python src/benchmark.py --algorithm all --sizes 4 5 6 7 --extra-edges 1000000 --trials 5 --warmups 1 --output assets/empirical_results_dense.csv --chart assets/benchmark_chart_dense.png
```

## Results

All three algorithms returned the same MST cost on every benchmark graph.
The sparse-graph measurements were:

| Islands | Routes | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 11 | 24.44% | 3,643 | 1.130880 | 0.026800 | 0.048680 |
| 20 | 21 | 11.05% | 9,837 | 8.852160 | 0.079060 | 0.148880 |
| 50 | 51 | 4.16% | 25,938 | 101.534260 | 0.443480 | 0.510720 |
| 100 | 101 | 2.04% | 52,517 | 838.435260 | 1.432560 | 3.336160 |
| 200 | 201 | 1.01% | 100,790 | 6,597.339080 | 6.229480 | 10.892460 |

![Sparse-graph benchmark](../assets/benchmark_chart.png)

The separate log-scale chart compares Prim and Kruskal without the much
slower baseline obscuring their difference:

![Prim versus Kruskal runtime on a log scale](../assets/benchmark_runtime_log.png)

The complete-graph measurements were:

| Islands | Routes | Density | MST cost | Baseline (ms) | Prim (ms) | Kruskal (DFS) (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 6 | 100.00% | 865 | 0.157840 | 0.010980 | 0.011900 |
| 5 | 10 | 100.00% | 546 | 2.028440 | 0.015120 | 0.015520 |
| 6 | 15 | 100.00% | 2,094 | 28.571180 | 0.023440 | 0.017680 |
| 7 | 21 | 100.00% | 1,550 | 586.306080 | 0.035520 | 0.039580 |

For these complete graphs, the chart omits its two lower panels (MST cost and
edge density) because they do not add a useful comparison:

![Dense-graph benchmark](../assets/benchmark_chart_dense.png)

At 200 islands in the sparse benchmark, the baseline took about **1,060
times** as long as Prim and **606 times** as long as DFS Kruskal. Prim was
faster than DFS Kruskal in the measured sparse cases. At seven islands in
the dense benchmark, the baseline took about **586 ms**, while Prim and
Kruskal took about **0.036 ms** and **0.040 ms**, respectively. The dense
benchmark is intentionally small because exhaustive enumeration becomes
impractical as the number of routes grows. These measurements are specific
to the machine, Python runtime, and generated inputs; very short timings can
vary with timer overhead and system load.
