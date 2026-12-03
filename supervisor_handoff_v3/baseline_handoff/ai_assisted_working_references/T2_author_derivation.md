# T2 — Constructive achievability under restorative observations

**Status:** AI-assisted private mathematical working reference; independent author derivation, novelty adjudication and human review remain pending.  
**Date:** 3 December 2026.  
**Theoretical baseline:** `e69f6bc77e151ddefdd3a5dbe2732cafe9246aef`.  
**Companion:** `T1_author_derivation.md`.  
**Scope:** synthetic theory only. No operational quiz, deployment or participant data.

This file provides worked derivations for study and criticism. Despite its requested filename, it is not an independently authored proof or manuscript. Keep the provenance visible. Do not copy these arguments into a submission as the authors' own work. The research team must independently reconstruct and validate the results and obtain clarification of conference eligibility for the AI-assisted research workflow. No human review decisions are implied by this file.

## 1. Research question and candidate contribution

T1 establishes upper bounds on timely detection under a global false-alarm ceiling. T2 asks when an admissible policy attains these bounds, and how to construct and certify such a policy without enumerating all adaptive decision trees.

The central candidate result is an exact favorable-suffix characterization of the small-false-alarm regime, together with a constructive fixed-schedule approximation for general inventories and an exact covering recurrence for monotone suffixes. A separate rolling-count construction provides a sufficient power guarantee for certain qualified inventories at larger false-alarm ceilings. These are distinct policies with distinct hypotheses. None establishes a general performance guarantee for the originally proposed two-step planner.

## 2. Model, notation and assumptions

Use exactly the T1 finite-inventory historical-loss model. The bank is $I=\{1,\ldots,N\}$, with integers

$$1\le m\le K\le N,\qquad J=K-m+1.$$

Every item has known fixed parameters $0<p_i<1$, $0\le g_i,\rho_i\le1$. Under the null $H_\infty$ the state is always mastered. Under $H_\nu$, one forced loss occurs immediately before probe $\nu$, with $1\le\nu\le J$. The response is binary with correctness probability $p_i$ when mastered or restored and $g_i$ when unmastered. After the response the unmastered state restores with probability $\rho_i$, independently of the response conditional on state and item. There are no later losses. Observation and transition laws depend on the past only through state and item.

A common nonanticipating policy uses a private seed independent of the hypothesis and latent draws. Each item may be selected at most once per run. At most K probes may be used. No alarm before the first response; first alarm is absorbing; quitting without alarm is allowed. Set $\tau=\infty$ for no alarm. The fixed class commits to a possibly randomized item order before observation, with arbitrary history-dependent stopping. The adaptive class also permits response-dependent item selection. Fixed policies are a subset of adaptive policies.

For either policy class $\mathcal C$ define

$$a_\pi=P_\infty^\pi(\tau\le K),\qquad b_{\pi,\nu}=P_\nu^\pi(\nu\le\tau<\nu+m),$$
$$V_{\mathcal C}^*(\alpha)=\max_{\pi\in\mathcal C:a_\pi\le\alpha}\min_{1\le\nu\le J}b_{\pi,\nu},\qquad0\le\alpha\le1.$$

Premature alarms, late alarms, quitting and never alarming all fail to detect the loss in time. The objective is unconditional worst-onset timely probability, not conditional power given survival, expected delay, average-run-length control or a learning-gain objective. The maximum exists by the finite deterministic-tree convex hull argument in T1. Full null support implies both values are zero at alpha=0.

## 3. T2a — Exact favorable-suffix policy construction

### 3.1 Likelihood and column definitions

Let $P_i(y)$ and $G_i(y)$ denote the mastered and unmastered Bernoulli response masses. For each item define

$$\ell_i(y)=G_i(y)/P_i(y),\qquad z_i=\max_{y\in\{0,1\}}\ell_i(y),$$
$$F_i(x)=z_i[\rho_i+(1-\rho_i)x].$$

