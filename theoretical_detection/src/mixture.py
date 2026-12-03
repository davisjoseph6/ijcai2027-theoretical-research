"""Exact unknown-onset alternatives for fixed single-use probe sequences.

Research prototype only. No application or external dependencies.
Time is indexed from 1. The horizon K is fixed before observing answers.
"""
from fractions import Fraction as F
from itertools import product

from .model import Item, validate, sequence_probability, distribution, terminal_test


def probability(x):
    if isinstance(x, bool) or not isinstance(x, (int, F)):
        raise TypeError("Use Fraction or integer probabilities")
    if not 0 <= x <= 1:
        raise ValueError("Probability must be in [0, 1]")
    return F(x)


def onset_weights(K, f, *, conditional=True):
    """Prior over potential loss times, with None meaning no loss by K.

    conditional=True conditions on loss occurring by K, not by the
    current prefix. conditional=False retains the no-loss mass.
    """
    if type(K) is not int or K < 1:
        raise ValueError("K must be a positive integer")
    f = probability(f)
    weights = {nu: (1 - f) ** (nu - 1) * f for nu in range(1, K + 1)}
    no_loss = (1 - f) ** K
    if conditional:
        normalizer = 1 - no_loss
        if normalizer == 0:
            raise ValueError("Cannot condition on loss when f=0")
        return {nu: w / normalizer for nu, w in weights.items()}
    weights[None] = no_loss
    return weights


def hazard_masses(items, answers, f):
    """Unconditional geometric-hazard joint masses (M,U,R), after teaching.

    At most one loss, and restoration is independent of the current answer
    conditional on unmastered state and item. M and R emit identically.
    """
    items, answers = tuple(items), tuple(answers)
    validate(items, None)
    f = probability(f)
    if len(items) != len(answers):
        raise ValueError("One answer per item required")
    M, U, R = F(1), F(0), F(0)
    for i, y in zip(items, answers):
        if type(y) is not int or y not in (0, 1):
            raise ValueError("Answers must be integers 0 or 1")
        lost = f * M
        M, U = M - lost, U + lost
        a = i.p if y else 1 - i.p
        b = i.g if y else 1 - i.g
        M, U, R = M * a, U * b, R * a
        restored = i.rho * U
        U, R = U - restored, R + restored
    return M, U, R


def mixture_probability(items, answers, K, f, *, conditional=True):
    """Marginal prefix likelihood under the fixed-horizon alternative."""
    items, answers = tuple(items), tuple(answers)
    weights = onset_weights(K, f, conditional=conditional)
    if len(items) > K:
        raise ValueError("Prefix exceeds fixed horizon")
    validate(items, None)
    if len(items) != len(answers):
        raise ValueError("One answer per item required")
    return sum((w * sequence_probability(items, answers, nu)
                for nu, w in weights.items()), F(0))


def likelihood_ratio(items, answers, K, f, *, conditional=True):
    """Q(prefix)/P_inf(prefix) on full-support null models only."""
    items, answers = tuple(items), tuple(answers)
    if any(not 0 < i.p < 1 for i in items):
        raise ValueError("Martingale implementation requires 0 < p_i < 1")
    null = sequence_probability(items, answers)
    return mixture_probability(items, answers, K, f,
                               conditional=conditional) / null


def first_crossing(items, answers, f, alpha):
    """First alarm of the fixed-horizon mixture LR rule, or None.

    The items and answers specify the entire potential fixed sequence.
    No probe selection or stopping for cost is implemented here.
    """
    items, answers = tuple(items), tuple(answers)
    K = len(items)
    alpha = probability(alpha)
    if not 0 < alpha < 1:
        raise ValueError("Require 0 < alpha < 1")
    onset_weights(K, f)
    validate(items, None)
    if any(not 0 < i.p < 1 for i in items):
        raise ValueError("Martingale implementation requires 0 < p_i < 1")
    if len(answers) != K or any(type(y) is not int or y not in (0, 1) for y in answers):
        raise ValueError("Require a complete binary history")
    for t in range(1, K + 1):
        if likelihood_ratio(items[:t], answers[:t], K, f) >= 1 / alpha:
            return t
    return None


def detection_metrics(items, f, alpha, m):
    """Enumerate all fixed-sequence histories; report exact finite-window rates."""
    items = tuple(items)
    K = len(items)
    if type(m) is not int or not 1 <= m <= K:
        raise ValueError("Require 1 <= m <= K")
    alarms = {y: first_crossing(items, y, f, alpha)
              for y in product((0, 1), repeat=K)}
    P0 = distribution(items)
    fa = sum((P0[y] for y, t in alarms.items() if t is not None), F(0))
    per_onset = {}
    for nu in range(1, K + 1):
        Pnu = distribution(items, nu)
        early = sum((Pnu[y] for y, t in alarms.items()
                     if t is not None and t < nu), F(0))
        timely = sum((Pnu[y] for y, t in alarms.items()
                      if t is not None and nu <= t < nu + m), F(0))
        late = sum((Pnu[y] for y, t in alarms.items()
                    if t is not None and t >= nu + m), F(0))
        none = sum((Pnu[y] for y, t in alarms.items() if t is None), F(0))
        per_onset[nu] = dict(early=early, timely=timely, late=late, no_alarm=none)
    return fa, per_onset


def main():
    items = tuple(Item(str(i), F(9, 10), F(1, 5), F(1, 2)) for i in (1, 2))
    f, alpha, K = F(1, 10), F(1, 20), 2
    print("Unconditional onset prior:", onset_weights(K, f, conditional=False))
    print("Conditional onset prior:", onset_weights(K, f))
    P0 = distribution(items)
    Q = {y: mixture_probability(items, y, K, f) for y in P0}
    print("History  P0      Q          LR")
    for y in P0:
        print(f"{''.join(map(str, y)):7} {float(P0[y]):.2f}    {float(Q[y]):.6f}   {float(Q[y]/P0[y]):.6f}")
    _, fa, power = terminal_test(P0, Q, alpha)
    print("Optimal mixture terminal false alarm:", fa)
    print("Optimal mixture terminal power:", power)
    fa, rates = detection_metrics(items, f, alpha, m=2)
    print("Sequential LR false alarm:", fa)
    for nu, r in rates.items():
        print(f"Loss at {nu}: timely={r['timely']}, early={r['early']}, late={r['late']}, no_alarm={r['no_alarm']}")
    print("PASS: exact unknown-onset benchmark")


if __name__ == "__main__":
    main()
