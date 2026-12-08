# Feasibility

Checked 2026-12-05 on this laptop (macOS 26.7.3, arm64, 14 cores, shared with other jobs; load average between 42 and 94 during the baseline).

## Tools
- uv 0.11.31 (Homebrew). Python 3.12.13 (managed by uv).
- torch 2.12.0 CPU wheel, numpy 2.2.6, pytest 8.4.2. All other packages pinned in environment/uv.lock.

## Install commands used
```
cd environment
uv lock      # resolved 37 packages in 2.26 s
uv sync      # installed from the shared wheel cache in 4.3 s
```

## Lockfiles and pinned inputs
- environment/uv.lock, sha256 73cd6a360d2dea4688514f069969a61760a21c1bc1334cbfed4e4ef26ccbef78.
- environment/pyproject.toml, sha256 ab49fefe0d649a02e5a0b8f6fb489433b50b86dfa4cdf0c8f069ac4a4d9b2fd1.
- CIFAR-10 binary archive, sha256 c4a38c50a1bc5f3a1c5537f2155ab9d68f9f25eb1ed8d9ddda3db29a59bca1dd (read in place from the shared cache).
- Reference code read, not executed: facebookresearch/vicreg at 4e12602, main_vicreg.py (MIT). The loss in src/vicreg_small.py is a reimplementation of Eq. 6, not a copy.

## Preflight results
- Unit tests: 8 of 8 passed (`.venv/bin/python -m pytest ../tests -q`, 2.5 s).
- Smoke run: 1 epoch on 1,024 images at 25/25/1 finished in 22.0 s (kept in private/smoke/).
- Development baseline timings are in BASELINE_FIDELITY.md. One 5-epoch setting (95 steps) took 652.8 s under load average near 60, so one protocol run is planned at about 11 minutes and the 10-run protocol at about 2 hours on a loaded machine. The time on an idle machine was not measured.
- Disk: 31 GB free; the package writes under 5 MB of results.

## Fit
- Fits on CPU. The only limit is wall time under the shared heavy lock.
