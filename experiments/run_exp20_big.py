"""
Bigger run of Experiment 20 (learned plan critic) for the paper:
  3 droplets, 30x30 chip, 5 critic seeds (Experiment 13's test tasks)
  4 droplets, 30x30 chip, 3 critic seeds (new test tasks)
  3 droplets, 40x40 chip, 3 critic seeds (new test tasks)
Every set-up: 1,200 training tasks, 300 test tasks (100 per blockage level 20/30/40%), 8 dice per test task.
Already built tasks and finished steps are skipped, so the run can be restarted after a stop.

  python experiments/run_exp20_big.py
"""
import os, subprocess, sys, time
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "exp20_rl_multi.py")
W = str(max(1, mp.cpu_count() - 1))
SETUPS = [(3, 30, 5), (4, 30, 3), (3, 40, 3)]


def run(*a):
    cmd = [sys.executable, SCRIPT, *a]
    print(">>", " ".join(a), flush=True)
    subprocess.run(cmd, check=True)


def out_dir(k, size):
    base = os.path.join(HERE, "..", "results", "rl_multi")
    return base if (k, size) == (3, 30) else os.path.join(base, f"k{k}_s{size}")


if __name__ == "__main__":
    t0 = time.time()
    for n, (k, size, seeds) in enumerate(SETUPS, 1):
        cfg = ["--droplets", str(k), "--size", str(size), "--workers", W]
        print(f"\n===== set-up {n}/3: {k} droplets, {size}x{size} chip, {seeds} seeds "
              f"({(time.time() - t0) / 60:.0f} min so far) =====", flush=True)
        run("tasks", "--set", "train", "--first", "9000000", "--n", "400", *cfg)
        run("tasks", "--set", "test", "--first", "0", "--n", "100", *cfg)
        run("collect", "--train_dice", "32", *cfg)
        for s in range(seeds):
            run("critic", "--seed", str(s), "--iters", "300", *cfg)
        run("test", "--dice", "8", *cfg)
        print(open(os.path.join(out_dir(k, size), "summary.txt")).read(), flush=True)
    print(f"\nALL DONE in {(time.time() - t0) / 60:.0f} min", flush=True)
