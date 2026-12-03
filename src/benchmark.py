"""Benchmark the brute-force baseline, Prim's, and DFS-based Kruskal's algorithms.

Run from the repository root, for example:

    python src/benchmark.py --sizes 10 50 100 --algorithm both

The benchmark creates reproducible connected weighted graphs, validates every
algorithm result, and writes measurements suitable for the empirical analysis.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

try:
    from .methods import (
        kruskals_DFS,
        underwaterCablesBaseline,
        underwaterCablesPrim,
    )
except ImportError:
    from methods import underwaterCablesBaseline, underwaterCablesPrim, kruskals_DFS


Edge = tuple[int, int, int]
Graph = tuple[list[int], list[Edge]]
Algorithm = Callable[[Graph], tuple[list[Edge], int] | str]


def _run_kruskal(graph: Graph) -> tuple[list[Edge], int] | str:
    """Adapt the DFS Kruskal function to the benchmark's graph API."""
    if not graph[0]:
        return [], 0
    mst, total_cost = kruskals_DFS(len(graph[0]), graph[1])
    if mst is None or total_cost is None:
        return "No spanning tree exists"
    return mst, total_cost


ALGORITHMS: dict[str, Algorithm] = {
    "baseline": underwaterCablesBaseline,
    "prim": underwaterCablesPrim,
    "kruskal": _run_kruskal,
}


@dataclass(frozen=True)
class BenchmarkResult:
    """Timing and correctness information for one algorithm and graph size."""

    vertices: int
    edges: int
    average_milliseconds: float
    total_cost: int
    trial_milliseconds: tuple[float, ...]
    algorithm: str = "kruskal"

    @property
    def minimum_milliseconds(self) -> float:
        return min(self.trial_milliseconds, default=0.0)

    @property
    def median_milliseconds(self) -> float:
        return statistics.median(self.trial_milliseconds)

    @property
    def maximum_milliseconds(self) -> float:
        return max(self.trial_milliseconds, default=0.0)

    @property
    def standard_deviation_milliseconds(self) -> float:
        if len(self.trial_milliseconds) < 2:
            return 0.0
        return statistics.stdev(self.trial_milliseconds)


def _validate_graph(graph: Graph) -> None:
    vertices, edges = graph
    vertex_set = set(vertices)
    if len(vertex_set) != len(vertices):
        raise ValueError("graph vertices must be unique")
    for edge in edges:
        if len(edge) != 3:
            raise ValueError("each edge must be a (u, v, cost) tuple")
        u, v, _ = edge
        if u not in vertex_set or v not in vertex_set:
            raise ValueError("edge endpoint is not present in graph vertices")
        if u == v:
            raise ValueError("self-loops are not supported")


def generate_graph(
    vertex_count: int,
    extra_edges: int = 0,
    rng: random.Random | None = None,
    *,
    topology: str = "random",
) -> Graph:
    """Create a reproducible connected graph with positive integer weights.

    ``extra_edges`` is added to a random spanning tree and is capped at the
    number of missing simple-graph edges. ``topology="chain"`` is available
    for reproducing the original benchmark's graph layout.
    """
    if vertex_count < 0:
        raise ValueError("vertex_count must be non-negative")
    if extra_edges < 0:
        raise ValueError("extra_edges must be non-negative")
    if topology not in {"random", "chain"}:
        raise ValueError("topology must be 'random' or 'chain'")

    generator = rng or random.Random()
    vertices = list(range(vertex_count))
    if topology == "chain":
        tree_edges = [
            (vertex, vertex + 1, generator.randint(1, 1_000))
            for vertex in range(max(0, vertex_count - 1))
        ]
    else:
        tree_edges = [
            (
                vertex,
                generator.randrange(vertex),
                generator.randint(1, 1_000),
            )
            for vertex in range(1, vertex_count)
        ]

    edges = list(tree_edges)
    existing_pairs = {frozenset((u, v)) for u, v, _ in edges}
    maximum_edges = vertex_count * (vertex_count - 1) // 2
    target_edges = min(vertex_count - 1 + extra_edges, maximum_edges)
    while len(edges) < target_edges:
        u, v = sorted(generator.sample(vertices, 2))
        if frozenset((u, v)) not in existing_pairs:
            existing_pairs.add(frozenset((u, v)))
            edges.append((u, v, generator.randint(1, 1_000)))
    return vertices, edges


