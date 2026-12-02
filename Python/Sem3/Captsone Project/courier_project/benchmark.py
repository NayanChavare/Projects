"""Phase 4 - runtime tests. Run:  python benchmark.py
Creates outputs/benchmark_results.csv and the runtime charts (PNG)."""
import csv
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.models import sort_key
from courier.sorting import insertion_sort, merge_sort, quick_sort
from courier.knapsack import knapsack_dp
from courier.graph import dijkstra
from courier.pipeline import plan_trip
from generate_data import make_graph, make_parcels, DATASETS

REPEATS = 3          # every test is run 3 times and the best time is kept
OUT = "outputs"
results = []         # rows for the csv file


def timeit(fn, *args):
    best = float("inf")
    for _ in range(REPEATS):
        t = time.perf_counter()
        fn(*args)
        best = min(best, time.perf_counter() - t)
    return best


def save(test, size, algo, seconds):
    results.append([test, size, algo, round(seconds * 1000, 4)])


def chart(xs, series, title, xlabel, filename, logy=True, logx=False):
    plt.figure(figsize=(7, 4.5))
    for name, ys in series.items():
        plt.plot(xs, ys, marker="o", label=name)
    if logy:
        plt.yscale("log")
    if logx:
        plt.xscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("time (ms)" + (" - log scale" if logy else ""))
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, filename), dpi=130)
    plt.close()


# ---------- Test 1: sorting algorithms ----------
print("Test 1: sorting ...")
sizes = [10, 50, 100, 500, 1000, 2000, 3000]
series = {"insertion sort": [], "merge sort": [], "quick sort": [], "Python sorted()": []}
for n in sizes:
    data = make_parcels(n, 50, seed=n)
    for name, fn in [("insertion sort", lambda d: insertion_sort(d, sort_key)),
                     ("merge sort", lambda d: merge_sort(d, sort_key)),
                     ("quick sort", lambda d: quick_sort(d, sort_key)),
                     ("Python sorted()", lambda d: sorted(d, key=sort_key))]:
        t = timeit(fn, data) * 1000
        series[name].append(t)
        save("sorting", n, name, t / 1000)
    print(f"  n={n:<5} insertion={series['insertion sort'][-1]:9.3f} ms  "
          f"merge={series['merge sort'][-1]:7.3f} ms  quick={series['quick sort'][-1]:7.3f} ms")
chart(sizes, series, "Sorting parcels: runtime vs number of parcels",
      "number of parcels", "chart_sorting.png")

# ---------- Test 2: knapsack ----------
print("Test 2: knapsack ...")
ns = [10, 25, 50, 100, 200, 400]
times_n = []
for n in ns:
    data = make_parcels(n, 50, seed=n)
    t = timeit(knapsack_dp, data, 200) * 1000
    times_n.append(t)
    save("knapsack vs n (W=200)", n, "DP", t / 1000)
caps = [50, 100, 200, 400, 800, 1600]
times_w = []
data = make_parcels(100, 50, seed=7)
for w in caps:
    t = timeit(knapsack_dp, data, w) * 1000
    times_w.append(t)
    save("knapsack vs capacity (n=100)", w, "DP", t / 1000)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].plot(ns, times_n, marker="o", color="tab:green")
axes[0].set_title("Knapsack DP: parcels (capacity 200 kg)")
axes[0].set_xlabel("number of parcels n")
axes[1].plot(caps, times_w, marker="o", color="tab:purple")
axes[1].set_title("Knapsack DP: capacity (100 parcels)")
axes[1].set_xlabel("capacity W (kg)")
for ax in axes:
    ax.set_ylabel("time (ms)")
    ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart_knapsack.png"), dpi=130)
plt.close(fig)
print("  done")

# ---------- Test 3: Dijkstra ----------
print("Test 3: Dijkstra ...")
node_counts = [20, 50, 100, 200, 500, 1000, 2000]
dtimes = []
for v in node_counts:
    g = make_graph(v, seed=v)
    t = timeit(dijkstra, g, 0) * 1000
    dtimes.append(t)
    save("dijkstra single source", v, "Dijkstra (heap)", t / 1000)
    print(f"  V={v:<5} {t:8.3f} ms")
chart(node_counts, {"Dijkstra (one source)": dtimes},
      "Dijkstra: runtime vs number of customers", "number of nodes V",
      "chart_dijkstra.png", logy=False)

# ---------- Test 4: whole pipeline on small / medium / large ----------
print("Test 4: full pipeline ...")
cap = {"small": 40, "medium": 100, "large": 150}
steps = ["sorting", "knapsack", "dijkstra", "tsp"]
step_times = {s: [] for s in steps}
names = list(DATASETS)
for name in names:
    nodes, n_parcels = DATASETS[name]
    g = make_graph(nodes)
    parcels = make_parcels(n_parcels, nodes)
    best = {s: float("inf") for s in steps}
    for _ in range(REPEATS):
        res = plan_trip(g, parcels, cap[name], 25)
        for s in steps:
            best[s] = min(best[s], res["times"][s])
    for s in steps:
        step_times[s].append(best[s] * 1000)
        save("full pipeline", name, s, best[s])
    print(f"  {name:<7} " + "  ".join(f"{s}={best[s] * 1000:.3f} ms" for s in steps))

fig, ax = plt.subplots(figsize=(7, 4.5))
width = 0.2
for i, s in enumerate(steps):
    xs = [j + (i - 1.5) * width for j in range(len(names))]
    ax.bar(xs, step_times[s], width, label=s)
ax.set_xticks(range(len(names)))
ax.set_xticklabels([f"{n}\n({DATASETS[n][0]} nodes, {DATASETS[n][1]} parcels)" for n in names])
ax.set_ylabel("time (ms)")
ax.set_title("Runtime of each step of one trip plan")
ax.legend()
ax.grid(True, axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "chart_pipeline.png"), dpi=130)
plt.close(fig)

# ---------- Test 5: TSP stops (how Dijkstra + NN grow with number of stops) ----------
print("Test 5: number of stops ...")
from courier.tsp import build_distance_matrix, nearest_neighbor
g = make_graph(500, seed=11)
stop_counts = [5, 10, 20, 40, 80, 160]
t_dij, t_nn = [], []
for k in stop_counts:
    stops = list(range(1, k + 1))
    t1 = timeit(build_distance_matrix, g, 0, stops) * 1000
    matrix, _ = build_distance_matrix(g, 0, stops)
    t2 = timeit(nearest_neighbor, 0, stops, matrix) * 1000
    t_dij.append(t1)
    t_nn.append(t2)
    save("stops (500 nodes)", k, "distance matrix (Dijkstra x k)", t1 / 1000)
    save("stops (500 nodes)", k, "nearest neighbour", t2 / 1000)
chart(stop_counts, {"distance matrix (k Dijkstra runs)": t_dij, "nearest neighbour": t_nn},
      "Route planning: runtime vs number of stops (500-node graph)",
      "number of delivery stops k", "chart_stops.png")

with open(os.path.join(OUT, "benchmark_results.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test", "size", "algorithm", "time_ms"])
    w.writerows(results)
print("\nSaved outputs/benchmark_results.csv and chart PNG files.")
