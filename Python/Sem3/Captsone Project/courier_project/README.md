# Integrated Courier Planner

**Course:** Design and Analysis of Algorithms (Lab Project)
**Name:** _<your name>_  **Roll No.:** _<your roll number>_  **Date:** _<submission date>_

A Python application that plans a delivery trip for a courier van by joining the
algorithms from the earlier labs:

| Step | Problem | Algorithm | File |
|------|---------|-----------|------|
| 1 | Which parcels are most urgent? | Merge sort (also compared with insertion sort, quick sort) | `courier/sorting.py` |
| 2 | Which parcels fit in the van for the best value? | 0/1 Knapsack, Dynamic Programming | `courier/knapsack.py` |
| 3 | Shortest road distance to each customer | Dijkstra's algorithm (min-heap) | `courier/graph.py` |
| 4 | In which order should the stops be visited? | Nearest-neighbour TSP approximation | `courier/tsp.py` |

`courier/pipeline.py` connects the four steps and times each one.

## Project structure

```
courier_project/
├── main.py              # run the planner (command line)
├── benchmark.py         # runtime tests + charts (Phase 4)
├── generate_data.py     # creates the sample datasets
├── demo_dp_table.py     # prints a full DP table for a tiny example
├── make_screenshots.py  # turns console logs into PNG evidence
├── requirements.txt
├── courier/             # the algorithms (package)
├── tests/test_all.py    # correctness tests
├── data/                # small / medium / large sample datasets (CSV)
├── docs/design.md       # Phase 1 - problem design and planning
├── docs/report.md       # final report (Phases 2-5)
├── outputs/             # logs, route pictures, runtime charts, benchmark CSV
└── screenshots/         # screenshots of program runs
```

## How to run

Needs Python 3.8 or newer. Only `matplotlib` is needed (for the pictures).

```bash
# 1. (optional) make a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / Mac

# 2. install
pip install -r requirements.txt

# 3. create the sample datasets (already included, but this recreates them)
python generate_data.py

# 4. run the planner
python main.py                                  # small dataset, 1 trip
python main.py --dataset medium
python main.py --dataset large --capacity 150 --pool 25
python main.py --dataset small --all-trips      # plan trips until all parcels are delivered

# 5. DP table example, tests and benchmarks
python demo_dp_table.py
python -m unittest discover -s tests -v
python benchmark.py
```

### Command line options of `main.py`

| Option | Meaning | Default |
|--------|---------|---------|
| `--dataset` | `small`, `medium` or `large` | `small` |
| `--capacity` | van capacity in kg | 40 / 100 / 150 (by dataset) |
| `--pool` | how many of the most urgent parcels are given to the knapsack | 25 |
| `--all-trips` | keep planning trips until no parcel is left | off |

## Input file formats

`nodes.csv`: `node_id,name,x,y` (node 0 is the depot)
`edges.csv`: `u,v,distance_km` (roads work in both directions)
`parcels.csv`: `parcel_id,dest_node,weight_kg,priority,deadline_hr`

You can test your own data by putting these three files in a new folder under
`data/` (and adding the folder name to the `choices` list in `main.py`).

## Output

* Console: sorted list, selected parcels, Dijkstra distances, route order, total km, step runtimes
* `outputs/route_<dataset>_trip<N>.png` - picture of the route
* `outputs/chart_*.png` and `outputs/benchmark_results.csv` - runtime results
* `outputs/run_*.txt`, `test_results.txt`, `dp_table_demo.txt` - saved console output

See `docs/report.md` for results and explanation.
