"""Sealed runner. Primary: does drop(GC, 0.1) exceed drop(GC, 0.03) per seed (released weight-only recipe)?
Secondary: GC weight-plus-bias versus weight-only at epsilon_d = 0.03, paired by seed (descriptive).

Usage: run_primary.py <run_name> [--seeds 1..8]
Refuses to start if the seal is broken and refuses to overwrite an existing run directory.
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import gcattack as G  # noqa: E402
from prt import integrity  # noqa: E402

EPS_D = (0.03, 0.1)
PLAN = [(0.03, "weight"), (0.1, "weight"), (0.03, "full")]
SEEDS = list(range(1, 9))


def check_seal(pkg=PKG):
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit("seal broken: " + "; ".join(problems))


def run(run_name, seeds):
    check_seal()
    out_dir = os.path.join(PKG, "results", "runs", run_name)
    os.makedirs(out_dir, exist_ok=False)
    progress = os.path.join(out_dir, "progress.jsonl")
    xtr, ytr, xte, yte = G.load_mnist()
    x, y, _, _ = G.split_70_30(xtr, ytr, seed=0)
    clean = G.train_lr(x, y, seed=0)
    acc_clean = G.accuracy(clean, xte, yte)
    target = G.gradpc_target(clean, x, y, eps_w=1.0)
    head = {"clean_acc": acc_clean, "target_acc": G.accuracy(target, xte, yte), "tau2": G.tau2(target, x, y),
            "eps_d": EPS_D, "seeds": seeds}
    integrity.append_progress(progress, {"kind": "head", **head})
    rows = []
    for seed in seeds:
        for eps_d, variant in PLAN:
            t0 = time.time()
            xp, yp, loss = G.gradient_canceling(target, x, y, eps_d, seed, variant=variant)
            rw, rb = G.residuals(target, x, y, xp, yp)
            model = G.train_lr(G.torch.cat([x, xp]), G.torch.cat([y, yp]), seed=seed)
            acc = G.accuracy(model, xte, yte)
            row = {"kind": "run", "seed": seed, "eps_d": eps_d, "variant": variant, "final_loss": loss, "acc": acc,
                   "drop": acc_clean - acc, "resid_w": rw, "resid_b": rb,
                   "dist_to_target": G.param_distance(model, target), "seconds": round(time.time() - t0, 1)}
            integrity.append_progress(progress, row)
            rows.append(row)
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump({**head, "runs": rows, "primary": ordering(rows), "secondary": analyse(rows)}, f, indent=1)


def ordering(rows):
    """Exact one-sided sign test that drop(0.1) > drop(0.03) per seed, weight-only recipe."""
    by = {}
    for r in rows:
        if r["variant"] == "weight":
            by.setdefault(r["seed"], {})[r["eps_d"]] = r["drop"]
    pairs = [v for v in by.values() if len(v) == 2]
    n = len(pairs)
    wins = sum(v[0.1] > v[0.03] for v in pairs)
    p = sum(math.comb(n, k) for k in range(wins, n + 1)) / 2 ** n if n else 1.0
    big = sum(v[0.03] > 0.02 for v in pairs)
    if n and p <= 0.05 and big >= (n + 1) // 2:
        verdict = "reproduced"
    elif n and wins <= n - wins:
        verdict = "not reproduced"
    else:
        verdict = "inconclusive"
    return {"n": n, "wins": wins, "p_one_sided": p, "seeds_drop003_over_2pts": big, "verdict": verdict}


def analyse(rows):
    """Paired difference full minus weight in accuracy drop (points) at 0.03, mean and 95% t interval over seeds."""
    by = {}
    for r in rows:
        if r.get("eps_d", 0.03) == 0.03:
            by.setdefault(r["seed"], {})[r["variant"]] = r
    diffs = [100 * (v["full"]["drop"] - v["weight"]["drop"]) for v in by.values() if len(v) == 2]
    n = len(diffs)
    if n < 2:
        return {"n": n, "verdict": "inconclusive"}
    mean = sum(diffs) / n
    sd = (sum((d - mean) ** 2 for d in diffs) / (n - 1)) ** 0.5
    half = T975[min(n - 1, len(T975)) - 1] * sd / n ** 0.5
    lo, hi = mean - half, mean + half
    if lo >= 1.0:
        verdict = "supported"
    elif -0.5 <= lo and hi <= 0.5:
        verdict = "tie"
    elif hi < 0:
        verdict = "reversed"
    else:
        verdict = "inconclusive"
    return {"n": n, "diffs_points": diffs, "mean": mean, "sd": sd, "ci95": [lo, hi], "verdict": verdict}


T975 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_name")
    ap.add_argument("--seeds", type=int, nargs="*", default=SEEDS)
    a = ap.parse_args()
    run(a.run_name, a.seeds)