Choose one maximizing response $y_i^*$, and set $q_i=P_i(y_i^*)>0$. If both responses maximize the ratio, choose one with the largest null mass. This tie choice affects the sufficient feasibility threshold, but not the slope column. Since the null expectation of $\ell_i$ equals one, $z_i\ge1$. Every $F_i$ is nondecreasing on the nonnegative reals and $F_i(1)=z_i\ge1$.

For alarm time $t\in\{1,\ldots,K\}$ and ordered distinct suffix $s$ of length $\min(t,m)$, write $c=(t,s)$. The vector $R_c$ has J components. For onset $\nu$, its component is zero unless $\nu\le t<\nu+m$. Otherwise it is the composition of favorable maps corresponding to probe positions $\nu,\ldots,t$, evaluated at 1. The onset-compatible part of the path always lies in s.

By T1's restoration-time expansion, the actual likelihood ratio for a path is obtained by composing maps with $\ell_i(y)$ rather than $z_i$. Each map is nonnegative and nondecreasing; replacing each likelihood factor by its maximum dominates the ratio for every compatible onset at once. This uses the response-independent restoration hazard. Conditioning on the full common policy seed justifies the path-law calculation even for adaptive choices.

The normalized column problem is

$$S^*=\max_{w\ge0,\ \sum_c w_c=1}\min_\nu\sum_c w_cR_{c,\nu}.$$

Its dual is

$$S^*=\min_{\eta\ge0,\ \sum_\nu\eta_\nu=1}\max_c\eta^T R_c.$$

The finite LP has an attained optimum. Every row has some positive column entry, so a mixture covering all rows has strictly positive value. The full-support assumption and finiteness ensure a finite slope. T1 proves $V_{\mathrm{adaptive}}^*(\alpha)\le\min(1,\alpha S^*)$ for every alpha.

### 3.2 Lemma: an implementable policy for each column

For c=(t,s), first choose $t-|s|$ distinct filler probes outside s and then administer s in its specified order. Such filler probes exist because $N\ge K\ge t$. Ignore filler responses. Raise an alarm at t if and only if every response in s equals its chosen favorable response. Otherwise quit without alarm. Do not alarm at other times. It is also possible to quit as soon as a required favorable response fails, without changing the alarm event. This is a fixed-schedule policy.

Define

$$Q_c=\prod_{i\in s}q_i.$$

Under the null its alarm mass is exactly $Q_c$: each scheduled response has the mastered law and the unconstrained filler histories sum to one. Under a compatible onset, the pre-onset constrained responses retain their null masses. The likelihood ratio from onset through the alarm is the corresponding favorable composition, by the T1 likelihood identity. Thus its timely alternative mass is exactly $Q_c R_{c,\nu}$. For an incompatible onset it is zero by the event definition, not necessarily because the total alarm mass is zero.

Therefore this single column is realizable with vector $(Q_c,Q_cR_c)$. No observed response is forced by the experimenter; the alarm occurs only on the favorable event. No item is reused within a run.

### 3.3 Theorem: equality in an explicit low-alpha interval

Let $w^*$ be any optimal column allocation. Define

$$A_* = \left(\sum_c\frac{w_c^*}{Q_c}\right)^{-1}>0.$$

For $0\le\alpha\le A_*$ choose column policy c at the root with probability

$$\lambda_c=\alpha w_c^*/Q_c,$$

and choose never-alarm with probability $1-\sum_c\lambda_c$. The latter is nonnegative precisely within the stated sufficient interval. Because the choice precedes observations and does not depend on the unknown onset, this is a common randomized fixed-schedule policy.

Its false-alarm probability is

$$a_\pi=\sum_c\lambda_c Q_c=\alpha\sum_cw_c^*=\alpha.$$

For each eligible onset,

$$b_{\pi,\nu}=\sum_c\lambda_cQ_cR_{c,\nu}=\alpha\sum_cw_c^*R_{c,\nu}.$$

