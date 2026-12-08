# Ideas

## Candidates

1. Full-parameter cancellation. Cancel the weight and bias gradients together instead of the weight gradient alone, as Theorem 1 asks. Cost: one extra tensor in the objective. Mechanism: a nonzero bias gradient at the target makes the retrained model move off the target.
2. Clipped GC against tau. Project poison pixels to the valid range during GC and measure how far the attained drop falls below the unclipped one as tau of the target grows. Table 3 already reports GC-c at three ratios, so the new part would be the dependence on tau.
3. Retraining to convergence. The released retraining runs 100 SGD epochs; reaching the target is a stationary point claim, so compare against a converged retrain (L-BFGS). Cheap, but it tests the evaluation, not the attack.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (arXiv 2303.03592v3), whose Algorithm 1 states the objective over the full parameter while its released LR script cancels only the weight tensor. Candidate 2 overlaps with its Table 3 (GC-c).

## Chosen hypothesis

Candidate 1. If GC cancels both the weight and bias gradients at the target, the bias residual of the mixed gradient at the target falls against weight-only GC, the retrained model ends closer to the target in L2, and the test accuracy drop at epsilon_d = 0.03 rises by at least 1 point, paired by seed. The outcomes can be told apart: a rise of 1 point or more (supported), a paired difference inside plus or minus 0.5 points (tie), or a fall (reversed). The mechanism check (bias residual and distance to target) separates "the bias matters" from "the optimizer behaves differently".

Development note (before the seal): on the 10,000 image slice the bias residual was the same for both variants to 3 digits (0.123 at epsilon_d = 0.03, 0.111 at 0.1, 2 seeds), because poison labels are fixed and the bias gradient of cross-entropy can only move through predicted probabilities. The paired drop difference at 0.03 was +14.62 and minus 1.42 points over 2 seeds. With that spread the hypothesis cannot be resolved at a feasible cohort, so PROTOCOL.md tests it only as a descriptive secondary measure.
