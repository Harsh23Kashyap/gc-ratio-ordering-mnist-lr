# Gap

Source: Lu, Kamath, Yu, "Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks", ICML 2023, arXiv 2303.03592v3.

## Demonstrated

- A target parameter w is reachable by poisoning at ratio epsilon_d only if the clean gradient at w can be cancelled by some poison distribution (Theorem 1). For logistic and cross-entropy losses this gives a threshold tau below which w cannot be reached with any poison (Examples 2 and 3).
- Gradient Canceling (Algorithm 1) searches for that poison by minimizing the norm of the mixed gradient at w over the poison features.
- On MNIST logistic regression, with a GradPC target at epsilon_w = 1 (tau = 1.15), GC drops test accuracy by 22.97 points at epsilon_d = 0.03 and 63.83 at epsilon_d = 0.1, from 92.35% clean (Table 2). Assumptions: the attacker knows the model and the clean training data, and poisoned pixels are unconstrained (clipping is studied separately as GC-c in Table 3).

## Reproducible here

- The LR row of Table 2 on CPU: 7,850 parameters, MNIST from the shared cache, float64. A development-slice run is in BASELINE_FIDELITY.md.
- Not reproduced: the neural network and CNN rows, the CIFAR-10 and TinyImageNet rows, and the defense tables.

## Weakness

- Theorem 1 asks for the full gradient to vanish at w, over weights and bias. The released LR script cancels only the weight gradient (the first parameter tensor), so the bias gradient at the target is left as it is in the clean data. Retraining then has a nonzero bias gradient at w and drifts away from it. On the development slice the weight residual after GC fell to about 1e-11 while the bias residual stayed near 0.05 to 0.06 (development check, 300 epochs, epsilon_d = 0.03 and 0.1).
- The paper does not state the GradPC step size or step count for the LR target, so the target, and with it tau, is not pinned down by the text.

## Prior work

- The paper itself does not compare weight-only and full cancellation; Section 4 and Algorithm 1 state the objective over the full parameter, and the code differs from that.
- Later work was not searched (quick depth).

## Outcomes

- Useful: cancelling weight and bias together raises the test accuracy drop at epsilon_d = 0.03 by at least 1 point over weight-only GC, paired by seed, with the bias residual at the target falling as predicted.
- Tie: the paired difference stays within plus or minus 0.5 points; the bias term does not matter for this model, and the released shortcut is harmless.
- Failure: full cancellation lowers the drop, or the bias residual does not fall, which would mean the reimplementation does not do what it claims.