def _run_algorithm(
    algorithm_name: str,
    graph: Graph,
) -> tuple[list[Edge], int]:
    _validate_graph(graph)
    try:
        algorithm = ALGORITHMS[algorithm_name]
    except KeyError as error:
        raise ValueError(
            f"unknown algorithm {algorithm_name!r}; choose baseline, prim, or kruskal"
        ) from error

    result = algorithm(graph)
    if not isinstance(result, tuple):
        raise RuntimeError(
            f"{algorithm_name} reported that the generated graph is disconnected"
        )
    mst, total_cost = result
    expected_edge_count = max(0, len(graph[0]) - 1)
    if len(mst) != expected_edge_count:
        raise RuntimeError(
            f"{algorithm_name} returned {len(mst)} edges; "
            f"expected {expected_edge_count}"
        )
    if sum(edge[2] for edge in mst) != total_cost:
        raise RuntimeError(f"{algorithm_name} returned an inconsistent total cost")
    return mst, total_cost


def benchmark(
    sizes: Sequence[int],
    *,
    extra_edges: int = 0,
    trials: int = 3,
    seed: int = 202,
    algorithm: str = "kruskal",
    warmups: int = 1,
    topology: str = "random",
) -> list[BenchmarkResult]:
    """Benchmark one algorithm for each requested vertex count."""
    if trials < 1:
        raise ValueError("trials must be at least 1")
    if warmups < 0:
        raise ValueError("warmups must be non-negative")
    if algorithm not in ALGORITHMS:
        raise ValueError("algorithm must be 'baseline', 'prim', or 'kruskal'")

    rng = random.Random(seed)
    results: list[BenchmarkResult] = []
    for size in sizes:
        if size < 0:
            raise ValueError("benchmark sizes must be non-negative")
        graph = generate_graph(size, extra_edges, rng, topology=topology)
        for _ in range(warmups):
            _run_algorithm(algorithm, graph)

        durations: list[float] = []
        total_cost: int | None = None
        for _ in range(trials):
            start = time.perf_counter_ns()
            _, measured_cost = _run_algorithm(algorithm, graph)
            durations.append((time.perf_counter_ns() - start) / 1_000_000)
            if total_cost is None:
                total_cost = measured_cost
            elif measured_cost != total_cost:
                raise RuntimeError(f"{algorithm} returned different costs across trials")

        assert total_cost is not None
        results.append(
            BenchmarkResult(
                vertices=size,
                edges=len(graph[1]),
                average_milliseconds=statistics.mean(durations),
                total_cost=total_cost,
                trial_milliseconds=tuple(durations),
                algorithm=algorithm,
            )
        )
    return results


def benchmark_suite(
    sizes: Sequence[int],
    *,
    algorithms: Sequence[str] = ("prim", "kruskal"),
    extra_edges: int = 0,
    trials: int = 3,
    seed: int = 202,
    warmups: int = 1,
    topology: str = "random",
) -> list[BenchmarkResult]:
    """Benchmark multiple algorithms on identical graphs.

    Graphs are regenerated from the same seed for each algorithm so their
    timings and costs are directly comparable.
    """
    selected = tuple(algorithms)
    if not selected:
        raise ValueError("at least one algorithm is required")
    for algorithm in selected:
        if algorithm not in ALGORITHMS:
            raise ValueError(f"unknown algorithm {algorithm!r}")

    results: list[BenchmarkResult] = []
    for algorithm in selected:
        results.extend(
            benchmark(
                sizes,
                extra_edges=extra_edges,
                trials=trials,
                seed=seed,
                algorithm=algorithm,
                warmups=warmups,
                topology=topology,
            )
        )

    grouped: dict[int, dict[str, BenchmarkResult]] = {}
    for result in results:
        grouped.setdefault(result.vertices, {})[result.algorithm] = result
    for vertex_count, by_algorithm in grouped.items():
        costs = {result.total_cost for result in by_algorithm.values()}
        if len(costs) != 1:
            raise RuntimeError(
                f"algorithms disagree on MST cost for {vertex_count} vertices"
            )
    return results


