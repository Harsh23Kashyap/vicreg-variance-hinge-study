# Ideas

## Candidates
1. Std hinge versus variance hinge. Replace max(0, 1 - sqrt(Var + eps)) with max(0, 1 - Var) and keep everything else fixed. Tests the method-text claim that the std form is crucial.
2. Halved variance term. The released main_vicreg.py divides each branch's variance term by 2, so at mu = 25 the code trains with an effective mu of 12.5 relative to Eq. 6. Compare Eq. 6 against the code form at 25/25/1.
3. Coefficient stability edge. Appendix text says nu above mu was unstable. Sweep nu over 1, 25 and 50 at lambda = mu = 25 and record when training diverges or collapses.
4. Seed spread for Table 7. Run the three Table 7 rows over several seeds to put a spread on the Inv + Var vs full-loss gap.

## Novelty check
- Not searched (quick depth).
- Closest paper already met in the reading: Barlow Twins, arXiv 2103.03230 (https://arxiv.org/abs/2103.03230), recorded from metadata only; whether it tests candidate 1 or 2 is not known.

## Chosen hypothesis
- Candidate 1. Mechanism: for a dimension with spread s, the gradient of Var with respect to an embedding entry scales with s, while the gradient of sqrt(Var + eps) does not shrink as s falls toward 0.01 (with eps = 1e-4 it does shrink below that). With invariance pulling views together, a variance hinge should therefore push back more weakly on dimensions that have shrunk, leaving more low-spread dimensions and a lower-rank representation.
- Prediction if the mechanism holds: under the variance hinge, the fraction of embedding dimensions with std below 0.1 is higher, and probe Top-1 is lower by more than the equivalence margin in PROTOCOL.md.
- Told-apart outcomes: (a) variance hinge lower by more than the margin, with the dimension-floor check moving the same way: supports; (b) difference inside the margin: tie, the std choice does not matter at this scale; (c) variance hinge higher by more than the margin: contradicts at this scale; (d) accuracy drop without the dimension-floor change: accuracy effect not explained by the stated mechanism.
