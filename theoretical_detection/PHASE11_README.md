# Phase 11: finite-memory matched-risk detection and a revealed-restoration upper bound

Synthetic research only. No operational quiz changes. Requires the Phase 1–10 files and their existing SciPy dependency (small-instance oracle comparisons). The detector, ROC bound and policy evaluator themselves use the standard library.

From `theoretical_detection/`, with the theory environment activated:

```bash
python -m py_compile src/window_detector.py tests/test_window_detector.py experiments/t8_window_study.py experiments/verify_t8_window.py
python -m src.window_detector
python -m unittest discover -s tests -v
python -m experiments.t8_window_study
python -m experiments.verify_t8_window results/t8_window
python -m experiments.t8_window_study --seed 20261217 --banks 2 --output results/t8_window_replication
python -m experiments.verify_t8_window results/t8_window_replication
```

The default and replication each contain 2 shared homogeneous controls, 8 independently seeded heterogeneous bank evaluations across four sizes, and 7 matched-risk policies per case. The finite-memory policy uses disjoint, predetermined time-slot pools; each slot chooses at most one probe and the adaptive selector can depend on the preceding response. All seven methods have the same *exact* 1/20 global false-alarm probability through ex-ante threshold randomization. They are restricted heuristic families, not globally optimal baselines. The small-instance global adaptive oracle is additionally checked. The verifier recomputes policy metrics, bounds and small-instance oracle certificates without numerical optimization, using the same evaluator; the unit tests separately compare the evaluator with enumeration of full observation histories.

The ROC bound uses a common more informative channel with dummy restoration time revealed under both laws, and drops the single-use constraint on the reference channel. It need not improve all previous upper bounds; take the minimum. The new detector is nominal, not robust to arbitrary parameter error. Neither a general minimax approximation ratio nor superiority over prior rollout policies is established. Negative findings must be retained. No participant-level data are used.

The proof reference is AI-assisted material for independent reconstruction and review, not submission prose. Do not present it as independently authored. Do not deploy or merge into the live quiz branch.
