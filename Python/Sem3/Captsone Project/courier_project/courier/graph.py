"""Customer graph + Dijkstra's algorithm."""
import csv
import heapq


class Graph:
    def __init__(self):
        self.adj = {}      # node -> list of (neighbour, distance_km)
        self.coords = {}   # node -> (x, y)  (only used for drawing)
        self.names = {}    # node -> name

    def add_node(self, node, name="", x=0.0, y=0.0):
        self.adj.setdefault(node, [])
        self.names[node] = name
        self.coords[node] = (x, y)

    def add_edge(self, u, v, w):
        # roads can be used in both directions
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    def edge_weight(self, u, v):
        return min(w for (x, w) in self.adj[u] if x == v)


def load_graph(nodes_path, edges_path):
    g = Graph()
    with open(nodes_path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_node(int(r["node_id"]), r["name"], float(r["x"]), float(r["y"]))
    with open(edges_path, newline="") as f:
        for r in csv.DictReader(f):
            g.add_edge(int(r["u"]), int(r["v"]), float(r["distance_km"]))
    return g


def dijkstra(graph, source):
    """Shortest distance from source to every node. Uses a min-heap.
    Returns (dist, prev). Complexity O((V + E) log V)."""
    dist = {node: float("inf") for node in graph.adj}
    prev = {node: None for node in graph.adj}
    dist[source] = 0
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                      # old entry, skip it
        for v, w in graph.adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, prev


def get_path(prev, source, target):
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    if path[0] != source:
        return []                         # not reachable
    return path


def floyd_warshall(graph):
    """Only used in tests to double check Dijkstra on small graphs."""
    nodes = list(graph.adj)
    d = {a: {b: float("inf") for b in nodes} for a in nodes}
    for a in nodes:
        d[a][a] = 0
        for b, w in graph.adj[a]:
            d[a][b] = min(d[a][b], w)
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d
