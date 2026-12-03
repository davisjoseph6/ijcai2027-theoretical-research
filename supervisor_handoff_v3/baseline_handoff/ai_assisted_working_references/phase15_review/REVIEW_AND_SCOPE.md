# Private scientific decision record — T1–T3, 3 December 2026

Baseline: `e69f6bc77e151ddefdd3a5dbe2732cafe9246aef` on `research/ijcai2027-historical-loss-theory-20261203`.

AI-assisted internal review material, not author-written manuscript or supplementary proof. Do not copy into the submission. Do not publish this dossier or merge the theoretical branch into the operational study. No institutional approval or human review is conferred by this record.

## 1. Evidence available

- Phase 14: clean committed source snapshot, 53 changed files reported inside the theoretical directory; 99 regression tests, selected extended experiments, 30 SHA-256 checks. Existing Python 3.12.3, NumPy 2.5.5 and SciPy 1.18.1 environment, not a fresh dependency installation. Source snapshot and evidence retained locally by the researcher.
- T1/T2/T3 reference files installed and corresponding modules rerun. Latest terminal log `Pasted text(20261203-115607).txt`: all 99 tests passed (9.347 s); eight standalone Phase 6 exact certificates; Phase 12 full-path verification (8 Phase 6, 2 Phase 9 endpoint, 2 Phase 9 global certificates and 632 paths for slope). These overlap previous checks; do not sum them as independent experiments.
- Two restoration studies: 576 paired certificates each, 573 closed each; 6 parameter-box rows each. Combined 1152 verified, 1146 exact, six nonclosed. Each study also reports eight witness certificates; do not treat repeated witnesses as new banks.
- Phase 9 replication: 102 exact endpoint certificates, 102 supporting lines, 60 full oracle certificates and one strict endpoint gap. This is a replication subset of the larger earlier Phase 9 investigation.
- The researcher reported T1 10/10, T2 12/12 and T3 12/12 validation obligations complete. Actual author derivations, reviewer reports, dates and novelty comparisons have not been supplied. Record them below. A checked box is self-reported completion, not a document demonstrating independent human review. Keep a distinction between computational reproduction and scientific validation.

## 2. Decisions for the supervisor

Original documents inspected: `IJCAI 2027 – One-Page Claim(1).docx` (supervisor) and `IJCAI_2027_One_Page_Claim_Davis_Joseph(1).docx` (29 November 2026). The supervisor calls for universal impossibility and a tractable executed-policy guarantee, with second-person proof checks and exact small-instance verification before 10 January 2027. The original candidate specifies a two-step Bayes-cost planner with a mixture likelihood-ratio gate at 1/alpha. Current T1/T2 results use a constrained worst-onset objective, and the strongest constructive policies are a randomized fixed suffix strategy and a qualified-inventory rolling-count scan. They do not prove the original two-step planner's guarantee. The original per-item cost and geometric prior are not part of the constrained minimax objective. Need explicit supervisor decision on that change.

Recommended route (not approved yet): use the constrained minimax problem and the strongest constructive policies, with exact finite oracle and class separations. Present education as motivating application; do not claim empirical learner calibration or recovery benefits. Alternative: retain original planner, state restrictions on f and other parameters, and prove its executed-policy performance. If neither route has substantive novelty and reviewed T1/T2 proofs, do not claim readiness for main track.

## 3. Gate obstruction: a diagnostic of the original claim

This is a private AI-assisted scope diagnostic, not a new principal novelty claim. It applies to the geometric-prior mixture likelihood gate as explicitly stated in the candidate's one-page claim; it does not inspect or run the actual two-step planner. A different likelihood definition or gate changes the example.

For full-support null, define z=max over i and answers of the single-probe likelihood ratio. z>=1. Every forced-onset path likelihood ratio at time t for an onset nu<=t is at most z^(t-nu+1), by favorable affine-map dominance: F_i(x)=z_i[rho_i+(1-rho_i)x]<=z*x for x>=1, and iterating the favorable maps keeps values >=1. This bound holds conditional on the same private seed and the observed history, even if actions are adaptive. Under geometric hazard f, the mixture LR at t is the sum of (1-f)^t and the weighted forced-onset likelihood ratios with weights f(1-f)^(nu-1). This expression assumes the alternative model allows no loss through t, as in the original proposal.

Thus for every path at t<=K:

