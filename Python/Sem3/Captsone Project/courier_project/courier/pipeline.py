"""Joins all four algorithms into one delivery trip plan."""
import time
from .models import sort_key
from .sorting import merge_sort
from .knapsack import knapsack_dp
from .tsp import build_distance_matrix, nearest_neighbor, expand_route, route_length


def plan_trip(graph, parcels, capacity, pool_size=25, depot=0):
    """Plan ONE trip. Returns a dictionary with results and step timings."""
    times = {}

    # step 1: sort parcels (earliest deadline first)
    t = time.perf_counter()
    sorted_parcels = merge_sort(parcels, sort_key)
    times["sorting"] = time.perf_counter() - t

    # step 2: only the most urgent parcels are considered for this trip
    pool = sorted_parcels[:pool_size]
    t = time.perf_counter()
    best_value, chosen, _ = knapsack_dp(pool, capacity)
    times["knapsack"] = time.perf_counter() - t

    # step 3: shortest paths between depot and every delivery point
    stops = sorted({p.dest for p in chosen})
    t = time.perf_counter()
    matrix, prevs = build_distance_matrix(graph, depot, stops)
    times["dijkstra"] = time.perf_counter() - t

    # step 4: decide the visiting order
    t = time.perf_counter()
    order, total = nearest_neighbor(depot, stops, matrix)
    times["tsp"] = time.perf_counter() - t

    full_route = expand_route(order, prevs)

    return {
        "sorted": sorted_parcels,
        "pool": pool,
        "best_value": best_value,
        "chosen": chosen,
        "stops": stops,
        "matrix": matrix,
        "order": order,
        "total_distance": total,
        "full_route": full_route,
        "checked_length": route_length(graph, full_route),
        "times": times,
    }
