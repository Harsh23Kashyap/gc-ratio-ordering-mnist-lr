# Paper selection

Checked 2026-12-05. Speed-first shortlist of 2 candidates; the first one passed the feasibility gate, so the second was not assessed further.

## Candidate 1: Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks

- Venue and year: ICML 2023 (arXiv comment "Accepted to ICML 2023").
- Authors: Yiwei Lu, Gautam Kamath, Yaoliang Yu. Yu is last of 3 authors. All three are listed with "School of Computer Science, University of Waterloo, Canada" and "Vector Institute" in the arXiv source (icml2023.tex). The paper is also listed on Yu's own publication page (https://cs.uwaterloo.ca/~y328yu/publication/lu-ky-23/).
- Open access: https://arxiv.org/abs/2303.03592v3 (PDF and LaTeX source both public).
- Code: https://github.com/watml/plim at commit 03a54a73a30904d7e8390fd892aa7d36e25c068e. The repository has no LICENSE file (checked by shallow clone: top level holds README.md, GC/, GradPC/, gaussian/, scaling/ and nothing else). The code is therefore read only inside private/ and the mechanism is reimplemented.
- Data: MNIST (60,000 train, 10,000 test). The Hugging Face card for ylecun/mnist states "MIT Licence"; the original distribution page was not checked. A copy is already in the shared cache. The secondary check uses a synthetic 2D OR dataset (4 points, each repeated 50 times with small Gaussian noise), generated locally.

### Feasibility gate

- Authorship: pass (Yu is a co-author with a Waterloo affiliation on the paper itself).
- Access: pass (arXiv v3).
- Artifact: pass with a condition. Upstream code is unlicensed, so it stays private; the attack is about 40 lines of autograd and is reimplemented in this package. Dependencies are pip only (torch, numpy).
- Data: pass (MNIST public, already cached; OR dataset synthetic).
- Compute fit: pass by estimate, not yet run. The model is multinomial logistic regression with 7,850 parameters. The clean gradient g(mu) is computed once because the target parameter is fixed, so each Gradient Canceling step touches only the poisoned points (1,260 at epsilon_d = 0.03, 4,200 at epsilon_d = 0.1 on a 42,000 image training split). 1,000 steps plus one retrain to convergence is estimated at under 10 minutes per run on a laptop CPU. The GradPC target model needs one training pass of logistic regression plus one corruption pass. No compile step, no timing study, no GPU.
- Scale: the reported effect (accuracy drop of 22.97 points at epsilon_d = 0.03 and 63.83 points at epsilon_d = 0.1, from 92.35% clean accuracy) is stated at full MNIST scale with logistic regression, which is the scale that fits here, so nothing has to be shrunk.

### Substance scores

- Scientific value (30): 24. The threshold tau gives a training-free, checkable prediction of when a model-targeted poisoning attack can succeed, and Gradient Canceling is the matching attack.
- Centrality (25): 22. Data poisoning and min-max reachability sit in the middle of Yu's listed robustness and optimization interests.
- Headroom (20): 15. The paper itself says tau "tends to be more conservative as the dimension of the problem increases" and that Table 2 "still has room to improve" in the tightness of tau, which leaves a measurable question.
- Scale invariance (15): 14. The logistic regression row of Table 2 and the OR dataset figure are reported at the scale reproduced here.
- Application and fit (10): 8. Pure numpy or PyTorch on CPU; synthetic and MNIST data.
- Total: 83 of 100.

## Candidate 2: Indiscriminate Data Poisoning Attacks on Neural Networks

- Shortlisted only: Lu, Kamath and Yu, TMLR 2022, with code at https://github.com/watml/TGDA-Attack (repository page responds; license not read).
- Not gated or scored, because candidate 1 passed first. Its main attack trains neural networks through total-gradient descent ascent, which is a heavier CPU fit than candidate 1.

## Chosen paper

Chosen paper: Exploring the Limits of Model-Targeted Indiscriminate Data Poisoning Attacks (Lu, Kamath, Yu, ICML 2023). It was the first candidate to pass the gate, it has a sub-hour CPU primary experiment on public data with pip-only dependencies, and its central claim (the threshold tau predicts reachability) is directly testable at the reported scale.

Primary result to reproduce: Table 2, MNIST logistic regression row (clean accuracy 92.35%, GradPC target with epsilon_w = 1 giving a 70.87 point drop and tau = 1.15, Gradient Canceling drops of 22.97 and 63.83 points at epsilon_d = 0.03 and 0.1). Secondary check: Figure 1, the threshold tau on the 2D OR dataset.
