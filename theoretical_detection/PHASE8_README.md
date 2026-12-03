# Phase 8 — General low-false-alarm structure

Private synthetic research, 3 December 2026. Additive only; requires Phases 1–7, Python and SciPy in the theory environment. Nothing touches the live quiz, GitHub or VPS.

## Run in WSL

```bash
cd ~/ijcai2027_theory/theoretical_detection
source ../.venv-theory/bin/activate
unzip -n ~/IJCAI2027_theory_phase8.zip
python -m py_compile src/low_alpha.py tests/test_low_alpha.py experiments/t5_low_alpha_study.py experiments/verify_t5_low_alpha.py
python -m src.low_alpha
python -m unittest discover -s tests -v
python -m experiments.t5_low_alpha_study
python -m experiments.verify_t5_low_alpha results/t5_low_alpha
python -m experiments.t5_low_alpha_study --seed 20261210 --banks 48 --output results/t5_low_alpha_replication
python -m experiments.verify_t5_low_alpha results/t5_low_alpha_replication
```

Run without Python optimization flags (assertions are part of the certificate checks). Output directories must be new or empty. Solver versions may change the selected feasible weights and hence the sufficient alpha threshold, not the true exact slope; verify rational intervals, do not demand identical solver-selected policies or timing. Reference executions used SciPy 1.17.0.

## Files and scope

- `src/low_alpha.py`: suffix enumeration (type deduplication), rational slope certificates, LP proposals, fixed policy construction.
- `tests/test_low_alpha.py`: eight new tests, 66 accumulated; includes independent forward probability recursion, every suffix outcome on small examples, fixed policy realization and full oracle comparisons.
- `experiments/t5_low_alpha_study.py`: deterministic seeded synthetic cases, full-oracle comparisons, three larger repeated-type inventories, exact certificate datasets. Output: slopes.csv, comparisons.csv, summary.json, witnesses.json.
- `experiments/verify_t5_low_alpha.py`: no numerical optimizer; regenerates columns, cross-checks each with forward probability recursion, checks rational primal/dual certificates and full oracle certificates for small cases. Shares existing probability/oracle implementation; not independent peer review.
- `proofs/T5_low_alpha_reference.md`: AI-assisted private study reference, reconstruction tasks and limitations.
- `reference_phase8`, `reference_phase8_replication`: actual executed outputs and certificate-verification logs.

The exact low-alpha theorem assumes full-support null, known probabilities, independent restoration and at most one loss. The threshold is sufficient, not maximal. At alpha above the threshold, the slope is only an upper bound and the constructed policy is a feasible lower bound. No claim of global approximation ratio, all-alpha equality, human learning outcomes or confirmed literature novelty. The explicit suffix LP is polynomial in N only for fixed m, not unrestricted. Larger cases share repeated types and are not full adaptive-oracle evaluations. The experiments include the same Phase 6 witness and same three large banks in both runs; do not treat these as independent banks.

Keep proof notes private until independently reconstructed and reviewed. Stage only new source, tests, experiment scripts and readme. Do not stage the virtual environment or merge into the live quiz branch.
