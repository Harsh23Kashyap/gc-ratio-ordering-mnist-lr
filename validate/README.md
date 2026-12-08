# validate

Independent checks with no imports from `src/` or `scripts/`.

- `validate_primary.py <run name> [<output name>]`: recomputes the 24 cells, sign test, verdicts and the secondary t interval from the progress log, checks the seal, and runs 8 planted corruptions. Writes `results/<output name>` (default `<run name>-validation.json`). Under one second.
- `compare_rerun.py <original> <rerun> "<command>"`: compares two runs within the sealed tolerances and writes `results/rerun.json`.
