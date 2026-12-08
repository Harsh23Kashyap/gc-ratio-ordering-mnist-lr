# Substance

## What an expert learns

With a reimplemented Gradient Canceling attack on MNIST logistic regression and a GradPC target whose tau(2) is 3.90, raising the poison ratio from 0.03 to 0.1 did not raise the accuracy drop (2 of 8 seeds, mean 22.39 versus 16.81 points), so the Table 2 ordering depends on parts of the setup this reimplementation does not match.

## Strongest objection

The setup is not the paper's. Our target drops accuracy by 31.74 points against the paper's 70.87, its tau(2) is 3.90 against 1.15, GC runs with Adam because the released step rule diverged, and retraining is 100 epochs of SGD rather than a converged solver. No retrained model came within 6.76 in L2 of the target, so the result may describe our optimizer and retrain more than the attack. A matched target and a converged retrain are unrun.

## Auditor verdict

Accept. All 10 claims trace to their evidence: the 8 numeric claims from local runs were recomputed from results/runs/primary-1/summary.json (2 of 8 wins, p = 0.965, mean drops 22.39 and 16.81, ranges, H2 mean minus 1.61 with interval minus 7.52 to 4.30), and the validation and rerun files say passed and matched. One wording fix: C6 now says the bias residual was 0.305 to 0.306 at epsilon_d = 0.03 (seed 3 is 0.3053), changed in claims.json, CLAIMS.md, FINDINGS.md and the site. The result is a negative reproduction under a stated, weaker setup, not a refutation of the paper, and every page says so.
