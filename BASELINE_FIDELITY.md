# Baseline fidelity

Written 2026-12-05 before any baseline run. The authors release code and ImageNet checkpoints but no outputs for a small setting, so this is the smallest baseline that can show the Table 7 ordering, on a development slice only, with no retraining at ImageNet scale.

## Reported
- Source: arXiv 2105.04906v3, Table 7 (Appendix, p. 19), ResNet-50, 100 ImageNet pretraining epochs, linear probe Top-1.
- Inv only (1, 0, 0): collapse. Inv + Var (1, 1, 0): 57.5. VICReg (25, 25, 1): 68.6.
- Ordering to reproduce: Inv only < Inv + Var < VICReg 25/25/1.
- Table 4 (p. 8) gives the same ordering with BN in the expander: collapse, 57.5, 68.6.

## Ours
- Encoder: 4-layer CNN (32, 64, 128, 256 channels, BN, ReLU), 256-d representation. The paper uses ResNet-50 with 2048 outputs.
- Expander: 3 linear layers of width 512, BN and ReLU after the first two (paper: width 8192).
- Loss: Eq. 6 reimplemented in src/vicreg_small.py. The variance term is not halved (the released main_vicreg.py halves it; see reading notes).
- Data: development slice only. Pretraining on the first 5,000 images of CIFAR-10 data_batch_1; probe trained on test_batch images 0 to 1,999 and scored on test_batch images 2,000 to 3,999 (2,000 images).
- Training: Adam lr 1e-3, wd 1e-6, batch 256, 5 epochs (95 steps), affine crop and flip, color jitter, grayscale. No blur or solarize. The paper uses LARS, batch 2048, 100 epochs.
- Probe: full-batch logistic regression on standardized frozen features, Adam lr 1e-2, 300 steps. The paper uses SGD for 100 epochs on ImageNet.
- Extra reference row: a random-initialized encoder with 0 pretraining epochs (same probe), so "collapse" can be read against a floor.
- One seed (0) per setting. Absolute numbers are not expected to match ImageNet.

## Tolerance
- Collapse, stated before running: a setting is collapsed if the representation effective rank on the 2,000 scored images is below 2.0, or its probe Top-1 is not above the random-init probe Top-1.
- Pass: Inv only is collapsed; Inv + Var and 25/25/1 are not collapsed; 25/25/1 Top-1 is above Inv + Var Top-1 by more than 2.2 points (two binomial standard errors at p = 0.4 and 2,000 images: 2 x sqrt(0.4 x 0.6 / 2000) = 0.022).
- Partial: the collapse contrast holds but the 25/25/1 vs Inv + Var gap is at or under 2.2 points.
- Fail: Inv only is not collapsed, or Inv + Var is collapsed.

## Verdict
Runs: 2026-12-05, actual local execution, one seed, through the shared heavy lock. Outputs, receipts and progress log in results/baseline/.

| Setting (lambda, mu, nu) | Probe Top-1 (of 2,000) | Representation effective rank | Embedding mean std | Embedding effective rank | Seconds |
|---|---|---|---|---|---|
| Random init, 0 epochs | 0.4125 | 78.0 | 0.322 | 229.5 | 6.7 |
| Inv only (1, 0, 0) | 0.3940 | 21.6 | 0.013 | 190.6 | 652.8 |
| Inv + Var (1, 1, 0) | 0.4780 | 51.3 | 1.031 | 9.2 | 138.2 |
| VICReg (25, 25, 1) | 0.4830 | 101.2 | 0.635 | 166.6 | 166.0 |

- Inv only is collapsed by the pre-stated rule: its probe Top-1 (0.394) is not above the random-init probe (0.4125). Its embedding std fell to 0.013 against the target of 1.0. Its representation effective rank (21.6) stays above 2.0, so the collapse is in the embedding and in probe accuracy, not a single-vector representation.
- Inv + Var and 25/25/1 are not collapsed: both are 6.6 and 7.1 points above random init.
- 25/25/1 minus Inv + Var is 0.5 points, under the pre-stated 2.2-point resolution. On the same 2,000 images, 252 were right only under Inv + Var and 262 only under 25/25/1 (514 discordant, 25.7 percent).
- Verdict: Partial. The collapse contrast of Table 7 reproduces at this scale; the accuracy gain from the covariance term does not resolve in probe Top-1 on 2,000 images. The covariance term does show in the embedding: effective rank 166.6 with it against 9.2 without it.
- Run note: src/vicreg_small.py was edited while the Inv only row was running (overwrite check moved to the start, eval batch size capped at the slice length). The receipt hashes inputs when a run ends, so the random-init receipt records the earlier sha256 (15d19dc3...) and the other three record the current one (f7b6b701...), although the Inv only process had loaded the earlier file. By reading the diff, neither change alters the computed numbers for these settings; this was not checked by a rerun.
- Wall time varied 4.7 times between settings with the same step count (138 s to 653 s), most likely because the machine was shared (load average 42 to 94). These seconds are not a compute cost estimate for an idle machine.
