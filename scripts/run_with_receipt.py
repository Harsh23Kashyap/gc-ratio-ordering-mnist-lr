"""Run the sealed primary runner once and keep a gzip receipt of the call.

Usage: run_with_receipt.py <run_name>
The receipt goes to results/receipts/<run_name>.json.gz and is never overwritten.
"""
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

run_name = sys.argv[1]
env_dir = os.path.join(PKG, "environment")
cmd = [os.path.join(env_dir, ".venv", "bin", "python"), os.path.join(PKG, "scripts", "run_primary.py"), run_name]
inputs = [os.path.join(PKG, p) for p in ("scripts/run_primary.py", "src/gcattack.py", "PROTOCOL.md", "environment/uv.lock")]
rec = integrity.run_with_receipt(cmd, os.path.join(PKG, "results", "receipts", run_name + ".json.gz"),
                                 cwd=env_dir, timeout=4 * 3600, inputs=inputs)
print(f"returncode={rec['returncode']} timed_out={rec['timed_out']} seconds={rec['seconds']}")
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
