# Gradient Canceling ratio ordering on MNIST logistic regression

An independent reimplementation and test of one result from Lu, Kamath and Yu, "Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks", ICML 2023 (arXiv 2303.03592v3), with a small web application for reading the runs.

## Question

Table 2 of the paper reports that Gradient Canceling (GC) lowers the test accuracy of multinomial logistic regression on MNIST by 22.97 points at poison ratio epsilon_d = 0.03 and by 63.83 points at 0.1. Does the larger ratio give the larger drop in a separate reimplementation?

## Finding

Not reproduced under our setup. Drop(0.1) was larger than drop(0.03) in 2 of 8 seeds (one-sided sign test p = 0.965); the sealed protocol required at least 7 of 8 for "reproduced". The control is the same attack at the smaller ratio on the same seed. Mean drop over 8 seeds: 22.39 points at 0.03 (range 14.81 to 34.14) and 16.81 points at 0.1 (range 10.49 to 28.24), each scored on the 10,000 MNIST test images. Clean model 91.90% (paper 92.35%); our GradPC target 60.16%, a 31.74 point drop (paper 70.87); tau(2) of our target 3.90 (paper 1.15).

Main limit: our target is weaker than the paper's, GC uses Adam because the released step rule diverged in a smoke test, and retraining is 100 epochs of SGD. We read the disagreement as a difference in setup, not as evidence against the paper's result.

Secondary (descriptive): also cancelling the bias gradient changed the drop at 0.03 by a mean of minus 1.61 points over 8 seeds (95% t interval minus 7.52 to 4.30), which is inconclusive. Control: weight-only GC with the same seed, target, budget and optimizer.

Details: FINDINGS.md, CLAIMS.md, claims.json.

## What was done

- Reproduced (attempted): the Table 2 MNIST logistic regression GC row at epsilon_d = 0.03 and 0.1, with a GradPC target and the tau(2) threshold, reimplemented in `src/gcattack.py`. The upstream research code has no license, so it was neither copied nor run.
- Extended and measured: GC that cancels weight and bias gradients, against the weight-only variant of the released script.
- Checked: an independent validator recomputed all 24 cells from the progress log (23 of 23 checks, 8 of 8 planted corruptions rejected), and a clean rerun into a new directory gave all 24 drops bit-equal.
- Application (`website/`): a seed list, an evidence sheet, a seed comparison, a step-through of one run and a JSON export, built around one slope chart with the paper's Table 2 line drawn dashed.

## How to run

Python 3.12, CPU only, no credentials. From this folder:

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 validate/validate_primary.py primary-1 "$(mktemp -d)/primary-1-validation.json"
python3 validate/validate_primary.py primary-rerun-1 "$(mktemp -d)/primary-rerun-1-validation.json"
python3 environment/check_mnist.py
```

The MNIST idx gzip files must sit in the path named by `CACHE` in `src/gcattack.py`; their sha256 values are in FEASIBILITY.md and SOURCES.md. The primary run takes about 13 minutes on a laptop CPU: `cd environment && .venv/bin/python ../scripts/run_primary.py <new run name>`. A clean rerun is the same command with another new run name, then `python3 validate/compare_rerun.py primary-1 <new run name> "<command used>"`, which writes `results/rerun.json`.

Website:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The preview binds 127.0.0.1.

## Evidence labels

Each claim in claims.json carries one label: `actual local execution` (run here), `separately implemented local validation` (the validator), `clean rerun`, `authored diagnostic` (our reading of the cause), `proposed` (the paper's reported numbers) and `unrun`.

## Limits

- One model row (logistic regression on MNIST) and one target; nothing here speaks to the paper's neural network rows, its defenses or its absolute numbers.
- 8 seeds sharing one target; the seed is the only independent unit.
- The seed spread at a fixed budget (14.81 to 34.14 points at 0.03) may come from the short SGD retrain. A converged retrain and a target near the paper's tau = 1.15 are unrun.
- The validator does not check the 42,000 / 18,000 split or dataset hashes, which the outputs do not record.

## Licenses and credits

Our code is under the MIT License (LICENSE). Data and third-party terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The paper is cited by its arXiv id 2303.03592.

Built by Harsh Kashyap.

An independent study of "Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks" (Lu, Kamath and Yu); not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
