# Phase 9 — maximal linear regime (synthetic research only)

Extract from the theoretical_detection directory on the isolated branch. No existing source is overwritten. Existing Phase 1–8 files, Python and SciPy are required. No participant data, deployment or network access is needed for the experiments.

```bash
python -m py_compile src/linear_regime.py tests/test_linear_regime.py experiments/t6_linear_regime_study.py experiments/verify_t6_linear_regime.py
python -m src.linear_regime
python -m unittest discover -s tests -v
python -m experiments.t6_linear_regime_study
python -m experiments.verify_t6_linear_regime results/t6_linear_regime
python -m experiments.t6_linear_regime_study --seed 20261212 --banks 48 --output results/t6_linear_regime_replication
python -m experiments.verify_t6_linear_regime results/t6_linear_regime_replication
```

The default study uses 24 random banks and three shared benchmarks; the replication uses 48 random banks and the same three benchmarks. Both certify both policy classes on all banks and cross-check supporting lines by exact unrestricted scalar pricing. Full minimax comparisons are deliberately limited to the three benchmarks and random indices 0, 2 and 11 (separate from all-bank endpoint certificates). The first exploratory all-bank full-oracle run was stopped for runtime; final study uses this reduced check design and completed successfully. No outcomes were filtered by certificate favorability. Some full minimax comparison intervals are nonzero; only the endpoint intervals all closed in the reference runs. The exact small-instance horizon and inventory limits from Phase 5 remain. SciPy versions may choose different certificates. The verifier checks the rational witnesses, summary and CSV, not independent mathematical peer review.

Use `proofs/T6_linear_regime_reference.md` as private AI-assisted study notes only. Reconstruct and verify the proofs independently. Do not stage these notes as author-written research or merge changes into the quiz. Keep results and reference files private until submission policy and anonymity have been reviewed.
