# T1 — Fundamental detection limits under restorative observations

**Status:** AI-assisted mathematical working reference; independent author derivation and human review remain pending.  
**Date:** 3 December 2026.  
**Theoretical baseline:** `e69f6bc77e151ddefdd3a5dbe2732cafe9246aef`.  
**Scope:** synthetic theory only. No operational quiz, deployment, or participant data.

This file is a worked reference for reconstructing T1. It is not independently authored manuscript text, an originality certificate, or a signed proof review. Preserve this provenance. The author must derive and check the arguments, resolve objections and establish eligibility of the AI-assisted research workflow before submission. The review fields at the end are intentionally unfinished.

## 1. Research question and precise claim

How reliably can an adaptive observation policy detect that a hidden state has previously been lost, when obtaining an observation may itself restore the hidden state and erase evidence of the loss, and each available observation item can be used only once?

We seek upper bounds on the best achievable worst-onset probability of timely detection, subject to a global false-alarm constraint. An impossibility result must apply to every admissible policy, including randomized adaptive policies, rather than only to an implemented detector.

The candidate T1 is a family of finite-sample upper certificates. The coupling, likelihood, suffix and reference-experiment arguments below are complementary; none is claimed to dominate all the others universally. Section 5 establishes the upper half of the rare-alarm slope result. Its constructive attainment belongs to T2.

## 2. Mathematical model

### 2.1 Inventory and observations

Let the inventory be $I=\{1,\ldots,N\}$, with integers

$$1\le m\le K\le N,\qquad J=K-m+1.$$

Here $K$ is the maximum probe budget, $m$ the length of the timely-detection window, and $J$ the number of eligible loss onsets. Item $i$ has known fixed parameters

$$0<p_i<1,\qquad 0\le g_i\le1,\qquad 0\le\rho_i\le1.$$

The binary response laws are

$$P_i(1)=p_i,\quad P_i(0)=1-p_i,$$
$$G_i(1)=g_i,\quad G_i(0)=1-g_i.$$

The latent state is retained mastery M, unmastered U, or restored mastery R. M and R have the same emission law $P_i$; U has emission law $G_i$. Under the null $H_\infty$, the state always remains M. Under $H_\nu$, for an eligible onset $\nu\in\{1,\ldots,J\}$, loss is forced immediately before probe $\nu$. The state changes from M to U. After each response, U becomes R with probability $\rho_i$. There is no subsequent loss. Conditional on the current state and selected item, the restoration coin is independent of the current response. The specified transition and emission laws depend on the past only through the current state and item.

The ordering is essential: forced loss, observation, then restoration. Restoration after the final response of an observed path cannot change the probability of that path.

### 2.2 Policy class and stopping

An admissible policy chooses an unused item based on observed history and private randomization. It can quit without alarm or alarm after an observed response. No alarm is allowed at time zero. An alarm is absorbing. Each path uses at most K distinct probes. Let $\tau=\infty$ when no alarm occurs. The same policy, including the distribution of its private random seed, is used under all hypotheses; the seed is independent of the latent experimental randomness and onset.

The adaptive class permits all predictable item choices subject to the inventory. The fixed class permits a randomized ex ante item sequence and arbitrary history-dependent stopping. Every fixed policy is adaptive-admissible, so any upper bound on the adaptive class also bounds the fixed class.

### 2.3 Objective

For a policy $\pi$, write

$$a_\pi=P_\infty^\pi(\tau\le K),\qquad b_{\pi,\nu}=P_\nu^\pi(\nu\le\tau<\nu+m).$$

The success event excludes premature alarms, late alarms, quitting and never alarming. Define

$$V^*(\alpha)=\max_{\pi:a_\pi\le\alpha}\min_{1\le\nu\le J}b_{\pi,\nu},\qquad 0\le\alpha\le1.$$

A private seed determines a deterministic finite observation tree. There are finitely many admissible deterministic trees, so randomized performance vectors form their compact convex hull. The never-alarm policy is feasible. Thus the maximum is attained. This is a finite decision-theoretic observation, not a novelty claim.

