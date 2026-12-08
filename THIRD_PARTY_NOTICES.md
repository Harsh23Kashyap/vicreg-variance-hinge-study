# Third-party notices

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), licensed CC BY 4.0, commit 620163e. Its signs list (references/signs.md) was used to review the website design; no Unslop text or code is copied into the site.
- VICReg reference code, https://github.com/facebookresearch/vicreg at commit 4e12602fd495af83efd1631fbe82523e6db092e0, MIT License. Read for the loss function; the loss in src/vicreg_small.py is a fresh reimplementation.
- Site build tools: Vite and TypeScript, installed from npm as dev dependencies under their own licenses (MIT for Vite, Apache-2.0 for TypeScript); not shipped in website/dist beyond Vite's generated bundle.
- Python dependencies pinned in environment/uv.lock and installed from PyPI under their own licenses: PyTorch 2.12.0 (BSD-3-Clause), NumPy 2.2.6 (BSD-3-Clause), pytest 8.4.2 (MIT). None are copied into this repository.
- CIFAR-10 (Krizhevsky, Nair and Hinton), https://www.cs.toronto.edu/~kriz/cifar.html, read from a local cache and not redistributed; see DATA_AND_LICENSES.md.
