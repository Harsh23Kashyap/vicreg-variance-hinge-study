"""Independent validator for the sealed protocol run (std hinge vs variance hinge).

Reads only raw outputs (results/protocol/*.json and receipts), PROTOCOL.md rules and the
Top-1 definition (fraction of scored images classified correctly). Does not import src/ or scripts/.
Recomputes the primary endpoint and every reported count, compares them with
results/protocol-analysis.json, and checks that planted corruptions are rejected.

Usage: python3 validate/validate_protocol.py [--out results/protocol-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN_DIR = os.path.join(PKG, "results", "protocol")
SEEDS = [0, 1, 2, 3, 4]
ARMS = {"std_hinge": "std", "var_hinge": "var"}
N_SCORED = 4000
T_CRIT_DF4 = 2.7764451  # two-sided 95 percent, df 4
MARGIN = 2.0
DISCORDANT_FLOOR = 200
COLLAPSE_TOP1 = 0.4125
COLLAPSE_RANK = 2.0
TOL = 1e-6
EXPECTED_ARGS = {"pretrain_batch": "data_batch_2", "pretrain_n": 5000, "probe_batch": "test_batch",
                 "probe_train": "4000:6000", "probe_eval": "6000:10000", "epochs": 5, "batch_size": 256,
                 "exp_width": 512, "coeffs": [25.0, 25.0, 1.0]}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def rel(p):
    return os.path.relpath(p, PKG)


def load_inputs():
    runs, receipts, hashes = {}, {}, {}
    for seed in SEEDS:
        for arm in ARMS:
            name = f"{arm}_seed{seed}"
            jp = os.path.join(RUN_DIR, f"{name}.json")
            rp = os.path.join(RUN_DIR, f"{name}.receipt.json.gz")
            with open(jp) as f:
                runs[name] = json.load(f)
            with gzip.open(rp, "rt") as f:
                receipts[name] = json.load(f)
            hashes[rel(jp)] = sha256(jp)
            hashes[rel(rp)] = sha256(rp)
    ap = os.path.join(PKG, "results", "protocol-analysis.json")
    with open(ap) as f:
        analysis = json.load(f)
    hashes[rel(ap)] = sha256(ap)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    return runs, receipts, analysis, seal, hashes


def evaluate(runs, receipts, analysis, seal):
    """Return (checks, recomputed). Every check is a dict name/ok/detail."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    src_hash = seal["files"]["src/vicreg_small.py"]
    per_seed = []
    for seed in SEEDS:
        row = {"seed": seed}
        for arm, form in ARMS.items():
            name = f"{arm}_seed{seed}"
            r, rc = runs[name], receipts[name]
            a = r.get("args", {})
            ec = r.get("eval_correct", [])
            check(f"{name}: args match protocol", a.get("seed") == seed and a.get("var_form") == form
                  and all(a.get(k) == v for k, v in EXPECTED_ARGS.items()),
                  f"seed {a.get('seed')}, form {a.get('var_form')}, eval {a.get('probe_eval')}")
            check(f"{name}: scored set has {N_SCORED} images", len(ec) == N_SCORED, f"{len(ec)}")
            top1 = sum(1 for x in ec if x) / len(ec) if ec else float("nan")
            check(f"{name}: probe_top1 equals mean of eval_correct", abs(top1 - r["probe_top1"]) < TOL,
                  f"recomputed {top1:.6f}, stored {r['probe_top1']:.6f}")
            try:
                stdout = json.loads(rc["stdout"].strip().splitlines()[-1])
            except (ValueError, IndexError):
                stdout = {}
            check(f"{name}: receipt stdout matches stored metrics",
                  abs(stdout.get("probe_top1", -1) - r["probe_top1"]) < TOL
                  and stdout.get("emb_stats") == r.get("emb_stats") and stdout.get("rep_stats") == r.get("rep_stats"),
                  "probe_top1, emb_stats, rep_stats")
            check(f"{name}: receipt exit 0 and sealed source hash", rc["returncode"] == 0 and not rc["timed_out"]
                  and list(rc["input_sha256"].values()) == [src_hash], "")
            cmd = rc["cmd"]
            check(f"{name}: receipt command names this run", cmd[cmd.index("--seed") + 1] == str(seed)
                  and cmd[cmd.index("--var-form") + 1] == form and cmd[cmd.index("--out") + 1].endswith(f"{name}.json"), "")
            key = arm.split("_")[0]
            row[f"{key}_top1"] = top1
            row[f"{key}_correct"] = ec
            row[f"{key}_frac"] = r["emb_stats"]["frac_dims_std_below_0.1"]
            row[f"{key}_collapsed"] = top1 <= COLLAPSE_TOP1 or r["rep_stats"]["effective_rank"] < COLLAPSE_RANK
        row["diff_points"] = 100.0 * (row["var_top1"] - row["std_top1"])
        n = min(len(row["std_correct"]), len(row["var_correct"]))
        row["discordant"] = sum(1 for i in range(n) if row["std_correct"][i] != row["var_correct"][i])
        per_seed.append(row)

    diffs = [r["diff_points"] for r in per_seed]
    mean = sum(diffs) / len(diffs)
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (len(diffs) - 1))
    hw = T_CRIT_DF4 * sd / math.sqrt(len(diffs))
    lo, hi = mean - hw, mean + hw
    if hw > MARGIN:
        outcome = "inconclusive"
    elif hi < 0 and mean < -MARGIN:
        outcome = "supports"
    elif lo > 0 and mean > MARGIN:
        outcome = "contradicts"
    elif lo >= -MARGIN and hi <= MARGIN:
        outcome = "tie"
    else:
        outcome = "inconclusive"
    mech = sum(1 for r in per_seed if r["var_frac"] > r["std_frac"])

    # compare with the producer's reported analysis
    rep = {r["seed"]: r for r in analysis["per_seed"]}
    for r in per_seed:
        p = rep.get(r["seed"], {})
        check(f"seed {r['seed']}: reported Top-1 and difference", abs(p.get("std_top1", -9) - r["std_top1"]) < TOL
              and abs(p.get("var_top1", -9) - r["var_top1"]) < TOL and abs(p.get("diff_points", -99) - r["diff_points"]) < 1e-4,
              f"diff {r['diff_points']:+.4f} points")
        check(f"seed {r['seed']}: reported discordant count", p.get("correctness_discordant") == r["discordant"]
              and p.get("discordant_flag") == (r["discordant"] < DISCORDANT_FLOOR), f"{r['discordant']} of {N_SCORED}")
        check(f"seed {r['seed']}: reported collapse flags", p.get("std_collapsed") == r["std_collapsed"]
              and p.get("var_collapsed") == r["var_collapsed"], "")
        check(f"seed {r['seed']}: n_scored", p.get("n_scored") == N_SCORED, "")
    pr = analysis["primary"]
    check("primary: mean, SD, interval", abs(pr["mean_diff_points"] - mean) < 1e-4 and abs(pr["sd_points"] - sd) < 1e-4
          and abs(pr["ci95_points"][0] - lo) < 2e-3 and abs(pr["ci95_points"][1] - hi) < 2e-3,
          f"mean {mean:+.4f}, SD {sd:.4f}, 95 percent CI [{lo:+.4f}, {hi:+.4f}] (reported t 2.776, exact 2.7764)")
    check("primary: outcome by sealed rule", pr["outcome"] == outcome, outcome)
    check("mechanism: seeds with higher fraction under variance hinge",
          analysis["mechanism"]["seeds_var_frac_higher"] == mech and analysis["mechanism"]["met"] == (mech >= 4), f"{mech} of 5")
    check("pairing: both arms of a seed are distinct runs", all(
        runs[f"std_hinge_seed{s}"]["eval_correct"] != runs[f"var_hinge_seed{s}"]["eval_correct"] for s in SEEDS), "")

    recomputed = {"primary_endpoint": mean, "sd_points": sd, "ci95_points": [lo, hi], "half_width_points": hw,
                  "outcome": outcome, "mechanism_seeds": mech,
                  "per_seed": [{"seed": r["seed"], "std_top1": r["std_top1"], "var_top1": r["var_top1"],
                                "diff_points": r["diff_points"], "discordant": r["discordant"],
                                "std_collapsed": r["std_collapsed"], "var_collapsed": r["var_collapsed"]} for r in per_seed]}
    return checks, recomputed


