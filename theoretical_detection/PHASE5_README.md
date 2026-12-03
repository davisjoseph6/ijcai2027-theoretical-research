# Phase 5 — Globally constrained minimax adaptive stopping oracle

Synthetic theoretical research only. No operational quiz, network, participant data or deployment dependencies. Additive files for the isolated theory worktree. Prior files are not changed.

## Run (WSL, theory directory)

Activate `../.venv-theory`. Install SciPy into that environment only (`python -m pip install 'scipy>=1.13,<2'`); no extra dependency is required to verify saved rational witnesses. The development run used SciPy 1.17.0. Use Python 3.12 or newer. Do not run these commands on the VPS.

```bash
python -m src.constrained_oracle
python -m unittest discover -s tests -v
python -m experiments.t3_constrained_study
python -m experiments.verify_t3_witnesses results/t3_constrained
python -m experiments.t3_constrained_study --seed 20261204 --banks 48 --output results/t3_constrained_replication
python -m experiments.verify_t3_witnesses results/t3_constrained_replication
```

The optimizer uses SciPy/HiGHS to propose weights; all reported lower and upper bounds are rational. Exact means the interval closes to zero exactly. A solver success or a small gap alone is not a claim of exact optimality. Small-instance guard N<=8, K<=4; computational cost grows rapidly. Do not change the cap blindly. Results directories are non-overwriting. `reference_phase5` and `reference_replication` contain generated CSV, summary and witnesses. The witness verifier does not call the LP solver.

## Scope and scientific status

The adaptive class includes randomized nonanticipating single-use probe policies and stopping (one first alarm or no alarm). The fixed class includes arbitrary ex ante randomized single-use schedules, with fully history-dependent stopping decisions. There is no cost beyond K and the global null alarm ceiling. All eligible forced onset laws are evaluated; no geometric onset prior in this minimax objective. Quitting is allowed, and alarms before onset, after its window, and no alarm count as failures. Parameters are known and synthetic. No human validation claimed.

This is a finite decision-tree LP and Bellman pricing method, using classical LP duality and dynamic programming, not a novelty claim for those techniques. Exact separation is certified for the stated banks; no universal strict advantage is asserted. The certified scan family is not feasible by its conservative calibration on the Phase 5 sampled K=3,m=2 banks; that is a limitation of that certificate, not evidence that detection is impossible. The sampled banks use p in {0.5,...,0.9}, g in {0.1,...,0.4}, rho in {0.1,...,0.9}, independent uniform draws on the grid, N=K=3, m=2, alpha=0.05. They are not empirical samples. No claim that Phase 4 lookahead equals this oracle. Keep proof reference private and reconstruct independently; do not submit AI-generated prose as author-written manuscript text.
