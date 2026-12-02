# Phase 1 - Courier Problem Design and Planning

## 1. Problem statement

A courier company has one depot and many customers spread over a city. Every
morning a van leaves the depot with a limited load (kg), delivers parcels to
customers and comes back. There are usually more parcels waiting than the van can
carry, so the planner has to decide:

1. which parcels are the most urgent,
2. which of them to load into the van (limited weight, maximum benefit),
3. how far each customer is on the road network, and
4. in what order to visit the customers so that the trip is short.

Each question matches one algorithm we studied in the labs, so the project joins
them into one program.

## 2. Data design

### 2.1 Parcel

| Attribute | Type | Meaning |
|-----------|------|---------|
| `parcel_id` | string | e.g. `P0007` |
| `dest_node` | int | graph node of the customer |
| `weight_kg` | int | integer so the DP table can use it as an index |
| `priority` | int 1-5 | 5 = most important (e.g. medicine, express) |
| `deadline_hr` | int | hours left before the deadline |
| `value` | int (calculated) | `priority * 10 + max(0, 48 - deadline_hr) // 4` |

`value` is the benefit the knapsack tries to maximise. It rises when the priority
is high and when the deadline is close, so the DP prefers important and urgent
parcels, not just any parcels that fill the van.

### 2.2 Delivery points and graph

* Each customer (and the depot, node 0) is a **node** with an x, y position.
* A **road** is an undirected **weighted edge** (weight = distance in km).
* The graph is stored as an **adjacency list**: `node -> [(neighbour, km), ...]`.
  Roads are sparse (each node has about 3-6 roads), so an adjacency list uses
  less memory than a V x V matrix and works well with Dijkstra's heap version.
* Graphs are connected (a ring through all nodes is added first), so every
  customer is reachable.

### 2.3 Files

CSV files: `nodes.csv`, `edges.csv`, `parcels.csv` (formats are in the README).
Three datasets are provided:

| Dataset | Nodes | Parcels | Van capacity |
|---------|-------|---------|--------------|
| small | 12 | 15 | 40 kg |
| medium | 40 | 100 | 100 kg |
| large | 200 | 1000 | 150 kg |

## 3. Algorithm selection

| Task | Chosen algorithm | Why this one | Other options considered |
|------|------------------|--------------|--------------------------|
| Sort parcels (deadline, then priority) | **Merge sort** | O(n log n) in every case, stable, so equal parcels keep their order | Insertion sort is O(n^2); quick sort is also fast but not stable. All three are timed in Phase 4. |
| Choose parcels for the van | **0/1 knapsack (DP)** | A parcel is either taken or left; greedy by value can give a wrong answer, DP gives the exact optimum | Greedy (value/weight), brute force (2^n) |
| Shortest path to customers | **Dijkstra with min-heap** | All distances are positive; O((V+E) log V) | Bellman-Ford (slower), Floyd-Warshall (O(V^3), too heavy for 200+ nodes) |
| Visiting order | **Nearest-neighbour TSP** | The exact TSP is NP-hard; NN is simple, O(k^2) and gives a reasonable tour | Brute force (k!), used only in tests to measure how good NN is |

## 4. How the parts work together

```
 parcels.csv ──► [1] MERGE SORT ──► sorted list (earliest deadline first)
                                      │
                                      ▼  take the first `pool` parcels
                          [2] KNAPSACK DP (capacity = van kg)
                                      │
                                      ▼  chosen parcels -> set of delivery nodes (stops)
 nodes.csv   ─┐
 edges.csv   ─┴► graph ─► [3] DIJKSTRA from depot and from every stop
                                      │
                                      ▼  distance matrix between depot + stops
                          [4] NEAREST-NEIGHBOUR TSP
                                      │
                                      ▼
              visiting order  ─►  expand with Dijkstra paths  ─►  full road route + km
```

Why this order:

* Sorting first means the knapsack only looks at the **most urgent** parcels
  (`pool` parameter). Otherwise a van could be filled with valuable but
  not-urgent parcels while a nearly-late parcel waits.
* The knapsack runs before the routing because the route depends on which
  customers actually get a parcel in this trip.
* Dijkstra is run only from the depot and the chosen stops (k + 1 runs), not from
  every node. This gives the real road distance between every pair of stops.
* The TSP step works on this small distance matrix, and then each leg of the
  tour is replaced by the real Dijkstra path to get the complete route.
* If parcels are left over, the same procedure is repeated for the next trip
  (`--all-trips`).

## 5. Expected complexity

| Step | Time | Note |
|------|------|------|
| Merge sort | O(n log n) | n = parcels |
| Knapsack DP | O(m * W) | m = pool size, W = capacity in kg; table is (m+1) x (W+1) |
| Dijkstra x (k+1) | O(k (V+E) log V) | k = stops |
| Nearest neighbour | O(k^2) | |

## 6. Test plan

* Sorting: output must equal Python's `sorted()` for random data.
* Knapsack: DP value must equal brute force for 12 parcels (15 random tests); the
  weight limit must never be exceeded.
* Dijkstra: must equal Floyd-Warshall on a 25-node graph.
* TSP: every stop visited exactly once, tour starts and ends at the depot, and the
  length is compared with the brute-force optimum for 7 stops.
* Whole pipeline: route length from the matrix must equal the length obtained by
  adding the real roads one by one.
* Runtime: small / medium / large datasets and growing input sizes (Phase 4).
