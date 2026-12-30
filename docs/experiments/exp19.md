# Experiment 19: Where could a learned router win at all? (headroom audit)

[<- Experiment 18](exp18.md) · [All experiments](README.md) · [Experiment 20 ->](exp20.md)

| | |
|---|---|
| **Question** | How much room does any learned router have over our planners, measured with upper bounds? |
| **Result** | Single droplet: +1 to +4 tasks of 300. Execution decisions (who goes first): at most +0.3 to +3 pts; re-planning after every failure hurts (-10 to -18 pts). The real room is choosing the joint plan for 3 droplets: +7.9 pts. |
| **Type** | Positive and negative results |
| **When** | 1 Dec 2026 (phase: Learning) |
| **Scripts** | [`experiments/exp19_rl_headroom.py`](../../experiments/exp19_rl_headroom.py) |
| **Library code** | [`medaroute/multi.py`](../../medaroute/multi.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/rl_headroom/`](../../results/rl_headroom/) |

## Set-up, results and findings

A learned router can only beat a planner if the *best possible* router is clearly better than that planner. So
before training more agents we measured that room with upper bounds
([`exp19_rl_headroom.py`](../../experiments/exp19_rl_headroom.py), same tasks as the earlier experiments, common random numbers).

| Setting | Our best planner | Upper bound | Room |
|---|:---:|:---:|:---:|
| One droplet, 40% blocked (Exp 7b, of 300) | 194 | 195 (exact optimum) | **+1** |
| One droplet, 50% blocked | 121 | 125 | +4 |
| 2 droplets, 30% blocked: who goes first while moving | 59.0% | 59.3% (best order in hindsight) | +0.3 pts |
| 2 droplets, 40% blocked: who goes first | 26.7% | 28.0% | +1.3 pts |
| 3 droplets, 30% blocked: who goes first | 50.3% | 53.3% | +3.0 pts |
| 2 droplets, 30% / 40%: each droplet alone on the chip | 59.0% / 26.7% | 70.3% / 39.3% | +11 / +13 pts (mostly unavoidable) |
| 3 droplets, 30% / 40%: each droplet alone on the chip | 50.3% / 16.3% | 73.7% / 30.3% | +23 / +14 pts (mostly unavoidable) |
| 3 droplets, all levels: which joint plan to run (Exp 20) | 54.0% | 61.8% (best candidate in hindsight) | **+7.9 pts** |

- **One droplet:** nothing to win. Our best PPO (Experiment 7) is already close to the proven optimum (187 vs 195 tasks at 40% blocked).
- **Execution decisions** (which droplet goes first when plans meet) are worth at most 1.3 points with 2 droplets
  and 3 points with 3, even for an all-knowing chooser. **Re-planning after every failed move hurts**: −10 to −18
  points (the droplets have to stop while the new plan is made).
- **The real room is in choosing the joint plan** for 3 droplets: up to +7.9 points. Experiment 20 goes after it.

## Protocol as documented in the script

`experiments/exp19_rl_headroom.py`:

```text
Experiment 19 - Where could a learned (deep RL) router beat our planners at all?

A learned router can only beat a planner if the best possible router is clearly
better than that planner. This experiment measures that room ("headroom") with
upper bounds, on the same tasks as the earlier experiments:

  single droplet   the exact deadline-optimal router vs health-aware A*
                   (Experiment 7b, read from results/health_ppo/)
  several droplets (Experiments 12/13 tasks, 30x30 chip, reshaping droplets)
     Joint plan (Exp 13)          Conflict-Based Search + action dependency graph
     + order switching            a droplet that is only waiting for the planned
                                  order (it is physically free to move) goes now
     best of the two, per run     knows the dice in advance and picks the better
                                  of the two for every run: an upper bound for ANY
                                  policy that only decides who goes first
     + re-plan after a failure    after every failed move, wait until no droplet is
                                  moving and re-plan all droplets jointly
     Independent droplets (bound) every droplet routed as if it were alone on the
                                  chip: no router that shares the chip can do better
                                  except by luck
  hidden defects   oracle vs our Bayesian router (Experiment 18, read from results/)

Execution runs use common random numbers, so every method sees the same dice.

  python experiments/exp19_rl_headroom.py --droplets 2 3 --levels 0.2 0.3 0.4 --n 100 --tag a
  python experiments/exp19_rl_headroom.py --summary
Outputs: results/rl_headroom/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp19_rl_headroom.py --droplets 2 3 --levels 0.2 0.3 0.4 --n 100 --tag a
python experiments/exp19_rl_headroom.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp19_rl_headroom.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--levels` | `[0.2, 0.3, 0.4]` | float (nargs +) |  |
| `--n` | `100` | int |  |
| `--reps` | `3` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  |  |
| `--summary` | `flag` |  |  |

## Result files in the repository

- `results/rl_headroom/` (9 files): `headroom_multi.csv`, `headroom_single.csv`, `rl_headroom.png`, `runs_k2_0.2.jsonl`, `runs_k2_0.3.jsonl`, `runs_k2_0.4.jsonl`, `runs_k3_0.2.jsonl`, `runs_k3_0.3.jsonl`, `runs_k3_0.4.jsonl`
