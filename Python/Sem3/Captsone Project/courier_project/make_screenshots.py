"""Turns the saved console logs in outputs/ into PNG pictures for the report.
(Real terminal screenshots can be used instead - this is just so the
repository has evidence images that can be re-created with one command.)"""
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

JOBS = [
    # log file, picture name, first line, last line, title
    ("run_small.txt", "shot_small_run.png", 0, 58, "python main.py --dataset small --all-trips  (trip 1 shown)"),
    ("run_medium.txt", "shot_medium_run.png", 0, 62, "python main.py --dataset medium"),
    ("run_large.txt", "shot_large_run.png", 0, 45, "python main.py --dataset large --capacity 150 (first part)"),
    ("dp_table_demo.txt", "shot_dp_table.png", 0, 40, "python demo_dp_table.py"),
    ("test_results.txt", "shot_tests.png", 0, 40, "python -m unittest discover -s tests -v"),
    ("benchmark_log.txt", "shot_benchmark.png", 0, 40, "python benchmark.py"),
]

for log, pic, a, b, title in JOBS:
    with open(os.path.join("outputs", log)) as f:
        lines = f.read().rstrip().split("\n")[a:b]
    lines = [textwrap.shorten(l, 110) if len(l) > 110 else l for l in lines]
    h = max(2.5, 0.19 * len(lines) + 0.9)
    fig = plt.figure(figsize=(10, h), facecolor="#1e1e1e")
    fig.text(0.02, 1 - 0.35 / h, "$ " + title, color="#6fcf97", family="monospace", fontsize=9)
    fig.text(0.02, 1 - 0.7 / h, "\n".join(lines), color="#e0e0e0", family="monospace",
             fontsize=8, va="top", linespacing=1.35)
    fig.savefig(os.path.join("screenshots", pic), dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", pic)
