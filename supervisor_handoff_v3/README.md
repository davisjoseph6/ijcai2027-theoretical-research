# Phase 24 — Final evidence consistency audit and collection

Private AI-assisted research dossier preparation. Python 3.12 standard library only. Run after reproducing Phases 19–23, using the existing v2 handoff. Does not execute inputs or write to existing research directories. No quiz, Git, VPS, mail, participant data or approval actions. No changes to the five deferred review records.

```bash
sha256sum -c SHA256SUMS
python -m py_compile audit_and_collect.py
python audit_and_collect.py \
  --proof-dir "$HOME/ijcai2027_independent_proofs" \
  --prior-handoff "$HOME/IJCAI2027_supervisor_handoff_v2" \
  --output "$HOME/IJCAI2027_supervisor_handoff_v3"
cd "$HOME/IJCAI2027_supervisor_handoff_v3"
sha256sum -c SHA256SUMS
cat audit_status.json
```

Expected status `COLLECTED_FOR_SUPERVISOR_REVIEW` and final PASS; scientific approval and submission eligibility remain `NOT_ASSESSED`. All five new phase manifests have 39 entries total (9+10+5+8+7); 12 reproduction files should match (4+4+1+2+1). All 30 Phase 14 evidence checks are retained. The collector does not infer mathematical validity or originality from file hashes or a matching result. A hash manifest is an integrity check, not a signature. A missing/mismatched input stops collection; don't overwrite evidence or regenerate a hash manifest to conceal a mismatch. For a second run use a new output directory. Review privacy and all scope qualifications before sending. Phase 18 is not included; preserve it separately if needed for later review. The optional `--recent-only` mode is for local testing of Phases 21–23 only and is not a complete handoff.