L_mix(t) <= 1 + [1-(1-f)^t](z^t-1) <= 1+K f (z^K-1).

Whenever the final upper bound is strictly less than 1/alpha, no detector constrained by that gate can alarm, no matter how well its item selector plans. Forced-onset timely power is zero. This does not invalidate false-alarm control. It refutes an unconditional power claim across all positive f and does not refute an appropriately restricted guarantee. The original claim did not state a lower bound on f; a result may legitimately restrict the class of histories/parameters, with supervisor agreement.

For the previously documented T2 qualified scan illustration, K=12, m=5, p=97/100, g=1/10, rho=1/50, alpha=1/20. Take f=10^-18 (deliberately tiny positive theoretical hazard, not a realistic or fitted forgetting rate). Then z=30 and gate=20. The loose bound is 1844322999999999997/250000000000000000 = 7.377292 (rounded). The exact maximum over all times and paths on this homogeneous bank is about 1.4408355534, obtained by composing the favorable map for each possible onset, and maximizing over t. Both values are below 20.

A different policy without that gate, the rolling-count scan with ell=5, h=3, has a null union-bound certificate A=1289979/625000000=0.0020639664, and reference count tail B=0.94810774819392. Its T2 sufficient power lower bound (1-A)B=923975474275457117613/976562500000000000000, about 94.6151%. Compare at the same global 5% false-alarm ceiling. These are certificates, not measurements of human performance and not exact optimum comparisons. No claim that the scan is generally superior or that the original two-step planner always fails.

See `check_original_gate.py` and `gate_check.txt` for exact-arithmetic execution. The proof of the general inequality uses the stated mathematical model; its arithmetic verification is not independent peer review.

## 4. Claim triage and novelty obligations

| Claim | Current role | Prior work / review obligation | Decision |
|---|---|---|---|
| T1 coupling, path cap and reference ROC | Complementary impossibility bounds | Coupling and Neyman–Pearson/Blackwell classical; check inventory-specific construction, causal garbling and tightness | Candidate retain; choose strongest in paper |
| T2 favorable-suffix reduction and explicit low-alpha policy | Main structural candidate | Generic rare-alarm equality follows from mixing individual alarm paths in finite experiments; establish substantive model-specific compression | Candidate retain |
| T2 uniform ratio and monotone recurrence | Main computational candidate | Structured covering/packing and greedy LPs are established; compare actual hypotheses of nonnegative box-greedy results, not just titles | Candidate retain subject to novelty |
| T2 qualified scan | Alternative practical achievability | Union bounds and count scans classical; restoration-aware stochastic domination and executed guarantee need review | Retain as supporting result if scope approved |
| T3 exact adaptive separation and restoration counterfactual | Main structural evidence | Adaptive gains are established; show specific finite historical-loss consequence and avoid universal restoration claim | Candidate retain |
| T3 maximal endpoint separation | Main structural evidence | Exposed-face convex geometry classical; exact strict gap for broad fixed comparator is model-specific | Candidate retain |
| T3 continuity | Supporting elementary bound | Generic continuity/coupling and risk rescaling; do not advertise new continuity theorem | Appendix if useful |
| Phase 11 scalable heuristic | Negative result and baseline | 3 wins, 9 ties, 58 losses against strongest listed baseline over 70 evaluations, six shared controls | No universal superiority claim |

Rechecked sources on 3 December 2026 (not exhaustive):

- Veeravalli, Fellouris, Moustakides, Quickest Change Detection with Controlled Sensing, https://arxiv.org/abs/2310.17223. Abstract describes repeatable controlled observation distributions and first-order asymptotic optimality under Lorden's criterion. The model-specific restorative finite-inventory structure must be compared to their actual Theorems 1–2 and Corollary 1, not treated as novel merely because their objective differs.
- Huang and Veeravalli, Finite-Horizon Quickest Change Detection Balancing Latency with False Alarm Probability, https://arxiv.org/html/2511.12803v1. Abstract and formulation use global finite-horizon false-alarm probability and latency exceedance, rather than our exact worst-onset timely-alarm objective. Finite horizon/global risk are not new. Review Theorem 1 and candidate procedures; cite the published version after verifying it.
- Tajer and Heydari, Probability-Maximizing Change Detection: Finite-Window Optimality, https://arxiv.org/abs/2609.02570 (2 September 2026). The abstract describes transient episodes, window success, average run length and an exactly optimal rule for a survival-weighted average criterion. Recent-onset likelihood aggregation is not new. Full authoritative text not retrieved in this review; compare the exact theorem statements before final novelty decisions.
- Faigle, Hoffman, Kern, A Characterization of Nonnegative Box-Greedy Matrices, https://doi.org/10.1137/0409001 (1996). Abstract addresses greedy packing under arbitrary nonnegative constraint bounds and upper bounds on variables. Our unit-cost covering LP and particular Toeplitz-like suffix columns are different formulations, but dualization may establish a relation. No conclusion that our recurrence is novel until full theorem-level comparison is made.

