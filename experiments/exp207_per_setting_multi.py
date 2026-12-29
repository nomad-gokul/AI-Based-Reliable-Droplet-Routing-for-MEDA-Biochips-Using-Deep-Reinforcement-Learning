"""
Experiment 207: Exp 205's per-setting check for several droplets. Joint planning (ours) against the three
sequential routers (health-aware A*, Shiro 2022 and our own single-droplet router, each run droplet by droplet) on
every setting (droplet count x wall level) of the stored multi-droplet sets, on time at the 2 x deadline, 95 % paired
bootstrap CI over that setting's tasks.

    python experiments/exp207_per_setting_multi.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp205_per_setting_30x60 as e205                          # noqa: E402

MH = os.path.join(ROOT, "results", "m_hard")
FILES = [("M-hard", "M-hard_long"), ("M-hard-r", "M-hard-r_long"), ("M-hard-r2", "M-hard-r2_long"),
         ("M-hard-r-s60", "M-hard-r-s60_long"), ("M-hard-r-m07", "M-hard-r-m07_mm_long"),
         ("M-hard-r-m15", "M-hard-r-m15_mm_long"), ("M-hard-r-30x60", "M-hard-r-30x60_rc_long"),
         ("M-hard-r-elfar-30x60", "M-hard-r-elfar-30x60_rc_long"), ("M-hard-r-30x60-alt1", "M-hard-r-30x60-alt1_fresh_long"),
         ("M-hard-r-ds", "M-hard-r-ds_ds_long"), ("M-hard-r-c2", "M-hard-r-c2_c2_long"),
         ("M-hard-r-real", "M-hard-r-real_real_long")]
SEQ = {"Health-aware A* (sequential)", "Shiro 2022 (sequential)", "Sequential reshaping (ours)"}

if __name__ == "__main__":
    e205.main([(n, os.path.join(MH, f + ".csv")) for n, f in FILES], "SUMMARY_multi.md",
              "207: joint planning against the sequential routers on every single setting (several droplets, 2 x deadline)",
              ours="Joint planning (ours)", slack=2.0, others=SEQ)
