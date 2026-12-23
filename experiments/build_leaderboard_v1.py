"""
Build the v1.0 leaderboard page (benchmark/LEADERBOARD.md) from the scored files of the runner
experiments (Exps 27-30). Nothing is re-run: every number comes from a stored scored CSV.

  python experiments/build_leaderboard_v1.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RES = os.path.join(ROOT, "results")

PER_TASK = [  # track, title, file, reference, deadline
    ("B", "Single droplet under blockage (Exp 6 tasks)", "runner_check/B_scored_leaderboard.csv", "Health-aware A*", "1.5x"),
    ("R", "Reshaping under blockage (Exp 9 tasks)", "runner_r/R_scored_leaderboard.csv", "Health-aware A*", "1.5x"),
    ("M", "Multi-droplet, 2 and 3 droplets (Exp 12/13 tasks)", "runner_check/M_scored_leaderboard.csv",
     "Joint planning + joint re-planning (new)", "2x"),
]
SEQ = [  # track, title, file, reference, what
    ("D", "Hidden defects (Exp 18 sites; 2 settings x 10 chips x 400 jobs)", "runner_seq/D_v1_pooled_pooled.csv", "counts"),
    ("S", "Sensing cost (Exp 17 sites; 2 settings x 10 chips x 600 jobs)", "runner_seq/S_v1_pooled_pooled.csv", "ours"),
    ("L", "Lifetime wear (Exp 11 sites; 2 wear models x 10 chips x 1,000 jobs)", "runner_lg_l/L_v1_pooled_pooled.csv",
     "Health- and velocity-aware reshaping"),
    ("LG", "Liang et al. meda-env, degrade 0.5 (n = 2, 3, 4 x 5 chips x 2,000 games)", "runner_lg_l/LG_v1_pooled_pooled.csv",
     "Health-aware planner"),
]


def ci(s, k=100, dg=1):
    p, lo, hi = (float(x) for x in s.split(";"))
    return f"{k * p:+.{dg}f} [{k * lo:+.{dg}f}, {k * hi:+.{dg}f}]"


def main():
    L = ["# MEDA routing benchmark v1.0: leaderboard (draft)", "",
         "Every number is read from the scored files of Experiments 27-31 (`results/runner_*`); "
         "nothing is estimated. v1.0 rules: on time = delivered and t <= ceil(s T); eventual = within "
         "10 T; sequence tracks use Elfar's 2:1 shape library and T_r2. Differences are against the "
         "track's reference router, with 95 % paired bootstrap CIs over tasks (per-task tracks) or "
         "chips (sequence tracks). Rebuild: `python experiments/build_leaderboard_v1.py`.", ""]
    for tr, title, f, ref, dl in PER_TASK:
        rows = list(csv.DictReader(open(os.path.join(RES, f))))
        rows.sort(key=lambda r: -float(r["headline_on_time"]) if r["headline_on_time"] not in ("", "nan") else 1)
        L += [f"## Track {tr}: {title}", "", f"Deadline {dl}; headline = on-time over the medium + hard tiers; "
              f"reference: {ref}.", "",
              "| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |", "|---|---|---|---|---|"]
        for r in rows:
            t = r["time_ratio_vs_ref"].split(";")
            L.append(f"| {r['router']} | {100 * float(r['headline_on_time']):.1f} % | {ci(r['headline_on_time_vs_ref'])} | "
                     f"{100 * float(r['stress_eventual']):.1f} % | {float(t[0]):.3f} [{float(t[1]):.3f}, {float(t[2]):.3f}] |")
        L.append("")
    # ML: headline has a single medium setting at 2x, so the per-setting on-time is shown as well
    per = list(csv.DictReader(open(os.path.join(RES, "runner_ml/ML_scored_per_setting.csv"))))
    board = {r["router"]: r for r in csv.DictReader(open(os.path.join(RES, "runner_ml/ML_scored_leaderboard.csv")))}
    sets = sorted({r["setting"] for r in per})
    L += ["## Track ML: Multi-droplet, large (Exp 20 test tasks: 4 droplets on 30x30, 3 on 40x40)", "",
          "Deadline 2x; reference: joint planning. At 2x the tier rule labels 5 of the 6 settings easy (the best "
          "router is on time >= 85 %), so the headline (medium + hard) is the single setting k4_s30_b0.40; the "
          "per-setting on-time is shown too.", "",
          "| Router | headline on-time | vs ref (pts) | " + " | ".join(sets) + " |", "|---|---|---|" + "---|" * len(sets)]
    for name in sorted(board, key=lambda n: -float(board[n]["headline_on_time"])):
        r = board[name]
        cells = [f"{100 * float(next(x for x in per if x['setting'] == st and x['router'] == name)['on_time']):.0f} %"
                 for st in sets]
        L.append(f"| {name} | {100 * float(r['headline_on_time']):.1f} % | {ci(r['headline_on_time_vs_ref'])} | "
                 + " | ".join(cells) + " |")
    L.append("")
    for tr, title, f, ref in SEQ:
        rows = list(csv.DictReader(open(os.path.join(RES, f))))
        rows.sort(key=lambda r: -float(r["on_time"]))
        L += [f"## Track {tr}: {title}", "", f"Reference: {ref}. Usable life = jobs until the rolling on-time share "
              "(50 jobs) first drops below 0.5.", "",
              "| Router | on-time | vs ref (pts) | usable life (jobs) | vs ref (jobs) | reads / job | dead at end |",
              "|---|---|---|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['router']} | {100 * float(r['on_time']):.1f} % | {ci(r['on_time_vs_ref'])} | "
                     f"{float(r['life']):.0f} | {ci(r['life_vs_ref'], k=1, dg=1)} | {float(r['reads_per_job']):.1f} | "
                     f"{float(r['dead']):.0f} |")
        L.append("")
    L += ["## Not on the board yet", "",
          "- A (bioassays; task set not frozen, needs the UCR assay files).",
          "- Learned routers (PPO, Liang's MARL, the plan critic) are not wrapped yet (backlog R1).", ""]
    out = os.path.join(ROOT, "benchmark", "LEADERBOARD.md")
    open(out, "w", newline="\n").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