Taking minima gives $\min_\nu b_{\pi,\nu}=\alpha S^*$. Hence the following chain closes:

$$\alpha S^*\le V_{\mathrm{fixed}}^*(\alpha)\le V_{\mathrm{adaptive}}^*(\alpha)\le\alpha S^*.$$

Thus

$$\boxed{V_{\mathrm{fixed}}^*(\alpha)=V_{\mathrm{adaptive}}^*(\alpha)=\alpha S^*\quad(0\le\alpha\le A_*).}$$

At alpha=0 the never-alarm policy suffices. The construction automatically gives $A_*S^*\le1$ because its timely power is a probability. A simpler sufficient threshold is the minimum $Q_c$ over the positive-weight columns, since a weighted harmonic mean is at least the minimum.

### 3.4 What this theorem does not prove

The sufficient threshold depends on the chosen optimal allocation and actual null event probabilities. It need not be the maximal threshold; other mixtures or multi-alarm-leaf trees may attain the slope further. For fixed $w^*$, if alpha exceeds $A_*$ the displayed mixing weights sum to more than one, so this construction fails. That is not evidence that every policy fails to attain the slope there. Phase 9 addresses maximal endpoints separately; T3 treats strict endpoint separation. The rare-alarm equality argument using all complete paths extends to much more general finite controlled experiments. The restoration-specific candidate contribution is the favorable-suffix compression and consequences, not the abstract mixing argument.

## 4. T2b — Uniform fixed-schedule approximation for heterogeneous banks

For full ordered distinct suffix $s=(i_1,\ldots,i_m)$ set

$$c_d(s)=F_{i_d}\circ\cdots\circ F_{i_m}(1),\qquad C(s)=\sum_{d=1}^m c_d(s),$$
$$C_{\max}=\max_s C(s).$$

The coefficient index d runs from earliest to latest onset within a suffix. Every coefficient is at least one, but they need not be nonincreasing in a heterogeneous bank. Choose an exact maximizing suffix s. T1 gives $S^*\le C_{\max}/J$ by summing the timely ratios of any alarm path and then averaging over the J onsets.

For each t=1,...,K, construct a fixed schedule as in Section 3, with the last $\min(t,m)$ items of s as its final suffix at time t. Distinct filler items precede it when needed. Let $Q_t$ be its favorable null mass. For any compatible onset $\nu$, the ratio for its alarm event is $c_{m-(t-\nu)}(s)$; for other onsets the timely mass is zero. In particular at t=nu the ratio is $c_m$, and at t=nu+m-1 it is $c_1$.

Define

$$A_0=\frac{K}{\sum_{t=1}^K Q_t^{-1}}.$$

At $0\le\alpha\le A_0$ mix the K strategies with probabilities $\alpha/(K Q_t)$, reserving any leftover weight for never alarming. These probabilities sum to at most one. Every chosen strategy contributes null alarm mass alpha/K. Hence total risk equals alpha.

For a fixed eligible onset there are exactly m timely alarm times in the horizon: $\nu,\ldots,\nu+m-1$. Their coefficients cover all m terms in C(s) once, irrespective of nu. Therefore

$$b_{\pi,\nu}=\frac{\alpha}{K}\sum_{t=\nu}^{\nu+m-1} c_{m-(t-\nu)}(s)=\frac{\alpha C_{\max}}{K}.$$

All rows are equal. Combining with T1 yields the slope sandwich

$$\boxed{\frac{C_{\max}}{K}\le S^*\le\frac{C_{\max}}{J}.}$$

For positive alpha within the feasible interval, the uniform policy has positive power and

$$\boxed{\frac{\min_\nu b_{\pi,\nu}}{V_{\mathrm{adaptive}}^*(\alpha)}\ge\frac{J}{K}=1-\frac{m-1}{K}.}$$

