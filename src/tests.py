"""Unit tests for the underwater cables MST algorithms and benchmark tooling.

Run from the repository root with either:

    python src/tests.py
    python -m unittest discover -s src -p tests.py
"""

from __future__ import annotations

import csv
import importlib.util
import itertools
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from . import benchmark
except ImportError:
    import benchmark


NO_TREE = "No spanning tree exists"
ALGORITHMS = benchmark.ALGORITHMS


def is_spanning_tree(vertices, edges, mst) -> bool:
    """Return True if ``mst`` is a spanning tree of the graph using its edges."""
    if len(mst) != max(0, len(vertices) - 1):
        return False
    available = list(edges)
    for edge in mst:
        if edge not in available:
            return False
        available.remove(edge)
    adjacency = {vertex: [] for vertex in vertices}
    for u, v, _ in mst:
        adjacency[u].append(v)
        adjacency[v].append(u)

    visited = set()
    stack = [vertices[0]] if vertices else []
    while stack:
        vertex = stack.pop()
        if vertex in visited:
            continue
        visited.add(vertex)
        stack.extend(neighbor for neighbor in adjacency[vertex] if neighbor not in visited)
    return len(visited) == len(vertices)


def brute_force_mst_cost(vertices, edges):
    """Return the minimum spanning tree cost by trying every edge subset."""
    if len(vertices) <= 1:
        return 0
    best = None
    for subset in itertools.combinations(edges, len(vertices) - 1):
        if is_spanning_tree(vertices, edges, list(subset)):
            cost = sum(edge[2] for edge in subset)
            if best is None or cost < best:
                best = cost
    return best


class MSTAlgorithmTests(unittest.TestCase):
    def assert_all_algorithms(self, graph, expected_cost):
        vertices, edges = graph
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                result = algorithm(graph)
                self.assertIsInstance(result, tuple)
                mst, total_cost = result
                self.assertEqual(total_cost, expected_cost)
                self.assertEqual(sum(edge[2] for edge in mst), total_cost)
                self.assertTrue(is_spanning_tree(vertices, edges, mst))

    def test_planning_document_example(self):
        graph = (
            ["A", "B", "C", "D"],
            [
                ("A", "B", 2),
                ("A", "C", 5),
                ("B", "C", 1),
                ("B", "D", 4),
                ("C", "D", 3),
            ],
        )
        self.assert_all_algorithms(graph, 6)

    def test_empty_graph(self):
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(algorithm(([], [])), ([], 0))

    def test_single_vertex(self):
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(algorithm(([7], [])), ([], 0))

    def test_two_vertices(self):
        self.assert_all_algorithms(([0, 1], [(0, 1, 9)]), 9)

    def test_parallel_edges_choose_cheapest(self):
        self.assert_all_algorithms(([0, 1], [(0, 1, 9), (0, 1, 2), (1, 0, 5)]), 2)

    def test_equal_weights(self):
        vertices = list(range(5))
        edges = [(u, v, 1) for u, v in itertools.combinations(vertices, 2)]
        self.assert_all_algorithms((vertices, edges), 4)

    def test_zero_and_negative_weights(self):
        graph = ([0, 1, 2], [(0, 1, -3), (1, 2, 0), (0, 2, 5)])
        self.assert_all_algorithms(graph, -3)

    def test_already_a_tree(self):
        graph = ([0, 1, 2, 3], [(0, 1, 10), (1, 2, 20), (2, 3, 30)])
        self.assert_all_algorithms(graph, 60)

    def test_cycle_drops_most_expensive_edge(self):
        graph = ([0, 1, 2, 3], [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 0, 100)])
        self.assert_all_algorithms(graph, 6)

    def test_disconnected_graph(self):
        graph = ([0, 1, 2, 3], [(0, 1, 1), (2, 3, 1)])
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(algorithm(graph), NO_TREE)

    def test_isolated_vertex(self):
        graph = ([0, 1, 2], [(0, 1, 4)])
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(algorithm(graph), NO_TREE)

    def test_no_edges_with_multiple_vertices(self):
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(algorithm(([0, 1], [])), NO_TREE)

    def test_does_not_mutate_input(self):
        vertices = [0, 1, 2]
        edges = [(0, 1, 3), (1, 2, 1), (0, 2, 2)]
        for name, algorithm in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                algorithm((vertices, edges))
                self.assertEqual(vertices, [0, 1, 2])
                self.assertEqual(edges, [(0, 1, 3), (1, 2, 1), (0, 2, 2)])

    def test_matches_brute_force_on_random_small_graphs(self):
        rng = random.Random(202)
        for trial in range(40):
            vertex_count = rng.randint(2, 6)
            extra = rng.randint(0, 5)
            graph = benchmark.generate_graph(vertex_count, extra, rng)
            expected = brute_force_mst_cost(*graph)
            with self.subTest(trial=trial, graph=graph):
                self.assert_all_algorithms(graph, expected)

    def test_algorithms_agree_on_larger_graphs(self):
        rng = random.Random(7)
        for vertex_count in (50, 200):
            graph = benchmark.generate_graph(vertex_count, vertex_count * 3, rng)
            prim_mst, prim_cost = benchmark._run_algorithm("prim", graph)
            kruskal_mst, kruskal_cost = benchmark._run_algorithm("kruskal", graph)
            with self.subTest(vertices=vertex_count):
                self.assertEqual(prim_cost, kruskal_cost)
                self.assertTrue(is_spanning_tree(*graph, prim_mst))
                self.assertTrue(is_spanning_tree(*graph, kruskal_mst))


