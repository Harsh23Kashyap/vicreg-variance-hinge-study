# Paper selection

Checked 2026-12-05. Speed-first rule: at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was recorded from metadata and its LICENSE file only.

## Candidate 1: VICReg: Variance-Invariance-Covariance Regularization for Self-Supervised Learning
- Venue and year: ICLR 2022 (arXiv 2105.04906v3, comment "Accepted at ICLR 2022").
- Authors: Adrien Bardes (Facebook AI Research; Inria, ENS, CNRS, PSL), Jean Ponce (Inria, ENS, CNRS, PSL; Center for Data Science, NYU), Yann LeCun (Facebook AI Research; Courant Institute, NYU; Center for Data Science, NYU). LeCun is last author, 3 of 3. Affiliations read from the author block of the arXiv source.
- Open access: https://arxiv.org/abs/2105.04906v3
- Code: https://github.com/facebookresearch/vicreg at 4e12602fd495af83efd1631fbe82523e6db092e0, MIT License (LICENSE file read).
- Data: CIFAR-10 (https://www.cs.toronto.edu/~kriz/cifar.html), public, no formal license on the page; MNIST as fallback. The paper's own experiments use ImageNet, which is not used here.
- Feasibility gate:
  - Authorship: pass (professor is an author with NYU affiliation).
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: pass (MIT code, pure PyTorch; the loss is 27 lines in main_vicreg.py).
  - Data: pass (CIFAR-10 binary already in the shared cache, md5 matches the official c32a1d4ab5d03f1284b67883e8d87530).
  - Compute fit: pass, estimated. The target is Table 7 (loss-coefficient ablation: invariance only collapses; invariance plus variance trains; all three terms train best). Planned scale: a small CNN encoder, a 3-layer expander of width 512 or 1024, a 10,000-image CIFAR-10 training subset, 3 coefficient settings, a few epochs each, then a linear probe. Estimate about 3 to 5 CPU minutes per setting, so under 15 minutes per full pass. Not yet timed.
  - Install: pip only (torch CPU wheel, numpy). No compile from source, no timing study.
  - Scale: the collapse effect (Inv alone and Inv plus Cov give "collapse" in Table 7) is a qualitative outcome that should show at small scale; the paper says the same coefficients gave "excellent results on MNIST and Cifar-10 and 100" but reports no numbers for them. The absolute ImageNet numbers (57.5 and 68.6 Top-1) are not expected to transfer.
  - Result: PASS.
- Substance scores: scientific value 24/30, centrality 23/25, headroom 13/20, scale invariance 12/15, application and fit 8/10. Total 80/100.

## Candidate 2: Barlow Twins: Self-Supervised Learning via Redundancy Reduction
- Venue and year: ICML 2021 (arXiv 2103.03230v3, comment "to appear at ICML 2021").
- Authors: Jure Zbontar, Li Jing, Ishan Misra, Yann LeCun, Stephane Deny (LeCun 4 of 5). Affiliations not verified, because candidate 1 passed first.
- Open access: https://arxiv.org/abs/2103.03230v3
- Code: https://github.com/facebookresearch/barlowtwins at 8e8d284ca0bc02f88b92328e53f9b901e86b4a3c, MIT License (LICENSE file read).
- Feasibility gate: not evaluated (speed-first rule).
- Substance scores: not scored.

## Chosen paper
Chosen paper: VICReg (arXiv 2105.04906v3). It is the first candidate that passed the gate. Its core claim (the variance term alone prevents collapse, and the covariance term adds accuracy on top) is a qualitative contrast that should still show with a tiny encoder on a CIFAR-10 subset, and its code and data are pip-installable and public.
