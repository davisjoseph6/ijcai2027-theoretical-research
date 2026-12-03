# Phase 10 — fixed-box robustness (synthetic research only)

Requires the Phase 1–9 theory worktree and its Python/SciPy environment. Do not copy into the operational quiz or its environment. This package adds files only.

From `~/ijcai2027_theory/theoretical_detection`:

```bash
source ../.venv-theory/bin/activate
unzip -n ~/IJCAI2027_theory_phase10.zip
python -m py_compile src/robust_detection.py tests/test_robust_detection.py experiments/t7_robust_study.py experiments/verify_t7_robust.py
python -m src.robust_detection
python -m unittest discover -s tests -v
python -m experiments.t7_robust_study
python -m experiments.verify_t7_robust results/t7_robust
python -m experiments.t7_robust_study --seed 20261214 --banks 12 --output results/t7_robust_replication
python -m experiments.verify_t7_robust results/t7_robust_replication
```

Expected: 83 tests; each study 39 bank/radius rows and 78 exactly closed robust LP certificates. Different numerical solvers may produce different optimal mixtures and nonzero certificate gaps; never infer exactness from tolerance. The verifier reconstructs alarm-path probabilities using `sequence_probability`, without SciPy optimization, and verifies the rational dual over exhaustive tree columns. The benchmark is shared by the two studies. Output directories must be new or empty. `--banks 24` can be used for a larger replication; the initial local attempt exceeded the execution limit and is not included in the evidence.

Scope: fixed unknown item-specific parameters in a full Cartesian box; common policy independent of true parameters; single use; one forced onset; independent restoration after observation. All experimental banks for the exhaustive robust oracle have N=K=2; the oracle supports N<=3,K<=2, capped at 4096 vertices. The projected evidence process can be updated online on larger banks but its box experiments here use two probes; the large-bank scan result uses Phase 4's dominating-process certificate, not the robust LP. No claim of robust e-detector power, universal adaptive superiority, human calibration, or literature novelty. No theorem proof has received independent review. Exact verification refers to rational calculations under these assumptions, not an external audit.
