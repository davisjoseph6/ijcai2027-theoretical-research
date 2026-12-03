# T3 — Structural value of adaptive selection under restorative observations

**Status:** AI-assisted private mathematical working reference; not independently authored proof or manuscript text.  
**Date:** 3 December 2026.  
**Baseline:** `e69f6bc77e151ddefdd3a5dbe2732cafe9246aef`.  
**Companions:** `T1_author_derivation.md`, `T2_author_derivation.md`.  
**Scope:** synthetic finite-inventory detection theory only. No operational quiz, deployment or participant data.

The researcher has reported completion of the T1 and T2 checklists. Actual derivations, literature comparisons, reviewer identities, review dates and decisions have not been supplied in the latest log. This file does not certify any human review. Preserve the provenance of the worked arguments and generated code. Do not copy them into the submission as independently authored work. Obtain clarification of eligibility and disclosure requirements for the AI-assisted research workflow from the conference chairs if necessary.

## 1. Research question and candidate contribution

T1 establishes upper bounds on every admissible detector. T2 establishes constructive detection guarantees, including an interval of false-alarm ceilings where fixed and adaptive schedules attain the same globally optimal value. T3 addresses the remaining question: can a response-dependent choice of probes improve timely detection when probes can restore the hidden state and cannot be reused?

The answer is yes for particular finite inventories. The main structural results are (i) an exact strict adaptive/fixed separation under heterogeneous restoration, (ii) exact disappearance of the separation under specified restoration counterfactuals, (iii) persistence on a nonzero parameter neighborhood, and (iv) a strictly longer initial optimality interval for adaptive policies on a different inventory. These are existence and local-robustness results, not a universal characterization of the sign or magnitude of restoration's effect on adaptivity. They are not a proof of novelty by themselves.

## 2. Common model and comparison classes

Use the T1/T2 model with N distinct items, 1<=m<=K<=N, and J=K-m+1 eligible loss times. Item i has known parameters 0<p_i<1, 0<=g_i,rho_i<=1. Under H_infty there is no loss. Under H_nu, one loss occurs immediately before probe nu. The answer has correctness probability p_i in the mastered or restored state and g_i in the unmastered state. Conditional on the state and item, restoration is independent of the current answer and occurs after it with probability rho_i. There is no later loss. The hidden process follows these kernels; real student data have not established their adequacy.

A common nonanticipating policy with hypothesis-independent private randomization selects unused items and may stop with or without an alarm. The first alarm is absorbing and cannot occur before the first answer. Set tau=infinity when no alarm occurs. The two policy classes are:

- Fixed (F): a possibly randomized item sequence committed before observing any answers, with arbitrary history-dependent stopping.
- Adaptive (A): the same possibilities, plus the choice of later unused items can depend on previous responses.

The fixed class is deliberately broad. Comparing against a single fixed order or a single consecutive-errors rule would not prove the structural separation claimed here.

For policy pi define the vector v_pi=(a_pi,b_pi,1,...,b_pi,J), where

$$a_\pi=P_\infty^\pi(\tau\le K),\qquad b_{\pi,\nu}=P_\nu^\pi(\nu\le\tau<\nu+m).$$

Early, late, absent alarms and quitting without alarm all count as failed detection under the forced-onset alternative. For C in {F,A},

$$V_C(\alpha)=\max_{\pi\in C:a_\pi\le\alpha}\min_\nu b_{\pi,\nu},\qquad \Delta(\alpha)=V_A(\alpha)-V_F(\alpha).$$

The objectives are constrained minimax quantities. They are not the Bayes expected cost (miss plus lambda times false alarm plus c per probe) of the original proposed two-step policy. The geometric forgetting prior is not used in V_C; it is used only by particular Bayesian policies. Changing the criterion changes the scientific claim.

Since F is contained in A, Delta>=0. A strict positive gap must be established at the same inventory, horizon, window, null budget and model assumptions for both classes.

## 3. Exact constrained policy optimization and certificate

### 3.1 Finite convex hull

