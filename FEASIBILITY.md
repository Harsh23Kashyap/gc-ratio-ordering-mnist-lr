# Feasibility

Checked 2026-12-05 on the local laptop (Apple silicon, CPU only).

## Tools

- Python 3.12 managed by uv 0.11.31 (Homebrew build).
- Pins in environment/pyproject.toml and environment/uv.lock: numpy 2.2.6, torch 2.5.1, pytest 8.4.2. Installed with `uv lock` then `uv sync --python 3.12`; the venv is 382 MB.
- environment/uv.lock sha256 733957bc6fcb3201041c93bcfa76056563f01085b342e8acf0cb6021250dbd80.

## Inputs

- MNIST idx files from the shared cache, sha256: train-images 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609, train-labels 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c, t10k-images 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6, t10k-labels f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6.
- No upstream code is executed. The attack, GradPC target and tau are reimplemented in src/gcattack.py.

## Preflight

- `pytest -q tests`: 6 passed in 20.33 s (actual local execution).
- Timing on the 10,000 image development slice: 100 epoch retrain about 17 s; 300 epoch GC at epsilon_d = 0.1 about 17 to 18 s; one full development run (GC plus retrain) about 58 s.
- The released GC step rule (plain steps of size 10 on the summed objective) diverged on the slice (loss 2.3e10 at step 0, 1.7e133 after 20 steps). Adam with step size 0.1 barely moved the loss (126 to 97 in 300 steps); Adam with step size 1.0 reached a weight residual of about 1e-11. The pinned recipe is Adam, step size 1.0, cosine decay, 300 epochs.
- A GradPC target of 100 ascent steps reached 9.6% accuracy with tau(2) = 34.7, far beyond what any epsilon_d below 1 can reach, so the target uses 10 ascent steps of 0.05 inside the epsilon_w = 1 ball.

## Fit

The primary cohort (8 seeds, 3 GC runs per seed, 42,000 training images) is estimated at 24 runs of about 2 to 4 minutes each, so 50 to 100 minutes of CPU through the heavy lock. Estimate only, scaled from the slice timings; not run.
