# Data and licenses

## Data
- CIFAR-10 binary version, https://www.cs.toronto.edu/~kriz/cifar-10-binary.tar.gz, sha256 c4a38c50a1bc5f3a1c5537f2155ab9d68f9f25eb1ed8d9ddda3db29a59bca1dd. Collected by Krizhevsky, Nair and Hinton; the dataset page gives no formal license and asks that the technical report "Learning Multiple Layers of Features from Tiny Images" (Krizhevsky, 2009) be cited. The archive is not redistributed here; the code reads it from a shared cache outside the package. Results files hold per-image correctness and indices, not images.
- Splits used: pretraining on 5,000 images of data_batch_2; probe trained on test_batch images 4000 to 5999 and scored on 6000 to 9999.

## Code
- Our code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- Reference read, not copied: facebookresearch/vicreg at 4e12602fd495af83efd1631fbe82523e6db092e0, MIT.
- Runtime dependencies pinned in environment/uv.lock: PyTorch 2.12.0 (BSD-3-Clause), NumPy 2.2.6 (BSD-3-Clause), pytest 8.4.2 (MIT). Site build: Vite (MIT), TypeScript (Apache-2.0).

## Paper
VICReg, arXiv 2105.04906v3. The paper is cited and linked, not redistributed.
