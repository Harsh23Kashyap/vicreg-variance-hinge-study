# Findings: std hinge versus variance hinge in VICReg at small scale

Paper: VICReg (Bardes, Ponce and LeCun), arXiv 2105.04906v3. Setting: a 4-layer CNN pretrained for 5 epochs on 5,000 CIFAR-10 images, coefficients 25/25/1, a linear probe scored on 4,000 held-out test images, 5 paired seeds. The protocol was sealed before any run (results/freeze.json).

## Primary result

Replacing the std hinge max(0, 1 - sqrt(Var + eps)) with the variance hinge max(0, 1 - Var) changed probe Top-1 by a mean of +0.21 points over 5 seeds (variance hinge minus std hinge, each seed scored on 4,000 images). The 95 percent t interval is [-1.15, +1.58] points, half-width 1.36. The interval lies inside the pre-stated equivalence margin of [-2.0, +2.0] and its half-width is under the 2.0-point precision floor, so by the sealed rule the outcome is a tie. The hypothesis (a drop of more than 2.0 points) is not supported.

Per-seed differences: +1.80, -0.75, +0.70, -0.85, +0.17 points.

## Control beside it

The control is the std-hinge arm, the paper's own loss, run with the same seed, data, schedule and coefficients. Its probe Top-1 ranged from 0.4705 to 0.4795 of 4,000 images across the 5 seeds. The variance-hinge arm ranged from 0.4630 to 0.4920.

## What failed

- The stated mechanism did not appear. The hypothesis needed more embedding dimensions with std below 0.1 under the variance hinge in at least 4 of 5 seeds. It held in 0 of 5: the fraction was 0.0 in both arms in every seed.
- The embedding spread moved the other way. Embedding mean std was 0.71 to 0.75 under the variance hinge against 0.61 to 0.63 under the std hinge. Embedding effective rank was lower under the variance hinge (156 to 158 against 168 to 172).
- No arm collapsed by the baseline rule in any seed.

## Checks

- The two arms classified 900 to 926 of 4,000 images differently per seed, above the 200 floor. This count is on per-image correctness only, so it is a lower bound on label disagreement.
- A separately written validator recomputed the primary result from raw outputs (mean +0.215, SD 1.097, interval [-1.148, +1.578]) and rejected 5 of 5 planted corruptions.
- A clean rerun of seed 0 matched both arms exactly (Top-1 0.474 and 0.492, all 4,000 per-image results identical).

## Reproduction before the extension

On a separate development slice with one seed, scored on 2,000 images, the Table 7 collapse contrast reproduced: Inv only reached 0.394, under the random-init probe at 0.4125, while Inv + Var reached 0.478 and 25/25/1 reached 0.483. The 0.5-point gain from the covariance term was under the 2.2-point resolution, so that part was Partial.

## How this relates to the paper

The paper calls the std form crucial, arguing from the gradient: the variance gradient goes to zero near collapse. We did not find a numeric ablation of the two forms in the tables we read. This setup differs from the paper's: a small CNN instead of ResNet-50, 5,000 images instead of ImageNet, 5 epochs instead of 100 to 1,000, and Adam instead of LARS. Here no embedding dimension approached collapse under either form, so the regime where the gradient argument applies was not reached. The tie says the choice did not matter at this scale. It does not test the paper's claim at ImageNet scale.

## Limits

- One architecture, one pretraining set of 5,000 images, 5 epochs, one coefficient setting (25/25/1).
- 5 seeds; the seed-level SD of 1.10 points was not measured before the seal.
- The CPU machine was shared, so wall times (102 s to 150 s per run inside the script, 106 s to 155 s per process in results/protocol/progress.jsonl) are not idle-machine timings.
- Novelty was not searched.

## Unrun

- Clean rerun of seeds 1 to 4 (8 of 10 runs). Set out_dir in scripts/rerun_clean.py to results/rerun-clean-2 and SEEDS to [1, 2, 3, 4], then run: cd <workspace>/toolkit && python3 -m prt heavy -- python3 -B ./scripts/rerun_clean.py
- Seed spread on the development slice (one seed only).
- Any longer schedule or larger model where dimensions approach collapse.
