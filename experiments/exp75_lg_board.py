"""
Experiment 75: the windowed space-time planner (Exp 74) on the frozen LG board (v1.0 scoring of Exp 29).

LG v1.0 settings n2/n3/n4 at degrade 0.5, 5 chips x 2,000 frozen games; the three Exp 29 routers are read from
Exp 29's chip-run cache, the windowed planner is run. Scored with medaroute.seq_scoring against the health-aware
planner (per-chip bootstrap): on-time (= clean success), usable life, dead electrodes at the end.

    python experiments/exp75_lg_board.py               # degrade 0.5 (the v1.0 board)
    DEGRADE=0.0 python experiments/exp75_lg_board.py   # also 1.0
"""
import contextlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import runner, seq_scoring as sq                  # noqa: E402
import exp29_lg_l_runner as e29                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "lg_board")


def main():
    os.makedirs(OUT, exist_ok=True)
    deg = os.environ.get("DEGRADE", "0.5")
    settings = [f"n{n}_d{float(deg):.1f}" for n in (2, 3, 4)]
    pols = list(runner.LG_ROUTERS) + list(runner.LG_EXTRA)
    sfx = "" if float(deg) == 0.5 else f"_d{float(deg):.1f}"
    jobs, end = os.path.join(OUT, f"LG_v1{sfx}_jobs.csv"), os.path.join(OUT, f"LG_v1{sfx}_end.csv")
    runner.run_sequence("LG", settings, pols, out=jobs, end=end, workers=4, cache=e29.CACHE, log=print)
    md = ["# Experiment 75: LG board with the windowed space-time planner", ""]
    for s in settings + [None]:
        buf = io.StringIO()
        args = [jobs, "--ref", "Health-aware planner", "--end", end, "--out", os.path.join(OUT, f"LG_{s or 'pooled' + sfx}")]
        if s:
            args += ["--settings", s]
        with contextlib.redirect_stdout(buf):
            sq.main(args)
        md += [f"## {s or 'pooled'}", "```", buf.getvalue().rstrip(), "```", ""]
    open(os.path.join(OUT, f"SUMMARY{sfx}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
