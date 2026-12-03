# Phase 16 — scientific positioning and decision dossier

3 December 2026 | Private AI-assisted research-review material | baseline e69f6bc77e151ddefdd3a5dbe2732cafe9246aef

Not submission prose, not independent review, not a certificate of originality. This record supplements (does not overwrite) Phase 15. No production software, participant data, reviewer links, or remote repository actions are involved.

## 1. Evidence ledger

User-reported Phase 15 execution: four SHA-256 checks passed; compilation and exact arithmetic diagnostic passed. At K=12, m=5, p=97/100, g=1/10, rho=1/50, alpha=1/20, f=10^-18, the homogeneous maximum mixture LR is approximately 1.4408355534, below threshold 20. The separate count scan has certified global false alarm <=0.0020639664 and timely power >=0.946150885658068. These are synthetic mathematical claims, not student outcomes or optimality of the scan. The extremely small prior is a counterexample to an unrestricted guarantee, not a calibrated forgetting rate. Phase 14 reproduced selected experiments from the committed snapshot (existing environment, not fresh dependencies). Phase 13 99 regression tests; Phase 6 restoration experiments 1146/1152 exactly closed certificates; six bounded but not exactly closed. Keep negative Phase 11 results (3 wins, 9 ties, 58 losses against the best listed baseline over 70 evaluations, six shared controls). Do not count repeated verification as additional independent experiments.

## 2. Scope crosswalk against both original claims

Both original DOCX files were reopened in this review. Supervisor claim: universal impossibility, tractable achievability, separation from run-of-errors at matched risk and small-bank exact optimum; target loss with costs lambda and c; second-person proof check; first draft 20 December, decision 10 January. Researcher's 29 November claim explicitly selects two-question lookahead minimizing expected cost and a geometric mixture likelihood gate.

| Original requirement | Current evidence | Gap / decision |
|---|---|---|
| Every-policy missed-loss limit | T1 finite-inventory coupling, suffix and ROC upper certificates | Human proof and novelty review |
| Tractable executed policy | T2 exact fixed mixture at small alpha; monotone recurrence; qualified count scan | Different policy from original two-step planner. Enumeration may be combinatorial. Scope decision required. |
| Delay guarantee in K,s,g,rho,f | Fixed-m worst-onset bounds under forced-onset laws; no f needed in minimax formulation | Not a general Bayesian expected-cost guarantee or proof for the originally proposed gate. |
| Exact optimum and run-of-errors comparison | Small-bank exact oracle; matched-risk scan experiment; rare-alarm equality | Do not imply all optimality and baseline claims concern a single policy in a single regime. |
| Vary f, s,g,rho,K; report risks and delay | Many synthetic forced-onset experiments; mixture-gate counterexample | If Bayesian planner retained, additional f and cost experiment/proof required. Timely-window power is not mean delay. |
| Classroom calibration | No verified per-item estimates supplied | Keep theoretical findings synthetic; supervisor must agree whether calibration can be deferred. |

Recommendation for decision (not approval): keep historical-loss question and finite-inventory model; focus on favorable-suffix reduction, constructive exact/approximate regimes, and restoration-specific strict separation; support with T1 upper bounds and scan. Treat original planner as a restricted claim or baseline, not a generally guaranteed method. Do not equate Bayes expected cost with constrained minimax power.

## 3. Literature comparisons performed on 3 December 2026

### A. Veeravalli, Fellouris, Moustakides, Quickest Change Detection with Controlled Sensing
Source: https://arxiv.org/pdf/2310.17223 (v1, October 2023; supervisor cites 2024 publication). Inspected parsed abstract, Section III/Theorem 1 (PDF page 8), Corollary 1 (PDF page 17). Screenshot attempt failed; exact published-version theorem numbering still to be checked. They bound Lorden delay asymptotically in mean time to false alarm using maximum action-specific KL information, and show first-order optimality of WCC. In our model the latent unmastered regime can end after any probe and post-restoration observations return to the null emission. Their persistent, action-controlled emission setting does not directly give our restorative affine suffix coefficients or exact constrained finite-bank minimax frontier. Do not claim adaptive sensing or likelihood-ratio methods are new. No implication test against all related controlled sensing literature completed.

