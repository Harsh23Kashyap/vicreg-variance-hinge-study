"""Development-slice baseline for Table 7 ordering. Writes results/baseline/<name>.json plus a receipt each."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SRC = os.path.join(PKG, "src", "vicreg_small.py")
OUT = os.path.join(PKG, "results", "baseline")
SETTINGS = {
    "random_init": (["--coeffs", "25", "25", "1", "--epochs", "0"]),
    "inv_only": (["--coeffs", "1", "0", "0"]),
    "inv_var": (["--coeffs", "1", "1", "0"]),
    "vicreg_25_25_1": (["--coeffs", "25", "25", "1"]),
}
COMMON = ["--seed", "0", "--pretrain-batch", "data_batch_1", "--pretrain-n", "5000",
          "--probe-train", "0:2000", "--probe-eval", "2000:4000", "--epochs", "5", "--threads", "10"]

os.makedirs(OUT, exist_ok=True)
for name, extra in SETTINGS.items():
    out = os.path.join(OUT, f"{name}.json")
    cmd = [PY, SRC, "--out", out] + COMMON + extra
    rec = integrity.run_with_receipt(cmd, os.path.join(OUT, f"{name}.receipt.json.gz"), timeout=900, inputs=[SRC])
    integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                              {"name": name, "returncode": rec["returncode"], "seconds": rec["seconds"], "stdout": rec["stdout"].strip()})
    print(name, rec["returncode"], rec["seconds"], rec["stdout"].strip(), rec["stderr"][-500:], flush=True)
