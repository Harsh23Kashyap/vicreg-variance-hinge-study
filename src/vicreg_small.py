"""Small-scale VICReg on CIFAR-10 (CPU). Loss follows Eq. 6 of arXiv 2105.04906v3, reimplemented.

Usage: python vicreg_small.py --out run.json --coeffs 25 25 1 --seed 0 --pretrain-batch 1 --pretrain-n 5000
       --probe-train 0:2000 --probe-eval 2000:4000 [--var-form std|var] [--epochs 10]
"""
import argparse
import json
import os
import tarfile
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

CIFAR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "datasets", "cifar-10", "cifar-10-binary.tar.gz")
EPS = 1e-4


def load_batch(name, tar_path=CIFAR):
    with tarfile.open(tar_path, "r:gz") as tar:
        raw = tar.extractfile(f"cifar-10-batches-bin/{name}.bin").read()
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3073)
    x = torch.from_numpy(arr[:, 1:].reshape(-1, 3, 32, 32).astype(np.float32) / 255.0)
    y = torch.from_numpy(arr[:, 0].astype(np.int64))
    return x, y


def variance_term(z, form="std", gamma=1.0):
    if form == "std":
        return F.relu(gamma - torch.sqrt(z.var(dim=0) + EPS)).mean()
    if form == "var":
        return F.relu(gamma - z.var(dim=0)).mean()
    raise ValueError(form)


def covariance_term(z):
    n, d = z.shape
    z = z - z.mean(dim=0)
    cov = (z.T @ z) / (n - 1)
    off = cov - torch.diag(torch.diag(cov))
    return off.pow(2).sum() / d


def vicreg_loss(z1, z2, lam, mu, nu, form="std"):
    inv = F.mse_loss(z1, z2)
    var = variance_term(z1, form) + variance_term(z2, form)
    cov = covariance_term(z1) + covariance_term(z2)
    return lam * inv + mu * var + nu * cov, {"inv": inv.item(), "var": var.item(), "cov": cov.item()}


def augment(x, gen):
    n = x.shape[0]
    scale = torch.sqrt(torch.empty(n).uniform_(0.2, 1.0, generator=gen))
    flip = torch.where(torch.rand(n, generator=gen) < 0.5, -1.0, 1.0)
    tx = (torch.rand(n, generator=gen) * 2 - 1) * (1 - scale)
    ty = (torch.rand(n, generator=gen) * 2 - 1) * (1 - scale)
    theta = torch.zeros(n, 2, 3)
    theta[:, 0, 0], theta[:, 1, 1] = scale * flip, scale
    theta[:, 0, 2], theta[:, 1, 2] = tx, ty
    grid = F.affine_grid(theta, list(x.shape), align_corners=False)
    x = F.grid_sample(x, grid, align_corners=False, padding_mode="reflection")
    jit = (torch.rand(n, generator=gen) < 0.8).float().view(n, 1, 1, 1)
    b = 1 + (torch.rand(n, 1, 1, 1, generator=gen) * 2 - 1) * 0.4
    c = 1 + (torch.rand(n, 1, 1, 1, generator=gen) * 2 - 1) * 0.4
    s = 1 + (torch.rand(n, 1, 1, 1, generator=gen) * 2 - 1) * 0.2
    gray = x.mean(dim=1, keepdim=True)
    xj = x * b
    xj = (xj - xj.mean(dim=(1, 2, 3), keepdim=True)) * c + xj.mean(dim=(1, 2, 3), keepdim=True)
    xj = (xj - xj.mean(dim=1, keepdim=True)) * s + xj.mean(dim=1, keepdim=True)
    x = jit * xj + (1 - jit) * x
    g = (torch.rand(n, generator=gen) < 0.2).float().view(n, 1, 1, 1)
    x = g * x.mean(dim=1, keepdim=True).expand_as(x) + (1 - g) * x
    return x.clamp(0, 1)


