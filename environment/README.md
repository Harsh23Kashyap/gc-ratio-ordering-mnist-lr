# Environment

Fresh machine setup (macOS or Linux, CPU only, no GPU, no credentials needed):

1. Install uv (tested with uv 0.11.31).
2. `cd environment && uv sync --python 3.12` installs the pins in `uv.lock` (numpy 2.2.6, torch 2.5.1, pytest 8.4.2) into `environment/.venv`.
3. Put the four MNIST idx gzip files in the cache path named in `src/gcattack.py` (`CACHE`) and check them against the sha256 values in FEASIBILITY.md.
4. Tests: `.venv/bin/python -m pytest -q ../tests`.
5. Primary run (only after the seal, through the heavy lock): `cd ../../../toolkit && python3 -m prt heavy -- bash -c "cd <package>/environment && .venv/bin/python ../scripts/run_primary.py primary-1"`.

`.venv` is a build output and is not part of the package.
