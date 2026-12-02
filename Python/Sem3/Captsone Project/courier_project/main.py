"""Integrated Courier Planner.

Usage examples:
    python main.py                       # small dataset, one trip
    python main.py --dataset medium
    python main.py --dataset large --capacity 150 --pool 40
    python main.py --dataset medium --all-trips   # keep planning until every parcel is delivered
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.graph import load_graph, dijkstra, get_path
from courier.models import load_parcels
from courier.pipeline import plan_trip

DEFAULT_CAPACITY = {"small": 40, "medium": 100, "large": 150}


def print_parcel_table(parcels, title, limit=None):
    print(f"\n{title}")
    print(f"{'ID':<8}{'Dest':>5}{'Wt(kg)':>8}{'Prio':>6}{'DL(h)':>7}{'Value':>7}")
    print("-" * 41)
    for p in (parcels if limit is None else parcels[:limit]):
        print(f"{p.parcel_id:<8}{p.dest:>5}{p.weight:>8}{p.priority:>6}{p.deadline:>7}{p.value:>7}")
    if limit is not None and len(parcels) > limit:
        print(f"... ({len(parcels) - limit} more)")


def draw_route(graph, result, path, title):
    fig, ax = plt.subplots(figsize=(8, 7))
    drawn = set()
    for u in graph.adj:                                   # all roads in light grey
        for v, _ in graph.adj[u]:
            if (v, u) not in drawn:
                drawn.add((u, v))
                (x1, y1), (x2, y2) = graph.coords[u], graph.coords[v]
                ax.plot([x1, x2], [y1, y2], color="#dddddd", linewidth=0.8, zorder=1)

    route = result["full_route"]
    xs = [graph.coords[n][0] for n in route]
    ys = [graph.coords[n][1] for n in route]
    ax.plot(xs, ys, color="tab:red", linewidth=2, zorder=3, label="delivery route")

    others = [n for n in graph.adj if n not in result["stops"] and n != 0]
    ax.scatter([graph.coords[n][0] for n in others], [graph.coords[n][1] for n in others],
               s=18, color="#999999", zorder=2, label="other customers")
    ax.scatter([graph.coords[n][0] for n in result["stops"]],
               [graph.coords[n][1] for n in result["stops"]],
               s=60, color="tab:blue", zorder=4, label="delivery stops")
    for number, node in enumerate(result["order"][1:-1], start=1):
        ax.annotate(str(number), graph.coords[node], textcoords="offset points",
                    xytext=(5, 5), fontsize=9, fontweight="bold")
    ax.scatter(*graph.coords[0], s=140, marker="s", color="black", zorder=5, label="depot")
    ax.set_title(title)
    ax.set_xlabel("x (km)")
    ax.set_ylabel("y (km)")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def run_one_trip(graph, parcels, capacity, pool, trip_no=1):
    result = plan_trip(graph, parcels, capacity, pool)

    print(f"\n================ TRIP {trip_no} ================")
    print_parcel_table(result["sorted"], "STEP 1 - Parcels sorted by deadline (merge sort), first 10:", 10)

    pool_ids = [p.parcel_id for p in result["pool"]]
    print(f"\nSTEP 2 - Knapsack DP on the {len(pool_ids)} most urgent parcels "
          f"(van capacity = {capacity} kg)")
    print_parcel_table(result["chosen"], "Selected parcels:")
    total_w = sum(p.weight for p in result["chosen"])
    print(f"\nParcels loaded : {len(result['chosen'])}")
    print(f"Total weight   : {total_w} / {capacity} kg")
    print(f"Total value    : {result['best_value']}")

    print(f"\nSTEP 3 - Dijkstra shortest distance from depot to each stop:")
    dist, prev = dijkstra(graph, 0)
    for s in result["stops"]:
        path = get_path(prev, 0, s)
        print(f"  Depot -> {s:>3}: {dist[s]:7.2f} km   path: {' -> '.join(map(str, path))}")

    print(f"\nSTEP 4 - Nearest neighbour visiting order:")
    print("  " + " -> ".join(map(str, result["order"])))
    print(f"\nFull road route ({len(result['full_route'])} nodes):")
    print("  " + " -> ".join(map(str, result["full_route"])))
    print(f"\nTotal route length (from distance matrix)  : {result['total_distance']:.2f} km")
    print(f"Total route length (adding road by road)   : {result['checked_length']:.2f} km")

    print("\nRuntime of each step:")
    for step, sec in result["times"].items():
        print(f"  {step:<10}: {sec * 1000:9.3f} ms")
    return result


def main():
    ap = argparse.ArgumentParser(description="Integrated courier planner")
    ap.add_argument("--dataset", default="small", choices=["small", "medium", "large"])
    ap.add_argument("--capacity", type=int, help="van capacity in kg")
    ap.add_argument("--pool", type=int, default=25,
                    help="how many of the most urgent parcels go into the knapsack")
    ap.add_argument("--all-trips", action="store_true", help="plan trips until no parcel is left")
    args = ap.parse_args()

    folder = os.path.join("data", args.dataset)
    graph = load_graph(os.path.join(folder, "nodes.csv"), os.path.join(folder, "edges.csv"))
    parcels = load_parcels(os.path.join(folder, "parcels.csv"))
    capacity = args.capacity or DEFAULT_CAPACITY[args.dataset]

    print(f"Dataset: {args.dataset}  |  nodes: {len(graph.adj)}  |  parcels: {len(parcels)}")
    os.makedirs("outputs", exist_ok=True)

    remaining = list(parcels)
    trip_no = 1
    while remaining:
        result = run_one_trip(graph, remaining, capacity, args.pool, trip_no)
        img = os.path.join("outputs", f"route_{args.dataset}_trip{trip_no}.png")
        draw_route(graph, result, img,
                   f"{args.dataset} dataset - trip {trip_no} "
                   f"({result['total_distance']:.1f} km, {len(result['chosen'])} parcels)")
        print(f"\nRoute picture saved to {img}")

        done = {p.parcel_id for p in result["chosen"]}
        if not done:
            print("No parcel fits in the van. Stopping.")
            break
        remaining = [p for p in remaining if p.parcel_id not in done]
        print(f"Parcels left after trip {trip_no}: {len(remaining)}")
        if not args.all_trips:
            break
        trip_no += 1


if __name__ == "__main__":
    main()