At alpha=0 the ratio is not defined; both values are zero. Since $Q_t$ is at least the full suffix null mass, $A_0\ge\prod_{i\in s}q_i$. For fixed m the relative guarantee approaches one as K grows. This does not imply good absolute detection, a nonvanishing feasible alpha as m grows, or a practical guarantee at alpha=0.05. It does not require the exact recurrence's monotonicity assumption.

If a nonmaximizing suffix s is used and a certified $U\ge C_{\max}$ is available, the justified ratio is $JC(s)/(KU)$. Do not claim J/K for an arbitrary heuristic suffix. Exact maximization may require up to $N!/(N-m)!$ candidate sequences. Polynomial complexity for fixed m must not be confused with polynomial complexity for variable m.

## 5. T2c — Exact monotone-suffix covering recurrence

### 5.1 Reduction to full suffixes

A short column at t<m can be dominated by appending m-t unused items and alarming at m. For every previously compatible onset, the new alarm is still timely (nu>=1, m<nu+m, nu<=t<m). The old terminal argument 1 is replaced by a composition of favorable maps applied to 1, which is at least 1; the preceding maps are nondecreasing. Newly compatible rows are nonnegative. Thus the full column dominates the short one. This is a dominance of normalized ratios, not of unconditional alarm probabilities. It may change the sufficient threshold because the favorable null mass becomes smaller. It is valid without the additional coefficient-monotonicity assumption.

Every full suffix s is available for any alarm time t=m,...,K, since there are enough distinct filler probes. Write j=t-m+1. The resulting column A_{j,s} has entry $c_{d+1}(s)$ in row $j+d$ for $0\le d<\min(m,J-j+1)$ and zero elsewhere. Coefficients beyond row J are truncated.

The covering LP is

$$Z^*=\min_{x\ge0}\sum_{j,s}x_{j,s}\quad\text{subject to }Ax\ge\boldsymbol1.$$

Its dual is

$$\max_{y\ge0}\sum_{j=1}^J y_j\quad\text{subject to }A^Ty\le\boldsymbol1.$$

Scaling an optimal slope allocation by $1/S^*$ yields feasible covering mass $1/S^*$. Conversely dividing any feasible covering allocation by its positive total mass gives a probability allocation whose minimum row value is at least the reciprocal mass. These two inequalities establish $Z^*=1/S^*$.

### 5.2 Additional structural hypothesis

Assume every full suffix satisfies

$$c_1(s)\ge c_2(s)\ge\cdots\ge c_m(s).$$

One sufficient condition is $z_i(1-\rho_i)\ge1$ for every item. Indeed for $x\ge1$,

$$F_i(x)-x=z_i\rho_i+[z_i(1-\rho_i)-1]x\ge0.$$

Thus applying an earlier map cannot decrease a later coefficient. A second sufficient case is a common likelihood map F across all items: its iterates starting from 1 are nondecreasing, since F(1)>=1 and F is nondecreasing. This includes homogeneous banks with arbitrary restoration probability. These are sufficient conditions, not necessary. Merely requiring $p_i\ge g_i$ does not suffice.

### 5.3 Backward recurrence: dual certificate

For j=J,...,1 define

$$y_j=\min_s\frac{1-\sum_{d=1}^{\min(m-1,J-j)}c_{d+1}(s)y_{j+d}}{c_1(s)}.$$

Select any minimizing suffix $s_j$. The denominator is positive. At the final row the sum is empty, hence $y_J>0$. Suppose later y values are nonnegative and all later column constraints hold. For any s the future weighted sum in this numerator is bounded by the column constraint for the same suffix starting at j+1: coefficient $c_{d+1}(s)\le c_d(s)$ and every y is nonnegative; that column may also contain an extra nonnegative term. Thus the numerator is nonnegative. Taking its minimum over suffixes preserves nonnegativity and enforces every column constraint starting at j. In addition the minimizing column $A_{j,s_j}$ is tight. Backward induction proves dual feasibility and tightness for each chosen column.

