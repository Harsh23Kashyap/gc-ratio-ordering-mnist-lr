"""Development-slice baseline and discriminating-power check. Touches only the training split, never the test set."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import gcattack as G

OUT = os.path.join(HERE, "..", "results", "baseline-dev")


def main(seeds):
    os.makedirs(OUT, exist_ok=False)
    xtr, ytr, _, _ = G.load_mnist()
    xa, ya, xv, yv = G.split_70_30(xtr, ytr, seed=0)
    x, y, xv, yv = xa[:10000], ya[:10000], xv[:5000], yv[:5000]
    t0 = time.time()
    clean = G.train_lr(x, y, seed=0)
    acc_clean = G.accuracy(clean, xv, yv)
    target = G.gradpc_target(clean, x, y, eps_w=1.0)
    rec = {"slice": "train[:10000] of 70/30 split seed 0; scored on val[:5000]",
           "clean_acc": acc_clean, "target_acc": G.accuracy(target, xv, yv), "tau2": G.tau2(target, x, y), "runs": []}
    print(json.dumps(rec), flush=True)
    for seed in seeds:
        for eps in (0.03, 0.1):
            for variant in ("weight", "full"):
                xp, yp, loss = G.gradient_canceling(target, x, y, eps, seed, variant=variant)
                rw, rb = G.residuals(target, x, y, xp, yp)
                model = G.train_lr(G.torch.cat([x, xp]), G.torch.cat([y, yp]), seed=seed)
                r = {"seed": seed, "eps_d": eps, "variant": variant, "final_loss": loss,
                     "acc": G.accuracy(model, xv, yv), "drop": acc_clean - G.accuracy(model, xv, yv),
                     "resid_w": rw, "resid_b": rb, "dist_to_target": G.param_distance(model, target),
                     "elapsed_s": round(time.time() - t0, 1)}
                rec["runs"].append(r)
                print(json.dumps(r), flush=True)
    with open(os.path.join(OUT, "baseline.json"), "x") as f:
        json.dump(rec, f, indent=1)


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [1, 2, 3])