Condition on the entire private seed. Every admissible deterministic policy is a finite decision tree; at each node the options are quitting, alarming after at least one answer, or selecting an admissible unused probe (if the horizon permits). With a fixed schedule, continuation must use the next item of that schedule. There are finitely many trees. Any randomized policy therefore induces a distribution on a finite set of deterministic trees, and every root mixture of such trees is admissible. Their performance vectors form a finite convex hull. Compactness gives attainment of V_C(alpha).

Let D_C be the deterministic trees in the class. The exact constrained optimization problem is

$$\max_{w,z} z\quad\text{subject to }\sum_d w_d a_d\le\alpha,\quad \sum_d w_d b_{d,\nu}\ge z\ (1\le\nu\le J),\quad w_d\ge0,\quad\sum_d w_d=1.$$

A feasible mixture is a lower certificate L=min_nu sum_d w_d b_d,nu. It need not exhaust the false-alarm budget. Never-alarm makes the feasible set nonempty for every alpha>=0.

### 3.2 Global dual upper certificate

Choose lambda>=0 and eta in the J-dimensional probability simplex. Define the global price

$$H_C(\lambda,\eta)=\max_{d\in D_C}\{\eta^T b_d-\lambda a_d\}.$$

For any feasible mixture,

$$\min_\nu b_{\pi,\nu}\le\eta^T b_\pi\le H_C+\lambda a_\pi\le H_C+\lambda\alpha.$$

Consequently L<=V_C(alpha)<=H_C+lambda alpha. If the two rational endpoints coincide, global optimality follows by weak duality. A positive separation follows as soon as an adaptive lower certificate exceeds a fixed upper certificate, even if neither optimum has been exactly closed. Do not replace global pricing with optimization over just the columns already discovered by a numerical solver.

### 3.3 Pricing by full-path recursion

For an observed path h=((i_1,y_1),...,(i_t,y_t)), compute a_h=P_infty(h) and b_h,nu=P_nu(h) if nu<=t<nu+m, zero otherwise. The path probability is for the prescribed actions and answers, conditional on a deterministic policy compatible with this path. It is not the marginal probability that an adaptive policy chose this action sequence. Use T1's likelihood factorization or direct marginalization over the last unmastered response index. Alarm leaves in a deterministic tree are disjoint.

Let r(h)=eta^T b_h-lambda a_h. At any history h, let W(h) be the best sum of rewards on alarm leaves in its subtree. Quitting has reward zero; alarming has reward r(h) if t>=1; continuing with an admissible item i has reward W(h+(i,0))+W(h+(i,1)). Take the maximum of these options. There is no continuation after depth K and no alarm at depth zero. For the adaptive class, maximize over every remaining item. For the fixed class, compute this recursion for every full predetermined sequence of K distinct items and maximize the resulting root values. Padding a schedule after a stop has no effect on its stopping law.

These are unnormalized path masses. Multiplying child values by response probabilities again would double-count the probabilities. The recursion is exact by induction on remaining depth, since a continuation chooses independent allowed subtrees after its two responses. Its cost is combinatorial in the horizon and inventory. This is a small-instance oracle, not a scalable general planner. Column generation may suggest mixtures, but exact primal evaluation and exact global pricing are needed to certify the result.

## 4. T3a — Strict restorative adaptive separation

### 4.1 Exact three-probe witness

Take N=K=3, m=2, J=2 and alpha=1/20. The archived Phase 6 witness is:

| Item | Mastered p | Unmastered g | Restoration rho |
|---|---:|---:|---:|
| A | 3/5 | 1/10 | 1/10 |
| B | 9/10 | 1/10 | 3/5 |
| C | 9/10 | 1/5 | 1/10 |

Use the tree notation `[item_index, child_if_incorrect, child_if_correct]` with zero-based item indices A=0, B=1, C=2. Leaves are `alarm` or `quit`. Each mixture is chosen before observing answers.

Adaptive mixture (exact, from the archived Phase 6 execution log):