### 5.4 Forward recurrence: primal certificate

Only use column $A_{j,s_j}$ at each j, setting all other covering variables to zero. For j=1,...,J define

$$x_j=\frac{1-\sum_{d=1}^{\min(m-1,j-1)} x_{j-d}c_{d+1}(s_{j-d})}{c_1(s_j)}.$$

At j=1 no prior column contributes. At a later row j, the inherited coverage from previously selected columns cannot exceed the preceding row's total coverage of one: every surviving coefficient has weakly decreased, and expired columns disappear. With nonnegative earlier x this implies the numerator is nonnegative. The new column fills the deficit exactly. Induction proves $x\ge0$ and $Ax=\boldsymbol1$ (using the expanded vector over selected columns).

### 5.5 Optimality and realization

For arbitrary feasible x and y, weak duality follows directly:

$$\boldsymbol1^Ty\le y^TAx=x^TA^Ty\le\boldsymbol1^Tx.$$

For the recurrences, every row is tight and every used column is dual-tight. Thus both inequalities are equalities, implying $\sum_jx_j=\sum_jy_j=Z^*$. It follows that

$$\boxed{S^*=\left(\sum_{j=1}^J y_j\right)^{-1}.}$$

Normalize the chosen x by Z* to form the slope allocation $w_j=x_j/Z^*$. Normalize y by Z* for the probability-vector dual. At time t=j+m-1, select the fixed suffix strategy with probability $\alpha w_j/Q_j$, where $Q_j$ is its full favorable null mass. Section 3 proves equality of the original fixed and adaptive values for

$$0\le\alpha\le\left(\sum_{j=1}^J w_j/Q_j\right)^{-1}.$$

All onsets have equal power under this recurrence's chosen allocation. The threshold is sufficient, not necessarily maximal. Short-column domination did not assert preservation of the feasibility threshold from a short-column solution.

### 5.6 Algorithm and complexity

Pseudocode, with exact rational arithmetic:

```text
Enumerate distinct full suffix types and compute coefficient vectors
Reject recurrence if any vector violates monotonicity
For j from J down to 1:
    compute all residual ratios using already computed y
    select the smallest ratio and remember its suffix
For j from 1 up to J:
    fill uncovered row mass using the remembered suffix
Check every row constraint, every column constraint, and equal objectives
Normalize and compute the sufficient root-mixture threshold
```

If P is the number of enumerated suffix types, coefficient calculation costs O(Pm) arithmetic operations after enumeration. The backward pass and full certificate checking cost O(JPm); the forward pass costs O(Jm). Storage O(Pm+Jm) is a valid upper bound. P can be combinatorial. In the equal-map case a single coefficient vector suffices for the slope. Selecting a representative suffix with largest product of favorable null masses uses the m largest q values; sorting is O(N log N). The recurrence itself costs O(Jm) arithmetic operations, excluding rational bit costs. The independent homogeneous verifier builds a full matrix for pedagogical checking and can use quadratic storage in J. Do not conflate that verifier with the recurrence's storage bound.

## 6. T2d — A qualified-inventory rolling-count construction

This section gives a deliberately simple analytical scan guarantee, distinct from the optimal rare-alarm policies above. It is a working derivation using the same principles as the earlier Phase 4 qualified-bank scan. It is not a claim that the exact implementation selects this specific threshold or obtains the same numerical bound.

For all allowed items assume known constants

$$0\le q_{\min}\le q_{\max}<u_{\min}\le1,\qquad 0\le r_{\max}\le1,$$

with mastered wrong-answer probabilities $1-p_i\in[q_{\min},q_{\max}]$, unmastered wrong probabilities $1-g_i\ge u_{\min}$ and restoration probabilities $\rho_i\le r_{\max}$. Choose integers $1\le h\le\ell\le m$. Administer distinct items, using a fixed order or a predictable selection policy restricted to qualified items throughout K. Do not quit except at alarm or horizon. Alarm at the first full rolling window of length ell with at least h wrong answers.