def write_empirical_results(
    results: Sequence[BenchmarkResult],
    output_path: Path,
) -> None:
    """Write benchmark measurements to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    trial_count = max(
        (len(result.trial_milliseconds) for result in results),
        default=0,
    )
    header = [
        "algorithm",
        "vertices",
        "edges",
        "edge_density_percent",
        "mst_total_cost",
        "average_runtime_ms",
        "median_runtime_ms",
        "minimum_runtime_ms",
        "maximum_runtime_ms",
        "stddev_runtime_ms",
    ]
    header.extend(
        f"trial_{trial_number}_runtime_ms"
        for trial_number in range(1, trial_count + 1)
    )
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file, lineterminator="\n")
        writer.writerow(header)
        for result in results:
            possible_edges = result.vertices * (result.vertices - 1) / 2
            density = result.edges / possible_edges * 100 if possible_edges else 0.0
            row: list[object] = [
                result.algorithm,
                result.vertices,
                result.edges,
                f"{density:.2f}",
                result.total_cost,
                f"{result.average_milliseconds:.6f}",
                f"{result.median_milliseconds:.6f}",
                f"{result.minimum_milliseconds:.6f}",
                f"{result.maximum_milliseconds:.6f}",
                f"{result.standard_deviation_milliseconds:.6f}",
            ]
            row.extend(f"{duration:.6f}" for duration in result.trial_milliseconds)
            row.extend("" for _ in range(trial_count - len(result.trial_milliseconds)))
            writer.writerow(row)


def write_chart(results: Sequence[BenchmarkResult], output_path: Path) -> None:
    """Write a PNG chart, omitting cost and density panels for complete graphs."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError(
            "Creating a chart requires matplotlib; install it with "
            "'python -m pip install matplotlib'."
        ) from error

    output_path.parent.mkdir(parents=True, exist_ok=True)
    algorithms = list(dict.fromkeys(result.algorithm for result in results))
    colors = {
        "baseline": "tab:green",
        "prim": "tab:blue",
        "kruskal": "tab:orange",
    }
    complete_graphs = bool(results) and all(
        result.vertices >= 2
        and result.edges == result.vertices * (result.vertices - 1) // 2
        for result in results
    )
    if complete_graphs:
        figure, axes = plt.subplots(1, 2, figsize=(12, 4))
        runtime_axis, scaling_axis = axes
        cost_axis = density_axis = None
    else:
        figure, axes = plt.subplots(2, 2, figsize=(12, 8))
        runtime_axis, scaling_axis, cost_axis, density_axis = axes.flat

    for algorithm in algorithms:
        selected = [result for result in results if result.algorithm == algorithm]
        vertices = [result.vertices for result in selected]
        runtime = [result.average_milliseconds for result in selected]
        label = algorithm.title()
        color = colors.get(algorithm)
        plot_options = {"label": label}
        if color is not None:
            plot_options["color"] = color
        runtime_axis.plot(vertices, runtime, marker="o", **plot_options)
        scaling_axis.plot(
            vertices,
            [runtime[i] / max(vertices[i], 1) for i in range(len(vertices))],
            marker="o",
            **plot_options,
        )
        if cost_axis is not None and density_axis is not None:
            costs = [result.total_cost for result in selected]
            density = [
                result.edges / (result.vertices * (result.vertices - 1) / 2) * 100
                if result.vertices >= 2
                else 0.0
                for result in selected
            ]
            cost_axis.plot(vertices, costs, marker="o", **plot_options)
            density_axis.plot(vertices, density, marker="o", **plot_options)

    runtime_axis.set_title("Average Runtime")
    runtime_axis.set_xlabel("Vertices")
    runtime_axis.set_ylabel("Milliseconds")
    scaling_axis.set_title("Runtime Scaling")
    scaling_axis.set_xlabel("Vertices")
    scaling_axis.set_ylabel("Milliseconds / vertex")
    if cost_axis is not None and density_axis is not None:
        cost_axis.set_title("MST Cost")
        cost_axis.set_xlabel("Vertices")
        cost_axis.set_ylabel("Minimum total cost")
        density_axis.set_title("Generated Edge Density")
        density_axis.set_xlabel("Vertices")
        density_axis.set_ylabel("Density (%)")
    for axis in figure.axes:
        axis.grid(True, alpha=0.3)
        axis.legend()
    figure.suptitle("Underwater Cables Benchmark")
    figure.tight_layout()
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(figure)


