# Findings

Paper: Lu, Kamath and Yu, "Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks", ICML 2023 (arXiv 2303.03592v3). Question tested: in Table 2, MNIST multinomial logistic regression, Gradient Canceling (GC) lowers test accuracy by 22.97 points at poison ratio epsilon_d = 0.03 and by 63.83 points at 0.1. Does a larger ratio give a larger drop in our reimplementation?

## Primary result

Not reproduced under our setup. With weight-only GC (the variant in the released LR script), drop(0.1) was larger than drop(0.03) in 2 of 8 seeds (one-sided sign test p = 0.965). The sealed rule needed at least 7 of 8 for "reproduced" and called 4 or fewer of 8 "not reproduced". Label: actual local execution, then separately implemented local validation and clean rerun.

- drop(0.03): mean 22.39 points over 8 seeds, range 14.81 to 34.14; above 2 points in 8 of 8 seeds.
- drop(0.1): mean 16.81 points over 8 seeds, range 10.49 to 28.24.
- Each drop is scored on the 10,000 MNIST test images. Clean model 91.90% (paper 92.35%); GradPC target 60.16%, a 31.74 point drop (paper 70.87); tau(2) of our target 3.90 (paper tau = 1.15).

The paper reports the ratio ordering the other way. We read this as a difference in setup. Our target, our GC optimizer and our retraining all differ from the paper's (see Limits).

## Control

For the primary, the control is the same attack at the smaller ratio on the same seed (paired). For the secondary, the control is weight-only GC at epsilon_d = 0.03 with the same seed, target, budget and optimizer.

Secondary (descriptive): cancelling the bias gradient as well changed the drop at 0.03 by a mean of minus 1.61 points over 8 seeds, 95% t interval minus 7.52 to 4.30. Verdict "inconclusive" under the sealed rule, as the development slice predicted. At 0.03 the bias residual of the mixed gradient at the target was 0.305 to 0.306 for both variants in every seed, so the full variant did not reduce it. The weight residual was 1.37 to 1.56 at 0.03 and 0.46 to 0.54 at 0.1. Every retrained model ended 6.76 to 7.55 in L2 from the target, which itself sits within radius 1 of the clean model.

## What failed

- The released GC step rule (plain steps from step size 10) diverged in the smoke test. It was replaced with Adam, step size 1.0, cosine decay, 300 epochs, before the seal.
- The development baseline (10,000 training images, 5,000 validation images, seeds 1 and 2) was outside its preset tolerance: the target dropped accuracy by 10.64 points against a 40 point floor, and drop(0.1) was below drop(0.03) in 4 of 4 pairs.
- We did not find a GradPC target recipe matching the paper's 70.87 point drop with tau near 1.15 within the time box.

## Checks

- An independent validator with no imports from the runner recomputed the 24 cells from the progress log: 23 of 23 checks passed and 8 of 8 planted corruptions were rejected. It recovered 2 of 8 wins, p = 0.965 and the secondary interval minus 7.52 to 4.30.
- A clean rerun into a new directory matched: all 24 drops bit-equal, same verdict and win count. Caveat: bytecode from the first run was present, and the rerun may have loaded it.
- Not checked by the validator: the 42,000 / 18,000 split and the dataset hashes, which the outputs do not record.

## Limits

- One model row (LR on MNIST) and one target. This says nothing about the paper's neural network rows, its absolute numbers, its tau = 1.15 or its defenses.
- Our target is weaker than the paper's (31.74 versus 70.87 points) and its tau(2) is higher (3.90 versus 1.15). Both ratios sit below tau in the paper too, but ours sit further below it, and no retrained model came near the target. A target closer to the paper's may restore the ordering; we did not test that.
- GC uses Adam rather than the released step rule, and retraining is 100 epochs of SGD, not a converged solver. The spread across seeds at a fixed budget (14.81 to 34.14 points at 0.03) may come from the short retrain.
- 8 seeds and one shared target; the seed is the only independent unit.

## Unrun

- A GradPC target matching the paper's 70.87 point drop and tau near 1.15.
- A converged (L-BFGS) retrain, to test whether the seed spread comes from the SGD retrain.
- The released GC step rule with a step size that does not diverge.
- Upstream code: it has no license, so it was not run.
- Novelty search for full-parameter cancellation.