### 6.1 False-alarm certificate

Under the null the conditional wrong-answer probability is at most q_max for every history and chosen item. Independent uniform draws can couple its wrong indicator at each time below an iid Bernoulli(q_max) indicator. Use an arbitrary predictable distinct-probe padding after stopping to define a full K-response sequence, without changing the original alarm event. By union bound over full windows,

$$A=\min\left(1,(K-\ell+1)\sum_{k=h}^{\ell}\binom{\ell}{k}q_{\max}^k(1-q_{\max})^{\ell-k}\right)$$

bounds the global false-alarm probability. Overlapping windows need not be independent. A sharper exact crossing computation on the iid dominating sequence is possible, but is not necessary for this certificate.

### 6.2 Timely detection lower certificate

At onset nu, conditional on no previous alarm, the state is forced unmastered. Over the next ell probes couple the real process to a reference process starting unmastered with wrong-answer probability u_min when unmastered and q_min after restoration, and post-response restoration hazard r_max. Use common independent uniform draws for response and restoration. Whenever the reference remains unmastered, the real process also remains unmastered: the actual hazard is no larger. When reference is restored, the actual wrong-answer probability is at least q_min in either state. Thus at every step the reference wrong indicator is at most the real one. This argument holds conditionally on any pre-onset history, as long as all selected items qualify and the future padded policy is defined.

Compute $B=P(\text{reference wrong count in ell probes}\ge h)$ by a two-state count recursion. Initialize mass one at count zero in state U. For each count and state, multiply by that state's wrong/correct probabilities, increment the count on a wrong response, and then split U mass between U and restored M with probabilities 1-r_max and r_max. Mastered mass stays mastered. Sum both states at counts at least h after ell observations. This recursion is exact for rational parameters and uses O(ell^2) arithmetic operations with rolling O(ell) storage.

The probability of no alarm before nu is at least 1-A, because the two laws coincide before onset. Conditional on survival, if the reference count reaches h over the ell-probe block, then the real policy must have alarmed by the end of the block (or already alarmed since onset). Its alarm is timely because $\ell\le m$ and the block lies within K. Consequently

$$\boxed{a_\pi\le A,\qquad\min_\nu b_{\pi,\nu}\ge(1-A)B.}$$

If A<=alpha this is a feasible constructive guarantee. It remains valid for uncertain fixed parameters if all items obey the same envelope. A failure to find qualified scan parameters does not prove impossibility. The power bound is not exact global optimality. No comparison to the original two-step planner is implied.

## 7. Exact examples and numerical interpretation

### 7.1 Latest homogeneous recurrence instance with explicit emission probabilities

Your terminal benchmark specified K=5, m=2, z=3 and rho=1/3. It gave $J=4$, $F(x)=1+2x$, coefficients (7,3), and

$$x=(343,196,259,232)/2401,\qquad y=(232,259,196,343)/2401.$$

Both objectives equal $1030/2401$ and the slope is $2401/1030$. To realize this example physically in the mathematical model we must choose actual emissions. One compatible choice, made here for illustration (not an empirically estimated bank), is five distinct items with p=4/5, g=2/5, rho=1/3. Then incorrect is favorable with ratio (3/5)/(1/5)=3, and its null mass q=1/5. Every full favorable suffix has null mass 1/25.

The normalized weights at alarm times t=2,3,4,5 are $(343,196,259,232)/1030$. Therefore the recurrence mixture has sufficient threshold $A_*=1/25$. At alpha=1/25 the root probabilities are exactly the normalized weights, with no remaining never-alarm component. Under each onset the timely probability equals

$$\alpha S^*=2401/25750\approx0.0932427184.$$

