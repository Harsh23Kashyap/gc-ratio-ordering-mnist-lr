# Data and licenses

| Item | Source | Version or hash | License | In the package |
|---|---|---|---|---|
| MNIST idx files (4) | https://huggingface.co/datasets/ylecun/mnist | sha256 in SOURCES.md and FEASIBILITY.md | MIT as stated on the Hugging Face card; the original distribution page was not checked | No. Kept in a shared cache outside the package; Codex fetches and checks them |
| Paper (PDF and LaTeX) | https://arxiv.org/abs/2303.03592v3 | sha256 in SOURCES.md | arXiv distribution; no other license read | No. Cited by arXiv id only |
| Upstream research code | https://github.com/watml/plim at 03a54a73a30904d7e8390fd892aa7d36e25c068e | commit | No LICENSE file | No. Read only, not copied or run; the mechanism is reimplemented in src/ |
| Python packages (numpy 2.2.6, torch 2.5.1, pytest 8.4.2) | PyPI, pinned in environment/uv.lock | uv.lock | numpy BSD-3-Clause, torch BSD-3-Clause, pytest MIT | No. Installed by uv sync |
| Website build tools (Vite, TypeScript) | npm, pinned in website/package-lock.json | package-lock.json | MIT | No. Installed by npm ci |
| Our code, results and site | this package | results/freeze.json seals the run code | MIT (LICENSE) | Yes |

Results files under results/ were produced here from the inputs above. No personal data is used.
