# Integrated Courier Planner - Final Report

**Name:** _<your name>_  **Roll No.:** _<your roll number>_
**Repository / submission:** _<GitHub link or zip name>_

## 1. Introduction

This project joins four algorithms from the previous labs (sorting, knapsack DP,
Dijkstra and nearest-neighbour TSP) into one courier planning program. The
program decides which parcels go into the van, and in which order the customers
are visited, and it measures how long each part takes. The design is explained in
`docs/design.md` (Phase 1). This report covers the results of Phases 2 to 5.

How to run everything is in `README.md`.

## 2. Phase 2 - Package prioritisation and box filling

### 2.1 Sorting

Parcels are sorted by **deadline (earliest first)**, and parcels with the same
deadline by **priority (highest first)**. I used **merge sort** because it always
takes O(n log n) and it is stable. Insertion sort and quick sort were also
implemented so they could be compared in Phase 4 (section 4.1).

Output for the small dataset (first 10 of 15 parcels, from `outputs/run_small.txt`):

```
ID       Dest  Wt(kg)  Prio  DL(h)  Value
P0007       5      15     1      3     21
P0003      10       4     5      4     61
P0009       7      15     5     12     59
P0013       9      11     5     13     58
P0011       1       3     3     13     38
P0010       9       3     2     16     28
...
```

Note that P0007 is first only because its deadline is 3 hours. Its value (21) is low
because the priority is 1, which is why the knapsack later does not necessarily load it.

### 2.2 Knapsack with Dynamic Programming

`table[i][w]` = best total value using the first `i` parcels and a weight limit `w`.
For every parcel there are two choices: skip it (`table[i-1][w]`) or take it
(`table[i-1][w-weight] + value`), and the larger one is kept. The chosen parcels
are found by walking backwards through the table.

**Worked example** (`python demo_dp_table.py`, capacity 10 kg), so the table can be checked by hand:

```
Parcels:  A: weight=3 value=24   B: weight=4 value=60   C: weight=2 value=36
          D: weight=5 value=49   E: weight=1 value=12

DP table (rows = parcels considered, columns = weight limit)
           0   1   2   3   4   5   6   7   8   9  10
  none     0   0   0   0   0   0   0   0   0   0   0
     A     0   0   0  24  24  24  24  24  24  24  24
     B     0   0   0  24  60  60  60  84  84  84  84
     C     0   0  36  36  60  60  96  96  96 120 120
     D     0   0  36  36  60  60  96  96  96 120 120
     E     0  12  36  48  60  72  96 108 108 120 132

Best value : 132      Chosen : A, B, C, E      Total weight: 10 kg
```

The answer is 132 with A, B, C, E (3+4+2+1 = 10 kg). A greedy choice by value alone
would pick B (60) and D (49) first, then C (36), and fail to use the weight limit as well.

**Results on the datasets** (only the `pool = 25` most urgent parcels are given to the DP):

| Dataset | Parcels in file | Parcels loaded | Weight used | Total value |
|---------|-----------------|----------------|-------------|-------------|
| small (cap 40 kg) | 15 | 7 | 39 / 40 kg | 310 |
| medium (cap 100 kg) | 100 | 16 | 99 / 100 kg | 681 |
| large (cap 150 kg) | 1000 | 18 | 150 / 150 kg | 838 |

The packing plan (list of parcel IDs) for every trip is printed in the
"Selected parcels" table of each run (`outputs/run_*.txt`, `screenshots/`).

## 3. Phase 3 - Route maker and graph processing

### 3.1 Graph

The city is an undirected weighted graph stored as an adjacency list
(`node -> [(neighbour, km)]`). Node 0 is the depot. The datasets have 12, 40 and 200
nodes (33, 115 and 573 lines in `edges.csv` including header, i.e. 32 / 114 / 572 roads).
Edge weight = straight distance x a random road factor between 1.0 and 1.3.

### 3.2 Dijkstra

Dijkstra (with `heapq`) is run from the depot and from every delivery stop, which
gives the shortest road distance for every pair of stops. Example for the small dataset, trip 1:

```
Depot ->   1:  114.34 km   path: 0 -> 7 -> 2 -> 1
Depot ->   3:   65.20 km   path: 0 -> 8 -> 3
Depot ->   9:  144.06 km   path: 0 -> 7 -> 2 -> 9
Depot ->  10:   41.51 km   path: 0 -> 10
Depot ->  11:  116.42 km   path: 0 -> 7 -> 5 -> 11
```

### 3.3 Nearest-neighbour route

Starting at the depot, the van always goes to the closest stop that has not been visited
yet (using the Dijkstra distances) and finally returns to the depot. Then every leg is
replaced by the real Dijkstra path, to get the road-by-road route.

