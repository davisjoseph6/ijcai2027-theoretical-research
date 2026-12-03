# Two-probe exact compression — private mathematical working reference

Status: AI-assisted candidate result for supervisor review. Not independently authored, not an approved paper theorem, and not submission text. This is additive to the pinned theoretical baseline e69f6bc77e151ddefdd3a5dbe2732cafe9246aef. No changes to the operational study.

## Objective and assumptions

The model is exactly the T1–T3 model: known fixed item parameters p_i in (0,1), g_i and rho_i in [0,1]; single-use binary observations; one forced loss just before probe nu; response-independent restoration after each unmastered response; no later loss. Under the null every response has the mastered distribution. Private randomization is hypothesis independent. There are N items and at most K probes, 2 <= K <= N. Here the deadline window is m=2 and eligible onsets are 1,...,J=K-1. The first alarm tau succeeds only when nu <= tau < nu+2. False alarm is P_null(tau<=K) <= alpha. Fixed schedules may be randomized ex ante and use arbitrary history-dependent stopping; adaptive selection may also depend on past responses.

Write z_i=max_y G_i(y)/P_i(y) >= 1, q_i=P_i(y_i^*)>0 for one favorable response, and F_i(x)=z_i[rho_i+(1-rho_i)x]. For a two-item ordered suffix (i,k), i != k, its two timely likelihood coefficients are

    A(i,k)=F_i(z_k), B(i,k)=z_k.

The first coefficient corresponds to loss immediately before i and the second to loss immediately before k. In the last start position j=J only the first coefficient is eligible. A suffix starts at j and alarms at j+1; j-1 earlier distinct items can be ignored. By T1/T2's favorable-suffix argument, each realized alarm history is dominated coordinatewise by the appropriate favorable column. A length-one alarm at t=1 is dominated by appending an unused probe: F_i(z_k)>=z_i. (The additional onset coordinate, if eligible, is nonnegative.) This argument is specific to the low-alpha slope optimization, not a transformation preserving a policy's alarm mass at arbitrary alpha.

## Candidate lemma: at most two ordered suffix types suffice

Choose h with largest z_h; choose r != h with largest z_r among the other items. Fix any deterministic tie rule. Consider the two pairs

    P=(h,r), Q=(u,h),
    u in argmax_{i != h} F_i(z_h).

For an arbitrary distinct pair (i,k):

* If i=h, then z_k<=z_r. Since F_h is nondecreasing, A(i,k)<=A(P) and B(i,k)<=B(P).
* If i!=h, replace k by h (still distinct): z_k<=z_h implies A(i,k)<=F_i(z_h)<=F_u(z_h)=A(Q). Also B(i,k)<=B(Q).

Therefore every full suffix pair is dominated by one of P or Q in both coordinates, including when z values tie, rho is zero or one, or either retained vector is nonmonotone. The claim does not require that F_i(z_k)>=z_k. Some retained types may be redundant; two is an upper bound.

At each start j insert the two coefficients at rows j and j+1 (the latter omitted if j=J), zero elsewhere. Coordinatewise dominance persists after placement and truncation. Replacing a column in a normalized slope mixture by a dominating one cannot decrease any onset coordinate; the reduced family is a subset of the full family. Hence the optimal slope is exactly unchanged by the reduction.

Equivalently form the J-by-2J nonnegative matrix A with these placed columns. Let

    Z=min {sum x : A x>=1, x>=0}
     =max {sum y : A^T y<=1, y>=0}.

Feasibility and bounded finite optimum follow from positive first coefficients, one column per start, and all rows covered. The equality is standard finite LP duality. Normalizing a feasible covering vector by sum x gives a slope mixture with worst coordinate at least 1/sum x. Conversely scaling a normalized mixture of worst coordinate s>0 by 1/s gives a feasible covering vector. Thus S*=1/Z.

## Exact constructive consequence

An optimal cover x and dual y give a global certificate. For any common adaptive policy, each alarm path's weighted timely likelihood score using y is at most 1 (by the reduction and dual feasibility). Summing those scores with null alarm-path probabilities yields sum_nu y_nu b_pi,nu <= a_pi. Because sum y=Z, V_adaptive(alpha)<=alpha/Z. This argument also applies to random policies by conditioning on the private seed and averaging.

For column c at start j, let Q_c=q_i q_k be its null mass. A fixed schedule uses j-1 ignored fillers followed by the pair and alarms only on both favorable answers. It has exact null alarm mass Q_c and timely vector Q_c times the column. Fillers exist since j+1<=K<=N. Write w_c=x_c/Z. Select column policy c with probability alpha*w_c/Q_c and otherwise never alarm. For

    A0 = 1 / sum_c(w_c/Q_c) > 0,
    0 <= alpha <= A0,