def write_runtime_log_chart(
    results: Sequence[BenchmarkResult], output_path: Path
) -> None:
    """Write a log-scale runtime comparison for Prim's and Kruskal's algorithms."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError(
            "Creating a chart requires matplotlib; install it with "
            "'python -m pip install matplotlib'."
        ) from error

    selected_results = {
        algorithm: [result for result in results if result.algorithm == algorithm]
        for algorithm in ("prim", "kruskal")
    }
    if any(not selected for selected in selected_results.values()):
        raise ValueError("A log runtime chart requires both Prim and Kruskal results.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(8, 5))
    for algorithm, selected in selected_results.items():
        axis.plot(
            [result.vertices for result in selected],
            [result.average_milliseconds for result in selected],
            marker="o",
            label=algorithm.title(),
            color={"prim": "tab:blue", "kruskal": "tab:orange"}[algorithm],
        )
    axis.set_yscale("log")
    axis.set_title("Prim vs. Kruskal Runtime")
    axis.set_xlabel("Vertices")
    axis.set_ylabel("Average runtime (milliseconds, log scale)")
    axis.grid(True, which="both", alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(figure)


def write_plots_notebook(output_path: Path) -> None:
    """Create a notebook with runtime, density, cost, and scaling plots."""
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Underwater Cables Empirical Results\n",
                    "\n",
                    "Compare the brute-force baseline, scan-based Prim's, and DFS-based Kruskal's algorithms."
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import csv\n",
                    "from pathlib import Path\n",
                    "import matplotlib.pyplot as plt\n",
                    "\n",
                    "csv_path = next(path for path in (Path('empirical_results.csv'), Path('assets/empirical_results.csv')) if path.exists())\n",
                    "with csv_path.open('r', newline='', encoding='utf-8') as csv_file:\n",
                    "    rows = list(csv.DictReader(csv_file))\n",
                    "algorithms = sorted({row['algorithm'] for row in rows})\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "for algorithm in algorithms:\n",
                    "    selected = [row for row in rows if row['algorithm'] == algorithm]\n",
                    "    vertices = [int(row['vertices']) for row in selected]\n",
                    "    runtime = [float(row['average_runtime_ms']) for row in selected]\n",
                    "    plt.plot(vertices, runtime, marker='o', label=algorithm)\n",
                    "plt.xlabel('Number of vertices')\n",
                    "plt.ylabel('Average runtime (milliseconds)')\n",
                    "plt.title('Baseline, Prim, and DFS Kruskal Runtime')\n",
                    "plt.legend()\n",
                    "plt.grid(True, alpha=0.3)\n",
                    "plt.tight_layout()\n",
                    "plt.show()\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "for algorithm in algorithms:\n",
                    "    selected = [row for row in rows if row['algorithm'] == algorithm]\n",
                    "    vertices = [int(row['vertices']) for row in selected]\n",
                    "    runtime = [float(row['average_runtime_ms']) for row in selected]\n",
                    "    normalized = [runtime[i] / max(vertices[i], 1) for i in range(len(vertices))]\n",
                    "    plt.plot(vertices, normalized, marker='o', label=algorithm)\n",
                    "plt.xlabel('Number of vertices')\n",
                    "plt.ylabel('Average runtime / vertices (ms)')\n",
                    "plt.title('Runtime Scaling')\n",
                    "plt.legend()\n",
                    "plt.grid(True, alpha=0.3)\n",
                    "plt.tight_layout()\n",
                    "plt.show()\n",
                ],
            },
        ],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.14.7"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(notebook, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

def _parse_args(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[10, 20, 50, 100, 200, 500, 1_000],
        help="vertex counts to benchmark",
    )
    parser.add_argument(
        "--algorithm",
        choices=("baseline", "prim", "kruskal", "both", "all"),
        default="both",
        help=(
            "algorithm(s) to benchmark; 'both' compares Prim and Kruskal, "
            "'all' includes brute force and should use small graph sizes"
        ),
    )
    parser.add_argument(
        "--extra-edges",
        type=int,
        default=0,
        help="additional random edges per graph",
    )
    parser.add_argument("--trials", type=int, default=5, help="timed runs per graph")
    parser.add_argument("--warmups", type=int, default=1, help="untimed warmup runs")
    parser.add_argument("--seed", type=int, default=202, help="random seed")
    parser.add_argument(
        "--topology",
        choices=("random", "chain"),
        default="random",
        help="spanning-tree layout used to build each graph",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("assets/empirical_results.csv"),
        help="CSV output path",
    )
    parser.add_argument(
        "--notebook",
        type=Path,
        default=Path("assets/plots.ipynb"),
        help="plot notebook output path",
    )
    parser.add_argument(
        "--chart",
        type=Path,
        default=Path("assets/benchmark_chart.png"),
        help="PNG chart output path",
    )
    parser.add_argument(
        "--log-chart",
        type=Path,
        help="optional log-scale Prim/Kruskal runtime PNG output path",
    )
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the benchmark and create CSV and notebook deliverables."""
    args = _parse_args(arguments)
    if any(size < 1 for size in args.sizes):
        raise SystemExit("All benchmark sizes must be at least 1.")
    if args.algorithm == "both":
        algorithms = ("prim", "kruskal")
    elif args.algorithm == "all":
        algorithms = ("baseline", "prim", "kruskal")
    else:
        algorithms = (args.algorithm,)
    results = benchmark_suite(
        args.sizes,
        algorithms=algorithms,
        extra_edges=args.extra_edges,
        trials=args.trials,
        seed=args.seed,
        warmups=args.warmups,
        topology=args.topology,
    )
    write_empirical_results(results, args.output)
    write_plots_notebook(args.notebook)
    write_chart(results, args.chart)
    if args.log_chart is not None:
        write_runtime_log_chart(results, args.log_chart)

    print("algorithm | vertices | edges | density | average (ms) | median (ms) | MST cost")
    print("-" * 82)
    for result in results:
        density = (
            result.edges / (result.vertices * (result.vertices - 1) / 2) * 100
            if result.vertices >= 2
            else 0.0
        )
        print(
            f"{result.algorithm:9} | {result.vertices:8d} | {result.edges:5d} | "
            f"{density:7.2f}% | {result.average_milliseconds:13.6f} | "
            f"{result.median_milliseconds:12.6f} | {result.total_cost:8d}"
        )
    print(f"\nCSV: {args.output}")
    print(f"Notebook: {args.notebook}")
    print(f"Chart: {args.chart}")
    if args.log_chart is not None:
        print(f"Log runtime chart: {args.log_chart}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