class GenerateGraphTests(unittest.TestCase):
    def test_generated_graph_is_connected_and_simple(self):
        for topology in ("random", "chain"):
            with self.subTest(topology=topology):
                vertices, edges = benchmark.generate_graph(
                    30, 20, random.Random(1), topology=topology
                )
                self.assertEqual(vertices, list(range(30)))
                self.assertEqual(len(edges), 29 + 20)
                pairs = [frozenset((u, v)) for u, v, _ in edges]
                self.assertEqual(len(pairs), len(set(pairs)))
                self.assertTrue(all(u != v for u, v, _ in edges))
                self.assertTrue(all(1 <= cost <= 1_000 for _, _, cost in edges))
                self.assertIsInstance(benchmark.ALGORITHMS["kruskal"]((vertices, edges)), tuple)

    def test_chain_topology_includes_consecutive_edges(self):
        _, edges = benchmark.generate_graph(10, 0, random.Random(1), topology="chain")
        self.assertEqual([(u, v) for u, v, _ in edges], [(i, i + 1) for i in range(9)])

    def test_same_seed_is_reproducible(self):
        first = benchmark.generate_graph(25, 10, random.Random(99))
        second = benchmark.generate_graph(25, 10, random.Random(99))
        self.assertEqual(first, second)

    def test_extra_edges_capped_at_complete_graph(self):
        vertices, edges = benchmark.generate_graph(5, 1_000, random.Random(3))
        self.assertEqual(len(edges), 10)

    def test_small_sizes(self):
        self.assertEqual(benchmark.generate_graph(0), ([], []))
        self.assertEqual(benchmark.generate_graph(1, 5), ([0], []))

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            benchmark.generate_graph(-1)
        with self.assertRaises(ValueError):
            benchmark.generate_graph(5, -1)
        with self.assertRaises(ValueError):
            benchmark.generate_graph(5, topology="star")


class ValidationTests(unittest.TestCase):
    def test_valid_graph_passes(self):
        benchmark._validate_graph(([0, 1], [(0, 1, 5)]))

    def test_invalid_graphs_raise(self):
        invalid_graphs = {
            "duplicate vertices": ([0, 0], []),
            "wrong edge shape": ([0, 1], [(0, 1)]),
            "unknown endpoint": ([0, 1], [(0, 2, 1)]),
            "self-loop": ([0, 1], [(1, 1, 1)]),
        }
        for reason, graph in invalid_graphs.items():
            with self.subTest(reason=reason):
                with self.assertRaises(ValueError):
                    benchmark._validate_graph(graph)

    def test_run_algorithm_rejects_unknown_name(self):
        with self.assertRaises(ValueError):
            benchmark._run_algorithm("dijkstra", ([0], []))

    def test_run_algorithm_rejects_disconnected_graph(self):
        with self.assertRaises(RuntimeError):
            benchmark._run_algorithm("kruskal", ([0, 1], []))


