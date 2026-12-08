# validate

- validate_protocol.py: recomputes the primary result and every reported count from raw outputs, without importing src/ or scripts/, and checks that 5 planted corruptions are rejected. Writes results/protocol-validation.json by default; pass --out to write elsewhere.
- compare_rerun.py: compares results/rerun-clean/ with results/protocol/ under the PROTOCOL.md tolerance and writes results/rerun.json (refuses to overwrite).