Let $D=\lfloor K/m\rfloor\ge1$. The onset indices $1,1+m,\ldots,1+(D-1)m$ are eligible and their timely alarm windows are disjoint. Writing $a_{\pi,\nu}=P_\infty^\pi(\nu\le\tau<\nu+m)$, we have

$$\sum_{k=0}^{D-1}a_{\pi,1+km}\le a_\pi\le\alpha.$$

At least one of these windows has null alarm probability at most $\alpha/D$. This elementary budget argument will be used repeatedly. No independence of the alarm events is required.

## 3. T1a — Inventory-dependent coupling obstruction

### 3.1 Statement

For a remaining inventory $A\subseteq I$ and $0\le l\le |A|$, define

$$B_0(A)=1,$$
$$B_l(A)=\min_{i\in A}(1-|p_i-g_i|)\left[\rho_i+(1-\rho_i)B_{l-1}(A\setminus\{i\})\right],\quad l\ge1.$$

The recursion is a lower bound on the probability that a null and a forced-loss trajectory can be coupled to have identical observed histories throughout l further observations, starting before an unmastered observation under the alternative. Let $B=B_m(I)$.

Then for every admissible policy and eligible onset,

$$b_{\pi,\nu}\le a_{\pi,\nu}+1-B.$$

Consequently,

$$\boxed{V^*(\alpha)\le U_{\mathrm{coupling}}(\alpha):=1-\max\{0,B-\alpha/D\}.}$$

Equivalently the worst-onset probability of failure is at least $\max\{0,B-\alpha/D\}$.

### 3.2 Proof

Couple the policy seed under both laws. Before onset, use identical observations and hence identical item selections, stopping decisions and histories. When loss occurs under the alternative, the observations at any common selected item i have Bernoulli laws $P_i$ and $G_i$. A maximal Bernoulli coupling gives agreement with probability

$$1-\operatorname{TV}(P_i,G_i)=1-|p_i-g_i|.$$

For example, one can use the same uniform random draw and compare it with $p_i$ and $g_i$ to generate the binary observations. The probability of disagreement is exactly the difference of these parameters. Draw the restoration coin independently of the coupled responses, with probability $\rho_i$ under the alternative. Once restoration happens, the state-dependent emission laws coincide forever, so all future observations and actions can be coupled identically.

Induct on l. At l=0 no further agreement is required and the bound is 1. Suppose the histories match and the next item is i, while the alternative is still unmastered. With probability $1-|p_i-g_i|$ the responses agree. Conditional on agreement, restoration has probability $\rho_i$, after which future agreement has probability one. If restoration fails, the induction hypothesis bounds agreement for the remaining l-1 observations by $B_{l-1}(A\setminus\{i\})$. The bound for the next step is therefore the expression minimized in the recurrence. The chosen item can depend on the entire matching history, but the expression is at least its minimum over the available inventory. This holds for every possible seed and matching history.

Early stopping causes no problem: if both histories coincide up to stopping, the stopping decisions coincide. For a formal full-window coupling, pad the policy after termination with an arbitrary predictable order of remaining items, without changing its original alarm time. Since $N\ge K$, the padding can supply the needed observations. Any unused inventory after pre-onset observations is a subset of I with at least m items. Enlarging the available set can only decrease the minimum B_l: induction on l proves this using nonnegative coefficients and the enlarged set of minimizing choices. Hence the conditional agreement bound is at least $B_m(I)$, uniformly over pre-onset histories. If the policy has already stopped, both timely alarm indicators are zero.

It follows that the indicators of a timely alarm under the two laws can differ only on a coupling disagreement event of probability at most $1-B$. Thus $b_{\pi,\nu}-a_{\pi,\nu}\le1-B$. Use the disjoint-window budget from Section 2.3 and the fact that probabilities are at most one to obtain the stated minimax bound. QED (working derivation).

### 3.3 Interpretation and limitations

This argument covers adaptive selection and arbitrary randomized stopping. It does not assert that the coupling is globally optimal or that the resulting total-variation bound is tight. The inventory recurrence may require combinatorial search. For identical item parameters it simplifies to a scalar recursion. A policy-specific remaining-inventory bound may be stronger than the uniform $B_m(I)$ used here.