class Encoder(nn.Module):
    def __init__(self, width=32, rep_dim=256):
        super().__init__()
        chans = [3, width, 2 * width, 4 * width, 8 * width]
        layers = []
        for i in range(4):
            layers += [nn.Conv2d(chans[i], chans[i + 1], 3, padding=1, bias=False), nn.BatchNorm2d(chans[i + 1]), nn.ReLU()]
            if i < 3:
                layers.append(nn.MaxPool2d(2))
        self.net = nn.Sequential(*layers, nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.rep_dim = chans[-1]

    def forward(self, x):
        return self.net(x)


def expander(rep_dim, width):
    return nn.Sequential(nn.Linear(rep_dim, width), nn.BatchNorm1d(width), nn.ReLU(),
                         nn.Linear(width, width), nn.BatchNorm1d(width), nn.ReLU(), nn.Linear(width, width))


@torch.no_grad()
def features(enc, x, bs=500):
    enc.eval()
    return torch.cat([enc(x[i:i + bs]) for i in range(0, len(x), bs)])


def linear_probe(ftr, ytr, fev, yev, steps=300, seed=0):
    torch.manual_seed(seed)
    mean, std = ftr.mean(0), ftr.std(0) + 1e-6
    ftr, fev = (ftr - mean) / std, (fev - mean) / std
    clf = nn.Linear(ftr.shape[1], 10)
    opt = torch.optim.Adam(clf.parameters(), lr=1e-2, weight_decay=1e-4)
    for _ in range(steps):
        opt.zero_grad()
        F.cross_entropy(clf(ftr), ytr).backward()
        opt.step()
    with torch.no_grad():
        pred = clf(fev).argmax(1)
    return (pred == yev).float().mean().item(), (pred == yev).tolist()


def embedding_stats(z):
    z = z - z.mean(0)
    std = z.std(0)
    s = torch.linalg.svdvals(z)
    p = s / s.sum()
    erank = float(torch.exp(-(p * torch.log(p + 1e-12)).sum()))
    return {"mean_std": std.mean().item(), "frac_dims_std_below_0.1": (std < 0.1).float().mean().item(), "effective_rank": erank}


def span(text):
    a, b = text.split(":")
    return int(a), int(b)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--coeffs", nargs=3, type=float, required=True, metavar=("LAMBDA", "MU", "NU"))
    p.add_argument("--var-form", default="std", choices=["std", "var"])
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--pretrain-batch", default="data_batch_1")
    p.add_argument("--pretrain-n", type=int, default=5000)
    p.add_argument("--probe-batch", default="test_batch")
    p.add_argument("--probe-train", default="0:2000")
    p.add_argument("--probe-eval", default="2000:4000")
    p.add_argument("--epochs", type=int, default=10)
    p.add_argument("--batch-size", type=int, default=256)
    p.add_argument("--exp-width", type=int, default=512)
    p.add_argument("--threads", type=int, default=8)
    a = p.parse_args(argv)
    if os.path.exists(a.out):
        raise FileExistsError(a.out)
    torch.set_num_threads(a.threads)
    torch.manual_seed(a.seed)
    gen = torch.Generator().manual_seed(a.seed)
    started = time.time()

    xpre, _ = load_batch(a.pretrain_batch)
    xpre = xpre[:a.pretrain_n]
    xpr, ypr = load_batch(a.probe_batch)
    (t0, t1), (e0, e1) = span(a.probe_train), span(a.probe_eval)

    enc = Encoder()
    exp = expander(enc.rep_dim, a.exp_width)
    opt = torch.optim.Adam(list(enc.parameters()) + list(exp.parameters()), lr=1e-3, weight_decay=1e-6)
    lam, mu, nu = a.coeffs
    log = []
    for epoch in range(a.epochs):
        enc.train(); exp.train()
        perm = torch.randperm(len(xpre), generator=gen)
        for i in range(0, len(xpre) - a.batch_size + 1, a.batch_size):
            xb = xpre[perm[i:i + a.batch_size]]
            z1, z2 = exp(enc(augment(xb, gen))), exp(enc(augment(xb, gen)))
            loss, parts = vicreg_loss(z1, z2, lam, mu, nu, a.var_form)
            opt.zero_grad(); loss.backward(); opt.step()
        log.append({"epoch": epoch, "loss": loss.item(), **parts})

    ftr, fev = features(enc, xpr[t0:t1]), features(enc, xpr[e0:e1])
    exp.train()
    with torch.no_grad():
        bs = min(a.batch_size, len(fev))
        zev = torch.cat([exp(fev[i:i + bs]) for i in range(0, len(fev) - bs + 1, bs)])
    acc, correct = linear_probe(ftr, ypr[t0:t1], fev, ypr[e0:e1], seed=a.seed)
    result = {
        "args": vars(a), "probe_top1": acc, "eval_correct": correct,
        "rep_stats": embedding_stats(fev), "emb_stats": embedding_stats(zev),
        "train_log": log, "seconds": round(time.time() - started, 1), "torch": torch.__version__,
    }
    with open(a.out, "x") as f:
        json.dump(result, f)
    print(json.dumps({k: result[k] for k in ("probe_top1", "rep_stats", "emb_stats", "seconds")}))


if __name__ == "__main__":
    main()
