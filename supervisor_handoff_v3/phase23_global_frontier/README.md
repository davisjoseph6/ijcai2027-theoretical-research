# Phase 23 — Private exact global-optimum certificate

AI-assisted synthetic mathematical research, outside the live quiz. Python standard library is sufficient for the required verification. Run from a fresh extraction directory; do not overwrite any existing evidence.

```bash
sha256sum -c SHA256SUMS
python -m py_compile verify_global_frontier.py search_certificate.py
python verify_global_frontier.py --output reproduced_summary.json
cmp reference_summary.json reproduced_summary.json
```

Expected: all hashes pass, exact global certificate width 0, and a silent `cmp`. A second run needs a fresh output filename. Read `GLOBAL_OPTIMALITY.md` for the mathematical argument, exact result, and limitations. The optional discovery script requires NumPy and SciPy; it is not required for reproduction of the certificate. If desired, `python search_certificate.py --output new_candidate.json` followed by `python verify_global_frontier.py --certificate new_candidate.json` can attempt a new search; it need not reproduce the same trees. A numeric search is not a proof.

This does not validate scientific novelty, human review, the original two-step planner, or real-student parameters. No deployment, network, Git writes, or approval actions. Do not submit the AI-assisted reference as independently authored work. Keep the five formal review records deferred as instructed.
