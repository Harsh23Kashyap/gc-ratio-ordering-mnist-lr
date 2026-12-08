# scripts

- `run_primary.py <run name>`: the sealed primary run (8 seeds, ratios 0.03 and 0.1, both GC variants). Writes `results/runs/<run name>/progress.jsonl` and `summary.json`. About 13 minutes on a laptop CPU. Run from `environment/` with `.venv/bin/python ../scripts/run_primary.py <run name>`.
- `run_with_receipt.py <run name>`: wraps the primary run and writes a gzip receipt to `results/receipts/`.
- `baseline_dev.py`: the development-slice baseline (10,000 training and 5,000 validation images, seeds 1 and 2) written to `results/baseline-dev/`.

Use a new run name each time; never overwrite `primary-1` or `primary-rerun-1`.