For the uniform policy, $Q_1=1/5$ and $Q_2=\cdots=Q_5=1/25$. Thus $A_0=5/(5+100)=1/21$, and $C_{\max}=10$. At alpha=1/25 it attains 2/25=0.08. The relative power is $2060/2401\approx0.857976$, exceeding the guaranteed J/K=4/5. Note that A_0>A_* here; this does not prove the uniform policy is optimal up to A_0 or that the exact recurrence's threshold is maximal.

### 7.2 Twelve-probe moderate-restoration example from T1

For p=9/10, g=1/5, rho=1/2, K=12, m=3, we have q=1/10, z=8, coefficients (148,36,8), C_max=192, J=10. The uniform policy attains $16\alpha$ through $A_0=12/(10+100+10\cdot1000)=2/1685$. The exact recurrence slope is $19234337489671396/1028920188239325$ and the sufficient threshold from full suffixes is 1/1000. At alpha=1/1000, the optimum is approximately 0.0186937118 while the uniform policy attains 0.016. The ratio is about 85.59% (guaranteed at least 83.33%). These small absolute probabilities cannot justify claiming high power in a classroom.

At alpha=1/20, the rare-alarm mixture is no longer certified. The earlier finite-memory detector achieved approximately 0.274555 and T1's ROC bound is 0.408 for the same nominal bank. These form a bracket, not an exact optimum. The existing detector lost to the strongest evaluated baseline in 58 of 70 evaluations, including shared controls. Retain this negative result.

### 7.3 Qualified scan illustration

Take twelve distinct probes with p=97/100, g=1/10, rho=1/50, K=12 and m=5. Use ell=5, h=3, q_min=q_max=3/100, u_min=9/10, r_max=1/50. The union-bound false-alarm certificate is $A=1289979/625000000=0.0020639664$. The exact reference count tail is approximately 0.94810774819392. Therefore the scan is feasible at the 5% ceiling, and the conservative power guarantee $(1-A)B$ is approximately 0.946150885658068. This example was checked using a standalone exact rational count calculation. It is a simple illustrative certificate, not a reported output of `src.achievability` or a claim that these parameters describe actual learners. A stronger exact null scan calculation or alternate parameters may yield other guarantees.

## 8. Boundary cases and limitations

- If z=1 for all items, there is no response-law information about loss. The slope can still be positive because randomized alarm timing can succeed by chance; it does not demonstrate learning-state inference.
- If m=1, restoration after the only timely response cannot affect that response. The covering problem has no overlap, with slope equal to the best single-item favorable likelihood ratio divided by K.
- If rho=1 in a homogeneous bank, all full coefficients equal z. The covering optimum is $\lfloor K/m\rfloor/z$: onset rows 1,1+m,... up to J give a matching disjoint-row lower bound; columns beginning at those rows cover every row with weight 1/z. Thus slope is $z/\lfloor K/m\rfloor$.
- Nonmonotone heterogeneous example: an uninformative first item with p=g=1/2 and rho=1 followed by an item with p=.9, g=.2 and rho=0 has coefficients (1,8). The specialized recurrence must not be applied. General suffix LP and the aggregate sandwich remain available.
- If an incorrect response is impossible under the null but possible after loss, positive power at alpha=0 can occur; finite normalized slope analysis needs full null support.
- If restoration depends on the answer, maximizing ell_i need not maximize the whole affine map for each terminal value. The favorable response dominance requires a new proof.
- Repeated loss, repeated item use, correlated parameter uncertainty and hidden-state models outside the stated assumptions are not covered by the theorem as written.
- The synthetic results do not prove empirical learning gains or support deploying a changed quiz policy. Fixed-schedule mixtures, scan policies and the originally proposed two-step planner are different constructions.

## 9. Novelty obligations and manuscript positioning