The above is partial evidence, not a systematic or exhaustive novelty determination. Read the primary full texts, record theorem number/page and explicit implication or counterexample. Compare active hypothesis testing, controlled Markov observations, transient detection, Blackwell comparison, structured LPs, and teaching POMDPs using the earlier T1–T3 references. Avoid broad priority claims. No manuscript prose should be copied from this record.

## 5. Document actual validation

The checklists are self-reported complete. This table is deliberately not filled with invented reviewers or approvals. Populate from actual proof files and human comments; a brief authentic written review can suffice. No new institutional authorization form is needed for this theoretical review.

| Result | Author proof version/path | Closest source, theorem/page and comparison | Human reviewer/date | Actual objections, corrections, decision |
|---|---|---|---|---|
| T1 coupling and LR cap | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T1 suffix and ROC | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T2 exact suffix policy | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T2 approximation and recurrence | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T2 qualified scan | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T3 separation/counterfactuals | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T3 parameter neighborhood | Pending evidence | Pending evidence | Pending evidence | Pending evidence |
| T3 maximal endpoint separation | Pending evidence | Pending evidence | Pending evidence | Pending evidence |

Supervisor scope decision (date and actual reference): pending evidence.
Actual program-chair AI eligibility/disclosure response: pending evidence.
Author proof reconstruction and disclosure of assistance: pending evidence.

## 6. Submission compliance

Official main track: https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/ . The fresh indexed version seen 3 December says AI tools can be used in research with clear disclosure of AI-assisted mathematical results, experiments and analysis; no AI-generated initial manuscript text. An older opened version of the same official page has more restrictive language on generating content, with an explicit methodology/experimental-analysis exception. General policy: https://ijcai.org/generative_ai_policy/ (direct retrieval failed in this review). The versions differ; do not assume eligibility. Ask the program chairs at pcchair@2027.ijcai.org about the actual workflow: AI-assisted development of candidate mathematical results, working proofs, implementation, experiment design and verifiers; authors will take responsibility, independently verify and write manuscript and supplementary text themselves, and disclose the assistance. Ask about supplementary generated code and proofs specifically. Do not send private participant data or institutional documents. Retain the genuine reply. No contact has been made by this assistant.

Other official gates: seven main-content pages plus up to two reference pages; anonymized PDF and supplementary material (PDF/ZIP up to 50 MB); reciprocal reviewer or applicable exemption; primary-paper fee waiver conditions; no simultaneous formal submissions; reproducibility checklist. Abstract deadline 4 January 2027; full paper and author information 11 January 2027, 23:59 AoE. Supervisor proof-draft target 20 December and go/no-go 10 January. The abstract deadline precedes go/no-go, so obtain agreement to submit an abstract in advance, with final paper submission conditional on validation. Do not identify reviewers, institution, private repository, account paths or participant data in anonymous submission. No author-written submission exists in the provided materials.

## 7. Suggested private planning outline (not a manuscript)

Seven pages, subject to supervisor decision: 0.75 introduction/problem positioning; 1 model and related work; 1.25 detection limits; 1.5 suffix reduction and constructive policies; 1 structural separation; 1 computational verification; 0.5 limitations/conclusion and necessary disclosures. This is a page-budget proposal, not finalized content. Prioritize a small number of scientifically reviewed results and a self-contained argument. Appendix contains further proofs and exact certificates only if permitted and properly anonymized/disclosed. No further development of operational study is authorized.

Current readiness estimate: 68% evidence-backed, 71% provisional including reported reviews. Next 75% milestone requires review evidence and scope decision plus defensible comparisons with closest literature, not simply more tests. Acceptance cannot be guaranteed.
