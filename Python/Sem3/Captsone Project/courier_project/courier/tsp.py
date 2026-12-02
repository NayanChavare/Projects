"""Nearest neighbour TSP approximation on top of Dijkstra distances."""
from itertools import permutations
from .graph import dijkstra, get_path


def build_distance_matrix(graph, depot, stops):
    """Run Dijkstra from the depot and from every stop.
    Gives the shortest road distance between every pair of important points."""
    points = [depot] + list(stops)
    matrix = {}
    prevs = {}
    for p in points:
        dist, prev = dijkstra(graph, p)
        matrix[p] = {q: dist[q] for q in points}
        prevs[p] = prev
    return matrix, prevs


def nearest_neighbor(depot, stops, matrix):
    """Start at depot, always go to the closest unvisited stop, then come back.
    Not always optimal but fast: O(k^2) for k stops."""
    unvisited = set(stops)
    order = [depot]
    current = depot
    total = 0.0
    while unvisited:
        nxt = min(unvisited, key=lambda s: matrix[current][s])
        total += matrix[current][nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += matrix[current][depot]
    order.append(depot)
    return order, total


def expand_route(order, prevs):
    """Replace each leg of the TSP order by the real node-by-node path."""
    full = [order[0]]
    for a, b in zip(order, order[1:]):
        leg = get_path(prevs[a], a, b)
        full.extend(leg[1:])
    return full


def route_length(graph, nodes):
    return sum(graph.edge_weight(a, b) for a, b in zip(nodes, nodes[1:]))


def tsp_brute_force(depot, stops, matrix):
    """Best possible tour (checks every order). Tests only, k <= 8."""
    best = float("inf")
    for perm in permutations(stops):
        tour = [depot] + list(perm) + [depot]
        best = min(best, sum(matrix[a][b] for a, b in zip(tour, tour[1:])))
    return best