def corruptions(runs, receipts, analysis, seal):
    def reorder(rs):
        ec = rs["var_hinge_seed2"]["eval_correct"]
        rs["var_hinge_seed2"]["eval_correct"] = ec[2000:] + ec[:2000]

    def score_change(rs):
        rs["std_hinge_seed1"]["probe_top1"] += 0.01

    def membership(rs):
        rs["std_hinge_seed3"]["eval_correct"] = rs["std_hinge_seed3"]["eval_correct"][:-1] + [True]
        rs["std_hinge_seed3"]["eval_correct"][0] = not rs["std_hinge_seed3"]["eval_correct"][0]

    def membership_swap(rs):
        rs["var_hinge_seed0"], rs["var_hinge_seed4"] = rs["var_hinge_seed4"], rs["var_hinge_seed0"]

    def label_flip(rs):
        ec = rs["var_hinge_seed4"]["eval_correct"]
        i = ec.index(False)
        ec[i] = True

    tests = []
    for name, fn in [("reorder half of one run's per-image results", reorder),
                     ("change one stored score by 1 point", score_change),
                     ("replace one scored image's result (membership change)", membership),
                     ("swap two seeds' run files (membership change)", membership_swap),
                     ("flip one image from wrong to correct (label flip)", label_flip)]:
        rs = copy.deepcopy(runs)
        fn(rs)
        checks, _ = evaluate(rs, receipts, analysis, seal)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    return tests


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=os.path.join(PKG, "results", "protocol-validation.json"))
    a = p.parse_args()
    runs, receipts, analysis, seal, hashes = load_inputs()
    checks, recomputed = evaluate(runs, receipts, analysis, seal)
    tests = corruptions(runs, receipts, analysis, seal)
    rec = {"validator": "validate/validate_protocol.py", "inputs": hashes,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "metric_definition": "Top-1 = correct scored images / 4,000 (eval_correct per image); difference in points = 100 x (var - std)"}
    with open(a.out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks_failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests),
                      "primary": recomputed["primary_endpoint"], "outcome": recomputed["outcome"]}))


if __name__ == "__main__":
    main()