Small dataset, trip 1:

```
Visiting order : 0 -> 10 -> 3 -> 11 -> 1 -> 9 -> 0
Full road route: 0 -> 10 -> 7 -> 3 -> 5 -> 11 -> 1 -> 9 -> 2 -> 7 -> 0
Route length   : 386.61 km  (matrix)   386.61 km  (adding each road)
```

The route length is calculated in two different ways and both give the same number,
which is a useful check that the path expansion is correct.

| Dataset | Stops | Route length (trip 1) |
|---------|-------|-----------------------|
| small | 5 | 386.61 km |
| medium | 13 | 451.79 km |
| large | 17 | 654.08 km |

Route pictures: `screenshots/route_small_trip1.png`, `route_medium_trip1.png`,
`route_large_trip1.png` (red line = route, numbers = visiting order).

![medium route](../outputs/route_medium_trip1.png)

### 3.4 Planning more than one trip

With `--all-trips` the program repeats the process for the parcels that are left. For the
small dataset all 15 parcels were delivered in 4 trips (7 + 3 + 3 + 2 parcels, 386.61 + 287.10 + 316.64 +
258.66 = 1249.01 km).

## 4. Phase 4 - Performance testing and optimisation

All times were measured with `time.perf_counter()`; each test was run 3 times and the best
time is used. Results are in `outputs/benchmark_results.csv` and the charts below.
The exact numbers depend on the computer, so the **shape** of the curves matters more than the values.

### 4.1 Sorting algorithms

| n | insertion sort | merge sort | quick sort |
|---|---------------:|-----------:|-----------:|
| 10 | 0.006 ms | 0.012 ms | 0.012 ms |
| 100 | 0.357 ms | 0.201 ms | 0.229 ms |
| 500 | 8.699 ms | 1.308 ms | 1.329 ms |
| 1000 | 22.086 ms | 1.666 ms | 1.840 ms |
| 2000 | 84.620 ms | 3.651 ms | 3.632 ms |
| 3000 | 202.550 ms | 5.713 ms | 4.864 ms |

![sorting chart](../outputs/chart_sorting.png)

Insertion sort is slightly faster for tiny inputs (n = 10) but grows quadratically: going
from 2000 to 3000 parcels (1.5x) made it about 2.4x slower. Merge and quick sort grow almost linearly
in this range. I kept merge sort in the pipeline because it is stable and its time does not depend on the data.

### 4.2 Knapsack

![knapsack chart](../outputs/chart_knapsack.png)

* With capacity fixed at 200 kg, time grows roughly linearly with the number of parcels
  (100 parcels: 1.37 ms, 200: 2.78 ms, 400: 6.68 ms).
* With 100 parcels fixed, time grows roughly linearly with the capacity
  (100 kg: 0.92 ms, 1600 kg: 14.39 ms).

This matches O(n x W). It also shows why the `pool` limit is useful: running the DP on all
1000 parcels would cost 40x more than running it on the 25 most urgent ones.

### 4.3 Dijkstra

![dijkstra chart](../outputs/chart_dijkstra.png)

One Dijkstra run takes 0.013 ms for 20 nodes and 2.9 ms for 2000 nodes, a little more than linear,
as expected for O((V+E) log V).

### 4.4 Route planning vs. number of stops

![stops chart](../outputs/chart_stops.png)

On a 500-node graph, building the distance matrix (k Dijkstra runs) grew from 3.1 ms (5 stops) to
89.4 ms (160 stops), while nearest neighbour went from 0.003 ms to 0.86 ms. Nearest neighbour grows faster
(about quadratically) but is always much smaller than the Dijkstra part.

### 4.5 Whole pipeline: small, medium, large

| Dataset | Sorting | Knapsack | Dijkstra (matrix) | Nearest neighbour |
|---------|--------:|---------:|------------------:|------------------:|
| small | 0.024 ms | 0.071 ms | 0.077 ms | 0.007 ms |
| medium | 0.215 ms | 0.302 ms | 0.678 ms | 0.025 ms |
| large | 3.062 ms | 0.513 ms | 5.287 ms | 0.042 ms |

![pipeline chart](../outputs/chart_pipeline.png)

Observations:

* The Dijkstra step is the most expensive step on medium and large data (5.3 ms on large).
* On the large dataset, sorting all 1000 parcels (3.1 ms) costs more than the knapsack, because the
  knapsack only receives 25 parcels.
* The TSP step is almost free (0.04 ms), so using a better TSP method would not slow the system down much.
* Even for 1000 parcels and 200 nodes a whole trip is planned in about 9 ms, so speed is not a problem
  at this size.

### 4.6 Correctness evidence

`python -m unittest discover -s tests -v` runs 7 tests, all of them pass (`outputs/test_results.txt`):

