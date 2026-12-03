# Phase 3 — offline mathematical verification

Extract into `~/ijcai2027_theory/theoretical_detection` with `unzip -n`. This adds two Python files without replacing model.py or mixture.py. Requires the Phase 1 and Phase 2 files. No third-party libraries, human data, remote operations, or quiz changes.

From theoretical_detection with the independent theory venv active:

    python -m src.impossibility
    python -m unittest discover -s tests -v

Reference test run: 19 tests passed (10 new, 9 Phase 2). The new tests compare the affine subset dynamic program with exhaustive permutations, the adaptive overlap recurrence with independent depth-2 observation-tree enumeration, and the proposed finite-window bound with fixed and adaptive mixture-likelihood threshold rules. These are synthetic mathematical checks, not independent review or proof of novelty. The exact adaptive oracle conditions on loss just before probe 1 and optimizes weighted terminal overlap; it is not the global unknown-onset constrained sequential oracle. The full-support adaptivity example establishes only a gap in equal-prior terminal classification risk. The boundary tightness example uses p=1, outside the full-support likelihood-ratio assumption. The affine composition reduction is related to existing exact k-composition theory (Kawase, Makino, Seimi, 2016, arXiv:1601.05480). Do not claim the ordering algorithm itself is novel.

Author work: reconstruct the coupling proof including policy randomization and padded stopping; derive the disjoint-window bound; verify the assumptions and develop a nontrivial full-support sharpness or strengthening result. Keep author-written proof notes private until anonymity requirements are checked. Do not copy these notes into the submitted paper as original author text.
