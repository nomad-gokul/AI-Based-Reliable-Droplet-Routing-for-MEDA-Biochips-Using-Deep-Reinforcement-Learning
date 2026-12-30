"""
Experiment 233: the per-setting check (Exp 205) on the fresh realistic task sets (Exp 230). Ours against each other
planner on every single setting of V-soft-elfar-real-alt1 and V-hard-elfar-real-alt1, with the same rule as Exp 220.

    python experiments/exp230_fresh_real.py     # writes results/fresh_task_sets/V-*-elfar-real-alt1_long.csv
    python experiments/exp233_per_setting_real_fresh.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))

import exp205_per_setting_30x60 as e205

OUT = os.path.join(ROOT, "results", "fresh_task_sets")

if __name__ == "__main__":
    e205.OUT = OUT
    e205.main([(f"{b}-real-alt1", os.path.join(OUT, f"{b}-real-alt1_long.csv")) for b in ("V-soft-elfar", "V-hard-elfar")],
              "SUMMARY_per_setting.md", "233: ours against each other planner on every single setting (fresh realistic task sets)")
