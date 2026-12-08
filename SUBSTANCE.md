# Substance

## What an expert learns

With a small CNN, 5,000 CIFAR-10 images and 5 epochs at 25/25/1, swapping VICReg's std hinge for a variance hinge moved linear-probe Top-1 by +0.21 points (95 percent interval [-1.15, +1.58], 5 seeds, 4,000 scored images each), a tie, and no embedding dimension fell below std 0.1 under either form.

## Strongest objection

The paper's gradient argument is about dimensions near collapse, and this setup never reached that regime: the fraction of dimensions with std below 0.1 was 0.0 in both arms in all 5 seeds. A tie here therefore says little about longer schedules, ResNet-50 or ImageNet, where shrinking dimensions may occur and the variance hinge's weaker gradient could matter. Only seed 0 of 5 was cleanly rerun.

## Auditor verdict

Accept. 10 of 10 claims trace to their evidence files and to the site text; the tie is stated with its denominators and with the scale limit the strongest objection raises. Not thin: the sealed 5-seed protocol, an independent validator that rejected 5 of 5 planted corruptions, and an exact seed 0 clean rerun stand behind the result. Open: clean rerun of seeds 1 to 4.
