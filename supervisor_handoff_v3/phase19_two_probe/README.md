# Private two-probe evidence extension (Phase 19)

Standalone addition to the supervisor-ready scientific dossier. Phase number 19 is used to avoid colliding with the user's existing phase18_evidence directory. No manuscript, approval record, or production modifications. The five formal review records may remain empty; a supervisor-ready dossier is not an approved paper.

Run from this extracted folder:

```bash
sha256sum -c SHA256SUMS
python -m py_compile two_probe_certificate.py
python two_probe_certificate.py --output reproduced_default
python two_probe_certificate.py --seed 20261204 --banks 64 --output reproduced_replication
diff -u reference_default/summary.json reproduced_default/summary.json
diff -u reference_replication/summary.json reproduced_replication/summary.json
cmp reference_default/cases.json reproduced_default/cases.json
cmp reference_replication/cases.json reproduced_replication/cases.json
```

Expected all comparisons silent and PASS in both runs. Output paths must not exist; preserve original evidence and use different names if rerunning. The exact simplex is a verification implementation, not a complexity guarantee for that solver. No dependencies beyond Python standard library. See PROOF_AND_LIMITATIONS.md. Files are AI-assisted private working materials; no assertion of independently authored proofs or definitive novelty.
