# VICReg variance term at small scale: std hinge versus variance hinge

[Open the interactive study](https://harsh23kashyap.github.io/vicreg-variance-hinge-study/)

A small study of one design choice in VICReg (Bardes, Ponce and LeCun, ICLR 2022, arXiv 2105.04906v3). VICReg keeps each embedding dimension spread out with a hinge on its standard deviation. The paper calls that std form crucial. This project checks, in a small CPU setting, whether it beats a hinge on the raw variance.

## Question
With a 4-layer CNN pretrained for 5 epochs on 5,000 CIFAR-10 images at coefficients 25/25/1, does replacing the std hinge max(0, 1 - sqrt(Var + eps)) with the variance hinge max(0, 1 - Var) lower linear-probe Top-1 by more than 2.0 points?

## Finding
No. Over 5 paired seeds, each scored on 4,000 CIFAR-10 test images, the variance hinge changed Top-1 by a mean of +0.21 points (95 percent t interval [-1.15, +1.58]). That interval lies inside the pre-stated margin of [-2.0, +2.0], so by the sealed rule the outcome is a tie. The control, the paper's std hinge with the same seed, data and schedule, scored 0.4705 to 0.4795 of 4,000 images; the variance hinge scored 0.4630 to 0.4920. The predicted mechanism did not appear: no embedding dimension ended with std below 0.1 under either form, in any of the 5 seeds. This setup never reached the near-collapse regime the paper's gradient argument is about, so the tie does not test that argument at ImageNet scale.

## What was reproduced, extended and built
- Reproduced (development slice, 1 seed, 2,000 scored images): the Table 7 collapse contrast. Invariance alone scored 0.394, below the random-init probe at 0.4125; invariance plus variance 0.478; all three terms 0.483. The 0.5-point covariance gain is under the 2.2-point resolution, so that part is Partial (BASELINE_FIDELITY.md).
- Extended and measured: the std hinge against the variance hinge, sealed in PROTOCOL.md before any run (results/freeze.json), 10 runs (results/protocol/).
- Application: a static site (website/) with the result, the per-seed bench, a compare picker and an export whose checker ties each reading back to the validated run files.

## Install and run
From this folder, CPU only:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest tests -q
python3 -B validate/validate_protocol.py --out "$(mktemp -d)/validation.json"
python3 -B website/tools/check_export.py qa/exports/vicreg-hinge-reading-seed0.json
```

The CIFAR-10 binary archive must sit at ../../cache/datasets/cifar-10/cifar-10-binary.tar.gz (see environment/README.md for its URL and sha256). The full protocol (10 runs, about 2 to 3 CPU minutes each on the machine used) is `environment/.venv/bin/python scripts/run_protocol.py`; it refuses an existing output folder. The clean rerun is scripts/rerun_clean.py, compared by validate/compare_rerun.py.

Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). Set SITE_BASE to the path the host serves the site under before building.

## Evidence labels
- Primary result and per-seed values: actual local execution (results/protocol-analysis.json).
- Recomputed result and corruption tests (5 of 5 rejected): separately implemented local validation (results/protocol-validation.json).
- Seed 0, both arms: clean rerun, matched exactly (results/rerun.json). Seeds 1 to 4: unrun.
- Protocol: locally frozen (results/freeze.json).
- Site: locally QA checked (qa/qa-report.json, 39 of 39 checks). Hosting: awaiting deployment.

## Limits
- One architecture, 5,000 pretraining images, 5 epochs, one coefficient setting (25/25/1), Adam instead of LARS.
- 5 seeds; the seed SD of 1.10 points was not known before the seal.
- Wall times (106 s to 155 s per run, results/protocol/progress.jsonl) come from a shared CPU machine.
- Novelty was not searched.

## Licenses and credits
Our code is MIT (LICENSE). The loss is a fresh reimplementation after reading the MIT-licensed reference code at https://github.com/facebookresearch/vicreg (commit 4e12602). Data and third-party terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This project was carried out with AI assistance. It is an independent study and is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
