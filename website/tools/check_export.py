"""Check an exported seed sheet against the bundled data.json. Usage: python3 website/tools/check_export.py <export.json>"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
FIELDS = ("seed", "eps_d", "variant", "acc", "drop", "resid_w", "resid_b", "dist_to_target")


def main(path):
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if not data_path:
        return ["no bundled data.json"]
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        return ["bundled data.json does not match its own data_sha256"]
    ex = json.load(open(path))
    problems = []
    if ex.get("schema") != 1 or ex.get("kind") != "seed-sheet":
        problems.append("not a seed sheet with schema 1")
    if ex.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the bundled data")
    if ex.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not ex.get("claim_ids") or not set(ex["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    for key, seed_key in (("runs", "seed"), ("compare_runs", "compare_seed")):
        seed = ex.get(seed_key)
        want = sorted(([r[k] for k in FIELDS] for r in data["runs"] if r["seed"] == seed), key=str)
        got = sorted(([r.get(k) for k in FIELDS] for r in ex.get(key, [])), key=str)
        if not want or got != want:
            problems.append(f"{key} for seed {seed} do not match the bundled runs")
        for r in ex.get(key, []):
            if abs(data["head"]["clean_acc"] - r["acc"] - r["drop"]) > 1e-9:
                problems.append(f"{key}: drop is not clean accuracy minus accuracy for seed {seed} {r['eps_d']} {r['variant']}")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