## 4. T1b — Restorative likelihood cap

### 4.1 Path likelihood identity

Fix a deterministic policy seed and a possible observed alarm history $h=((i_1,y_1),\ldots,(i_t,y_t))$. Denote its null probability by $a_h>0$. Full null support ensures positivity of every feasible response path. Define

$$\ell_i(y)=\frac{G_i(y)}{P_i(y)},\qquad f_{i,y}(x)=\ell_i(y)[\rho_i+(1-\rho_i)x].$$

For $\nu\le t$, the likelihood ratio of this history under loss at $\nu$ versus null is

$$L_{\nu}(h)=f_{i_\nu,y_\nu}\circ\cdots\circ f_{i_t,y_t}(1).$$

Proof: before the onset the two laws coincide. Conditional on the fixed seed, item selections along the realized path are identical functions of previous responses. Thus no extra hypothesis-dependent action-selection factor occurs. At the final response the likelihood ratio is $\ell_{i_t}(y_t)$ because restoration occurs afterward. For an earlier unmastered observation, the likelihood ratio for the remaining path is one if restoration follows, or the remaining unmastered suffix ratio if restoration fails. Marginalizing these two possibilities gives the stated affine recursion. Backward induction proves the identity. If the policy is randomized, perform this calculation conditional on its seed and average at the level of event probabilities. Do not treat the marginal sequence of adaptive actions as independent of observations.

For an alarm history at t define its timely alternative mass $b_{h,\nu}$ to be $P_\nu(h)$ if $\nu\le t<\nu+m$ and zero otherwise. Then $b_{h,\nu}/a_h$ equals the above likelihood ratio on the timely indices and is zero elsewhere.

### 4.2 Universal maximum-path bound

Set

$$z_i=\max\{g_i/p_i,(1-g_i)/(1-p_i)\}\ge1,$$
$$F_i(x)=z_i[\rho_i+(1-\rho_i)x].$$

For $x\ge0$, $f_{i,y}(x)\le F_i(x)$, and each of these maps is nondecreasing. Thus replacing each answer by a maximizing answer bounds the suffix likelihood ratio from above, by backward induction. The same favorable answers work for all compatible onset indices because each individual map is dominated pointwise.

Define

$$M_m=\max_{(i_1,\ldots,i_m)\ \mathrm{distinct}} F_{i_1}\circ\cdots\circ F_{i_m}(1).$$

Any favorable suffix of length less than m can be extended by appending unused items. The new terminal argument in the original composition is at least one, since $F_i(1)=z_i\ge1$ and every map is nondecreasing. Therefore all timely path likelihood ratios are at most $M_m$. Summing over the disjoint timely alarm leaves and then averaging over the private seed gives

$$b_{\pi,\nu}\le M_m a_{\pi,\nu}.$$

Apply the disjoint-window budget to conclude

$$\boxed{V^*(\alpha)\le U_{\mathrm{LR}}(\alpha):=\min\{1,M_m\alpha/D\}.}$$

This is a finite-window bound, not a statement that the maximum-over-onset likelihood statistic is a martingale. It uses neither a prior on onset nor a false-alarm average run length.

## 5. T1c — Favorable-suffix upper certificate and aggregate evidence

### 5.1 Exact slope LP as an upper bound

For each alarm time $1\le t\le K$ and each ordered distinct-item suffix s of length $\min(t,m)$, define a column $R_{t,s}\in\mathbb R^J$. Its component at eligible onset $\nu$ is zero unless $\nu\le t<\nu+m$. Otherwise it is the corresponding favorable composition from probe $\nu$ through t. The suffix contains all the item positions needed to compute that component.

Define the positive finite number

$$S^*=\max_{w\ge0,\ \sum_c w_c=1}\min_{1\le\nu\le J}\sum_c w_c R_{c,\nu},$$

where c indexes these columns. Positivity follows by mixing columns with positive support for each eligible onset. Finiteness follows from full support and the finite inventory. This finite LP has an attained optimum. Its dual representation is