Retain the model-specific suffix compression, explicit policy construction, structural covering recurrence and quantitative approximation result as candidates for further review. Do not label generic LP duality, randomized tests, affine recurrences or the existence of an initial linear segment as new mathematical machinery. Compare the exact assumptions and conclusions against the sources in `literature/PHASE12_novelty_audit.md`, including controlled sensing, fixed-horizon active hypothesis testing, finite-window transient detection, and structured covering LPs. Specific leads include Kawase, Makino and Seimi (2016), DOI 10.4230/LIPIcs.ISAAC.2016.42; Hoffman, Kolen and Sakarovitch (1985), DOI 10.1137/0606070; and the nonnegative box-greedy matrix literature. These are leads for full-text theorem-level review, not new verified novelty adjudication in this document.

For the supervisor, emphasize the exact question, policy class, risk criterion, theorem assumptions, and whether the stated guarantee covers the originally proposed policy. Obtain explicit agreement if replacing the original two-step planner guarantee with the revised structural-theorem paper. The one-page claim is not automatically fulfilled by this collection of results.

## 10. Computational reproduction and independent exercise

From the isolated theory worktree (WSL, not VPS):

```bash
cd ~/ijcai2027_theory
source .venv-theory/bin/activate
cd theoretical_detection
python -m src.low_alpha
python -m src.suffix_structure
python -m src.achievability
python -m unittest discover -s tests -v
```

The existing regression suite should report 99 tests. These commands exercise existing modules, not newly generated source. Preserve actual output; if a module's CLI differs, inspect that module rather than treating an assumed output as evidence. Run the existing independent-implementation path verifier as needed. Do not overwrite any existing experimental directories.

Independent programming exercise: in `~/ijcai2027_independent_proofs`, implement a small exact enumerator using only `fractions.Fraction` and the standard library. Use five distinct probes with the explicit parameters in Section 7.1. Enumerate binary response paths for each root schedule, marginalize the first restoration time, and calculate the alarm mass and all four timely probabilities under the proposed mixture. Do not import the provided model or oracle while constructing this scratch program. First calculate the probability of one component by hand; then verify the exact total risk and equal row powers. Record your code, commands and reasoning. A copied reference is not an independent implementation. No additional code is supplied for this exercise so that you can reconstruct it yourself.

## 11. Author reconstruction and human review record

All fields below are pending. Enter actual author reasoning, reviewer objections, dates and resolutions. Do not complete these fields by copying the worked references or declaring a PASS based on software tests.

| Obligation | Author reconstruction | Supervisor review | Second human review | Decision |
|---|---|---|---|---|
| Column realization, including filler responses | Pending | Pending | Pending | Pending |
| Exact low-alpha mixture and threshold | Pending | Pending | Pending | Pending |
| Uniform power and approximation | Pending | Pending | Pending | Pending |
| Short-column domination and covering equivalence | Pending | Pending | Pending | Pending |
| Backward and forward recurrence feasibility | Pending | Pending | Pending | Pending |
| Weak duality and exact attainment | Pending | Pending | Pending | Pending |
| Qualified scan coupling and survival | Pending | Pending | Pending | Pending |
| Counterexamples, complexity and scope | Pending | Pending | Pending | Pending |
| Closest prior theorems and originality | Pending | Pending | Pending | Pending |

Author's own derivation location: pending. Independent program and outputs: pending. Closest theorem numbers and page references: pending. Objections and corrections: pending. Revised scope approved by supervisor: pending. Conference AI-use clarification: pending.

Official main-track CFP checked 3 December 2026: https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/ . The retrieved call restricts LLM manuscript assistance to polishing author-written text, with a specific provision for labeled methodology or experimental-analysis material. The general AI policy link could not be retrieved during this check. Seek written clarification at pcchair@2027.ijcai.org about AI-assisted mathematical results and research code; do not assume eligibility. Keep this AI-assisted file private and out of the submission. Abstract deadline 4 January 2027; full paper including appendix deadline 11 January 2027, both 23:59 AoE.

**Current decision:** computational evidence supports the candidate results under the model. Independent derivation, novelty, revised scope and human proof review remain unfinished. No changes to the production application, VPS, participant data, or reviewer links are made or authorized here.
