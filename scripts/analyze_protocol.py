"""Applies the PROTOCOL.md analysis plan to results/protocol/ and writes results/protocol-analysis.json.

Reads only the per-run JSON files; never edits them. Refuses to overwrite its output.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
T975_DF4 = 2.776
MARGIN = 2.0
COLLAPSE_TOP1 = 0.4125
COLLAPSE_RANK = 2.0
DISCORDANT_FLOOR = 200


def load(d, name):
    with open(os.path.join(d, f"{name}.json")) as f:
        return json.load(f)


def main():
    d = os.path.join(HERE, "results", "protocol")
    rows = []
    for s in SEEDS:
        a, b = load(d, f"std_hinge_seed{s}"), load(d, f"var_hinge_seed{s}")
        ca, cb = a["eval_correct"], b["eval_correct"]
        disc = sum(1 for x, y in zip(ca, cb) if bool(x) != bool(y))
        rows.append({
            "seed": s, "n_scored": len(ca),
            "std_top1": a["probe_top1"], "var_top1": b["probe_top1"],
            "diff_points": 100.0 * (b["probe_top1"] - a["probe_top1"]),
            "correctness_discordant": disc, "discordant_flag": disc < DISCORDANT_FLOOR,
            "std_emb_frac_below_0.1": a["emb_stats"]["frac_dims_std_below_0.1"],
            "var_emb_frac_below_0.1": b["emb_stats"]["frac_dims_std_below_0.1"],
            "std_collapsed": a["probe_top1"] <= COLLAPSE_TOP1 or a["rep_stats"]["effective_rank"] < COLLAPSE_RANK,
            "var_collapsed": b["probe_top1"] <= COLLAPSE_TOP1 or b["rep_stats"]["effective_rank"] < COLLAPSE_RANK,
            "std_rep_rank": a["rep_stats"]["effective_rank"], "var_rep_rank": b["rep_stats"]["effective_rank"],
            "std_emb_rank": a["emb_stats"]["effective_rank"], "var_emb_rank": b["emb_stats"]["effective_rank"],
            "std_emb_mean_std": a["emb_stats"]["mean_std"], "var_emb_mean_std": b["emb_stats"]["mean_std"],
            "std_seconds": a["seconds"], "var_seconds": b["seconds"],
        })
    diffs = [r["diff_points"] for r in rows]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1))
    half = T975_DF4 * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if half > MARGIN:
        outcome = "inconclusive"
    elif hi < 0 and mean < -MARGIN:
        outcome = "supports"
    elif lo > 0 and mean > MARGIN:
        outcome = "contradicts"
    elif lo >= -MARGIN and hi <= MARGIN:
        outcome = "tie"
    else:
        outcome = "inconclusive"
    mech = sum(1 for r in rows if r["var_emb_frac_below_0.1"] > r["std_emb_frac_below_0.1"])
    out = {
        "per_seed": rows,
        "primary": {"mean_diff_points": mean, "sd_points": sd, "t_crit_df4": T975_DF4,
                    "ci95_points": [lo, hi], "half_width_points": half, "outcome": outcome,
                    "target": "mean below -2.0 and interval excludes 0"},
        "mechanism": {"seeds_var_frac_higher": mech, "needed": 4, "met": mech >= 4},
        "note": "discordance is counted on per-image correctness (the only per-image field saved), a lower bound on label disagreement",
    }
    with integrity.open_new(os.path.join(HERE, "results", "protocol-analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["primary"]), json.dumps(out["mechanism"]))


if __name__ == "__main__":
    main()
