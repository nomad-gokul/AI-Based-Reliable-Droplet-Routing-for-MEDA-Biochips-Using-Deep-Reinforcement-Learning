"""
Experiment 23 - Difficulty tiers for the MEDA routing benchmark, from stored reference results.

No new simulation. Reads the stored result tables of Experiment 6 (blockage sweep, single
droplet) and Experiment 13 (joint planning, 2 and 3 droplets) and assigns every setting a
difficulty tier from the on-time success s* of the BEST reference router in that setting:

  easy     s* >= 0.85
  medium   0.40 <= s* < 0.85
  hard     0.10 <= s* < 0.40
  stress   s* < 0.10 and best eventual success (10x budget) >= 0.50
           (scored on eventual success and routing time only)
  excluded s* < 0.10 and best eventual success < 0.50 (mostly infeasible tasks)

The rule is defined in docs/research/benchmark_spec.md (section "Difficulty tiers").

  python experiments/exp23_tier_calibration.py
Output: results/benchmark_tiers/tiers.csv
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "results", "benchmark_tiers")


def tier(s_on, s_ev):
    if s_on >= 0.85:
        return "easy"
    if s_on >= 0.40:
        return "medium"
    if s_on >= 0.10:
        return "hard"
    return "stress" if s_ev >= 0.50 else "excluded"


def best(rows, key):
    r = max(rows, key=lambda r: (float(r[key]), float(r["ev"])))
    return r


def exp6(fname, track):
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "blockage_sweep", fname))))
    out = []
    for b in sorted({r["blockage"] for r in rows}, key=float):
        rs = [dict(r, on=r["success_deadline"], ev=r["success_no_deadline"]) for r in rows if r["blockage"] == b]
        r = best(rs, "on")
        ev = max(float(x["ev"]) for x in rs)
        out.append(dict(track=track, droplets=1, blockage=float(b), n=int(r["n"]), best_router=r["method"],
                        best_on_time=round(float(r["on"]), 3), best_eventual=round(ev, 3),
                        reachable=round(float(r["reachable_tasks"]), 3), tier=tier(float(r["on"]), ev)))
    return out


def exp13():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "joint_multi", "joint_multi_results.csv"))))
    out = []
    for k in sorted({r["droplets"] for r in rows}):
        for b in sorted({r["blockage"] for r in rows if r["droplets"] == k}, key=float):
            rs = [r for r in rows if r["droplets"] == k and r["blockage"] == b]
            for r in rs:
                r["on"] = int(r["success_deadline"]) / int(r["n"])
                r["ev"] = int(r["success_no_deadline"]) / int(r["n"])
            r = best(rs, "on")
            ev = max(x["ev"] for x in rs)
            out.append(dict(track="multi-droplet (Exp 13, 30x30, 12-electrode reshaping droplets)", droplets=int(k),
                            blockage=float(b), n=int(r["n"]), best_router=r["method"], best_on_time=round(r["on"], 3),
                            best_eventual=round(ev, 3), reachable="", tier=tier(r["on"], ev)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = (exp6("blockage_results_soft_30.csv", "blockage soft (Exp 6, 30x30, 3x3 droplet)")
            + exp6("blockage_results_soft_30_worn.csv", "blockage soft + worn (Exp 6)")
            + exp6("blockage_results_hard_30_worn.csv", "blockage hard walls + worn (Exp 6, 1x1 droplet)")
            + exp13())
    with open(os.path.join(OUT, "tiers.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['track'][:34]:34s} k={r['droplets']} b={r['blockage']:.1f}  on={r['best_on_time']:.3f} "
              f"ev={r['best_eventual']:.3f}  {r['tier']:8s} ({r['best_router']})")


if __name__ == "__main__":
    main()
