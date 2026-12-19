"""
Backlog P2b: score the stored sequence-track runs with medaroute.seq_scoring.

  track S  Experiment 17 (results/sensing/<regime>/chipNN_<policy>.npz), reference "ours"
  track L  Experiment 11 (results/lifetime_wear, results/lifetime_wear_elfar), reference
           "Health- and velocity-aware reshaping"

Writes the long-format job and chip-end files (large, kept on the laptop, not committed) and the
scored tables to results/benchmark_scoring/seq_*.

  python experiments/score_sequence_tracks.py
"""
import contextlib
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute import seq_scoring as sq  # noqa: E402

RES = os.path.join(HERE, "..", "results")
OUT = os.path.join(RES, "benchmark_scoring")
os.makedirs(OUT, exist_ok=True)


def run(name, jobs, end, ref, settings=None):
    t0 = time.time()
    buf = io.StringIO()
    args = [jobs, "--ref", ref, "--end", end, "--out", os.path.join(OUT, name)]
    if settings:
        args += ["--settings", *settings]
    with contextlib.redirect_stdout(buf):
        sq.main(args)
    txt = buf.getvalue()
    with open(os.path.join(OUT, name + "_table.txt"), "w") as f:
        f.write(txt)
    print(f"== {name} ({time.time() - t0:.0f} s)\n{txt}", flush=True)


t0 = time.time()
S_jobs, S_end = os.path.join(OUT, "seq_S_jobs.csv"), os.path.join(OUT, "seq_S_end.csv")
n = sq.exp17_to_long(os.path.join(RES, "sensing"), S_jobs, S_end)
print(f"track S: {n} chip runs converted ({time.time() - t0:.0f} s)", flush=True)
L_jobs, L_end = os.path.join(OUT, "seq_L_jobs.csv"), os.path.join(OUT, "seq_L_end.csv")
n = sq.exp11_to_long([os.path.join(RES, "lifetime_wear"), os.path.join(RES, "lifetime_wear_elfar")], L_jobs, L_end)
print(f"track L: {n} chip runs converted", flush=True)

run("seq_S_base", S_jobs, S_end, "ours", ["base"])
run("seq_S_all", S_jobs, S_end, "ours")
run("seq_L_simple", L_jobs, L_end, "Health- and velocity-aware reshaping", ["lifetime_wear"])
run("seq_L_elfar", L_jobs, L_end, "Health- and velocity-aware reshaping", ["lifetime_wear_elfar"])
print(f"done in {time.time() - t0:.0f} s", flush=True)
