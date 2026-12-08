"""Compare a clean rerun against the sealed primary run by the PROTOCOL.md rerun tolerance.

Rule (PROTOCOL.md, Rerun tolerance): same primary verdict, win count within 1, each drop within 1 point.
Reads only progress.jsonl and summary.json of both runs. Writes results/rerun.json (never overwrites).

Usage: python3 validate/compare_rerun.py <original run> <rerun> <command string>
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def load(name):
    with open(os.path.join(PKG, "results", "runs", name, "summary.json")) as f:
        return json.load(f)


def main():
    a_name, b_name, command = sys.argv[1], sys.argv[2], sys.argv[3]
    a, b = load(a_name), load(b_name)
    diffs, info = [], []
    if a["primary"]["verdict"] != b["primary"]["verdict"]:
        diffs.append({"field": "primary.verdict", "original": a["primary"]["verdict"], "rerun": b["primary"]["verdict"]})
    if abs(a["primary"]["wins"] - b["primary"]["wins"]) > 1:
        diffs.append({"field": "primary.wins", "original": a["primary"]["wins"], "rerun": b["primary"]["wins"]})
    key = lambda r: (r["seed"], r["eps_d"], r["variant"])
    ra, rb = {key(r): r for r in a["runs"]}, {key(r): r for r in b["runs"]}
    if set(ra) != set(rb):
        diffs.append({"field": "runs membership", "original": len(ra), "rerun": len(rb)})
    max_dd = 0.0
    for k in sorted(set(ra) & set(rb)):
        dd = abs(ra[k]["drop"] - rb[k]["drop"])
        max_dd = max(max_dd, dd)
        if dd > 0.01 + 1e-12:
            diffs.append({"field": f"runs[{k}].drop", "original": ra[k]["drop"], "rerun": rb[k]["drop"]})
    exact_runs = all(ra[k]["drop"] == rb[k]["drop"] for k in ra if k in rb)
    for f in ("clean_acc", "target_acc", "tau2"):
        info.append({"field": f, "original": a[f], "rerun": b[f], "equal": a[f] == b[f]})
    info.append({"field": "secondary.verdict", "original": a["secondary"]["verdict"], "rerun": b["secondary"]["verdict"]})
    info.append({"field": "max abs drop difference (points)", "value": 100 * max_dd, "all drops bit-equal": exact_runs})
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1, python -B, "
                       "new run directory; data read from the shared MNIST cache (no model or result caches exist in the runner)",
        "original_run": f"results/runs/{a_name}",
        "rerun_run": f"results/runs/{b_name}",
        "commands": [command],
        "compared": ["primary.verdict", "primary.wins", "runs[*].drop"],
        "excluded_fields": ["runs[*].seconds"],
        "tolerances": {"primary.verdict": "exact", "primary.wins": "within 1", "runs[*].drop": "within 0.01 (1 point)"},
        "informational": info,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={not diffs} differences={len(diffs)} max_drop_diff_points={100 * max_dd:.4f} bit_equal={exact_runs}")


if __name__ == "__main__":
    main()
