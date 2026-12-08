# src

`gcattack.py`: our reimplementation of the multinomial logistic regression model, the GradPC target, the tau(2) reachability threshold and Gradient Canceling (weight-only and weight plus bias). Sealed in `results/freeze.json`; do not edit.

Used by `scripts/run_primary.py` and `tests/test_gc.py`. MNIST is read from the path in `CACHE`.