$$S^*=\min_{\eta\ge0,\ \sum_\nu\eta_\nu=1}\max_c\eta^T R_c.$$

The equality follows from finite LP duality (or the finite zero-sum minimax theorem). For the upper bound alone, any feasible probability vector $\eta$ supplies a valid upper certificate $\max_c\eta^T R_c$, whether or not optimal.

For every alarm leaf h, its normalized timely vector is componentwise bounded by the favorable column associated with its alarm time and recent item suffix. For a deterministic policy the total null alarm mass is the sum of its alarm leaf masses. For a randomized policy, integrate over its common seed. If $a_\pi>0$, grouping the masses by columns and dividing by $a_\pi$ gives a probability vector w. Thus

$$\frac{b_{\pi,\nu}}{a_\pi}\le\sum_c w_c R_{c,\nu}\qquad\text{for all }\nu.$$

Taking minima yields $\min_\nu b_{\pi,\nu}\le a_\pi S^*\le\alpha S^*$. At $a_\pi=0$, full support implies zero timely power: for almost every seed there is no alarm leaf with positive null mass, so none can have positive alternative mass. Therefore

$$\boxed{V^*(\alpha)\le\min\{1,\alpha S^*\}.}$$

A more direct dual proof multiplies the componentwise leaf inequalities by a probability vector $\eta$ and sums: $\min b\le\eta^Tb\le(\max_c\eta^T R_c)a_\pi$. This proves the bound for all policies, not just for a numerical oracle.

The number of suffix columns is at most $K N!/(N-m)!$. Computing the vectors costs additional polynomial factors in the window and horizon; rational bit costs are separate. Fixed m permits polynomial enumeration in N and K, but variable m does not. This compression avoids enumerating all complete observation trees. The claim that the bound is attained for sufficiently small alpha needs T2's explicit fixed-schedule construction and is not proved by the dual upper bound alone.

### 5.2 Aggregate-evidence bound

For a full suffix $s=(i_1,\ldots,i_m)$ define

$$c_d(s)=F_{i_d}\circ\cdots\circ F_{i_m}(1),\qquad C(s)=\sum_{d=1}^m c_d(s),$$
$$C_{\max}=\max_{s\ \mathrm{distinct}}C(s).$$

For an alarm at $t\ge m$, its timely ratio components are bounded by the corresponding full-suffix coefficients. Deleting components for ineligible onsets cannot increase their sum. For an alarm at $t<m$, prepend unused items to extend the short suffix to length m. The existing trailing coefficients remain unchanged, and the added coefficients are nonnegative. Hence the sum of the timely ratio components of any alarm path is at most $C_{\max}$. (Prepending here is different from the appending argument used for $M_m$.)

Summing over alarm leaves and seeds establishes

$$\sum_{\nu=1}^J b_{\pi,\nu}\le C_{\max}a_\pi.$$

The minimum is at most the arithmetic mean, giving

$$\boxed{V^*(\alpha)\le\min\{1,\alpha C_{\max}/J\},\qquad S^*\le C_{\max}/J.}$$

The second inequality follows directly by summing the rows of the normalized column LP. This avoids inferring a slope bound from a single nonzero value of alpha. T2 supplies the complementary constructive lower bound $C_{\max}/K\le S^*$.

## 6. T1d — Restoration-aware reference ROC bound

### 6.1 Statement and construction

Orient each item's binary output by complementing it when $p_i<g_i$. Let $(a_i,d_i)$ be the resulting mastered and unmastered probabilities of output one, so $a_i\ge d_i$. Define

$$p^*=\max_i a_i,\qquad g^*=\min_i d_i,\qquad r^*=\min_i\rho_i.$$

The reference observation channel has mastered probability $p^*$ and unmastered probability $g^*$. It can be reused without inventory constraints and has restoration probability $r^*$. The reference tester is additionally given the reference restoration time, truncated to m. Under both hypotheses this reference time has the same distribution.

Let L be the number of source observations through the first restoration coin success, truncated to m. Draw these coins independently with probability $r^*$ after each source observation. The law of L is

