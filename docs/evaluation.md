# Empirical Evaluation

## Method

`src/benchmark.py` generates reproducible connected weighted graphs. Each graph
starts with a spanning tree and receives ten additional edges, so the
algorithms are measured on the same graph sizes and edge sets. One warm-up run
is discarded, then five timed runs are recorded. The reported average is the
arithmetic mean of those five runs; the CSV also contains the median, minimum,
maximum, standard deviation, and every individual trial.

Run the full comparison with:

```text
python src/benchmark.py --algorithm both --extra-edges 10
```

The benchmark validates that each result contains exactly `|V| - 1` edges and
that the baseline and greedy algorithms return the same MST cost.

## Benchmarking Results

The following measurements were produced on Python 3.14.7 with seed `202`.

| Algorithm | Vertices | Edges | Edge Density | MST Cost | Average (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 10 | 19 | 42.22% | 2,173 | 0.014440 | 0.013600 |
| Baseline | 20 | 29 | 15.26% | 6,313 | 0.057000 | 0.053000 |
| Baseline | 50 | 59 | 4.82% | 23,338 | 0.194740 | 0.196500 |
| Baseline | 100 | 109 | 2.20% | 50,694 | 0.596920 | 0.497300 |
| Baseline | 200 | 209 | 1.05% | 101,794 | 2.313680 | 2.078300 |
| Baseline | 500 | 509 | 0.41% | 244,548 | 15.873620 | 16.002100 |
| Baseline | 1,000 | 1,009 | 0.20% | 515,579 | 69.384100 | 67.985500 |
| Greedy | 10 | 19 | 42.22% | 2,173 | 0.020720 | 0.015200 |
| Greedy | 20 | 29 | 15.26% | 6,313 | 0.024300 | 0.023400 |
| Greedy | 50 | 59 | 4.82% | 23,338 | 0.068240 | 0.052000 |
| Greedy | 100 | 109 | 2.20% | 50,694 | 0.106840 | 0.106400 |
| Greedy | 200 | 209 | 1.05% | 101,794 | 0.217260 | 0.218100 |
| Greedy | 500 | 509 | 0.41% | 244,548 | 0.732160 | 0.565900 |
| Greedy | 1,000 | 1,009 | 0.20% | 515,579 | 1.317060 | 1.294500 |

## Analysis

Both algorithms return the same minimum cable cost for every graph size,
confirming correctness on the generated inputs. The baseline repeatedly scans
all edges while it grows the connected set, so its runtime increases much more
quickly as the graph grows. The greedy implementation sorts the edges once and
uses disjoint-set operations to reject cycles; it is substantially faster at
1,000 vertices in this experiment.

The timings are empirical rather than proofs of complexity. Hardware,
interpreter state, and background system activity can change individual
measurements. The generated CSV and plots notebook provide the complete trial
data for further analysis.
