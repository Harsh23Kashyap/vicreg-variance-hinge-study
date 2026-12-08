import json
import os
import subprocess
import sys

import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import vicreg_small as vs  # noqa: E402

RUNNER = os.path.join(PKG, "scripts", "run_protocol.py")


def test_variance_term_is_gamma_on_collapsed_batch():
    z = torch.ones(64, 16)
    assert vs.variance_term(z, "std").item() == pytest.approx(1 - 1e-2, abs=1e-6)
    assert vs.variance_term(z, "var").item() == pytest.approx(1.0)


def test_variance_term_zero_when_spread_exceeds_gamma():
    torch.manual_seed(0)
    z = torch.randn(4096, 8) * 3
    assert vs.variance_term(z, "std").item() == 0.0
    assert vs.variance_term(z, "var").item() == 0.0


def test_var_hinge_gradient_vanishes_near_collapse_std_hinge_does_not():
    torch.manual_seed(0)
    base = torch.randn(256, 4) * 1e-3
    grads = {}
    for form in ("std", "var"):
        z = base.clone().requires_grad_(True)
        vs.variance_term(z, form).backward()
        grads[form] = z.grad.norm().item()
    # ratio is 2 * sqrt(Var + eps), about 0.02 at spread 1e-3 with eps = 1e-4
    assert grads["var"] < 0.05 * grads["std"]


def test_covariance_term_small_for_independent_and_large_for_copies():
    torch.manual_seed(0)
    assert vs.covariance_term(torch.randn(20000, 4)).item() < 1e-3
    a = torch.randn(512, 1)
    assert vs.covariance_term(torch.cat([a, a], dim=1)).item() > 0.1


def test_invariance_is_mse():
    z1, z2 = torch.zeros(4, 3), torch.ones(4, 3)
    _, parts = vs.vicreg_loss(z1, z2, 1, 0, 0)
    assert parts["inv"] == pytest.approx(1.0)


def test_augment_keeps_shape_and_range():
    x = torch.rand(8, 3, 32, 32)
    y = vs.augment(x, torch.Generator().manual_seed(1))
    assert y.shape == x.shape and y.min() >= 0 and y.max() <= 1


def test_cli_refuses_to_overwrite(tmp_path):
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(FileExistsError):
        vs.main(["--out", str(out), "--coeffs", "1", "0", "0", "--epochs", "0", "--pretrain-n", "300",
                 "--probe-train", "0:200", "--probe-eval", "200:400"])


def test_runner_refuses_without_valid_seal(tmp_path):
    proc = subprocess.run([sys.executable, RUNNER, "--package", str(tmp_path), "--dry-run"], capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal" in (proc.stdout + proc.stderr).lower()
