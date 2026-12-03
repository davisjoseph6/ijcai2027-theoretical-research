# Phase 13 — suffix structure and proof-review gate

Private theoretical worktree only. No changes to prior files. Standard library for new core recurrence; the experiment uses the existing SciPy LP for cross-checks and Phase 12 independent-implementation path evaluator. Requires Phases 1–12. The reference workbook is AI-assisted and is not manuscript or supplementary proof text.

```bash
cd ~/ijcai2027_theory/theoretical_detection
source ../.venv-theory/bin/activate
unzip -n ~/IJCAI2027_theory_phase13.zip
python -m py_compile src/suffix_structure.py tests/test_suffix_structure.py experiments/t9_suffix_structure_study.py
python -m src.suffix_structure
python -m unittest discover -s tests -v
python -m experiments.t9_suffix_structure_study
python -m experiments.t9_suffix_structure_study --seed 20261220 --banks 24 --output results/t9_suffix_structure_replication
```

Compare both summary JSONs and CSVs with `reference_phase13/default` and `reference_phase13/replication`. Expected 99 regression tests; 44 and 56 bank evaluations; 39 and 51 small LP comparisons, all closed in reference run; 35 and 43 exact recurrence certificates; 99 and 127 independent path check groups. Solver versions may differ, but exact certificate checks must hold. The experiments include eight shared controls each. The new core deliberately rejects nonmonotone suffixes for the recurrence; the sandwich still applies. The lower ratio is restricted to the sufficient alpha0, which can be tiny. Exact suffix maximization may be exponential in m. No claim of independent human review, empirical validity or novelty. Keep workbook private. Review and scope approval are now the bottleneck, not more regression tests.
