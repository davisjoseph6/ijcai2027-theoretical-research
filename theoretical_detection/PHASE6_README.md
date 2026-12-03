# Phase 6 — Restoration-specific separation and robustness

Requires the verified Phase 1–5 theory files and SciPy in the separate `.venv-theory`. No quiz changes, network or participant data. Run from `~/ijcai2027_theory/theoretical_detection` in WSL. Do not use Python -O; verification uses assertions.

```
python -m py_compile src/restoration_structure.py tests/test_restoration_structure.py experiments/t3_restoration_study.py experiments/verify_t3_restoration.py
python -m unittest discover -s tests -v
python -m experiments.t3_restoration_study
python -m experiments.verify_t3_restoration results/t3_restoration
```

Optional additional-seed study (new output directory, no overwrite):
```
python -m experiments.t3_restoration_study --seed 20261205 --banks 36 --replication-seed 20261206 --replication-banks 36 --output results/t3_restoration_new_seeds
python -m experiments.verify_t3_restoration results/t3_restoration_new_seeds
```

Default: 72 paired banks, 288 bank-condition rows, 576 rational certificates; independent-of-SciPy verifier checks all of these and the selected witness box rows. Sweep.csv contains 22 exploratory witness evaluations; the script evaluates and verifies these during generation, but the standalone verifier does not store or recheck their individual certificates. Different SciPy versions may choose different optimal dual weights or mixtures, so verify intervals rather than require identical witnesses. Reference outputs from SciPy 1.17.0. All previous source files unchanged. Results directories must be empty or absent. `proofs/T3_restoration_structure_reference.md` is private AI-assisted reference, not an author proof. Commit only the new source, tests, experiment scripts and this README, not the environment or private proof notes.
