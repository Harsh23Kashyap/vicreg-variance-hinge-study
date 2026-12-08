# Exposure ledger

Every data slice whose labels or model outputs were seen, and when. The evaluation cohort in PROTOCOL.md must not appear here before the sealed run.

| Date | Use | Pretraining images | Probe train | Probe scored | Arms seen |
|---|---|---|---|---|---|
| 2026-12-05 | smoke (private/smoke/s1.json) | data_batch_1 [0, 1024) | test_batch [0, 2000) | test_batch [2000, 4000) | std hinge 25/25/1, 1 epoch |
| 2026-12-05 | development baseline (results/baseline/) | data_batch_1 [0, 5000) | test_batch [0, 2000) | test_batch [2000, 4000) | random init; 1/0/0; 1/1/0; 25/25/1, std hinge only |

Not yet seen: data_batch_2 (any image), test_batch [4000, 10000), and the variance-hinge arm on any slice.
