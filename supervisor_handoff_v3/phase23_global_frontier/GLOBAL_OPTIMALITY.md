# Phase 23 — Exact global optimum at the Phase 22 common false-alarm ceiling

3 December 2026 | Private AI-assisted research reference | synthetic theory only. Additive to baseline `e69f6bc77e151ddefdd3a5dbe2732cafe9246aef`. Not submission text, an independent human proof review or a novelty certificate. The five formal review records remain deferred until supervisor evaluation. No operational software or student data is used.

## 1. Scientific question

Phase 22 proves a strict rolling-count versus expanded consecutive-errors separation. The supervisor's original one-page claim also asks for a comparison with an exact optimum. The new comparison closes that specific gap on the SAME homogeneous inventory and risk budget. It does not assert that the original two-step planner is the rolling-count detector, that the rolling-count detector is globally optimal, or that an exponential finite-tree oracle is a generally tractable deployed policy.

The inventory has N=K=12, m=5, J=8, p=97/100, g=1/10, rho=1/50. Use full null support, independent post-response restoration conditional on state and item, one forced onset immediately before probe nu, no later loss, single-use items, common private seed, and no alarm before the first probe. Restored and retained mastery have identical emissions. Success is the unconditional event nu <= tau < nu+m, for nu=1,...,8. False alarm is a=P_null(tau<=12). The objective is max min_nu b_nu subject to a<=alpha.

Set alpha equal to the exact rolling-count false-alarm probability from Phase 22:

    alpha = 4869213481956782056959/200000000000000000000000
          = 0.02434606740978391 (rounded).

The scan alarms on the first complete window of four responses containing at least two errors. The run family comprises all 364 predetermined start, cutoff and consecutive-error threshold triples, never-alarm, and arbitrary ex ante randomization. Pre-start questions are administered and can restore the latent state. The original two-step mixture-gated Bayesian planner is a distinct policy, not covered by the optimality conclusion.

## 2. Why all fixed and adaptive item-selection policies reduce to stopping trees here

All 12 items are identical in their emission and restoration parameters, not merely in their favorable likelihood maps. For any deterministic adaptive selection policy, simulate the policy's choices of item labels internally while administering a fixed order of distinct physical items. Conditional on the generated response history, both systems have the same latent-state transition and observation kernels because the labels do not affect those kernels. Induction in time, under each of the nine hypotheses, gives the same distribution of responses and alarm time. A common private seed extends this construction to arbitrary randomized policies. The budget and single-use constraints remain satisfied. Thus, for this inventory and objective, the globally optimal fixed-order and adaptive-selection values are equal, at every alpha. This fact does not extend to arbitrary heterogeneous inventories (T3 supplies a counterexample).

For a deterministic stopping rule represent every possible binary response prefix as a node in a complete binary tree of depth K. Bit 0 is correct, bit 1 incorrect. Root heap index is 1; children are 2n and 2n+1. A set of alarm leaves must be an antichain: no alarm leaf is a prefix of another alarm leaf. Every such antichain is an admissible causal stopping rule by continuing until an alarm or horizon. An early quit can be replaced by continuation with no further alarm descendants, with no change to the objective. This replacement need not preserve per-item cost; no cost term is part of the minimax objective. An empty antichain never alarms. Conversely, every deterministic stopping rule induces an antichain of first-alarm histories, and a randomized rule is a mixture of these finite trees. Every fixed-order stopping tree is implementable with the 12 distinct items. The complete prefix tree contains 8,191 nodes, including root. The root is not an allowed alarm node. There are far more stopping trees than prefix nodes; the algorithm does not enumerate all trees individually.

## 3. Exact prefix masses

Let a_h be the null probability of prefix h of length t. Define b_h,nu to be the forced-onset probability of h if nu<=t<nu+m, zero otherwise. For any allowed alarm-leaf set L, its vector is the sum of (a_h,b_h,1,...,b_h,J) over h in L, since first-alarm leaves are disjoint.

For rational arithmetic at depth t, use integer masses M,U with denominator 5000^t. Immediately before observation t=nu in the alternative move all M mass to U. Under the null never do so. For bit y set (e_M,e_U)=(97,10) if correct, (3,90) if incorrect. The post-response update of integer masses is

    M' = 50*M*e_M + U*e_U,
    U' = 49*U*e_U.

Divide by 5000^(t+1) after an update from depth t. Starting from M=1,U=0, prefix likelihood is (M+U)/5000^t. This is equivalent to marginalizing the restoration coin. The calculation uses scaled integers with common denominator D=5000^12; it never relies on floating point. Distinguishing retained versus restored mastery is unnecessary here because there is at most one forced loss and the two mastered states emit identically.

A second computation enumerates all 4096 full histories and sums over every possible unmastered dwell length, treating no restoration before the end as right censoring. For each alternative, the weight of an unmastered segment of length l shorter than the remaining horizon is (1-rho)^(l-1)*rho; for the final censored component it is (1-rho)^(l-1). Multiply independent emissions conditional on that dwell length. Marginalize full histories by summing children to their parent, then apply the same timely mask. All 8191 prefix vectors (including root; nine coordinates per vector) match the first computation exactly. This is an independent probability calculation, not human-independent authorship or review.

## 4. Global support maximum: proof and certification

For lambda>=0 and eta>=0 with sum eta=1, put r(h)=eta dot b_h-lambda*a_h. For every deterministic rule its corresponding linear support score is the sum of r(h) over its alarm leaves. At a nonroot node h, the maximum available score in its subtree is

    W(h) = max{0, r(h), W(h0)+W(h1)}

