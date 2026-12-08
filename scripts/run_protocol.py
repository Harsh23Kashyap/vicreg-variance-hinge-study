"""Sealed runner for PROTOCOL.md: std hinge vs variance hinge at 25/25/1 on the evaluation cohort.

Run only through: cd toolkit && python3 -m prt heavy -- <venv python> scripts/run_protocol.py
Refuses to start if the seal in results/freeze.json is missing or any sealed file changed,
and refuses to write into an existing results/protocol/ directory.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
ARMS = {"std_hinge": "std", "var_hinge": "var"}
COHORT = ["--pretrain-batch", "data_batch_2", "--pretrain-n", "5000",
          "--probe-batch", "test_batch", "--probe-train", "4000:6000", "--probe-eval", "6000:10000"]
TRAIN = ["--coeffs", "25", "25", "1", "--epochs", "5", "--batch-size", "256", "--exp-width", "512", "--threads", "10"]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--package", default=HERE)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    pkg = os.path.abspath(a.package)
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        sys.exit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("refusing to run: seal check failed: " + "; ".join(changed))
    out_dir = os.path.join(pkg, "results", "protocol")
    plan = [(arm, form, seed) for seed in SEEDS for arm, form in ARMS.items()]
    if a.dry_run:
        print(json.dumps({"seal": "ok", "runs": len(plan), "out_dir": out_dir}))
        return
    os.makedirs(out_dir, exist_ok=False)
    py = os.path.join(pkg, "environment", ".venv", "bin", "python")
    src = os.path.join(pkg, "src", "vicreg_small.py")
    progress = os.path.join(out_dir, "progress.jsonl")
    for arm, form, seed in plan:
        name = f"{arm}_seed{seed}"
        out = os.path.join(out_dir, f"{name}.json")
        cmd = [py, src, "--out", out, "--seed", str(seed), "--var-form", form] + COHORT + TRAIN
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, f"{name}.receipt.json.gz"), timeout=1800, inputs=[src])
        integrity.append_progress(progress, {"name": name, "returncode": rec["returncode"], "seconds": rec["seconds"],
                                             "timed_out": rec["timed_out"]})
        print(name, rec["returncode"], rec["seconds"], flush=True)


if __name__ == "__main__":
    main()
