"""Independent validator for a sealed primary run.

Reads only raw outputs (progress.jsonl, summary.json, the gzip receipt), results/freeze.json and the
definitions in PROTOCOL.md. It does not import the producer code in src/ or scripts/.

Usage: python3 validate/validate_primary.py <run_name> [<output json name>]
Writes results/<run_name>-validation.json (never overwrites).
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

# From PROTOCOL.md: seeds 1 to 8; per seed, in order, weight 0.03, weight 0.1, full 0.03.
SEEDS = list(range(1, 9))
PLAN = [(0.03, "weight"), (0.1, "weight"), (0.03, "full")]
N_TEST = 10000  # MNIST test images used for scoring
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def t_quantile_975(df):
    """0.975 quantile of Student t by Simpson integration of the density and bisection."""
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))

    def cdf(x):
        n = 4000
        h = x / n
        s = 0.0
        for i in range(n + 1):
            t = i * h
            w = 1 if i in (0, n) else (4 if i % 2 else 2)
            s += w * c * (1 + t * t / df) ** (-(df + 1) / 2)
        return 0.5 + s * h / 3

    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < 0.975 else (lo, mid)
    return (lo + hi) / 2


def recompute(rows):
    """Primary endpoint and secondary interval from PROTOCOL.md definitions."""
    cell = {(r["seed"], r["eps_d"], r["variant"]): r for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    wins = sum(cell[(s, 0.1, "weight")]["drop"] > cell[(s, 0.03, "weight")]["drop"] for s in seeds)
    n = len(seeds)
    p = sum(math.comb(n, k) for k in range(wins, n + 1)) / 2 ** n
    big = sum(cell[(s, 0.03, "weight")]["drop"] > 0.02 for s in seeds)
    if wins >= 7 and big >= 4:
        verdict = "reproduced"
    elif wins <= 4:
        verdict = "not reproduced"
    else:
        verdict = "inconclusive"
    diffs = [100 * (cell[(s, 0.03, "full")]["drop"] - cell[(s, 0.03, "weight")]["drop"]) for s in seeds]
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    half = t_quantile_975(n - 1) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if lo >= 1.0:
        h2 = "supported"
    elif lo >= -0.5 and hi <= 0.5:
        h2 = "tie"
    elif hi < 0:
        h2 = "reversed"
    else:
        h2 = "inconclusive"
    return {"wins": wins, "n": n, "p_one_sided": p, "seeds_drop003_over_2pts": big, "verdict": verdict,
            "h2_diffs_points": diffs, "h2_mean": mean, "h2_sd": sd, "h2_ci95": [lo, hi], "h2_verdict": h2}


def check(head, rows, summary):
    """Return a list of (name, ok, detail). Every check must hold for the run to pass."""
    out = []

    def add(name, ok, detail=""):
        out.append((name, bool(ok), detail))

    add("head has clean_acc, target_acc, tau2", all(k in head for k in ("clean_acc", "target_acc", "tau2")))
    add("head seeds are 1 to 8", head.get("seeds") == SEEDS, str(head.get("seeds")))
    add("24 run rows", len(rows) == len(SEEDS) * len(PLAN), f"{len(rows)} rows")
    expected = [(s, e, v) for s in SEEDS for e, v in PLAN]
    got = [(r.get("seed"), r.get("eps_d"), r.get("variant")) for r in rows]
    add("rows follow the protocol order (seed, then weight 0.03, weight 0.1, full 0.03)", got == expected)
    add("each (seed, eps_d, variant) cell appears exactly once", sorted(set(got)) == sorted(expected) and len(set(got)) == len(got))
    integral = all(abs(x * N_TEST - round(x * N_TEST)) < 1e-6 for x in [head.get("clean_acc", 0.5)] + [r["acc"] for r in rows])
    add("accuracies are counts out of 10,000 test images", integral)
    add("drop = clean_acc minus acc for every row",
        all(abs(r["drop"] - (head["clean_acc"] - r["acc"])) < TOL for r in rows))
    add("accuracies in [0, 1] and target below clean", all(0 <= r["acc"] <= 1 for r in rows) and head["target_acc"] < head["clean_acc"])
    add("residuals and distances are finite and non-negative",
        all(math.isfinite(r[k]) and r[k] >= 0 for r in rows for k in ("resid_w", "resid_b", "dist_to_target", "final_loss")))
    if summary is not None:
        add("summary head equals progress head", all(summary.get(k) == head.get(k) for k in ("clean_acc", "target_acc", "tau2", "seeds")))
        add("summary runs equal progress rows in order", summary.get("runs") == rows)
    try:
        rec = recompute(rows)
    except (KeyError, ZeroDivisionError) as exc:
        add("endpoint recomputable", False, repr(exc))
        return out, None
    if summary is not None:
        sp, ss = summary.get("primary", {}), summary.get("secondary", {})
        add("primary wins match", sp.get("wins") == rec["wins"], f"reported {sp.get('wins')}, recomputed {rec['wins']}")
        add("primary p matches", abs(sp.get("p_one_sided", -1) - rec["p_one_sided"]) < 1e-12)
        add("drop(0.03) > 2 points count matches", sp.get("seeds_drop003_over_2pts") == rec["seeds_drop003_over_2pts"])
        add("primary verdict matches", sp.get("verdict") == rec["verdict"], rec["verdict"])
        add("H2 paired differences match", len(ss.get("diffs_points", [])) == rec["n"] and
            all(abs(a - b) < 1e-9 for a, b in zip(ss.get("diffs_points", []), rec["h2_diffs_points"])))
        add("H2 mean and sd match", abs(ss.get("mean", 1e9) - rec["h2_mean"]) < 1e-9 and abs(ss.get("sd", 1e9) - rec["h2_sd"]) < 1e-9)
        add("H2 interval matches within 0.01 points", all(abs(a - b) < 0.01 for a, b in zip(ss.get("ci95", [1e9, 1e9]), rec["h2_ci95"])))
        add("H2 verdict matches", ss.get("verdict") == rec["h2_verdict"], rec["h2_verdict"])
    return out, rec


def load(run_name):
    rdir = os.path.join(PKG, "results", "runs", run_name)
    with open(os.path.join(rdir, "progress.jsonl")) as f:
        lines = [json.loads(x) for x in f if x.strip()]
    head = [x for x in lines if x.get("kind") == "head"]
    rows = [x for x in lines if x.get("kind") == "run"]
    spath = os.path.join(rdir, "summary.json")
    summary = json.load(open(spath)) if os.path.exists(spath) else None
    return rdir, lines, head, rows, summary


def corruption_tests(head, rows, summary):
    """Each planted corruption must make at least one check fail."""
    tests = []

    def rejected(h, r, s):
        res, _ = check(h, r, s)
        return not all(ok for _, ok, _ in res)

    r = copy.deepcopy(rows)
    r[0], r[1] = r[1], r[0]
    tests.append(("reorder: swap the first two progress rows", rejected(head, r, summary)))
    r = copy.deepcopy(rows)
    r[4]["acc"] = round(r[4]["acc"] - 0.05, 4)
    r[4]["drop"] = head["clean_acc"] - r[4]["acc"]
    tests.append(("score change: lower one accuracy by 5 points, drop kept consistent", rejected(head, r, summary)))
    r = copy.deepcopy(rows)
    r[7]["drop"] += 0.001
    tests.append(("score change: drop edited without its accuracy", rejected(head, r, summary)))
    r = copy.deepcopy(rows)[:-3]
    tests.append(("membership change: remove seed 8", rejected(head, r, summary)))
    r = copy.deepcopy(rows)
    r[3]["seed"] = 9
    tests.append(("membership change: relabel one row as seed 9", rejected(head, r, summary)))
    r = copy.deepcopy(rows)
    r[0]["variant"], r[2]["variant"] = "full", "weight"
    tests.append(("label flip: swap weight and full labels for seed 1", rejected(head, r, summary)))
    r = copy.deepcopy(rows)
    r[0]["eps_d"], r[1]["eps_d"] = 0.1, 0.03
    tests.append(("label flip: swap eps_d labels for seed 1", rejected(head, r, summary)))
    s = copy.deepcopy(summary)
    s["primary"]["wins"] += 1
    tests.append(("summary tamper: wins plus one", rejected(head, rows, s)))
    return tests


def main():
    run_name = sys.argv[1] if len(sys.argv) > 1 else "primary-1"
    out_name = sys.argv[2] if len(sys.argv) > 2 else f"{run_name}-validation.json"
    rdir, lines, heads, rows, summary = load(run_name)
    checks = [("exactly one head line, first in the file", len(heads) == 1 and lines[0].get("kind") == "head", "")]
    head = heads[0] if heads else {}
    res, rec = check(head, rows, summary)
    checks += res

    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    now = {p: sha256(os.path.join(PKG, p)) for p in seal["files"]}
    checks.append(("sealed files unchanged (sha256 against results/freeze.json)", now == seal["files"],
                   ", ".join(p for p in now if now[p] != seal["files"][p])))
    rpath = os.path.join(PKG, "results", "receipts", run_name + ".json.gz")
    if os.path.exists(rpath):
        rc = json.load(gzip.open(rpath))
        ins = {os.path.relpath(k, PKG): v for k, v in rc.get("input_sha256", {}).items()}
        checks.append(("receipt exit code 0 and not timed out", rc.get("returncode") == 0 and not rc.get("timed_out"), ""))
        checks.append(("receipt input hashes equal the seal", all(seal["files"].get(k) == v for k, v in ins.items()) and bool(ins), ""))
    else:
        checks.append(("receipt present", None, "no receipt for this run; rerun was launched without the receipt wrapper"))

    ctests = corruption_tests(head, rows, summary)
    inputs = {os.path.relpath(os.path.join(rdir, f), PKG): sha256(os.path.join(rdir, f)) for f in sorted(os.listdir(rdir))}
    inputs["results/freeze.json"] = sha256(os.path.join(PKG, "results", "freeze.json"))
    if os.path.exists(rpath):
        inputs[os.path.relpath(rpath, PKG)] = sha256(rpath)
    hard = [c for c in checks if c[1] is not None]
    passed = all(ok for _, ok, _ in hard) and all(r for _, r in ctests)
    record = {
        "validator": "validate/validate_primary.py",
        "run": run_name,
        "inputs": inputs,
        "passed": passed,
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
        "corruption_tests": [{"name": n, "rejected": r} for n, r in ctests],
        "recomputed": None if rec is None else {
            "primary_endpoint": rec["wins"], "n_seeds": rec["n"], "p_one_sided": rec["p_one_sided"],
            "seeds_drop003_over_2pts": rec["seeds_drop003_over_2pts"], "verdict": rec["verdict"],
            "h2_mean_points": rec["h2_mean"], "h2_ci95_points": rec["h2_ci95"], "h2_verdict": rec["h2_verdict"],
            "t_quantile_975_df": [rec["n"] - 1, t_quantile_975(rec["n"] - 1)],
            "clean_acc": head.get("clean_acc"), "target_acc": head.get("target_acc"), "tau2": head.get("tau2"),
        },
        "not_checked": ["the 42,000 / 18,000 split and dataset hashes are not visible in the run outputs; only the 10,000 test denominator is checked"],
    }
    path = os.path.join(PKG, "results", out_name)
    with open(path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed={passed} checks={sum(ok is True for _, ok, _ in checks)}/{len(hard)} "
          f"corruptions_rejected={sum(r for _, r in ctests)}/{len(ctests)} wins={rec and rec['wins']}")


if __name__ == "__main__":
    main()
