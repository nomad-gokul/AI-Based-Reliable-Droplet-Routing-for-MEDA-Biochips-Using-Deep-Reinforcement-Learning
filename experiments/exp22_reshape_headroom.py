"""
Experiment 22 - how much could droplet reshaping help in Liang et al.'s simulator? (backlog A1)

medaroute/liang_env.py now lets a 7 x 7 droplet change to an equal-area rectangle
(SHAPES: 7x7, 6x8, 8x6, 5x10, 10x5; a reshape succeeds with the mean health of the new
footprint). Before building the reshaping planner (A2), this measures the headroom on the
chips of Experiment 21's protocol: the health-aware planner (no reshaping) plays 2,000 games
in a row on one chip (30 x 60, 2 droplets), and at every step of every unfinished droplet we
record the move-success probability of its 7 x 7 footprint and that of the best of the five
shapes at the same centre. Nothing here changes how the games are played.

  python experiments/exp22_reshape_headroom.py            # 2 droplets, degrade 0.5 / 1.0, chips 0-4
Outputs: results/liang_reshape/headroom_steps.csv (per game quarter), headroom_summary.csv
"""
import argparse, csv, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import liang_env as le

OUT = os.path.join(ROOT, "results", "liang_reshape")
W, L = 30, 60


class Recorder(le.PlannerAgent):
    def __init__(self):
        super().__init__(health_aware=True)
        self.rows = []      # (p7, pbest, best shape) per droplet-step

    def reset(self, env):
        super().reset(env)
        self.maps_p = le.shape_prob_maps(env.m_health)   # health changes only between games

    def act(self, env):
        rm = env.routing_manager
        for d, done in zip(rm.droplets, rm.getTaskStatus()):
            if not done:
                ps = self.maps_p[:, d.y_center, d.x_center]
                self.rows.append((ps[0], ps.max(), int(ps.argmax())))
        return super().act(env)


def job(arg):
    n, deg, chip, games = arg
    t0 = time.time()
    env = le.make_env(W, L, n, deg, seed=chip)
    tasks = le.task_list(env, games, chip)
    rec = Recorder()
    per_q = []
    q = games // 4
    for g, t in enumerate(tasks):
        start = len(rec.rows)
        r = le.run_episode(env, t, rec)
        per_q.append((g // q, start, len(rec.rows), r["success"]))
    a = np.array([r[:2] for r in rec.rows])
    shapes = np.array([r[2] for r in rec.rows])
    out = []
    for quarter in range(4):
        idx = [(s, e) for qq, s, e, _ in per_q if qq == quarter]
        sel = np.concatenate([np.arange(s, e) for s, e in idx]) if idx else np.array([], int)
        p7, pb = a[sel, 0], a[sel, 1]
        gain = pb - p7
        succ = np.mean([sc for qq, _, _, sc in per_q if qq == quarter]) * 100
        out.append(dict(agents=n, degrade=deg, chip=chip, quarter=quarter + 1, steps=len(sel),
                        all_arrived=round(succ, 1), p7_mean=round(p7.mean(), 4), pbest_mean=round(pb.mean(), 4),
                        gain_mean=round(gain.mean(), 4), share_gain_005=round(np.mean(gain > 0.05) * 100, 2),
                        share_gain_020=round(np.mean(gain > 0.20) * 100, 2),
                        exp_steps_7=round(np.mean(1 / np.maximum(p7, 1e-3)), 3),
                        exp_steps_best=round(np.mean(1 / np.maximum(pb, 1e-3)), 3),
                        share_best_not_square=round(np.mean(shapes[sel] != 0) * 100, 2)))
    print(f"{n} droplets degrade {deg} chip {chip}: done in {time.time() - t0:.0f}s; last quarter "
          f"p7 {out[-1]['p7_mean']:.3f} best {out[-1]['pbest_mean']:.3f} gain>0.05 on {out[-1]['share_gain_005']:.1f}% of steps",
          flush=True)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--agents", type=int, default=2)
    p.add_argument("--degrade", type=float, nargs="+", default=[0.5, 1.0])
    p.add_argument("--chips", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    p.add_argument("--games", type=int, default=2000)
    p.add_argument("--procs", type=int, default=10)
    args = p.parse_args()
    os.makedirs(OUT, exist_ok=True)
    jobs = [(args.agents, d, c, args.games) for d in args.degrade for c in args.chips]
    t0 = time.time()
    with Pool(min(args.procs, len(jobs))) as pool:
        rows = [r for out in pool.map(job, jobs) for r in out]
    path = os.path.join(OUT, "headroom_steps.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    # summary over chips: mean and 95% CI (t, 5 chips) per degrade and quarter
    keys = ["all_arrived", "p7_mean", "pbest_mean", "gain_mean", "share_gain_005", "share_gain_020",
            "exp_steps_7", "exp_steps_best", "share_best_not_square"]
    summ = []
    for d in args.degrade:
        for qq in range(1, 5):
            sel = [r for r in rows if r["degrade"] == d and r["quarter"] == qq]
            row = dict(agents=args.agents, degrade=d, quarter=qq, chips=len(sel))
            for k in keys:
                v = np.array([r[k] for r in sel], float)
                ci = 2.776 * v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else 0.0
                row[k] = round(v.mean(), 4); row[k + "_ci"] = round(ci, 4)
            summ.append(row)
            print(f"degrade {d} quarter {qq}: arrived {row['all_arrived']:.1f}%  p7 {row['p7_mean']:.3f}  "
                  f"best shape {row['pbest_mean']:.3f} (+{row['gain_mean']:.3f} +- {row['gain_mean_ci']:.3f})  "
                  f"gain>0.05 on {row['share_gain_005']:.1f}% of steps  expected steps per move "
                  f"{row['exp_steps_7']:.2f} -> {row['exp_steps_best']:.2f}")
    with open(os.path.join(OUT, "headroom_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(summ[0].keys()))
        w.writeheader(); w.writerows(summ)
    print(f"total {time.time() - t0:.0f}s")
