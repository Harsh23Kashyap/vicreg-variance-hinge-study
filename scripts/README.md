# scripts

- baseline_dev.py: development baseline for the Table 7 contrast (1 seed, 2,000 scored images).
- run_protocol.py: the sealed 10-run protocol into results/protocol/; `--dry-run` checks the seal only.
- analyze_protocol.py: applies the sealed analysis plan, writes results/protocol-analysis.json.
- rerun_clean.py: clean rerun into results/rerun-clean/ (fresh caches, no bytecode); refuses an existing folder.