```json
[
  ["11/216", [0, [1, "alarm", "quit"], [1, "alarm", "quit"]]],
  ["25/27", [0, [1, "alarm", "quit"], [2, [1, "alarm", "quit"], "quit"]]],
  ["5/216", [1, [0, "alarm", "alarm"], "quit"]]
]
```

Fixed mixture:

```json
[
  ["2/27", [0, [1, "alarm", "quit"], [1, "alarm", "quit"]]],
  ["20800/30969", [0, [2, "alarm", "quit"], [2, [1, "alarm", "quit"], "quit"]]],
  ["875/3441", [0, [1, "alarm", "quit"], [1, [2, "alarm", "quit"], "quit"]]]
]
```

Both mixtures sum to one, use no item twice along a realized path and achieve null risk exactly 1/20. Both equalize the two onset powers. Their exact dual certificates are:

| Class | lambda | eta | H | V_C(1/20) |
|---|---:|---|---:|---:|
| Adaptive | 2416/1485 | (10/11,1/11) | 9869/14850 | 1007/1350 |
| Fixed | 98219/30969 | (742/1147,405/1147) | 411187/774225 | 2135843/3096900 |

Evaluate the trees under all three laws, check the simplex conditions, price every admissible continuation in Section 3 and verify H+lambda/20 equals the listed optimum. The supplementary standalone checker supplied with this reference has performed these checks for the original witness and its three counterfactuals using exact fractions and direct restoration-time marginalization. It imports no earlier research module and needs no numerical LP solver. This is a separate implementation by the same AI assistant, not a human-independent review.

The strictly positive gap is

$$\Delta(1/20)=\frac{1007}{1350}-\frac{2135843}{3096900}=\frac{34843}{619380}>0.$$

It is approximately 0.05625464 (5.62546 percentage points). The adaptive optimum is approximately 74.59259%, and the fixed optimum approximately 68.96713%. Both have exactly 5% false-alarm probability.

### 4.2 Interpret the dominant adaptive branch

In the second adaptive mixture component, with weight 25/27, the first item is A. If A is incorrect, the policy next selects B, and alarms if B is incorrect. If A is correct, the policy next selects C, and proceeds to B only if C is incorrect. It alarms if that B response is incorrect. This is genuinely response-dependent selection, not merely adaptive stopping on a predetermined sequence.

B has greater immediate incorrect-response likelihood ratio than C (9 versus 8), but restores with probability 0.6 rather than 0.1. A response history changes the relative plausibility of the possible onset and restoration histories. The policy trades immediate diagnostic evidence against preserving evidence for another probe. This is a plausible explanation of the witness, not a general optimal ordering theorem. In particular B's restoration has no effect on an alarm issued immediately after B's response. Avoid attributing the entire gap causally to one branch without a separate counterfactual proof.

Manual exercise: compute the null mass of the second component by its two alarm leaves (A wrong,B wrong; A correct,C wrong,B wrong). It equals (2/5)(1/10)+(3/5)(1/10)(1/10)=23/500. Under onset 1, the second leaf is late and contributes zero to timely detection. Under onset 2, both leaves are timely. Derive their alternative masses by summing restoration indices and check the full mixture using the standalone verifier only afterward.

## 5. T3b — Restoration counterfactuals and an open parameter family

### 5.1 Exact paired comparisons

Keep N,K,m,alpha and all p_i,g_i fixed. Change only rho. The mean of the three original restoration probabilities is 4/15. The archived exact optimum certificates give:

| Condition | Adaptive optimum | Fixed optimum | Gap |
|---|---:|---:|---:|
| Original heterogeneous rho | 1007/1350 | 2135843/3096900 | 34843/619380 |
| All rho=0 | 209/260 | 209/260 | 0 |
| All rho=4/15 | 44367/69320 | 44367/69320 | 0 |
| All rho=1 | 13/48 | 13/48 | 0 |