### B. Huang and Veeravalli, Finite-Horizon Quickest Change Detection Balancing Latency with False Alarm Probability
Source: https://arxiv.org/html/2511.12803v1 (16 November 2025). Inspected Section 2, equations (1)–(3), Section 3, Theorem 1, equation (5). Independent observations have a persistent post-change density. They minimize latency at specified delay-tail and global false-alarm probabilities; Theorem 1 gives an asymptotic logarithmic lower bound as horizon grows. Thus finite horizon and global probability of false alarms are established, not new.

Specific mathematical relationship (author must reconstruct): write a=P_infty(tau<=K), D_nu=P_nu(tau>=nu+m) and b_nu=P_nu(nu<=tau<nu+m), with tau=infinity for no alarm. By disjoint events, b_nu=1-D_nu-P_nu(tau<nu). The pre-onset observation law is the null law for a common causal policy, so P_nu(tau<nu)=P_infty(tau<nu)<=a<=alpha. Hence 1-D_nu-alpha<=b_nu<=1-D_nu. This explains exactly the difference between the two risk conventions on common eligible onsets; the conventions are related, not unrelated objectives. It is not a new theorem about the Huang model. The restoration and inventory restrictions, rather than a difference in the definition of delay alone, must support originality.

### C. Tajer and Heydari, Probability-Maximizing Change Detection: Finite-Window Optimality
Source: https://arxiv.org/abs/2609.02570 (2 September 2026). Only abstract-level content verified in this review; full authoritative text retrieval failed. Finite-window stopping success and multiple transient episodes are studied with average-run-length control and an exact survival-weighted average objective. Recent-onset LR aggregation and finite-window success are not new. Do not assert no theorem subsumes ours until full text checked, including the likelihood kernel and admissible controls. Compare unconditional worst forced-onset power, global finite-horizon probability constraint, single use and action-controlled return to null emissions. This is a high-priority unresolved source.

### D. Rafferty, Brunskill, Griffiths, Shafto, Faster Teaching via POMDP Planning
Source: https://doi.org/10.1111/cogs.12290 (online 2015, Cognitive Science 40, 2016, pp.1290–1332). Inspected Sections 3 and 3.2 and experimental discussion on publisher page. Their state transitions depend on pedagogical action; the framework permits both diagnosing and changing knowledge, including forgetting and feedback questions. Do NOT claim that sensing/teaching changing a hidden state or a tutoring POMDP is novel. Their example objective is learning efficiency / time to mastery; our candidate contribution concerns detecting a historical loss even after restoration, with finite inventory and an unconditional minimax timely-alarm criterion. The model can be encoded in a general POMDP; novelty cannot be the mere existence of that encoding or its Bellman equation.

### E. Faigle, Hoffman, Kern, A Characterization of Nonnegative Box-Greedy Matrices
Source: https://doi.org/10.1137/0409001 (SIAM J. Discrete Math. 9(1), 1996, pp.1–6). Publisher abstract inspected. Their definition concerns ordered nonnegative packing LPs for a broad family of right-hand sides, upper boxes and ordered costs; their forbidden-submatrix characterization may be relevant to the dual of our covering problem. Our recurrence uses equal right-hand sides and a specific family of ordered truncated suffix columns. This is NOT a proof of non-implication; a special case of their theorem could still yield the recurrence. Full characterization and explicit matrix mapping pending. Treat the recurrence as an efficient specialization unless originality is established.

### F. Other established active testing
Naghshvar and Javidi, Sequentiality and Adaptivity Gains in Active Hypothesis Testing, DOI https://doi.org/10.1109/JSTSP.2013.2261279 (2013), abstract: distinguishes adaptive vs nonadaptive and sequential vs nonsequential sampling and bounds their gains. Controlled Markovian observations and control costs: https://doi.org/10.1080/07474946.2014.961864, abstract. Generic adaptivity advantage and controlled Markov observations are established. The exact restoration counterfactual and strict endpoint extension in our finite-bank setting need to carry the specific structural contribution. Full theorem comparisons remain pending. The supervisor's Gao et al. (2026) reference is not uniquely identified by the available title fragment; obtain exact title/DOI rather than invent a citation.

