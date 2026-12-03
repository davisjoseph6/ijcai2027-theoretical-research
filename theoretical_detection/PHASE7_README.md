# Phase 7 — Conditional-risk-budget rollout, sharp likelihood cap, restricted exact optimality

Private synthetic research reference, 3 December 2026. Additive files only; no quiz, participant, VPS, deployment, or network dependencies. Existing Phase 1–6 source is required. Python 3.12; SciPy already installed for small-instance LP experiments. Core planning and exact rational verification use only the standard library.

## Run (WSL, not VPS)

```bash
cd ~/ijcai2027_theory/theoretical_detection
source ../.venv-theory/bin/activate
unzip -n ~/IJCAI2027_theory_phase7.zip
python -m py_compile src/budgeted_rollout.py tests/test_budgeted_rollout.py experiments/t4_rollout_study.py experiments/verify_t4_rollout.py
python -m src.budgeted_rollout
python -m unittest discover -s tests -v
python -m experiments.t4_rollout_study
python -m experiments.verify_t4_rollout results/t4_rollout
python -m experiments.t4_rollout_study --seed 20261207 --banks 24 --trials 100 --output results/t4_rollout_replication
python -m experiments.verify_t4_rollout results/t4_rollout_replication
```

A larger independent simulation is recommended after reproduction, e.g. `--seed 20261208 --banks 48 --trials 1000 --output results/t4_rollout_larger`. This may be computationally expensive. Do not overwrite prior output; the script rejects nonempty destinations. Record hardware, interpreter and dependency versions. The reference runs used Python in the assistant's Linux environment with SciPy 1.17.0; timings are illustrative, not cross-machine guarantees.

## Files

- `src/budgeted_rollout.py`: bounded-depth conditional risk-reward frontier; incumbent-preserving rollout; optional Pareto safeguard; exact path likelihood-ratio cap; explicit globally optimal block policy in a restricted homogeneous regime.
- `tests/test_budgeted_rollout.py`: 11 new tests (total 58); exact scalar-price equivalence in the two-step unrestricted case, independent forced-onset probability traversal, scan and blind preservation, exact cap versus brute-force permutations and observations, restricted sharpness, and oracle comparisons.
- `experiments/t4_rollout_study.py`: exact small-instance policies and approximate column-generation mixtures, plus exploratory simulation up to N=48,K=20. `exact.csv` and `small_witnesses.json` are exact rational records; `scale.csv` and `scale_details.json` contain simulation counts and per-bank/policy simultaneous Hoeffding intervals. Only rows with `trials_per_law=0` are exact in the scale study. Runtime includes simulation/online search, not an isolated per-action microbenchmark. Fixed mixture-LR baseline uses uniform eligible-onset weights and threshold 1/alpha. All included methods share the same upper false-alarm ceiling, not necessarily equal realized false alarms.
- `experiments/verify_t4_rollout.py`: re-evaluates small-instance policies, restricted portfolio mixtures, priced columns and Phase 5 primal-dual certificates without SciPy optimization. Does not verify MC outcomes independently or infer exact probabilities from MC.
- `proofs/T4_budgeted_rollout_reference.md`: mathematical study reference, not author-written manuscript.
- `reference_phase7` and `reference_phase7_replication`: actual executed outputs.

## Scientific limits

The online algorithm preserves a fixed weighted average of timely probabilities. Optional `pareto=True` preserves every onset relative to a feasible baseline (`seed='scan'` uses the certified fixed scan when available, otherwise a blind grid-time mixture). This guarantee requires the exact specified known null/alternative kernels and common policy; it is not robust to unmodeled probability misspecification. The priced portfolio uses exact small-instance policy evaluation and numerical LP proposals, not a scalable minimax solver. The analytical cap bounds maximum path LR exactly, not exact detection power in general. Its sharpness theorem is limited to homogeneous distinct probes, either m=1 or certain restoration, and the explicit low-alpha range. No literature novelty or independent proof acceptance is asserted. Keep negative outcomes (including cases where the portfolio does not beat the fixed oracle). All Monte Carlo intervals are simultaneous only within a bank/policy; 100 trials per law are exploratory, not a precise cross-policy significance analysis.

Stage only the five new code/test/experiment/readme paths; keep AI-assisted reference notes outside manuscript and private until review. Never stage the virtual environment or merge into the live quiz branch.
