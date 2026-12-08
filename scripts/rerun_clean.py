"""Clean rerun of all 10 sealed protocol runs into results/rerun-clean/.

Same locked venv (no new build), bytecode writing off (-B, PYTHONDONTWRITEBYTECODE=1),
a fresh empty cache directory for torch and XDG caches. Refuses to start if the seal fails
or the output directory exists. Run through the heavy lock:
cd toolkit && python3 -m prt heavy -- python3 <pkg>/scripts/rerun_clean.py
"""
import json
import os
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
ARMS = {"std_hinge": "std", "var_hinge": "var"}
COHORT = ["--pretrain-batch", "data_batch_2", "--pretrain-n", "5000",
          "--probe-batch", "test_batch", "--probe-train", "4000:6000", "--probe-eval", "6000:10000"]
TRAIN = ["--coeffs", "25", "25", "1", "--epochs", "5", "--batch-size", "256", "--exp-width", "512", "--threads", "10"]


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit("refusing to run: seal check failed: " + "; ".join(changed))
    out_dir = os.path.join(PKG, "results", "rerun-clean")
    os.makedirs(out_dir, exist_ok=False)
    cache = tempfile.mkdtemp(prefix="rerun-cache-")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", TORCH_HOME=cache, XDG_CACHE_HOME=cache,
               PYTHONPYCACHEPREFIX=os.path.join(cache, "pyc"))
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    src = os.path.join(PKG, "src", "vicreg_small.py")
    progress = os.path.join(out_dir, "progress.jsonl")
    for seed in SEEDS:
        for arm, form in ARMS.items():
            name = f"{arm}_seed{seed}"
            cmd = [py, "-B", src, "--out", os.path.join(out_dir, f"{name}.json"), "--seed", str(seed),
                   "--var-form", form] + COHORT + TRAIN
            rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, f"{name}.receipt.json.gz"),
                                             timeout=1800, env=env, inputs=[src])
            integrity.append_progress(progress, {"name": name, "returncode": rec["returncode"],
                                                 "seconds": rec["seconds"], "timed_out": rec["timed_out"]})
            print(name, rec["returncode"], rec["seconds"], flush=True)
    print(json.dumps({"done": True, "out_dir": out_dir, "cache_dir": cache}))


if __name__ == "__main__":
    main()
