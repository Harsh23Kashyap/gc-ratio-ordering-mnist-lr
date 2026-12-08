"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "runs", "primary-1", "summary.json")))
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "runs", "primary-1", "progress.jsonl"))]
    for k, v in data["head"].items():
        if rows[0][k] != v:
            problems.append(f"head.{k} differs from progress.jsonl")
    if data["primary"] != summary["primary"]:
        problems.append("primary differs from summary.json")
    for k, v in data["secondary"].items():
        if summary["secondary"][k] != v:
            problems.append(f"secondary.{k} differs from summary.json")
    if len(data["runs"]) != len(rows) - 1:
        problems.append("run count differs from progress.jsonl")
    for got, src in zip(data["runs"], rows[1:]):
        for k, v in got.items():
            if src[k] != v:
                problems.append(f"run seed {src['seed']} {src['eps_d']} {src['variant']}: {k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
