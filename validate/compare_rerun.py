"""Compare results/rerun-clean/ against results/protocol/ by the PROTOCOL.md rerun tolerance.

Tolerance (PROTOCOL.md, Rerun tolerance): probe Top-1 within 1.0 point and the embedding
fraction of dims with std below 0.1 within 0.02. Runs missing from the rerun directory are
listed as not rerun, never as matched. Writes results/rerun.json (refuses to overwrite).
"""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(PKG, "results", "protocol")
NEW = os.path.join(PKG, "results", "rerun-clean")
NAMES = [f"{arm}_seed{s}" for s in range(5) for arm in ("std_hinge", "var_hinge")]
TOL = {"probe_top1": 0.01, "emb_stats.frac_dims_std_below_0.1": 0.02}


def get(d, path):
    head, _, tail = path.partition(".")
    return d[head] if not tail else d[head][tail]


def main():
    diffs, compared, rows, missing = [], [], [], []
    for name in NAMES:
        np_ = os.path.join(NEW, f"{name}.json")
        if not os.path.exists(np_):
            missing.append(name)
            continue
        with open(os.path.join(ORIG, f"{name}.json")) as f:
            o = json.load(f)
        with open(np_) as f:
            n = json.load(f)
        row = {"run": name}
        for path, tol in TOL.items():
            a, b = get(o, path), get(n, path)
            row[path] = {"original": a, "rerun": b, "abs_diff": abs(a - b)}
            compared.append(f"{name}.{path}")
            if abs(a - b) > tol:
                diffs.append({"field": f"{name}.{path}", "original": a, "rerun": b, "tolerance": tol})
        oc, nc = o["eval_correct"], n["eval_correct"]
        row["per_image_correct_identical"] = oc == nc
        row["per_image_changed"] = sum(1 for x, y in zip(oc, nc) if x != y)
        rows.append(row)
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/uv.lock, torch 2.12.0 CPU), no new build; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, fresh empty TORCH_HOME and XDG_CACHE_HOME",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "python3 -B ./scripts/rerun_clean.py",
                        "python3 -B validate/compare_rerun.py"],
           "compared": compared, "excluded_fields": ["seconds", "train_log", "args.out"],
           "tolerances": {"probe_top1": "1.0 point (0.01)", "emb_stats.frac_dims_std_below_0.1": "0.02"},
           "runs_compared": len(rows), "runs_planned": len(NAMES), "runs_not_rerun": missing,
           "matched": not diffs and bool(rows), "differences": diffs, "per_run": rows,
           "scope_note": f"{len(rows)} of {len(NAMES)} runs rerun; matched refers to those runs only"}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "runs_compared": len(rows), "not_rerun": missing, "differences": diffs}))


if __name__ == "__main__":
    main()