| Test | What it checks |
|------|----------------|
| sorting | merge, quick and insertion sort give the same key order as Python's `sorted()` (300 parcels); empty list works |
| knapsack | DP value equals brute force on 15 random cases of 12 parcels; weight never above capacity; nothing is loaded if no parcel fits |
| dijkstra | distances equal Floyd-Warshall on a 25-node graph from 3 sources |
| TSP | tour starts/ends at depot, visits each stop once, never shorter than the brute-force optimum |
| pipeline | route length from the matrix equals the sum of real roads |

For the TSP test with 7 stops, the **worst nearest-neighbour / optimal ratio was 1.137**
over 10 random cases, i.e. at most 13.7% longer than the best tour in these tests.

### 4.7 Suggestions for future optimisation

1. **Do not sort everything.** Only `pool` parcels are used, so `heapq.nsmallest(pool, ...)` would
   cost O(n log pool) instead of O(n log n). This matters most for large n, where sorting was the 2nd biggest cost.
2. **Reuse Dijkstra results.** The same customers appear in several trips; caching the shortest-path
   trees (or computing all-pairs once for popular customers) avoids repeating the most expensive step.
3. **Faster DP.** Keep only a 1-D array when the packing list is not needed, or use NumPy to update a whole row at once.
   The weights could also be rounded to 5 kg units to make W smaller.
4. **Better route.** Add a 2-opt improvement after nearest neighbour to remove crossing legs. This costs little
   because the TSP step is only about 0.04 ms now.
5. **Bigger graphs.** For many thousands of nodes, bidirectional Dijkstra or A* using the x, y positions
   would stop the search early.
6. **More realistic model.** Delivery time windows, several vans, and parcel volume as a second constraint (2-D knapsack).

## 5. Phase 5 - Result explanation and limitations

**What the system does.** For the medium dataset (100 parcels, 40 customers, 100 kg van) the planner sorts
the parcels, sends the 25 most urgent to the DP, loads 16 parcels (99 kg, value 681), visits 13 customers and
returns to the depot after 451.79 km. All steps together take about 1.2 ms.

**Why the results are believable.** Each algorithm is checked against a slow but obviously correct method
(brute force or Floyd-Warshall) in the tests, and the route length is calculated in two different ways.

**Limitations (what I know is not perfect).**

* The knapsack only sees the `pool` most urgent parcels. A very valuable parcel with a late deadline
  can therefore wait for a later trip, even if it would have fitted. The pool size is a compromise between speed and quality.
* The "value" formula (`priority * 10 + (48 - deadline) // 4`) was chosen by me; a real company would choose
  its own weights.
* Nearest neighbour is not optimal. In my tests it was up to about 14% longer than the best tour, and for
  more stops it can be worse.
* The route goes back through the same roads sometimes (for example node 7 appears twice in the small
  route) because the graph is sparse and the stops are far away from each other.
* The datasets are random (generated by `generate_data.py` with a fixed seed), not real city data.
  Distances are in km and one van with one weight limit is used.
* The deadline is only used for sorting and for the value. The program does not check whether the van
  can really arrive before the deadline.

**Conclusion.** The four lab algorithms work well together: sorting reduces the problem to the urgent parcels,
the DP chooses the best load, Dijkstra gives real distances, and nearest neighbour makes a short route from them.
The experiments confirmed the expected complexities (quadratic insertion sort, O(nW) knapsack,
near-linear Dijkstra), and showed that Dijkstra is the main cost of the planner.

## 6. Files and evidence list

| Evidence | Location |
|----------|----------|
| Design and planning | `docs/design.md` |
| Source code | `courier/`, `main.py`, `benchmark.py`, `generate_data.py` |
| Sample datasets | `data/small`, `data/medium`, `data/large` |
| DP table output | `outputs/dp_table_demo.txt`, `screenshots/shot_dp_table.png` |
| Program run logs | `outputs/run_small.txt`, `run_medium.txt`, `run_large.txt` |
| Screenshots | `screenshots/` |
| Route pictures | `outputs/route_*.png` |
| Runtime charts | `outputs/chart_sorting.png`, `chart_knapsack.png`, `chart_dijkstra.png`, `chart_stops.png`, `chart_pipeline.png` |
| Benchmark data | `outputs/benchmark_results.csv`, `outputs/benchmark_log.txt` |
| Tests | `tests/test_all.py`, `outputs/test_results.txt` |

## 7. References

* Cormen, Leiserson, Rivest, Stein - *Introduction to Algorithms* (merge sort, 0/1 knapsack, Dijkstra).
* Python documentation: `heapq`, `time.perf_counter`, `unittest`.
* Class notes and previous lab programs (sorting, DP, graphs).