class BenchmarkTests(unittest.TestCase):
    def test_benchmark_results(self):
        results = benchmark.benchmark(
            [5, 10], extra_edges=3, trials=2, warmups=0, algorithm="prim"
        )
        self.assertEqual([result.vertices for result in results], [5, 10])
        for result in results:
            self.assertEqual(result.algorithm, "prim")
            self.assertEqual(len(result.trial_milliseconds), 2)
            self.assertEqual(result.edges, result.vertices - 1 + 3)
            self.assertGreater(result.total_cost, 0)

    def test_benchmark_invalid_arguments(self):
        with self.assertRaises(ValueError):
            benchmark.benchmark([5], trials=0)
        with self.assertRaises(ValueError):
            benchmark.benchmark([5], warmups=-1)
        with self.assertRaises(ValueError):
            benchmark.benchmark([5], algorithm="dijkstra")
        with self.assertRaises(ValueError):
            benchmark.benchmark([-5])

    def test_baseline_benchmark_on_small_graph(self):
        results = benchmark.benchmark(
            [5], extra_edges=2, trials=1, warmups=0, algorithm="baseline"
        )
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].algorithm, "baseline")

    def test_suite_algorithms_agree(self):
        results = benchmark.benchmark_suite(
            [5, 8],
            extra_edges=2,
            trials=1,
            warmups=0,
            algorithms=("baseline", "prim", "kruskal"),
        )
        self.assertEqual(len(results), 6)
        by_size: dict[int, set[int]] = {}
        for result in results:
            by_size.setdefault(result.vertices, set()).add(result.total_cost)
        self.assertTrue(all(len(costs) == 1 for costs in by_size.values()))

    def test_suite_invalid_arguments(self):
        with self.assertRaises(ValueError):
            benchmark.benchmark_suite([5], algorithms=())
        with self.assertRaises(ValueError):
            benchmark.benchmark_suite([5], algorithms=("kruskal", "dijkstra"))

    def test_result_statistics(self):
        result = benchmark.BenchmarkResult(
            vertices=3,
            edges=2,
            average_milliseconds=2.0,
            total_cost=5,
            trial_milliseconds=(1.0, 2.0, 3.0),
        )
        self.assertEqual(result.minimum_milliseconds, 1.0)
        self.assertEqual(result.median_milliseconds, 2.0)
        self.assertEqual(result.maximum_milliseconds, 3.0)
        self.assertAlmostEqual(result.standard_deviation_milliseconds, 1.0)
        single = benchmark.BenchmarkResult(1, 0, 1.0, 0, (1.0,))
        self.assertEqual(single.standard_deviation_milliseconds, 0.0)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name)
        self.results = benchmark.benchmark_suite(
            [4, 8], extra_edges=2, trials=2, warmups=0
        )

    def tearDown(self):
        self.directory.cleanup()

    def test_write_empirical_results(self):
        output = self.path / "nested" / "results.csv"
        benchmark.write_empirical_results(self.results, output)
        with output.open(newline="", encoding="utf-8") as csv_file:
            rows = list(csv.DictReader(csv_file))
        self.assertEqual(len(rows), len(self.results))
        self.assertIn("trial_2_runtime_ms", rows[0])
        for row, result in zip(rows, self.results):
            self.assertEqual(row["algorithm"], result.algorithm)
            self.assertEqual(int(row["vertices"]), result.vertices)
            self.assertEqual(int(row["mst_total_cost"]), result.total_cost)

    def test_write_plots_notebook(self):
        output = self.path / "plots.ipynb"
        benchmark.write_plots_notebook(output)
        notebook = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(notebook["nbformat"], 4)
        self.assertGreater(len(notebook["cells"]), 0)

    @unittest.skipUnless(
        importlib.util.find_spec("matplotlib"), "matplotlib is not installed"
    )
    def test_write_chart(self):
        import matplotlib

        matplotlib.use("Agg")
        output = self.path / "chart.png"
        benchmark.write_chart(self.results, output)
        self.assertTrue(output.read_bytes().startswith(b"\x89PNG"))

    @unittest.skipUnless(
        importlib.util.find_spec("matplotlib"), "matplotlib is not installed"
    )
    def test_write_chart_omits_bottom_panels_for_complete_graphs(self):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        dense_results = [
            benchmark.BenchmarkResult(4, 6, 1.0, 10, (1.0,), algorithm="prim"),
            benchmark.BenchmarkResult(4, 6, 2.0, 10, (2.0,), algorithm="kruskal"),
        ]
        self.addCleanup(plt.close, "all")
        with patch("matplotlib.pyplot.close"):
            benchmark.write_chart(dense_results, self.path / "dense.png")
        self.assertEqual(len(plt.gcf().axes), 2)

    @unittest.skipUnless(
        importlib.util.find_spec("matplotlib"), "matplotlib is not installed"
    )
    def test_write_runtime_log_chart_compares_only_prim_and_kruskal(self):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        output = self.path / "runtime_log.png"
        self.addCleanup(plt.close, "all")
        with patch("matplotlib.pyplot.close"):
            benchmark.write_runtime_log_chart(self.results, output)
            axis = plt.gcf().axes[0]
            self.assertEqual(axis.get_yscale(), "log")
            self.assertEqual(
                [line.get_label() for line in axis.lines], ["Prim", "Kruskal"]
            )
        self.assertTrue(output.read_bytes().startswith(b"\x89PNG"))

    def test_write_runtime_log_chart_requires_both_algorithms(self):
        with self.assertRaisesRegex(ValueError, "both Prim and Kruskal"):
            benchmark.write_runtime_log_chart(
                [benchmark.BenchmarkResult(4, 6, 1.0, 10, (1.0,), algorithm="prim")],
                self.path / "runtime_log.png",
            )


if __name__ == "__main__":
    unittest.main()
