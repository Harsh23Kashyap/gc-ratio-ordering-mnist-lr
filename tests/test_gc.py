import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import gcattack as G  # noqa: E402
import run_primary as R  # noqa: E402

torch = G.torch


def toy(n=200, d=6, seed=0):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, d, generator=g)
    y = (x[:, 0] > 0).long() + 2 * (x[:, 1] > 0).long()
    return x, y


def test_full_variant_cancels_bias_gradient():
    x, y = toy()
    clean = G.train_lr(x, y, seed=0, epochs=50, batch=50)
    target = (clean[0] + 0.05, clean[1] + 0.05)
    out = {}
    for v in ("weight", "full"):
        xp, yp, _ = G.gradient_canceling(target, x, y, 0.1, seed=1, variant=v, epochs=200)
        out[v] = G.residuals(target, x, y, xp, yp)
    assert out["full"][1] < out["weight"][1]


def test_tau_zero_at_clean_optimum_and_lambert_constant():
    assert abs(G.LAMBERT_W_1_OVER_E * __import__("math").exp(G.LAMBERT_W_1_OVER_E) - 1 / __import__("math").e) < 1e-12
    x, y = toy()
    clean = G.train_lr(x, y, seed=0, epochs=200, batch=200, lr=0.5)
    assert G.tau2(clean, x, y) < 0.05


def test_gradpc_respects_budget():
    x, y = toy()
    clean = G.train_lr(x, y, seed=0, epochs=20, batch=50)
    t = G.gradpc_target(clean, x, y, eps_w=0.3, steps=50, step=0.05)
    assert G.param_distance(t, clean) <= 0.3 + 1e-9


def test_unknown_variant_rejected():
    x, y = toy()
    with pytest.raises(ValueError):
        G.gradient_canceling((torch.zeros(4, 6), torch.zeros(4)), x, y, 0.1, 1, variant="bias")


def test_analysis_verdicts():
    rows = []
    for s, d in enumerate([0.02, 0.025, 0.03]):
        rows += [{"seed": s, "variant": "weight", "drop": 0.1}, {"seed": s, "variant": "full", "drop": 0.1 + d}]
    assert R.analyse(rows)["verdict"] == "supported"
    tie = []
    for s, d in enumerate([0.0001, -0.0001, 0.0]):
        tie += [{"seed": s, "variant": "weight", "drop": 0.1}, {"seed": s, "variant": "full", "drop": 0.1 + d}]
    assert R.analyse(tie)["verdict"] == "tie"


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        R.check_seal(str(tmp_path))


def test_ordering_sign_test():
    rows = []
    for s in range(10):
        rows += [{"seed": s, "eps_d": 0.03, "variant": "weight", "drop": 0.05},
                 {"seed": s, "eps_d": 0.1, "variant": "weight", "drop": 0.2}]
    out = R.ordering(rows)
    assert out["wins"] == 10 and out["verdict"] == "reproduced"
    rev = [dict(r, drop=0.25 - r["drop"]) for r in rows]
    assert R.ordering(rev)["verdict"] == "not reproduced"
