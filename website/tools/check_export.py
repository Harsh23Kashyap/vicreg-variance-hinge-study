"""Accept an exported seed reading only if it ties back to the bundled data.json, its claims and the validated run files.

Usage: python3 website/tools/check_export.py <exported.json>   (run from the package folder)
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def fail(msg):
    print("REJECT", msg)
    sys.exit(1)


def main():
    if len(sys.argv) != 2:
        fail("usage: check_export.py <exported.json>")
    try:
        exp = json.load(open(sys.argv[1]))
    except (OSError, ValueError) as e:
        fail(f"cannot read export: {e}")
    path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if path is None:
        fail("no data.json beside the checker")
    data = json.load(open(path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("bundled data.json does not match its own sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "seed", "diff_display", "compare_seed", "evidence"):
        if key not in exp:
            fail(f"missing field {key}")
    if exp["kind"] != "vicreg-hinge-seed-reading":
        fail("unknown kind")
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        fail("provenance does not match the bundled data")
    known = {c["id"] for c in data["claims"]}
    if not exp["claim_ids"] or not set(exp["claim_ids"]) <= known:
        fail("unknown claim id")
    seeds = {s["seed"]: s for s in data["seeds"]}
    s = seeds.get(exp["seed"])
    if s is None or exp["compare_seed"] not in seeds or exp["compare_seed"] == exp["seed"]:
        fail("seed or compare seed not in the data")
    if exp["diff_display"] != s["diff_display"] or exp.get("compare_diff_display") != seeds[exp["compare_seed"]]["diff_display"]:
        fail("difference does not match the data")
    lo, hi = data["primary"]["margin_points"]
    if exp.get("inside_margin") is not (lo <= s["diff_points"] <= hi):
        fail("inside_margin does not match the data")
    if exp["evidence"] != s["evidence"]:
        fail("evidence files or hashes do not match the data")
    print(f"ACCEPT seed {exp['seed']} reading {exp['diff_display']} points, data {exp['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