$$w_l=P(L=l)=\begin{cases}r^*(1-r^*)^{l-1},&1\le l<m,\\(1-r^*)^{m-1},&l=m.\end{cases}$$

Use the convention that an empty product is one, including when $r^*=1$. Under the reference null, all source responses have probability $p^*$ of one. Under the reference alternative, the first L responses have probability $g^*$ of one and all remaining responses have probability $p^*$ of one. Conditional on L, the emissions are independent. If C is the count of ones among the first L observations, the two reference laws on $(l,c)$ are

$$P(l,c)=w_l\binom lc(p^*)^c(1-p^*)^{l-c},$$
$$Q(l,c)=w_l\binom lc(g^*)^c(1-g^*)^{l-c},\qquad 0\le c\le l.$$

Use the usual binomial boundary conventions. The order of the first l responses given c is uniformly distributed under either law on events of positive probability. The remaining responses have the same law under both hypotheses, conditional on L. Thus $(L,C)$ is sufficient for the reference binary experiment; one common stochastic kernel reconstructs the full trajectory from these statistics. Zero-probability cells may be omitted.

Define

$$\operatorname{ROC}_{\mathrm{ref}}(u)=\max_{0\le\phi(l,c)\le1:\ \sum P(l,c)\phi(l,c)\le u}\sum Q(l,c)\phi(l,c).$$

The randomized Neyman–Pearson lemma computes this value by sorting the positive-null-mass cells in decreasing $Q/P$ order and randomizing on the boundary if necessary. Full null support of the items implies $0<p^*<1$, hence a reference cell with positive alternative mass has positive null mass.

The candidate bound is

$$\boxed{V^*(\alpha)\le U_{\mathrm{ROC}}(\alpha):=\operatorname{ROC}_{\mathrm{ref}}(\alpha/D).}$$

### 6.2 Binary channel domination

Suppose $p^*>g^*$. For each oriented item define

$$s_i=(a_i-d_i)/(p^*-g^*),\qquad v_i=d_i-s_i g^*.$$

Given a source bit X, generate an oriented output bit Z with probabilities

$$P(Z=1\mid X=0)=v_i,\qquad P(Z=1\mid X=1)=v_i+s_i.$$

These are valid probabilities: $0\le s_i\le1$; $v_i\ge d_i-g^*\ge0$; and $v_i+s_i=a_i+s_i(1-p^*)\le a_i+1-p^*\le1$. The generated output has probability $a_i$ under source mastered law and $d_i$ under source unmastered law. Undo the orientation when required. The kernel does not depend on the hypothesis. If $p^*=g^*$, all oriented item probabilities equal this common value; the kernel can generate the item output directly without using X.

### 6.3 Simulating a real adaptive policy from the reference experiment

First simulate the common pre-onset history and private policy seed using independent randomness; those histories have the same law under the null and the chosen forced onset. If the original policy already terminated, output no timely alarm. Otherwise begin the reference experiment just before the loss onset. Maintain a simulator flag indicating whether simulated restoration has occurred. Initialize the flag to not restored under BOTH hypotheses. Under the null it is only a dummy flag.

While the flag is not restored, the simulated policy chooses its next unused item from its past generated answers and seed. Use the reference source bit at the corresponding time and the item-specific stochastic kernel of Section 6.2. After generating the item response, advance the reference restoration coin. If it succeeds, set the simulator flag to restored. If it fails, independently set that flag to restored with probability

$$(\rho_i-r^*)/(1-r^*)$$

when $r^*<1$. This number is in [0,1] and the combined probability of setting the flag is exactly $\rho_i$. If $r^*=1$, all item restoration probabilities are one and no extra coin is needed. After simulated restoration, generate all future item responses directly with their mastered probabilities. At the final time no restoration coin is needed for the observed experiment. The truncated index L determines all relevant reference coin outcomes before the final observation.

