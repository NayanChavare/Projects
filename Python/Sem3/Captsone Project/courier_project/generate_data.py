"""Creates the sample datasets (small / medium / large) as CSV files.
Run:  python generate_data.py
A fixed random seed is used so everybody gets the same files."""
import csv
import math
import os
import random

from courier.graph import Graph
from courier.models import Parcel

DATASETS = {
    # name: (number of nodes, number of parcels)
    "small": (12, 15),
    "medium": (40, 100),
    "large": (200, 1000),
}


def make_graph(n_nodes, seed=1):
    """Random city: node 0 is the depot. Each node is joined to a few near nodes.
    A ring through all nodes is added first so the graph is always connected."""
    rnd = random.Random(seed)
    g = Graph()
    for i in range(n_nodes):
        name = "Depot" if i == 0 else f"Customer_{i}"
        g.add_node(i, name, round(rnd.uniform(0, 100), 1), round(rnd.uniform(0, 100), 1))

    def dist(a, b):
        (x1, y1), (x2, y2) = g.coords[a], g.coords[b]
        return round(math.hypot(x1 - x2, y1 - y2) * rnd.uniform(1.0, 1.3), 2)

    edges = set()
    order = list(range(n_nodes))
    rnd.shuffle(order)
    for a, b in zip(order, order[1:] + order[:1]):          # ring
        edges.add((min(a, b), max(a, b)))
    for a in range(n_nodes):                                # 3 nearest neighbours
        near = sorted((b for b in range(n_nodes) if b != a),
                      key=lambda b: math.hypot(g.coords[a][0] - g.coords[b][0],
                                               g.coords[a][1] - g.coords[b][1]))[:3]
        for b in near:
            edges.add((min(a, b), max(a, b)))

    g2 = Graph()                                            # rebuild with weights
    for i in range(n_nodes):
        g2.add_node(i, g.names[i], *g.coords[i])
    for a, b in sorted(edges):
        g2.add_edge(a, b, dist(a, b))
    return g2


def make_parcels(n_parcels, n_nodes, seed=2):
    rnd = random.Random(seed)
    return [Parcel(f"P{i + 1:04d}", rnd.randint(1, n_nodes - 1), rnd.randint(1, 15),
                   rnd.randint(1, 5), rnd.randint(2, 48))
            for i in range(n_parcels)]


def save_dataset(name, n_nodes, n_parcels):
    folder = os.path.join("data", name)
    os.makedirs(folder, exist_ok=True)
    g = make_graph(n_nodes)
    parcels = make_parcels(n_parcels, n_nodes)

    with open(os.path.join(folder, "nodes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["node_id", "name", "x", "y"])
        for i in range(n_nodes):
            w.writerow([i, g.names[i], *g.coords[i]])

    seen = set()
    with open(os.path.join(folder, "edges.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["u", "v", "distance_km"])
        for u in g.adj:
            for v, d in g.adj[u]:
                if (v, u) not in seen:
                    seen.add((u, v))
                    w.writerow([u, v, d])

    with open(os.path.join(folder, "parcels.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parcel_id", "dest_node", "weight_kg", "priority", "deadline_hr"])
        for p in parcels:
            w.writerow([p.parcel_id, p.dest, p.weight, p.priority, p.deadline])


if __name__ == "__main__":
    for name, (nodes, parcels) in DATASETS.items():
        save_dataset(name, nodes, parcels)
        print(f"created data/{name}/  ({nodes} nodes, {parcels} parcels)")
