# Gap

## Demonstrated
- VICReg (arXiv 2105.04906v3) trains a joint-embedding model with three loss terms: invariance between two views, a hinge on the per-dimension standard deviation of each batch of embeddings, and a penalty on off-diagonal covariance.
- Table 7 (p. 19) and Table 4 (p. 8): on ImageNet with ResNet-50 and 100 pretraining epochs, invariance alone collapses, invariance plus variance reaches 57.5 linear Top-1, and the full loss at 25/25/1 reaches 68.6. Each row is a single run; no seed count or error bar is given.
- The method text states that the hinge acts on the standard deviation rather than the variance, and calls this choice crucial because the variance gradient goes to zero as the inputs approach collapse.

## Reproducible here
- The Table 7 ordering (Inv only < Inv + Var < 25/25/1) on a CIFAR-10 subset with a 4-layer CNN, 5,000 pretraining images and a 2,000-image probe score set, on CPU in minutes per setting.
- The absolute ImageNet numbers are not reproducible here and are not a target.

## Weakness
- The std-versus-variance claim is argued from the gradient form but is not ablated in Table 4 or Table 7, the two tables read in full. I did not find a numeric comparison of the two hinge forms in the sections I read.
- "Collapse" has no numeric definition in the paper.
- Single runs per row, so the 57.5 vs 68.6 gap has no stated run-to-run spread.

## Prior work
- Not searched at quick depth. The closest work met in the reading is Barlow Twins (arXiv 2103.03230), recorded from metadata only during selection and not read for this question.

## Outcomes
- Useful: a hinge on variance gives a probe Top-1 lower than the std hinge by more than the pre-stated margin, together with more embedding dimensions below the 0.1 std floor. This supports the paper's argument with a measured number at small scale.
- Tie: the two forms land within the equivalence margin. At this scale the choice does not matter, which limits how far the "crucial" wording carries.
- Failure of the design: the baseline does not show the Table 7 ordering, so the hinge comparison has no working reference and is not run.
