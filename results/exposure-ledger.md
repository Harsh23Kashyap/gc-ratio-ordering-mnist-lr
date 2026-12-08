# Exposure ledger

Which data each step has seen. The MNIST test set (10,000 images) is the evaluation cohort and is reserved for the sealed run.

| Date | Step | Data touched | Test set touched |
|---|---|---|---|
| 2026-12-05 | Recipe smoke tests (timing, GC step rule, GradPC steps) | 70/30 split seed 0: train[:10000], val[:5000] | no |
| 2026-12-05 | Development baseline, scripts/baseline_dev.py seeds 1 and 2 | same slice | no |
| 2026-12-05 | Unit tests | synthetic 200 point, 6 feature data | no |