Under the reference null the source is mastered at every time. The dummy flag does not change the emission law: both before and after the dummy restoration the generated probability of a correct answer is $p_i$. Under the reference alternative the simulated flag cannot remain unmastered after reference restoration. While the flag is not restored the reference source has unmastered law, and the generated response has probability $g_i$ of correctness. The transition probability to restored is exactly $\rho_i$, independently of the current generated response conditional on the past and item. Once restored, future emissions have their mastered laws. These observations establish, by conditional induction, the correct simulated joint law under each hypothesis. The policy sees only its generated item responses, never the source observations or the restoration coins. Although the reference experiment reveals L to the kernel, the kernel uses coins causally: no future reference coin or source bit influences an earlier simulated action. Reconstructing the source bit order from $(L,C)$ uses the same conditional kernel under both laws, as above.

This produces a hypothesis-independent stochastic mapping from the reference experiment to the simulated timely-alarm indicator, even when the real policy is adaptive. It respects the real single-use constraint, although the reference channel has no such constraint. Stop the simulation at the first alarm, quit, or the end of the m-probe window. The null probability that this mapping outputs a timely alarm is $a_{\pi,\nu}$ and the alternative probability is $b_{\pi,\nu}$.

By the reference ROC optimization (equivalently, comparison of experiments followed by the Neyman–Pearson lemma),

$$b_{\pi,\nu}\le\operatorname{ROC}_{\mathrm{ref}}(a_{\pi,\nu}).$$

The ROC is nondecreasing. Apply the disjoint-window budget to at least one of the eligible disjoint windows to obtain $\min_\nu b_{\pi,\nu}\le\operatorname{ROC}_{\mathrm{ref}}(\alpha/D)$. Taking the maximum over feasible policies proves the claim. QED (working derivation).

### 6.4 Computational cost and looseness

There are $\sum_{l=1}^m(l+1)=m(m+3)/2$ count cells before removing zero-mass cells. Sorting requires $O(m^2\log m)$ comparisons. Computing probabilities requires additional arithmetic operations; rational bit costs are separate. The reference channel can combine extreme parameters from different items and reveals a latent variable not available to the actual detector. Consequently the bound can be loose. It is not necessarily the actual optimal ROC, and the proof does not construct an attainable policy in the original experiment. It assumes known fixed parameters; an uncertainty box requires a separate robust argument.

## 7. Combined impossibility certificate

Under the assumptions in Section 2, the preceding derivations give

$$\boxed{V^*(\alpha)\le\min\{1,\alpha S^*,U_{\mathrm{coupling}}(\alpha),U_{\mathrm{LR}}(\alpha),U_{\mathrm{ROC}}(\alpha)\}.}$$

The aggregate-evidence bound $\alpha C_{\max}/J$ is useful when the exact slope LP is not solved; since $S^*\le C_{\max}/J$, adding it to the minimum above is redundant when $S^*$ is available. If only a certified upper estimate of $S^*$ is known, use that estimate or the aggregate bound as appropriate. These are simultaneous upper bounds; taking their minimum is valid. Equality with this minimum is not claimed in general.

If a target timely detection probability exceeds any one of these upper bounds, no admissible adaptive or fixed-schedule detector can meet that target under the specified model and false-alarm constraint. If the target lies below the bounds, achievability does not follow; a constructive proof is needed.

## 8. Exact benchmark calculations

### 8.1 Homogeneous twelve-probe bank

Let every item have $p=9/10$, $g=1/5$, $\rho=1/2$, and set $N=K=12$, $m=3$, $\alpha=1/20$. Then $J=10$, $D=4$, and $\alpha/D=1/80$.

The favorable answer is incorrect, with null mass 1/10 and alternative mass 4/5. Hence $z=8$ and $F(x)=4+4x$. The consecutive favorable coefficients are $(148,36,8)$, so $M_3=148$ and $C_{\max}=192$.

Coupling: $1-|p-g|=3/10$. The scalar recurrence gives

$$B_0=1,\quad B_1=3/10,\quad B_2=39/200,\quad B_3=717/4000.$$

Therefore $U_{\mathrm{coupling}}=1-717/4000+1/80=3333/4000=0.83325$. The path cap gives $U_{\mathrm{LR}}=\min(1,148/80)=1$. The aggregate bound gives $\min(1,(1/20)(192/10))=24/25=0.96$.

