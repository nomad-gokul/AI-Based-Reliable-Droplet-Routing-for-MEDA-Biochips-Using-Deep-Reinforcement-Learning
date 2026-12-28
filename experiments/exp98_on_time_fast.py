"""Experiment 98: joint-on-time with a CBS limit of 5 (joint-on-time-fast) against joint-on-time on M and M-k4
(one die, from results/benchmark). M-hard was compared on routable tasks with the masks of Exp 87 and times as Exp 90.

    python experiments/exp98_on_time_fast.py
"""
import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from medaroute import scoring
import exp34_published_routers as e34
e34.NAMES["joint-on-time-fast"]="Joint-on-time, CBS limit 5"; e34.NAMES["joint-on-time"]="Joint planning, plan chosen for the deadline"
R=["joint-on-time-fast","joint-on-time","joint-hv-reshaping"]
ref=scoring.load(os.path.join(e34.OUT,"M_long.csv")); tiersM=scoring.tiers_from_results(ref,2.0)
for tr in ["multi-droplet","M-k4"]:
    rows=e34.multi_long(tr,routers=R); p=f"results/m_hard/{tr}_otf_long.csv"; e34.write_long(p,rows); data=scoring.load(p)
    S=[s for s in sorted(data) if tr!="multi-droplet" or tiersM[s] in scoring.HEADLINE_TIERS]; b=e34.NAMES["joint-on-time"]
    for r in R:
        n=e34.NAMES[r]; h=np.mean([scoring.on_time(data[s][n],2.0).mean() for s in S])
        d=scoring.bootstrap_diff([(scoring.on_time(data[s][n],2.0),scoring.on_time(data[s][b],2.0)) for s in S],n_boot=5000)
        print(tr, f"{n}: {100*h:.1f} %, {100*d[0]:+.1f} [{100*d[1]:+.1f}, {100*d[2]:+.1f}]")
