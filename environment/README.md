# Environment

CPU only, no GPU, no network access needed after install.

Setup on a fresh machine (macOS or Linux, uv 0.11 or later):

```
cd environment
uv sync --frozen
.venv/bin/python -c "import torch, numpy; print(torch.__version__, numpy.__version__)"
```

Expected output: `2.12.0 2.2.6`. The lockfile `uv.lock` pins Python 3.12 and every transitive package.

Data: the CIFAR-10 binary archive must sit at `../../cache/datasets/cifar-10/cifar-10-binary.tar.gz` relative to the package root (sha256 c4a38c50a1bc5f3a1c5537f2155ab9d68f9f25eb1ed8d9ddda3db29a59bca1dd, from https://www.cs.toronto.edu/~kriz/cifar-10-binary.tar.gz). The code reads it directly from the archive; nothing is extracted.

Tests: `.venv/bin/python -m pytest ../tests -q` from this folder.