For the reference ROC, $P(L=1)=1/2$, $P(L=2)=1/4$, $P(L=3)=1/4$. The largest likelihood ratios at the budget 1/80 correspond to $(L,C)=(3,0),(2,0),(3,1)$, followed by $(1,0)$. Their null masses are $1/4000$, $1/400$, $27/4000$, and $1/20$, respectively. Use all of the first three cells and a fraction $3/50$ of the fourth; this consumes exactly $1/80$. Their alternative contributions are $16/125$, $4/25$, $12/125$, and $3/125$. Thus

$$U_{\mathrm{ROC}}=51/125=0.408.$$

In this example the new ROC upper bound improves the coupling certificate by 42.525 percentage points. The existing Phase 11 finite-memory detector achieved approximately 0.274555 worst-onset probability in the reported nominal example. Thus the reported attainable value and the ROC bound bracket the optimal value; neither value is asserted to be the exact optimum at alpha=0.05. The Phase 13 recurrence gives $S^*=19234337489671396/1028920188239325$, and its sufficient equality regime includes alpha=1/1000, not alpha=1/20. Do not extrapolate rare-alarm equality.

### 8.2 Newly reproduced homogeneous recurrence benchmark

The latest user-provided terminal output evaluates $K=5$, $m=2$, $z=3$, $\rho=1/3$. Here $J=4$, $F(x)=1+2x$, and the suffix vector is (7,3). The covering matrix is

$$A=\begin{pmatrix}7&0&0&0\\3&7&0&0\\0&3&7&0\\0&0&3&7\end{pmatrix}.$$

The exact primal and dual vectors are

$$x=(1/7,4/49,37/343,232/2401),$$
$$y=(232/2401,37/343,4/49,1/7).$$

They satisfy $Ax=A^Ty=\boldsymbol1$ (meaning the two separate matrix products equal the all-ones vector) and both have sum $1030/2401$. Thus the covering optimum is $1030/2401$ and the reciprocal slope is

$$S^*=2401/1030.$$

For T1, the normalized dual $\eta=y/(1030/2401)$ supplies an upper slope certificate for full favorable suffix columns. Short columns can be dominated by appending unused probes and moving the alarm to m: the old onsets remain timely, and the old terminal argument 1 is replaced by a value at least one. This uses monotone favorable maps. Thus the normalized dual covers the original suffix LP as well. The corresponding constructive equality for sufficiently small alpha is T2. Since this benchmark specifies z and rho but not the individual null favorable-answer probabilities, it does not by itself specify the implementable false-alarm threshold for the constructive mixture.

## 9. Boundaries, counterexamples and scope restrictions

| Condition | Why it matters |
|---|---|
| Full null support | If p=1 and g=0, a single incorrect answer can reveal loss at zero null risk. A finite normalized likelihood slope need not exist. |
| No information | If every p_i=g_i, the observed laws coincide. The disjoint-window argument gives $V^*(\alpha)\le\alpha/D$; a randomized alarm at times m,2m,...,Dm with probability $\alpha/D$ each attains it because every eligible length-m window contains exactly one such time. |
| Certain restoration | If every rho_i=1, only the onset response contains direct loss evidence. The reference ROC reduces to a single binary observation experiment. |
| No restoration | If every rho_i=0, likelihoods reduce to products. The model becomes persistent change under finite single-use controlled sensing. |
| Response-dependent restoration | The affine map changes to a response-dependent map; maximizing the emission ratio need not maximize every suffix composition. Re-prove rather than reuse the favorable-suffix argument. |
| Repeated items or multiple losses | These change the inventory and/or hidden-state laws. The stated recurrence and compression cannot simply be transferred. |
| Unknown parameters | The nominal upper bounds and equality statements do not establish calibration or uniform performance of a nominal policy under misspecification. |
| Operational study | Synthetic mathematical guarantees do not establish student outcomes, educational benefit, or fidelity of the live quiz to this model. |

## 10. Novelty obligations and closest literature

The following are literature leads already identified during earlier phases, not a new exhaustive search or proof of priority:

