# Private scientific handoff index — IJCAI 2027

3 December 2026. Administrative evidence index and review aid, AI-assisted. Not a paper, abstract, independent proof, priority claim, or approval. Supervisor drafts the initial manuscript; the researcher supplies the scientific claim, proof and reproducibility evidence. The following candidate claims are pointers to prior working materials, not newly approved results.

## Decision to be made

Original supervisor question: detect a historical mastery loss within a fixed budget when each single-use probe can teach the concept. Original targets: universal impossibility, a tractable executed policy with a detection guarantee, and separation from a run-of-errors detector together with small-instance exact optimization. The original loss includes missed loss, false alarm and item-use costs. The current finite-inventory constrained minimax formulation is a proposed change, not the same objective. The original two-step geometric-prior gate is not generally guaranteed (Phase 15). Obtain the supervisor's actual decision about this revised scope before treating the current results as fulfilling the original claim. Recovery and learning gains are outside the theoretical scope. Classroom calibration, if retained, is separate from proof; no calibrated per-item estimates have been verified here.

## Evidence-to-claim map

| Candidate result | Working reference | Computational evidence | Boundary |
|---|---|---|---|
| T1 inventory coupling and likelihood obstruction | T1_author_derivation.md | src.impossibility, test_impossibility; regression log | Model assumptions; not a universal bound for every tutoring model |
| T1 revealed-restoration ROC | T1_author_derivation.md | Phase 14 t8 logs/results; K=12,m=3 illustration upper 0.408 | Synthetic reference experiment; human proof review required |
| T2 favorable-suffix reduction and exact low-alpha construction | T2_author_derivation.md | Phase 14 core_witnesses and suffix_benchmark; tests | Positive sufficient low-alpha interval, not all alpha |
| T2 uniform ratio and recurrence | T2_author_derivation.md | Phase 14 t9 logs/results; homogeneous recurrence exercise | Monotonicity assumptions; general suffix search may be combinatorial; classical LP overlap unresolved |
| T2 qualified scan | T2_author_derivation.md | src.achievability, test_achievability; prior terminal log: exact FA 0.02434607, exact worst power 0.96583708, certified >=0.95384967 | Different policy from original two-step planner; synthetic qualified inventory |
| T3 strict finite-instance separation | T3_author_derivation.md | T3 standalone verifier and Phase 14 core_witnesses | N=K=3,m=2,alpha=0.05; adaptive 1007/1350, fixed 2135843/3096900; positive gap 34843/619380 |
| T3 maximal linear-regime extension | T3_author_derivation.md | Phase 14 core_witnesses: fixed endpoint 388677/11122600, adaptive 129559/2961000 | N=K=4,m=2 witness; not universal |
| Original gate limitation | Phase 15 REVIEW_AND_SCOPE.md | check_original_gate.py, gate_check.txt | Extreme hazard f=10^-18, counterexample not empirical failure |

## Prior work and novelty decision

See Phase 16 SCIENTIFIC_POSITIONING.md. Do not claim generic controlled sensing, transient detection, linear programming duality, Bellman recursion, or adaptivity are novel. Most important candidates are restorative favorable-suffix reduction and strict endpoint separation. Full theorem-level comparison with Tajer and Heydari and Faigle, Hoffman and Kern remains unresolved in the reviewed materials. The supervisor's Gao et al. (2026) citation must be identified precisely. If a candidate result follows directly from known theorems, demote it to a supporting lemma or remove it as a novelty claim. A novelty audit is not proof of absolute priority.

## Private evidence record instructions

Place genuine existing records (or an accurate transcription/reference to them) in the separate handoff_records directory using the following names. Do not invent review comments or approval, and do not relabel an AI-generated derivation as independent. If a decision is negative or conditional, preserve it. Omit private participant identifiers and unrelated personal material. The collector only tests nonempty file presence; it does not certify their contents.

- supervisor_scope.md: actual decision on objective, policy and claim; date and source; remaining calibration requirements.
- ijcai_chair_reply.md: exact relevant program-chair reply, date, conditions, and scope of original question. Preserve the actual answer, even if restrictive.
- human_review.md: reviewer identity/role (private), date, proof versions, checked arguments, objections, corrections and unresolved issues. Include T1 and T2 at minimum per supervisor request.
- author_proof_index.md: references to genuine human derivations, versions and assistance disclosures; include actual reviewed derivations separately if needed for supervisor. Index alone is not proof.
- novelty_comparison.md: precise source, theorem number/page, hypothesis comparison, implication or counterexample, and unresolved questions.

## Scientific acceptance criteria for handoff

1. Supervisor agrees to the claim, objective and retained policy or specifies revisions.
2. T1 and T2 have written proofs, checked by another person; T3 reviewed if retained.
3. All claimed computations trace to archived inputs, outputs, and exact or explicitly bounded certificates. Six of 1,152 restoration certificates were not exact; retain this limitation. Phase 11 heuristic did not generally beat baselines; preserve negative results.
4. Novelty is defended against the closest actual theorems. Claims are no broader than proofs.
5. Actual program-chair clarification is consistent with the proposed AI-assisted workflow and any applicable disclosure requirements. The main-track call and general AI policy have differing wording; no eligibility conclusion inferred from a checkbox.
6. Supervisor receives the private evidence package and confirms that it is sufficient for drafting or returns specific corrections. Drafting, anonymization, submission and peer review remain separate tasks; no acceptance promise.

Official dates: abstract 4 January 2027; full paper 11 January 2027 (23:59 AoE). Supervisor's original proof draft target 20 December and go/no-go 10 January. Coordinate abstract decision before the abstract deadline. Source: https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/ . General AI policy: https://ijcai.org/generative_ai_policy/ .

This private collection deliberately separates AI-assisted working references and user-supplied records. Do not upload it as anonymous supplementary material. No production deployment is authorized; the operational study freeze remains separate.