## 4. Claim decisions (recommendations)

| Candidate | Decision | Rationale |
|---|---|---|
| Finite-tree oracle / convexification | supporting | classical constrained decision optimization |
| Coupling and revealed-restoration ROC | retain strongest validated bound | model-specific construction, classical comparison principles |
| Initial common linear regime | supporting lemma | generic finite alarm-path mixing; not itself restorative novelty |
| Favorable-suffix reduction | prioritize | simultaneous dominance over onset coordinates, restricted inventory and restorative affine structure |
| Uniform approximation and monotone recurrence | retain conditionally | exact consequences of suffix reduction; greedy LP overlap unresolved |
| Exact restoration counterfactual / maximal endpoint separation | prioritize | explicit finite examples with entire fixed class certified; no universal monotonicity claim |
| Original mixture gate counterexample | supporting | limits original scope; tiny f is deliberately extreme |
| General two-step planner superiority | drop unrestricted claim | no established guarantee and negative baseline findings |

The conjunction of model features is promising, not a priority or acceptance certificate. A reviewer may find these results elementary or insufficiently general. Strong novelty and significance remain open. No new computational experiments were required to make this comparison.

## 5. Submission gates and official sources (checked 3 December)

Main track https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/ : newer indexed text permits AI assistance in research with clear disclosure including mathematics and experiments, and disallows generating initial manuscript text. An older opened version has more restrictive content-generation wording. General policy https://ijcai.org/generative_ai_policy/ (updated 11 November 2026) prohibits generating new text/ideas/arguments/analyses in its writing rule and says annual calls cannot relax the policy; allows labeled outputs forming part of methodology/experimental analysis. Do not resolve the apparent tension by choosing the permissive wording. Obtain written program-chair guidance about this actual workflow, supplementary code and AI-assisted proof development; do not conceal AI involvement. No AI-generated manuscript or submission abstract supplied here.

Abstract 4 January 2027; full paper and author information 11 January 2027, both 23:59 AoE. In Paris in January this is 12:59 CET the following calendar day; use the official deadlines and submit well ahead. Seven body pages plus up to two reference pages; anonymized PDF; supplementary PDF/ZIP max 50 MB. Self-contained submission, official format, reproducibility checklist. No author-identifying material in submission or supplemental files. Reciprocal reviewer or exemption required by full-paper deadline: https://2027.ijcai.org/reciprocal-review-policy/ and https://2027.ijcai.org/ijcai-2027-submission-process/ (indexed summaries retrieved, direct page opens failed; actual qualification criteria not verified). Check qualified author and commitments; do not add an author solely to satisfy reviewer requirement. Check primary-paper designation and possible USD 100 fee, conflict declarations, no overlapping archival submissions. Confirm at least one author can present in person if accepted or obtain applicable exception. Abstract deadline precedes supervisor's 10 January final decision; ask for abstract approval before 4 January.

## 6. Genuine review and decision record — not preapproved

The user marked T1–T3 validation checklists complete. No actual human reviews, own proof versions or adjudication records have been supplied to the assistant. Fill with authentic evidence only. A brief written review is adequate if it identifies the proof version, objections and decision; no extra institutional signatory form is proposed.

| Gate | Actual evidence reference | Status |
|---|---|---|
| Supervisor agrees revised scope and minimax objective | | Pending evidence |
| Author proof reconstruction and responsibility | | Pending evidence |
| Second human proof reader, T1 & T2, actual corrections | | Reported complete; records pending |
| T3 review | | Reported complete; records pending |
| Full theorem-level originality comparison | | Incomplete |
| Chair confirms AI-research eligibility/disclosure | | Pending reply |
| Abstract authorization before 4 January | | Pending |
| Reciprocal reviewer/exemption and author list | | Pending |

Next steps: send scope and AI-policy questions (user sends, not automated); obtain actual independent proof/review records; verify full text of Tajer and Faigle, and precise Gao citation. Then decide main track, select validated claims, independently write the initial paper and abstract; prepare anonymous permitted evidence. No production deployment or changes during study freeze.