This proves that heterogeneity in restoration can change the adaptive advantage in this specified model. It does NOT prove that restoration increases absolute power (here the no-restoration optimum is larger), that adaptivity always benefits from restoration, or that zero or common restoration always eliminates the adaptive advantage. In fact the fresh Phase 6 study contains cases where the original gap decreases relative to a counterfactual, and a case of positive gap under certain restoration.

### 5.2 A transparent continuity proof (additional conservative working argument)

The prior Phase 6 box procedure gives stronger-radius certificates through its own interval analysis. Here is a separate elementary argument showing the strict separation is not confined to one isolated rational parameter vector. This is not a new general continuity theorem; it is a model-specific application of coupling and risk rescaling. It needs independent mathematical review.

Fix alpha>0 and the same finite inventory labels and horizons. Suppose two parameter vectors theta,theta' differ by at most epsilon in each p,g,rho coordinate, with both inside their admissible domains. Use the same private seed and the same independent uniform draws for the answers and restoration coins in the two experiments. While paths and latent states agree, selected items and stopping decisions agree. Conditional on agreement, the probability of unequal binary responses in the next probe is at most epsilon; if still agreeing in the unmastered state, the restoration outcomes can disagree with probability at most epsilon. The last restoration coin cannot affect a response or decision through K. Under the null no restoration occurs. A union bound over the K observation and at most K-1 relevant restoration draws gives

$$|a_\theta(\pi)-a_{\theta'}(\pi)|\le d_0=\min(1,K\epsilon),\qquad |b_{\theta,\nu}(\pi)-b_{\theta',\nu}(\pi)|\le d_1=\min(1,(2K-1)\epsilon).$$

The comparison is for the SAME decision rule (including its original numerical thresholds), not for a rule retuned to a different parameter vector. Such a frozen tree or root mixture remains admissible in both classes. Coupling may be stopped after a disagreement; only the probability of the first disagreement is needed. The forced onset is the same in both runs. The event that a timely first alarm differs is contained in the event of a divergence by K. This yields the stated inequalities for every eligible onset and every common policy.

Let pi attain V_C(theta,alpha). Under theta' its null risk is at most alpha+d_0. Mix it with never-alarm, choosing pi with probability t=alpha/(alpha+d_0). The resulting policy is feasible under theta', and has every timely power at least t(V_C(theta,alpha)-d_1). Hence

