"""
Experiment 206: Exp 205's per-setting check on the frozen 30 x 30 benchmark boards (results/published_v1, all six
single-droplet planners including the rebuilt Elfar 2023) and their fresh task sets (Exp 41). Ours minus each other
planner on every blockage level, 95 % paired bootstrap CI over that level's tasks.

    python experiments/exp206_per_setting_30x30.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp205_per_setting_30x60 as e205                          # noqa: E402

FILES = [(b, os.path.join(ROOT, "results", "published_v1", f"{b}_long.csv"))
         for b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")] + \
        [(f"{b}-alt{j}", os.path.join(ROOT, "results", "fresh_task_sets", f"{b}-alt{j}_long.csv"))
         for b in ("V-soft", "V-hard") for j in (1, 2)]

if __name__ == "__main__":
    e205.main(FILES, "SUMMARY_30x30.md", "206: ours against each other planner on every single setting (frozen 30 x 30 "
              "boards and fresh sets)")
