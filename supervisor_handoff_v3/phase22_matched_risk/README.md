# Phase 22 — private scientific evidence extension

Extract outside the theory worktree. No external Python dependencies, no production accesses. The new run-family comparison extends the earlier Phase 4 witness; the T3 script replays a previous witness. The proofs are AI-assisted internal working notes for review, not independent human proofs or paper text.

```bash
sha256sum -c SHA256SUMS
python -m py_compile verify_matched_risk.py verify_t3_core.py
python verify_matched_risk.py --output reproduced
python verify_t3_core.py
cmp reference/summary.json reproduced/summary.json
cmp reference/run_family.json reproduced/run_family.json
vim CORE_PROOF_AND_BASELINE.md
```

Expected: all hashes OK, both exact verifiers PASS, silent cmp. Use a fresh output directory if rerunning. The output includes exact per-onset early/timely/late/no-alarm and conditional delay, with delay counted in probes including the onset probe. The family of run rules uses arbitrary preassigned start, cutoff, threshold and ex ante mixing, but not arbitrary adaptive rules. Shared false-alarm ceiling, not equal realized risk. The robust bound is a mathematical perturbation certificate, not a human confidence region. No review or approval is inferred.
