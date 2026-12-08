# Baseline fidelity

Written 2026-12-05 before any baseline run. The authors release code but no target model, poison set, log or checkpoint (the repository holds scripts and notebooks only, and the LR script loads `target_models/mnist_gd_lr.pt`, which is not in it). So there is no released output to replay; this is the smallest baseline that can show the reported ordering, run on a development slice only.

## Reported

Table 2 of arXiv 2303.03592v3 (sections/experiments.tex), MNIST, multinomial logistic regression:

- Clean test accuracy 92.35%.
- GradPC target at epsilon_w = 1: test accuracy drop 70.87 points, tau = 1.15.
- Gradient Canceling test accuracy drop 22.97 points at epsilon_d = 0.03 and 63.83 points at epsilon_d = 0.1.
- Ordering: drop(GC, 0.1) > drop(GC, 0.03) > 0, and both below the target's own drop.

## Ours

- Reimplementation in src/gcattack.py; no upstream code is run.
- Development slice: the 70/30 split of the 60,000 MNIST training images (seed 0) gives 42,000 train and 18,000 validation images. The slice uses the first 10,000 of the 42,000 train images for clean training, target building and GC, and the first 5,000 validation images for scoring. The test set is not touched.
- Target: GradPC reimplemented as normalized full-batch gradient ascent projected onto an L2 ball of radius 1 over weights and bias. The paper does not state the GradPC step size or step count for LR. Written first as 100 steps of 0.05; changed to 10 steps of 0.05 after the smoke test in FEASIBILITY.md (100 steps gave tau(2) = 34.7).
- GC: written first as the released LR recipe (weight gradient only, sum form, plain steps from step size 10, cosine decay, 1,000 epochs, stop below loss 1, no clipping). That step rule diverged in the smoke test, so the run uses the average-gradient objective of Algorithm 1 with Adam, step size 1.0, cosine decay, 300 epochs, still weight gradient only and no clipping. Poison labels are kept; poison points start from a random subsample drawn with the run seed (seeds 1 and 2).
- Retraining: SGD, learning rate 0.1, batch 10,000, 100 epochs, zero init, float64, as in the released script.
- tau(2) is computed over weights and bias together with the average clean gradient.

## Tolerance

Stated before running. Because the slice is 10,000 images rather than 42,000 and the target recipe differs, absolute numbers are not expected to match. The baseline counts as reproducing the paper if all of these hold on the slice:

1. Clean accuracy within 3 points of 92.35% (89.35% to 95.35%).
2. The target's accuracy drop is at least 40 points.
3. drop(GC, 0.1) > drop(GC, 0.03) > 2 points.
4. tau(2) of the target is above 0.1 (the same side of epsilon_d = 0.1 as the paper's 1.15).

A miss on 1 or 3 means the reimplementation does not reproduce the mechanism and the design stops for an amendment. A miss on 2 or 4 only changes the target recipe, recorded here before the seal.

## Verdict

Run 2026-12-05, actual local execution, `scripts/baseline_dev.py 1 2` through `prt heavy`; log in results/baseline-dev.log, record in results/baseline-dev/baseline.json. Scored on 5,000 validation images.

- Clean accuracy 89.26% (criterion 1: pass, within 3 points of 92.35%).
- Target accuracy 78.62%, a drop of 10.64 points (criterion 2: miss, below 40).
- tau(2) = 0.423 (criterion 4: pass, above 0.1).
- GC drops, weight-only recipe, seeds 1 and 2: 1.62 and 18.80 points at epsilon_d = 0.03; 0.52 and 0.54 points at epsilon_d = 0.1. Weight plus bias variant: 16.24 and 17.38 at 0.03; 0.36 and 0.70 at 0.1.
- Criterion 3 fails: drop(GC, 0.1) was below drop(GC, 0.03) in 4 of 4 seed and variant pairs. The paper's ordering is reversed on the slice.

Decision: outside tolerance. The reimplementation does not reproduce the paper's ordering on the development slice. No retrained model came within 1.5 L2 of the target (distances 1.53 to 1.91), and the GC loss did not reach zero at either ratio, which fits tau(2) = 0.423 being above both ratios. The large seed spread at 0.03 (1.62 versus 18.80 points with the same poison budget) points at the 100 epoch SGD retrain on large-norm poison points rather than at reaching the target. Before the seal the design was changed: reproducing the ordering at full scale becomes the primary question, and the weight plus bias comparison becomes a descriptive secondary measure (see PROTOCOL.md, Analysis plan).
