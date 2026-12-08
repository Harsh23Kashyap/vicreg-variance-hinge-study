"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    analysis = load("results/protocol-analysis.json")
    validation = load("results/protocol-validation.json")
    rerun = load("results/rerun.json")
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    p = analysis["primary"]
    if data["primary"]["mean_diff_points"] != p["mean_diff_points"] or data["primary"]["ci95_points"] != p["ci95_points"]:
        problems.append("primary result differs from protocol-analysis.json")
    if data["primary"]["outcome"] != p["outcome"]:
        problems.append("outcome differs")
    if data["validation_passed"] is not True or validation["passed"] is not True:
        problems.append("validation not passed")
    matched = {r["run"] for r in rerun["per_run"]} if rerun["matched"] else set()
    rows = {r["seed"]: r for r in analysis["per_seed"]}
    if len(data["seeds"]) != len(rows):
        problems.append("seed count differs")
    for s in data["seeds"]:
        r = rows.get(s["seed"])
        if r is None:
            problems.append(f"seed {s['seed']} not in analysis")
            continue
        checks = {
            "diff_points": r["diff_points"],
            "std_collapsed": r["std_collapsed"],
            "var_collapsed": r["var_collapsed"],
            "std_frac_below": r["std_emb_frac_below_0.1"],
            "var_frac_below": r["var_emb_frac_below_0.1"],
            "rerun_matched": all(f"{a}_hinge_seed{s['seed']}" in matched for a in ("std", "var")),
        }
        for k, v in checks.items():
            if s[k] != v:
                problems.append(f"seed {s['seed']} {k} differs")
        if s["diff_display"] != f"{r['diff_points']:+.2f}" or s["diff_display"] not in claims["C3"]["display_values"]:
            problems.append(f"seed {s['seed']} display differs from C3")
        for ev in s["evidence"]:
            if validation["inputs"].get(ev["file"]) != ev["sha256"]:
                problems.append(f"seed {s['seed']} evidence hash differs for {ev['file']}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for msg in problems:
        print("FAIL", msg)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
