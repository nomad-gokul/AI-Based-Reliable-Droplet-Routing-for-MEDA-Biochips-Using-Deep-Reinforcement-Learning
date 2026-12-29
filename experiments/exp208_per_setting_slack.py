"""
Experiment 208: Exp 205's per-setting check at other deadlines. Ours against each other planner on every blockage
level of the frozen 30 x 30 boards (results/published_v1) and the four 30 x 60 boards (Exp 182), on time within
ceil(s T) for s = 1.25, 2 and 3, 95 % paired bootstrap CI over that level's tasks, no correction.

    python experiments/exp208_per_setting_slack.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp205_per_setting_30x60 as e205                          # noqa: E402

B4 = ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")
FILES = [(b, os.path.join(ROOT, "results", "published_v1", f"{b}_long.csv")) for b in B4] + \
        [(f"{b}-30x60", os.path.join(ROOT, "results", "chip_size", f"{b}-30x60_rc_long.csv")) for b in B4]

if __name__ == "__main__":
    for s, tag in ((1.25, "125"), (2.0, "2"), (3.0, "3")):
        e205.main(FILES, f"SUMMARY_slack{tag}.md", f"208: ours against each other planner on every single setting, "
                  f"deadline {s:g} T (30 x 30 and 30 x 60 boards)", slack=s)