- Veeravalli, Fellouris and Moustakides, *Quickest Change Detection With Controlled Sensing*, https://arxiv.org/abs/2310.17223 . Compare persistent-change controlled sensing and asymptotic delay bounds with our finite-window historical loss and endogenous restoration.
- Huang and Veeravalli, *Finite-Horizon Quickest Change Detection Balancing Latency with False Alarm Probability*, https://arxiv.org/abs/2511.12803 . Compare finite-horizon global false-alarm and latency objectives, including treatment of earlier alarms.
- Tartakovsky et al., *Detecting an Intermittent Change of Unknown Duration*, https://arxiv.org/abs/2210.17342 . Compare transient-change objectives and unknown durations.
- Blackwell, *Equivalent Comparisons of Experiments*, https://doi.org/10.1214/aoms/1177729032 . Classical experiment ordering is not our invention.
- Kawase, Makino and Seimi, *Optimal Composition Ordering Problems for Piecewise Linear Functions*, https://doi.org/10.4230/LIPIcs.ISAAC.2016.42 . Compare existing affine composition ordering with inventory recurrences.

Classical coupling, Neyman–Pearson testing, LP duality, Blackwell comparison and finite decision-tree convexification must be credited. The potential model-specific contribution is the inventory-aware restorative recurrences, suffix compression and reference-experiment simulation, and their combined structural implications. The generic existence of a rare-alarm linear regime follows from a more general single-alarm-path mixing argument and should not be advertised as restoration-specific novelty. Record full theorem and page comparisons, possible direct corollaries and counterexamples before asserting originality. Earlier literature review was incomplete, particularly for recent finite-window work.

## 11. Reproduction and independent exercise

Preserve the committed baseline. These WSL commands read or execute the isolated theoretical code and do not deploy anything:

```bash
cd ~/ijcai2027_theory
source .venv-theory/bin/activate
cd theoretical_detection
python -m src.impossibility
python -m src.window_detector
python -m src.suffix_structure
python -m experiments.verify_core_witnesses_independent
python -m unittest discover -s tests -v
```

The previously reported baseline contains 99 regression tests. Running them again is verification of code and finite examples, not proof of all the claims above. The Phase 14 evidence hashes can be rechecked separately with `sha256sum -c SHA256SUMS` from the extended evidence directory.

Independent programming exercise: in a new scratch file, implement the homogeneous scalar coupling recurrence using only `fractions.Fraction`, and enumerate the reference count cells with `math.comb`. Sort the exact likelihood ratios and compute the randomized Neyman–Pearson power at alpha/D. Do not import `src.window_detector` during the implementation. First calculate the example in Section 8.1 manually; compare your own result with $3333/4000$ and $51/125$. Then test rho=0 and rho=1. Explain why the reference bound applies to an adaptive policy, not just a fixed schedule. The exercise is pending, not completed by this document.

## 12. Author reconstruction and human review record

| Proof obligation | Author reconstruction | Human review | Decision |
|---|---|---|---|
| Model and objective, including early alarms | Pending | Pending | Pending |
| Coupling recurrence, inventory monotonicity and stopping | Pending | Pending | Pending |
| Likelihood factorization and path cap | Pending | Pending | Pending |
| Favorable-suffix upper certificate | Pending | Pending | Pending |
| Aggregate-evidence bound | Pending | Pending | Pending |
| Reference garbling, causal restoration and ROC bound | Pending | Pending | Pending |
| Boundary cases and exact numerical calculations | Pending | Pending | Pending |
| Closest prior results and original contribution | Pending | Pending | Pending |

For each obligation, record the author's derivation, exact assumptions, unresolved steps, counterexamples attempted, reviewer name and actual review date, objections, revisions and final keep/revise/drop decision. Do not prefill acceptance or signatures. If a proof cannot be defended, narrow or remove the result.

The original two-step planner guarantee is not established by these universal upper bounds. Supervisor agreement to the revised structural direction, independent specialist review, originality adjudication and clarification of the permitted AI-assisted research workflow remain necessary. Do not submit this AI-generated reference as independently authored work. No changes to the operational study, repository, participant records or VPS are authorized by this document.