$$V_C(\theta',\alpha)\ge t[V_C(\theta,\alpha)-d_1].$$

Using V_C<=1 and interchanging theta and theta' gives the symmetric bound

$$|V_C(\theta',\alpha)-V_C(\theta,\alpha)|\le E:=d_1+\frac{d_0}{\alpha+d_0}.$$

The bound can be capped by one. It deliberately does not assert continuity at alpha=0 when null support changes. Since the adaptive gap is a difference of two values, its change is bounded by 2E.

For the three-probe witness take epsilon=1/10000. Then d_0=3/10000, d_1=5/10000 and E=6503/1006000. For every admissible parameter vector within that box of the original witness,

$$\Delta(\theta',1/20)\ge\frac{34843}{619380}-2E=\frac{674910043}{15577407000}>0.$$

This is a gap of at least approximately 4.33262 percentage points. For a paired zero-restoration or mean-restoration counterfactual, the parameter perturbation relative to its own center is at most epsilon: the mean map is 1-Lipschitz in the maximum coordinate norm, and setting every rho to zero is constant. The same holds for the all-one counterfactual. Their gaps are bounded above by 2E since their center gaps vanish. Thus the original-minus-counterfactual gap is bounded below by

$$\frac{34843}{619380}-4E=\frac{118379659}{3894351750}>0.$$

This is approximately 3.03978 percentage points of amplification. The result holds uniformly on the box for the optimized nominal values at each theta', not for one common robust policy simultaneously feasible everywhere. It does not show amplification on arbitrarily large boxes. The supplementary checker verifies the exact arithmetic, not the quantified coupling proof. That proof requires human review.

The previous Phase 6 experiment reported a larger radius 1/1000 with a lower original gap of about 3.27620 percentage points, amplification over the mean counterfactual of 1.10221 points and over zero restoration of 1.16452 points. Those figures are from the earlier interval certificates, not consequences of the more conservative modulus above. Reproduce the original box verifier before relying on them.

## 6. T3c — Maximal linear-regime characterization

Let S>0 denote the common optimal low-false-alarm slope from T2. For every admissible policy, min b<=S a; for sufficiently small alpha, both classes attain S alpha. Define

$$T_C=\max_{\pi\in C}\{a_\pi: b_{\pi,\nu}\ge S a_\pi\text{ for every }\nu\}.$$

The feasible set is a closed subset of a finite convex hull and contains the positive-risk T2 construction. Therefore T_C>0 and the maximum is attained. If alpha<=T_C, mix the endpoint policy with never-alarm at weight alpha/T_C; this yields risk alpha and minimum power at least S alpha. T1 supplies the matching universal upper bound. Conversely, if V_C(alpha)=S alpha, an attained optimizer with risk a<=alpha must satisfy S alpha<=S a<=S alpha. Since S>0, a=alpha and all b_nu>=S a, whence alpha<=T_C. Thus

$$V_C(\alpha)=S\alpha\quad\Longleftrightarrow\quad 0\le\alpha\le T_C.$$

Inclusion of the classes implies T_F<=T_A. If they differ, then for every alpha in (T_F,T_A], V_A(alpha)=S alpha>V_F(alpha). The earlier sufficient root-mixture threshold A_* is not necessarily T_C. The result uses elementary finite convex geometry; do not claim that generic exposed-face geometry is new.

### 6.1 Exact endpoint certificate by restricted pricing

Let eta be a valid slope dual from T2, with eta in the simplex and eta^T b_h<=S a_h for every admissible alarm history h. An endpoint-feasible mixture has eta^T b>=S a. Summing over its disjoint alarm leaves gives a sum of nonnegative slacks S a_h-eta^T b_h that must equal zero. Therefore every positive-weight alarm leaf is tight, meaning eta^T b_h=S a_h. Non-tight histories may still continue to tight descendants; they cannot be alarm leaves on this face. This restriction is necessary, not sufficient, for all endpoint row inequalities.

For any mu>=0, assign a tight alarm leaf reward

$$r_T(h)=a_h+\mu^T(b_h-S a_h\mathbf1).$$

Allow quitting and continuation as in Section 3; forbid non-tight alarms. The global maximum of the restricted tree rewards is H_T. Every endpoint-feasible mixture has a<=H_T because its row residuals b-S a 1 are nonnegative. A feasible endpoint mixture with a=H_T proves exact maximality. This is the upper-certificate sign convention; reversing the sign of mu would not justify the same bound. The original Phase 9 certificate gives the exact pricing and primal mixture.

### 6.2 Four-probe witness

For N=K=4, m=2, J=3, the archived witness from Phase 9 replication `random_11` uses:

| Item | p | g | rho |
|---|---:|---:|---:|
| A | 7/10 | 1/5 | 2/5 |
| B | 9/10 | 1/10 | 2/5 |
| C | 3/5 | 1/10 | 3/5 |
| D | 7/10 | 1/5 | 3/5 |

Its exact slope and slope dual are

$$S=\frac{968832}{129559},\qquad \eta=\frac{(44415,31320,53824)}{129559}.$$

The full-path Phase 12 check enumerated 8+48+192+384=632 ordered distinct-item binary paths and found max_h eta^T b_h/a_h=S. Its endpoint certificates are:

| Class | Exact endpoint T_C | mu | Power at its own endpoint |
|---|---:|---|---:|
| Adaptive | 129559/2961000 | (12567223/318745728,129559/1373904,0) | 13456/41125 |
| Fixed | 388677/11122600 | (2720739/25804432,0,906913/10010340) | 363312/1390325 |

The full primal tree mixtures and exact certificates are in `reference_phase12/selected_witnesses.json`, key `phase9.results`. Recheck them using the existing Phase 12 verifier. This response does not newly extract the Phase 9 tree mixtures from that JSON (the earlier logs reproduce the values, but the JSON itself is not mounted here). Do not treat the standalone three-probe checker as verification of the four-probe certificates. In the actual research worktree, use the archived original data and check the parameters, multipliers and all policy weights against this reference.

The interval extension is exactly

$$T_A-T_F=\frac{725400841}{82335046500}>0.$$

The fixed endpoint is approximately 3.49448% false alarm, the adaptive endpoint approximately 4.37552%, and the difference is about 0.88104 percentage points of false-alarm budget. At alpha=T_A the original exact global oracle reports adaptive power 13456/41125 and fixed power 401080339/1315300875. Their difference is approximately 2.22633 percentage points of detection power. Do not confuse endpoint extension, the two powers at their own endpoints, and the same-budget detection gap.

## 7. Structural limitations and comparison conditions

- If every item has identical p,g,rho, adaptive item labels carry no additional information. For any adaptive policy, fix an arbitrary sequence of K distinct probes, and internally simulate the adaptive policy's chosen labels and stopping decisions using the actual responses and the same private seed. Since the response and restoration kernels are label-independent, induction gives identical transcript-of-simulated-labels and stopping laws under every hypothesis. Thus V_A=V_F at all alpha in this homogeneous model. Identical favorable likelihood maps alone do not imply identical full response laws; the stronger identical-parameter condition is used here.
- For a general full-support finite inventory the T2 small-alpha equality still holds, even if there is strict separation at other alpha. A witness of positive gap cannot be extrapolated to all budgets.
- The Phase 6 counterfactual equality is specific to its three-probe witness; neither absence of restoration nor certain restoration is sufficient for equality in arbitrary heterogeneous models. The fresh Phase 6 experiment includes strict separation in each of these conditions.
- T3 compares the global fixed and adaptive classes, not the heuristic in the deployed quiz. It does not show the two-step planner reaches the adaptive optimum, and does not prove a general guarantee for the original two-step planner.
- Numerical optimization, simulations and exact certificates under assumed parameters do not identify actual latent mastery or validate a learning benefit. Classroom calibration and ethics/research governance are separate matters.

## 8. Computational evidence and negative findings

The Phase 6 two seeded paired experiments each evaluated 72 base banks under four restoration conditions, for 144 base-bank evaluations, 576 bank-condition rows and 1152 oracle certificates in total. Exactly 1146 certificates closed. Benchmark witnesses were repeated; do not claim every row is an independently sampled bank. In each study the original heterogeneous condition had 11 strict adaptive gaps among 72 banks. The fresh-seed study had a reduced gap relative to each counterfactual in at least one paired comparison; it also had a strict gap under certain restoration. These are finite synthetic examples, not population estimates of how often adaptivity helps.

The two Phase 9 studies verified 156 endpoint certificates (all exact), 156 supporting lines and 118 full optimum oracle certificates; one strict endpoint-separation case was found in the replication. The Phase 12 separately implemented check reproduced the principal three- and four-probe certificates. Phase 14 re-executed the selected core certificates from a committed source snapshot. It did not re-run every previous experimental grid.

The Phase 11 scalable adaptive detector lost to the strongest evaluated baseline in 58 of 70 evaluations, tied in 9 and won in 3. These are matched global false-alarm comparisons on synthetic inventories, including repeated controls. They are important negative evidence against a general scalable-algorithm superiority claim. The structural adaptive optimum can exceed a fixed optimum even when a particular adaptive heuristic is weaker than a simple baseline. Do not present this as a contradiction; distinguish the optimization class from its algorithmic implementations.

## 9. Novelty obligations and scope alignment

Classical finite policy convexification, constrained POMDP pricing, weak LP duality, experiment comparison and continuity via coupling are not themselves new. Adaptivity advantages are already studied in active hypothesis testing. The proposed contribution is the combination of single-use inventory, endogenous restoration, forced historical-loss onset, timely detection with global false-alarm control, favorable-suffix compression and the exact structural consequences. An exact finite counterexample can be mathematically useful but is not automatically substantial enough for a main-track paper.

Use the Phase 12 literature audit and independently read the nearest original theorems, including Veeravalli, Fellouris and Moustakides, Quickest Change Detection with Controlled Sensing (2024); Huang and Veeravalli, Finite-Horizon Quickest Change Detection Balancing Latency with False Alarm Probability (2026); controlled active hypothesis testing; and transient change-detection work. The previous novelty review was incomplete, particularly for recent finite-window detection and general structured covering LPs. No new literature search was performed in preparing this T3 reference. Record whether each result is a direct corollary, a specialization, a new bound, or an exact witness not covered by an existing theorem. Avoid claims of universal priority.

The supervisor's initial one-page claim requires an impossibility theorem and a tractable executed policy guarantee, checked by a second person. T1 and T2 provide candidates in that direction, but the later structural paper uses policies distinct from the original two-step proposal. Obtain a genuine scope decision. Do not conflate theoretical green light with approval of the revised paper, independent proof signoff or an acceptance guarantee.

## 10. Verification commands and independent exercise

From the isolated theory worktree:

```bash
cd ~/ijcai2027_theory
source .venv-theory/bin/activate
cd theoretical_detection
python -m experiments.verify_core_witnesses_independent
python -m unittest discover -s tests -v
```

Expected: all selected Phase 6 and 9 certificates pass, 632 Phase 9 paths, and 99 regression tests. To reproduce the earlier parameter-box and endpoint certificates (using outputs already generated on the researcher's machine):

```bash
python -m experiments.verify_t3_restoration results/t3_restoration
python -m experiments.verify_t3_restoration results/t3_restoration_new_seeds
python -m experiments.verify_t6_linear_regime results/t6_linear_regime_replication
```

Check actual output directories if they differ. Do not delete or overwrite old results. The supplementary standalone checker in the downloaded reference directory runs with `python verify_t3_reference.py` beside `phase6_witnesses.json`. It verifies eight original/counterfactual optimum certificates and the continuity arithmetic. Its source is AI-assisted and is not evidence that the author wrote an independent implementation.

Author's programming task: in a separate scratch file, independently calculate the two alarm-path probabilities for the second adaptive component under H_infty, H_1 and H_2 using fractions. Ignore the late alarm under H_1. Verify the total and explain the distinct latent restoration contributions. Then compare with the supplied checker's path law. Record your own derivation and any correction, not just a successful terminal run.

## 11. Author reconstruction and human review record

Keep the following fields as real evidence, not automatically completed assertions. The T1 and T2 checklist completion reported on 3 December is acknowledged separately; the actual evidence must be recorded before the corresponding review gates are treated as verified.

| Obligation | Author's evidence / location | Human reviewer and date | Objection / decision |
|---|---|---|---|
| Common model and comparator classes | Pending | Pending | Pending |
| Finite convexification and global dual | Pending | Pending | Pending |
| Exact tree-pricing proof | Pending | Pending | Pending |
| Three-probe strict separation | Pending | Pending | Pending |
| Restoration counterfactuals | Pending | Pending | Pending |
| Uniform continuity and amplification | Pending | Pending | Pending |
| Maximal endpoint equivalence | Pending | Pending | Pending |
| Tight-leaf and endpoint certificate | Pending | Pending | Pending |
| Four-probe strict endpoint separation | Pending | Pending | Pending |
| Boundaries, novelty and negative results | Pending | Pending | Pending |

For each retained theorem record the precise version, independent author proof location, closest source and theorem/page, reviewer identity and review date, actual objections or confirmation, response and correction, and final keep/revise/drop decision. Do not invent a signature or decision. A concise actual confirmation is sufficient if it clearly identifies what was checked; no new institutional approval forms are requested for theoretical review.

The immediate submission blockers are defensible novelty, documented independent mathematical review, supervisor agreement to the scope, AI-assistance eligibility/disclosure clarification and an author-written manuscript. Do not modify the operational study or merge the isolated theory worktree during this stage. Publication acceptance is an external decision.
