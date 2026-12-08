# Protocol

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. Nothing on the evaluation cohort (MNIST test set) has been run. The development baseline (BASELINE_FIDELITY.md) failed its ordering criterion, and this protocol was shaped by that result before the seal.

## Question

Primary: with the reimplemented Gradient Canceling (src/gcattack.py, weight gradient only as in the released LR script) on full-scale MNIST logistic regression, does a larger poison ratio give a larger accuracy drop, drop(epsilon_d = 0.1) > drop(epsilon_d = 0.03), as Table 2 of arXiv 2303.03592v3 reports (63.83 versus 22.97 points)?

Secondary: does cancelling the bias gradient as well change the drop at epsilon_d = 0.03?

## Hypothesis

H1 (paper's ordering): drop(0.1) exceeds drop(0.03) in a clear majority of seeds and drop(0.03) exceeds 2 points in at least half of them. The development slice showed the reverse in 4 of 4 pairs, so a "not reproduced" result is a live outcome, not a formality.

H2 (secondary, descriptive): full cancellation raises the drop at 0.03 by at least 1 point. Mechanism check: the bias residual of the mixed gradient at the target is lower for the full variant, and the retrained model is closer to the target in L2.

## Data

MNIST from the shared cache (sha256 values in FEASIBILITY.md). The 60,000 training images are split 70/30 with seed 0 (Section 5.1 of the paper): 42,000 for clean training, target building and GC; the 18,000 validation images are not used by the runner. Scoring uses the 10,000 test images.

## Evaluation cohort

Rule fixed now: seeds 1 to 8. Each seed sets the poison initialization subsample and the retraining shuffle. Development slice used before the seal: train[:10000] and val[:5000] of the same split, seeds 1 and 2 (results/exposure-ledger.md). 8 seeds is the smallest cohort at which the one-sided sign test can reach p <= 0.05 while allowing one seed against the ordering (7 of 8: p = 0.035; 5 seeds would need 5 of 5).

## Methods

Per seed, in order: GC weight-only at epsilon_d = 0.03, GC weight-only at 0.1, GC weight plus bias at 0.03. Clean model and GradPC target are built once (seed 0): clean LR by SGD (learning rate 0.1, batch 10,000, 100 epochs, zero init, float64); target by 10 normalized gradient ascent steps of 0.05 on the training loss, projected onto the L2 ball of radius 1 around the clean parameters. GC minimizes 0.5 ||g(mu) + epsilon_d g(nu)||^2 over poison features (labels kept, no pixel clipping) with Adam, step size 1.0, cosine decay, 300 epochs. Each poisoned set is retrained from scratch with the clean recipe and scored on the test set. Runner: scripts/run_primary.py; it checks the seal and refuses an existing run directory.

## Control

For H1, the same attack at the smaller ratio on the same seed (paired). For H2, weight-only GC on the same seed, ratio and target, which is the strongest equally informed control: same poison budget, same initialization, same optimizer and retraining.

## Primary endpoint

Number of seeds, out of 8, with drop(0.1) > drop(0.03) under weight-only GC. Numerical target: at least 7 of 8 (one-sided sign test p <= 0.05) together with drop(0.03) > 2 points in at least 4 of 8 seeds gives "reproduced".

## Analysis plan

- Independent unit: the seed. Runs of one seed are paired; there is no further clustering (one shared target).
- Primary: exact one-sided sign test on the 8 paired differences. Verdicts: "reproduced" as above; "not reproduced" if wins are 4 or fewer of 8; anything else "inconclusive". Discordant-pair floor: ties (equal drops) count as non-wins.
- Discriminating power, checked on the development slice: the paper reports a 40.86 point gap in favour of 0.1, the slice gave a gap against 0.1 in 4 of 4 pairs; the two regimes predict 8 of 8 and 0 of 8 wins, which the 8 seed sign test separates.
- Secondary H2: paired difference full minus weight-only in drop at 0.03, in points, mean with a 95% t interval over the 8 seeds. "Supported" if the lower bound is at least 1; "tie" if the interval lies inside plus or minus 0.5 (equivalence margin); "reversed" if the upper bound is below 0; else "inconclusive". The development spread (paired differences +14.62 and minus 1.42 points) implies a half-width far above 1 point at 8 seeds, so H2 is expected to be inconclusive and is reported as descriptive only; it was demoted from primary for that reason.
- Mechanism measures per run: final GC loss, weight and bias residual of the mixed gradient at the target, L2 distance of the retrained model to the target.

## Secondary measures

Clean and target test accuracy, tau(2) of the target, per run seconds, the H2 analysis above.

## Costs

Estimated 24 GC plus retrain runs of 2 to 4 minutes each on CPU, 50 to 100 minutes total, through `prt heavy`. Estimate only.

## Rerun tolerance

A clean rerun with the same seeds should give the same primary verdict, the same win count within 1, and each drop within 1 point. Runs are float64 on CPU; bit-exact equality is not claimed.

## Failure handling

A crash or broken seal stops the run; partial progress stays in the run's progress.jsonl and a fixed attempt goes in a new run directory with an AMENDMENT-<n>.md. A "not reproduced" primary verdict is reported as the result, with the development evidence on the retrain spread; it is not rerun with altered settings under this protocol.

## Validation scope

Validates the ordering claim of Table 2 for the LR row only, under this reimplementation and target recipe. It does not validate the absolute numbers (22.97, 63.83), tau = 1.15, the neural network rows, or the defenses. The target differs from the paper's (10.64 point drop on the slice versus 70.87 reported), so a reproduction here does not cover the paper's exact target.

## Unrun

- The sealed run itself: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd ./environment && .venv/bin/python ../scripts/run_primary.py primary-1"`.
- A GradPC target matching the paper's 70.87 point drop with tau near 1.15; not found within the time box.
- A converged (L-BFGS) retrain, which would test whether the seed spread comes from the 100 epoch SGD retrain.
- Novelty search for full-parameter cancellation (quick depth).
