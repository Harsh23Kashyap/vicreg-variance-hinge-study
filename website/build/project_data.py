"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def signed(x):
    return f"{x:+.2f}"


def seeds_block(analysis, validation, rerun, claims):
    per_seed_strings = claims["C3"]["display_values"]
    matched_runs = {r["run"] for r in rerun["per_run"]} if rerun["matched"] else set()
    seeds = []
    for i, row in enumerate(analysis["per_seed"]):
        s = row["seed"]
        # The shown difference is the C3 string; the projection check confirms it equals the rounded raw value.
        assert per_seed_strings[i] == signed(row["diff_points"]), f"seed {s} difference disagrees with C3"
        files = [f"results/protocol/{arm}_hinge_seed{s}.json" for arm in ("std", "var")]
        seeds.append({
            "seed": s,
            "diff_points": row["diff_points"],
            "diff_display": per_seed_strings[i],
            "std_collapsed": row["std_collapsed"],
            "var_collapsed": row["var_collapsed"],
            "std_frac_below": row["std_emb_frac_below_0.1"],
            "var_frac_below": row["var_emb_frac_below_0.1"],
            "rerun_matched": all(f"{arm}_hinge_seed{s}" in matched_runs for arm in ("std", "var")),
            "evidence": [{"file": f, "sha256": validation["inputs"][f]} for f in files],
        })
    return seeds


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims_list = load("claims.json")["claims"]
    claims = {c["id"]: c for c in claims_list}
    analysis = load("results/protocol-analysis.json")
    validation = load("results/protocol-validation.json")
    rerun = load("results/rerun.json")
    primary = analysis["primary"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims_list],
        "primary": {
            "mean_diff_points": primary["mean_diff_points"],
            "ci95_points": primary["ci95_points"],
            "margin_points": [-2.0, 2.0],
            "outcome": primary["outcome"],
        },
        "validation_passed": validation["passed"],
        "seeds": seeds_block(analysis, validation, rerun, claims),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