these probabilities sum to at most 1. Its null mass is alpha, its timely vector is alpha*A*w, and its minimum is exactly alpha/Z by the upper bound. Consequently V_fixed(alpha)=V_adaptive(alpha)=alpha S* throughout this sufficient interval. A0 depends on the selected optimum and chosen favorable responses; it need not be maximal, or equal to the full column LP's best sufficient A0. Dominated columns with higher null mass can improve feasibility at larger alpha; the reduction preserves the slope, not the entire constrained frontier. No claims beyond the sufficient interval.

## Complexity

A constant number of passes over the inventory computes z values, the two largest indices, and u in O(N) rational arithmetic/comparison operations. The LP has 2J covering variables, J covering constraints and at most 4J-2 nonzeros (or the dual with J variables and 2J constraints); the unreduced full-length pair representation has J*N*(N-1) columns. For rational input encoded in binary, the construction and encoding are polynomial in N, K and the input bitlength, and standard rational LP algorithms give polynomial-time exact optimality in this encoding. The supplied dense rational simplex verifier uses Bland's rule, not a polynomial-time algorithm; its practical results do not prove a running-time bound. No claim for unrestricted m, strong polynomiality, or all alpha. For m fixed, prior full suffix enumeration is already polynomial in N; this result improves the inventory dependence and removes the monotone restriction specifically at m=2.

More generally, for a fixed prefix of m-1 distinct probes, replacing the final probe by an unused item of maximal z dominates every full suffix with that prefix, since every earlier favorable composition is nondecreasing. This gives a simple factor N-m+1 reduction of full-length enumeration, not a general two-type reduction or polynomial-in-m algorithm. This broader observation is not experimentally tested in this package.

## Explicit nonmonotone witness

N=K=3; m=2. Items (p,g,rho)=(9/10,1/10,1), (3/5,1/5,1), (1/2,1/2,1). Then z=(9,2,1). Retained vectors are (9,2) and (2,9). J=2. The two columns at start 1 have positive covering weights 1/11 each, all other weights zero. Dual y=(1/11,1/11) satisfies all four reduced constraints and all original columns. Thus Z=2/11 and S*=11/2. Both used pairs have null mass 1/25; the sufficient threshold is A0=1/25. At alpha=1/25, exact worst-onset probability is 11/50. Restricting to monotone pairs only gives slope 81/16, strictly worse than 11/2. This tests that the new reduction genuinely handles an instance outside the prior monotone recurrence's assumptions. It is not a claim of adaptivity advantage at small alpha.

## Computational evidence and checks

The standard-library Python script constructs the reduced LP, solves it in exact fractions, checks primal and dual feasibility and exact objective equality. Small banks also solve the full unreduced pair LP, verify every original dual column and enumerate complete observed alarm paths with independent forward latent-mass recursion (for N<=5). The primal policy mixture's null and alternative masses are checked by that recursion, using ignored pre-onset fillers. Larger banks are checked through the reduced exact certificate and the analytical dominance lemma, not by enumerating their unreduced LPs. This is a new synthetic study, not real-student data. Run without python -O.

Two seeds 20261203 and 20261204: 112 newly sampled small banks, 8 repeated controls (including the nonmonotone witness), 8 larger synthetic cases; 128 total cases, 120 exact full LP comparisons, 98 small full-path cases, 82076 alarm paths checked. N up to 10000, K up to 25, always m=2. All certificates passed in the generating environment. See the two summary JSONs and individual case files. No third-party solver, original repo imports, or production access. The full path enumeration uses the same item model but a different likelihood calculation; this is not independent human validation.

## Literature and significance limitations

The LP duality and polynomial solvability are classical, not claimed novel. See Khachiyan's theorem and Nemirovski's lecture notes, https://www2.isye.gatech.edu/~nemirovs/OPTITR2024.pdf (search-indexed theorem statement). Controlled sensing is well established; Veeravalli, Fellouris and Moustakides, DOI 10.1109/JSAIT.2024.3362324, study asymptotically optimal detection with controlled sensing under Lorden's criterion. Neither the combination of model assumptions nor this elementary dominance argument has been established as unprecedented. Compare against full related literature before asserting novelty. The result is a tractability strengthening within the existing project; the principal scientific story remains the restorative structure, constructive limits and adaptive separation. It does not repair the original mixture-gate guarantee, require student data, or validate teaching effects. Supervisor review and all five formal records remain deferred until the private dossier is delivered. Preserve AI provenance and confirm eligibility before submission.
