# Phase 12 — novelty gate and separate witness check

Extract only into the isolated theoretical_detection worktree. No external dependencies for the checker; Python standard library. The audit is a private AI-assisted working reference, not submission prose.

```bash
cd ~/ijcai2027_theory/theoretical_detection
source ../.venv-theory/bin/activate
unzip -n ~/IJCAI2027_theory_phase12.zip
python -m py_compile experiments/verify_core_witnesses_independent.py
python -m experiments.verify_core_witnesses_independent
python -m unittest discover -s tests -v
```

Compare checker output with reference_phase12/verify.txt. The checker validates selected archived synthetic witnesses with a separate path-law evaluator and exact rational pricing. It does not import the previous implementation or use SciPy. It is not independent human proof review. Prior 92-test suite is not rerun by this checker. No existing files should be replaced. Keep the novelty audit private until reviewed. Do not claim that generic rare-alarm equality is new. Obtain scope approval and independent proofs before crediting full novelty.
