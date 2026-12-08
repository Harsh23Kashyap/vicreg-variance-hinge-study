# src

vicreg_small.py: the 4-layer CNN encoder, expander, VICReg loss (std hinge or variance hinge via --var-form), CIFAR-10 loading straight from the archive, and the linear probe. One run writes one JSON with per-image probe results. Covered by the seal in results/freeze.json, so edits break the seal check.
