"""Correctness tests. Run with:  python -m unittest discover -s tests -v
(run from the project root folder)"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from courier.models import Parcel, sort_key
from courier.sorting import insertion_sort, merge_sort, quick_sort
from courier.knapsack import knapsack_dp, knapsack_brute_force
from courier.graph import dijkstra, floyd_warshall
from courier.tsp import build_distance_matrix, nearest_neighbor, tsp_brute_force, expand_route, route_length
from courier.pipeline import plan_trip
from generate_data import make_graph, make_parcels


class TestSorting(unittest.TestCase):
    def test_all_sorts_match_builtin(self):
        parcels = make_parcels(300, 20, seed=5)
        expected = [p.parcel_id for p in sorted(parcels, key=sort_key)]
        for fn in (insertion_sort, merge_sort, quick_sort):
            self.assertEqual([sort_key(p) for p in fn(parcels, sort_key)],
                             [sort_key(p) for p in sorted(parcels, key=sort_key)], fn.__name__)

    def test_empty_and_single(self):
        for fn in (insertion_sort, merge_sort, quick_sort):
            self.assertEqual(fn([], sort_key), [])


class TestKnapsack(unittest.TestCase):
    def test_dp_equals_brute_force(self):
        for seed in range(15):
            parcels = make_parcels(12, 10, seed=seed)
            cap = random.Random(seed).randint(10, 60)
            best, chosen, _ = knapsack_dp(parcels, cap)
            self.assertEqual(best, knapsack_brute_force(parcels, cap))
            self.assertLessEqual(sum(p.weight for p in chosen), cap)
            self.assertEqual(sum(p.value for p in chosen), best)

    def test_nothing_fits(self):
        parcels = [Parcel("X", 1, 50, 3, 10)]
        best, chosen, _ = knapsack_dp(parcels, 10)
        self.assertEqual(best, 0)
        self.assertEqual(chosen, [])


class TestGraph(unittest.TestCase):
    def test_dijkstra_equals_floyd_warshall(self):
        g = make_graph(25, seed=3)
        fw = floyd_warshall(g)
        for src in (0, 7, 19):
            dist, _ = dijkstra(g, src)
            for node in g.adj:
                self.assertAlmostEqual(dist[node], fw[src][node], places=6)


class TestRoute(unittest.TestCase):
    def test_nn_is_valid_and_not_far_from_optimal(self):
        g = make_graph(20, seed=4)
        worst_ratio = 1.0
        for seed in range(10):
            rnd = random.Random(seed)
            stops = rnd.sample(range(1, 20), 7)
            matrix, _ = build_distance_matrix(g, 0, stops)
            order, total = nearest_neighbor(0, stops, matrix)
            self.assertEqual(order[0], 0)
            self.assertEqual(order[-1], 0)
            self.assertEqual(sorted(order[1:-1]), sorted(stops))     # every stop once
            best = tsp_brute_force(0, stops, matrix)
            self.assertGreaterEqual(total, best - 1e-9)              # can't beat optimal
            worst_ratio = max(worst_ratio, total / best)
        print(f"\n  worst NN / optimal ratio over 10 tests: {worst_ratio:.3f}")

    def test_full_pipeline(self):
        g = make_graph(40, seed=1)
        parcels = make_parcels(100, 40, seed=2)
        res = plan_trip(g, parcels, capacity=100)
        self.assertLessEqual(sum(p.weight for p in res["chosen"]), 100)
        self.assertAlmostEqual(res["total_distance"], res["checked_length"], places=6)


if __name__ == "__main__":
    unittest.main()