when continuation is possible. At a terminal node take max{0,r(h)}. At root prohibit alarm and use the sum of the two child maxima (nonnegative). The quit, alarm, and continuation alternatives exhaust the allowed decisions. When continuing, the two response subtrees are disjoint and can be optimized separately. The leaf scores are unconditional prefix probabilities, so multiplying by another observation likelihood would double-count the probability. Backward induction proves W(root)=H, the global support maximum over every stopping tree, and hence over randomized rules. The pricing step uses integer arithmetic after putting the multipliers over a common denominator.

For any feasible policy with global null risk <=alpha,

    min_nu b_pi,nu <= eta dot b_pi <= H + lambda*a_pi <= H+lambda*alpha.

The finite-tree convex hull is compact and feasible, so an optimum exists. An explicit ex ante mixture of trees with nonnegative weights summing to one and null risk <=alpha gives a lower bound L=min_nu b_pi,nu. If exact rational arithmetic gives L=H+lambda*alpha, this is a global optimality certificate; no tolerance is required. The provided certificate lists nine deterministic stopping trees as heap-index antichains, their rational mixture weights, and the dual lambda and eta. The verifier checks the antichains, each tree's exact probability vector, the simplex and risk conditions, and globally prices every subtree. It then checks exact equality of the rational bounds. It also recomputes the Phase 22 run-family optimum from all 364 rule vectors using the previous explicit dual and mixture, and the scan risk and power. No SciPy import is needed for verification.

Optional `search_certificate.py` uses floating-point column generation to discover candidate trees and exact linear algebra to reconstruct a rational certificate. It is not the proof. Other numerical library versions may yield different but equally valid certificates, or fail to find one. The archived certificate independently verifies. Numerical solver convergence is not an assumption of the mathematical result.

## 5. Verified results and honest interpretation

At the common alpha=0.02434606740978391:

| Policy class or policy | Worst-onset timely probability | Realized false alarm |
|---|---:|---:|
| Optimal expanded randomized run family | 0.9586977852114169 | 0.01015251587631059 |
| Rolling-count detector | 0.9658370822363337 | 0.02434606740978391 |
| Global optimum, unrestricted history-dependent stopping | 0.9733007266705472 | 0.02434606740978391 |

Rounded values above are descriptive only. The exact global optimum is

    247915045269582823915620019243151688147501895175229966078780533390673670169461017597
    /254715771267989241063698960300195067107187870680282700174594882812500000000000000000.

The exact lower and upper values coincide. The supplied mixture has exact null risk alpha and its worst-onset value equals this optimum. The run-family optimum is feasible under alpha and also maximal without any risk constraint, as in Phase 22. Its realized risk is lower, so do not claim all three policies use identical realized risk. The scan and globally optimal stopping mixture do use the same realized risk.

- Scan exceeds run optimum by 0.7139297024916733 percentage points.
- Global optimum exceeds scan by 0.7463644434213592 percentage points.
- Global optimum exceeds run optimum by about 1.4602941459130325 percentage points.
- Scan misses 3.41629177636663% at its worst onset; the global optimum misses 2.66992733294528%.

Thus the scan is NOT globally optimal on this inventory. Its absolute optimality gap is small and now exactly quantified, not an unexplained claim of near-optimality. The result strengthens the evidence with a negative optimality finding; it does not overturn its strict advantage over the run family. All three are fixed-order implementations here; the global optimum equals the adaptive-selection optimum because of homogeneity. The heterogeneous T3 separation concerns a different inventory.

The full-history oracle requires O(J*2^K) stored path coordinates and O(J*2^K) arithmetic operations for a single support-pricing pass (with bit costs separate). Constructing and solving the exact constrained problem can be more expensive. The finite-memory rolling-count detector uses only four response bits, a count/threshold and time. The oracle is a reference for comparison, not a polynomial-in-K algorithm. Listing nine tree policies does not make the construction generally tractable; the trees themselves can grow exponentially. The low-alpha tractability result from Phase 20 is a different regime. The run family can attain the common low-alpha optimum in favorable-error inventories, so the exact slope equality does not imply strict run-family separation in that regime.

## 6. Consequences for final claim and handoff

The supervisor asks for universal impossibility, a tractable executed policy guarantee, matching exact optimum on small instances, and strict comparison with standard run-of-errors at matched risk. Current evidence gives a universal T1 bound, exact T2 low-alpha attainment and FPT slope computation under the stated assumptions, and a simple scan with strict run-family separation and an exact suboptimality gap at one different, higher-risk synthetic instance. It does not establish that one tractable policy both matches the global optimum and strictly beats the entire expanded run family on the same higher-risk class. It does not prove the initially proposed mixture-gated two-step Bayesian planner's guarantee or its expected-cost objective. If that conjunctive requirement or the original policy is retained, further results are needed; otherwise the supervisor must agree to a revised scientific claim. Do not equate exact solver certificates with independent human proof checking or originality.

Phase 23 reuses the Phase 4/22 synthetic inventory and deterministic verification, not new human measurements or new independent sampled banks. Retain the negative Phase 11 heuristic comparison, the six nonclosed restoration certificates, the Phase 15 gate counterexample, and the Phase 19–21 scope restrictions in the final dossier. The previous novelty comparison remains preliminary; no claim of priority or new literature adjudication is made in this phase. No classroom calibration is established. The genuine scope decision, policy eligibility, human review and authorship records are deferred, not approved. No operational study changes or publication guarantees.
