# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointers.

## C1
Replacing the std hinge with a variance hinge changed linear-probe Top-1 by a mean of +0.21 points over 5 paired seeds, each scored on 4,000 CIFAR-10 test images.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/primary/mean_diff_points, results/protocol-validation.json#/recomputed
- Display values: +0.21, 5, 4,000

## C2
The 95 percent interval is [-1.15, +1.58] points, inside the pre-stated margin of [-2.0, +2.0], so by the sealed rule the outcome is a tie.

- Label: separately implemented local validation
- Evidence: results/protocol-analysis.json#/primary/ci95_points, results/protocol-analysis.json#/primary/outcome, results/protocol-validation.json#/recomputed, PROTOCOL.md
- Display values: 95, -1.15, +1.58, -2.0, +2.0

## C3
Per-seed differences were +1.80, -0.75, +0.70, -0.85 and +0.17 points.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/per_seed
- Display values: +1.80, -0.75, +0.70, -0.85, +0.17

## C4
The control, the paper's own std hinge with the same seed, data and schedule, scored 0.4705 to 0.4795 of 4,000 images; the variance hinge scored 0.4630 to 0.4920.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/per_seed
- Display values: 0.4705, 0.4795, 4,000, 0.4630, 0.4920

## C5
The stated mechanism did not appear: more dimensions with std below 0.1 under the variance hinge held in 0 of 5 seeds, and the fraction was 0.0 in both arms in every seed.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/mechanism, results/protocol-analysis.json#/per_seed
- Display values: 0.1, 0, 5, 0.0

## C6
Embedding mean std was 0.71 to 0.75 under the variance hinge against 0.61 to 0.63 under the std hinge.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/per_seed
- Display values: 0.71, 0.75, 0.61, 0.63

## C7
The two arms classified 900 to 926 of 4,000 images differently per seed, a lower bound on label disagreement.

- Label: actual local execution
- Evidence: results/protocol-analysis.json#/per_seed
- Display values: 900, 926, 4,000

## C8
A clean rerun of seed 0 matched both arms exactly (Top-1 0.474 and 0.492, all 4,000 per-image results identical); seeds 1 to 4 were not rerun.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 0, 0.474, 0.492, 4,000, 1, 4

## C9
On a one-seed development slice of 2,000 images, the Table 7 collapse contrast reproduced: Inv only 0.394, under the random-init 0.4125, against 0.478 for Inv + Var and 0.483 for 25/25/1.

- Label: actual local execution
- Evidence: results/baseline/inv_only.json, results/baseline/random_init.json, results/baseline/inv_var.json, results/baseline/vicreg_25_25_1.json, BASELINE_FIDELITY.md
- Display values: 2,000, 7, 0.394, 0.4125, 0.478, 0.483, 25/25/1

## C10
The setup is a 4-layer CNN pretrained for 5 epochs on 5,000 images; it says nothing about ResNet-50 or ImageNet.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 4, 5, 5,000, 50
