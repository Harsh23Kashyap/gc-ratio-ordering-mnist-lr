"""Gradient Canceling on multinomial logistic regression (reimplemented from arXiv 2303.03592v3, Section 4).

The upstream repository has no license, so nothing here is copied from it. Variant "weight" cancels only the
weight gradient, as the released LR script does; variant "full" cancels the weight and bias gradients together.
"""
import gzip
import math
import os

import numpy as np
import torch
import torch.nn.functional as F

CACHE = "../../cache/datasets/mnist"
LAMBERT_W_1_OVER_E = 0.27846454276107380  # W(1/e) for tau(2), Example 2 of the paper
torch.set_default_dtype(torch.float64)


def _idx(path):
    with gzip.open(path, "rb") as f:
        data = f.read()
    magic = int.from_bytes(data[:4], "big")
    ndim = magic & 0xFF
    dims = [int.from_bytes(data[4 + 4 * i: 8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(data, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def load_mnist(cache=CACHE):
    def prep(x):
        return torch.tensor((x.reshape(len(x), -1) / 255.0 - 0.1307) / 0.3081)
    xtr, ytr = _idx(os.path.join(cache, "train-images-idx3-ubyte.gz")), _idx(os.path.join(cache, "train-labels-idx1-ubyte.gz"))
    xte, yte = _idx(os.path.join(cache, "t10k-images-idx3-ubyte.gz")), _idx(os.path.join(cache, "t10k-labels-idx1-ubyte.gz"))
    return prep(xtr), torch.tensor(ytr.astype(np.int64)), prep(xte), torch.tensor(yte.astype(np.int64))


def split_70_30(x, y, seed=0):
    """Section 5.1: 70% train, 30% validation, fixed permutation."""
    g = torch.Generator().manual_seed(seed)
    perm = torch.randperm(len(x), generator=g)
    cut = int(0.7 * len(x))
    return x[perm[:cut]], y[perm[:cut]], x[perm[cut:]], y[perm[cut:]]


def logits(params, x):
    w, b = params
    return x @ w.T + b


def grads(params, x, y, create_graph=False):
    loss = F.cross_entropy(logits(params, x), y, reduction="sum")
    return torch.autograd.grad(loss, params, create_graph=create_graph)


def train_lr(x, y, seed, epochs=100, lr=0.1, batch=10000):
    """Retraining recipe of the released LR script: SGD, learning rate 0.1, batch 10000, 100 epochs, zero init."""
    torch.manual_seed(seed)
    w = torch.zeros(10, x.shape[1], requires_grad=True)
    b = torch.zeros(10, requires_grad=True)
    opt = torch.optim.SGD([w, b], lr=lr)
    g = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        perm = torch.randperm(len(x), generator=g)
        for i in range(0, len(x), batch):
            idx = perm[i:i + batch]
            opt.zero_grad()
            F.cross_entropy(logits((w, b), x[idx]), y[idx]).backward()
            opt.step()
    return w.detach(), b.detach()


def accuracy(params, x, y):
    with torch.no_grad():
        return float((logits(params, x).argmax(1) == y).double().mean())


def gradpc_target(params, x, y, eps_w=1.0, steps=10, step=0.05):
    """Gradient ascent on the training loss in parameter space, projected onto an L2 ball of radius eps_w."""
    w0, b0 = params
    dw, db = torch.zeros_like(w0), torch.zeros_like(b0)
    for _ in range(steps):
        p = (w0 + dw).requires_grad_(True), (b0 + db).requires_grad_(True)
        gw, gb = torch.autograd.grad(F.cross_entropy(logits(p, x), y), p)
        n = torch.sqrt((gw ** 2).sum() + (gb ** 2).sum())
        dw, db = dw + step * gw / n, db + step * gb / n
        r = torch.sqrt((dw ** 2).sum() + (db ** 2).sum())
        if r > eps_w:
            dw, db = dw * eps_w / r, db * eps_w / r
    return w0 + dw, b0 + db


def tau2(target, x, y):
    """tau(2) = max(<theta, g(mu; theta)> / W(1/e), 0) with g the average gradient over weights and bias."""
    p = tuple(t.clone().requires_grad_(True) for t in target)
    gw, gb = grads(p, x, y)
    inner = (float((target[0] * gw).sum()) + float((target[1] * gb).sum())) / len(x)
    return max(inner / LAMBERT_W_1_OVER_E, 0.0)


def gradient_canceling(target, x, y, eps_d, seed, variant="weight", epochs=300, lr=1.0, log=None):
    """Minimise 0.5 ||g(mu) + eps_d g(nu)||^2 (average gradients) over poison features, labels kept.

    Optimiser: Adam with cosine-decayed step size. The released recipe (plain steps of size 10 on the summed form)
    diverged on the development slice, so the step rule is scale free instead.
    Poison points start as a random subsample of the clean training data drawn with `seed`.
    """
    if variant not in ("weight", "full"):
        raise ValueError(variant)
    keep = 1 if variant == "weight" else 2
    p = tuple(t.clone().requires_grad_(True) for t in target)
    gc = [g.detach() / len(x) for g in grads(p, x, y)[:keep]]
    n_p = int(eps_d * len(x))
    g = torch.Generator().manual_seed(seed)
    idx = torch.randperm(len(x), generator=g)[:n_p]
    xp, yp = x[idx].clone().requires_grad_(True), y[idx].clone()
    opt = torch.optim.Adam([xp], lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    loss_val = float("nan")
    for epoch in range(epochs):
        opt.zero_grad()
        gp = grads(p, xp, yp, create_graph=True)[:keep]
        loss = 0.5 * sum(((a + eps_d * b / n_p) ** 2).sum() for a, b in zip(gc, gp))
        loss_val = float(loss)
        if log is not None and epoch % 100 == 0:
            log(epoch, loss_val)
        loss.backward()
        opt.step()
        sched.step()
    return xp.detach(), yp, loss_val


def residuals(target, x, y, xp, yp):
    """Average gradient norms of weight and bias on clean plus poison data at the target."""
    p = tuple(t.clone().requires_grad_(True) for t in target)
    gw, gb = grads(p, torch.cat([x, xp]), torch.cat([y, yp]))
    n = len(x) + len(xp)
    return float(gw.norm()) / n, float(gb.norm()) / n


def param_distance(a, b):
    return float(torch.sqrt(((a[0] - b[0]) ** 2).sum() + ((a[1] - b[1]) ** 2).sum()))
