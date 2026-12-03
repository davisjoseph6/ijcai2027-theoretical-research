# Phase 4 — T2 constructive achievability, exact experiments

Synthetic theory only, no network/quiz code/deployment dependencies. Extract at `~/ijcai2027_theory/theoretical_detection` using `unzip -n`. Requires previously installed `src/model.py`, `src/mixture.py`, `src/impossibility.py` and the existing Phase 2–3 tests. Python standard library only.

```bash
source ../.venv-theory/bin/activate
python -m py_compile src/achievability.py tests/test_achievability.py experiments/t2_achievability_study.py
python -m src.achievability
python -m unittest discover -s tests -v
python -m experiments.t2_achievability_study
```

Expected: 30 passing tests (19 previous, 11 new), 213 study rows, 205 certified, 11 with >=90% guarantee, 8 with no certified scan. `results/t2_achievability/grid.csv` and `summary.json` contain all results. Use a fresh output directory for each run; the experiment refuses overwrites. Optional different-seed replication:

```bash
python -m experiments.t2_achievability_study --seed 20261204 --banks 24 --output results/t2_achievability_replication
```

The exact computations in `reference_phase4/` were executed using the supplied Phase 1–3 source in a separate sandbox, not the user's WSL checkout. `proofs/T2_achievability_reference.md` is private AI-assisted learning material, not author proof or manuscript text. The new scan is a deliberate alternative to the original mixture LR rule; a conservative guarantee holds for any selector from K distinct qualified probes. The lookahead heuristic is not optimized for minimax timely detection. The exact strict separation applies to the fixed run-threshold family and its ex ante mixtures on the specified homogeneous instance. No claim of novelty, independently approved theorem, full constrained optimum or empirical validation is made.

Stage only `src/achievability.py`, `tests/test_achievability.py`, `experiments/t2_achievability_study.py`, and `PHASE4_README.md` after review and passing local tests. Keep AI-assisted proofs and manuscript work private. Do not push or merge into the existing operational quiz branch. No source from that branch is required.
