# Protocol: std hinge versus variance hinge in VICReg at small scale

## Status at registration
UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal` (results/freeze.json). No evaluation-cohort image and no variance-hinge run has been seen (results/exposure-ledger.md).

## Question
The VICReg method text calls the hinge on the standard deviation, rather than on the variance, crucial, because the variance gradient goes to zero near collapse. Does replacing max(0, 1 - sqrt(Var + eps)) with max(0, 1 - Var) lower linear-probe accuracy at 25/25/1 on a CIFAR-10 subset with a small CNN?

## Hypothesis
Under the variance hinge, probe Top-1 is lower than under the std hinge by more than 2.0 points, and more embedding dimensions end with std below 0.1. Mechanism: the per-entry gradient of the variance hinge is 2 sqrt(Var + eps) times the std-hinge gradient (tests/test_vicreg_small.py checks the ratio is below 0.05 at spread 1e-3), so shrunken dimensions are pushed back more weakly. With eps = 1e-4 the ratio stops falling below spread 0.01, so the predicted effect is on dimensions with spread between 0.01 and 0.5.

## Data
CIFAR-10 binary archive (sha256 c4a38c50a1bc5f3a1c5537f2155ab9d68f9f25eb1ed8d9ddda3db29a59bca1dd), read in place.

## Evaluation cohort
- Rule fixed now: pretraining on data_batch_2 images [0, 5000); probe trained on test_batch [4000, 6000) and scored on test_batch [6000, 10000), 4,000 images.
- Development slice, used before the seal and not reused: data_batch_1 [0, 5000), test_batch [0, 4000).
- Discriminating-power check (development slice): the collapse contrast showed (Inv only 0.394 against 0.478 and 0.483, of 2,000 images), but the 0.5-point gap between Inv + Var and 25/25/1 was under the 2.2-point resolution at 2,000 images with one seed. The design was changed before the seal: the scored set was doubled to 4,000 images, the unit became 5 paired seeds, and the covariance-term gap is not an endpoint.
- Size: 4,000 scored images times 5 seeds is the smallest cohort that clears the precision floor (see Analysis plan); 3 seeds does not.

## Methods
- Code: src/vicreg_small.py, run by scripts/run_protocol.py. 4-layer CNN encoder (256-d), 3-layer expander of width 512, Adam lr 1e-3, wd 1e-6, batch 256, 5 epochs (95 steps), coefficients lambda = mu = 25, nu = 1, the development-baseline augmentations.
- Arms: std hinge (Eq. 6 of arXiv 2105.04906v3) and variance hinge (only the variance-term form changes).
- Seeds 0 to 4; each seed fixes initialization, augmentation draws and batch order identically for both arms.
- Probe: full-batch logistic regression on standardized frozen 256-d features, Adam lr 1e-2, wd 1e-4, 300 steps.

## Control
The std-hinge arm, with the same seed, data, schedule and coefficients. It is the paper's own loss, so it is the strongest equally informed control for this question.

## Primary endpoint
Mean over the 5 seeds of the paired difference in probe Top-1 (variance hinge minus std hinge) on the 4,000 scored images. Numerical target for "supports": the mean difference is below -2.0 points and the 95 percent interval excludes 0.

## Analysis plan
- Independent unit: the pretraining seed (5 pairs). Images are clustered within seed and are not treated as independent across seeds.
- Method: one-sample t interval (df 4) on the 5 per-seed paired differences.
- Minimum detectable effect and size: on the development slice the Inv + Var and 25/25/1 runs disagreed on 25.7 percent of 2,000 images, which gives a per-seed paired standard error of sqrt(0.257 / 4000) = 0.80 points. The precision floor is a 95 percent half-width of at most 2.0 points. With 5 seeds this holds if the seed-level standard deviation of the difference is at most 2.0 x sqrt(5) / 2.776 = 1.61 points, which leaves room above the 0.80-point image noise. With 3 seeds the limit would be 2.0 x sqrt(3) / 4.303 = 0.81 points, about the image noise alone, so 3 seeds cannot clear the floor. Seed-to-seed spread was not measured on the development slice (one seed); if the observed half-width exceeds 2.0 points the result is inconclusive, not a tie.
- Discordant-pair floor: each seed must have at least 200 of 4,000 images classified differently by the two arms; below that the pair is reported but flagged.
- Equivalence margin for a tie: the 95 percent interval lies inside [-2.0, +2.0] points.
- Outcomes: supports (interval below 0 and mean below -2.0); tie (interval inside the margin); contradicts (interval above 0 and mean above +2.0); inconclusive (anything else, including half-width above 2.0).
- Mechanism check: fraction of embedding dimensions with std below 0.1 on the scored images, per arm, paired by seed. The hypothesis needs it higher under the variance hinge in at least 4 of 5 seeds; an accuracy drop without this is reported as not explained by the stated mechanism.

## Secondary measures
Representation and embedding effective rank, embedding mean std, final loss terms per epoch, wall time per run.

## Costs
10 runs. Development runs of the same step count took 138 s to 653 s each on a shared machine, so 25 to 110 minutes in total through the heavy lock. CPU only, under 5 MB of outputs.

## Rerun tolerance
A clean rerun of any one seed and arm must reproduce probe Top-1 within 1.0 point and the dimension fraction within 0.02. Bitwise equality is not expected because thread scheduling in CPU kernels can change float sums.

## Failure handling
A run that exits non-zero or times out (1,800 s) is kept with its receipt, is not retried in the same directory, and is recorded in an AMENDMENT-1.md with a new run directory. If either arm collapses by the baseline rule (probe Top-1 not above 0.4125, the development random-init value, or representation effective rank below 2.0) in a seed, the seed is reported as collapsed and still counts in the analysis.

## Validation scope
The result applies to this CNN, a 5,000-image pretraining set, 5 epochs and the 25/25/1 coefficients. It says nothing about ResNet-50, ImageNet or long schedules, and it does not test the paper's other coefficient settings.

## Unrun
- The protocol itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_protocol.py`
- Seed spread on the development slice (not measured; one seed only).
- Idle-machine timing.
- Novelty search (quick depth).
