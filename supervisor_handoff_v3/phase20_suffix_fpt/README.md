# Phase 20 — exact general suffix compression

Private AI-assisted working package; not manuscript or independent proof review. No production changes. Python 3.12 standard library only. The unchanged Phase 19 helper is included locally as `phase19_reference.py`; no earlier installation or original repository import is needed. The reference runs use exact fractions and deterministic seeds.

Run without `-O` (assertions are part of the mathematical checker). Use a new directory if an output already exists; the script refuses overwrites.

```bash
sha256sum -c SHA256SUMS
python -m py_compile general_suffix_certificate.py phase19_reference.py
python general_suffix_certificate.py --output reproduced_default
python general_suffix_certificate.py --seed 20261206 --banks 48 --output reproduced_replication
cmp reference_default/summary.json reproduced_default/summary.json
cmp reference_default/cases.json reproduced_default/cases.json
cmp reference_replication/summary.json reproduced_replication/summary.json
cmp reference_replication/cases.json reproduced_replication/cases.json
```

Expected summaries: 46 and 62 cases; 40 and 56 exact full LP comparisons; 2822 and 2847 full-suffix dominance checks; 31342 and 39846 complete observed alarm paths; both PASS. The four cmp commands should return no output. Read PROOF_AND_LIMITATIONS.md for assumptions and proof details. All runs are synthetic. Hashes check integrity, not authenticity or scientific approval. Preserve existing Phase 19 and pinned research branch. No new Git commit required. Keep this package alongside the private handover; do not silently relabel it as author-independent material.
