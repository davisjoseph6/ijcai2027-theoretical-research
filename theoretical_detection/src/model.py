
"""Exact fixed-sequence model of historical mastery loss.

Synthetic theoretical research only.
No quiz or network dependencies.
"""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product


@dataclass(frozen=True)
class Item:
    item_id: str
    p: F    # P(correct | mastered)
    g: F    # P(correct | unmastered)
    rho: F  # P(restoration | unmastered after answer)

    def __post_init__(self):
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise ValueError("An item must have a nonempty ID")

        for name in ("p", "g", "rho"):
            value = getattr(self, name)

            if isinstance(value, bool) or not isinstance(value, (int, F)):
                raise TypeError("Use Fraction or integer probabilities")

            if not 0 <= value <= 1:
                raise ValueError(f"{name} must be in [0, 1]")


def validate(items, nu):
    if len({item.item_id for item in items}) != len(items):
        raise ValueError("Single-use items cannot be reused")

    if nu is not None and (type(nu) is not int or nu < 1):
        raise ValueError("nu must be None or a positive integer")


def sequence_probability(items, answers, nu=None):
    """P(answers | fixed items, loss just before probe nu).

    nu=None means no loss.
    Indices start at 1.
    nu beyond the observed prefix means loss has not
    occurred in that prefix.

    0 = wrong, 1 = correct.
    At most one loss is allowed.
    """

    items, answers = tuple(items), tuple(answers)
    validate(items, nu)

    if len(items) != len(answers):
        raise ValueError("One answer per item is required")

    # Unnormalized joint masses of state and observed history.
    M, U, R = F(1), F(0), F(0)

    for t, (item, y) in enumerate(zip(items, answers), start=1):

        if type(y) is not int or y not in (0, 1):
            raise ValueError("Answers must be integers 0 or 1")

        # 1. Forced forgetting before observation at nu.
        if t == nu:
            M, U = F(0), U + M

        # 2. Multiply by observation likelihood.
        mastered = item.p if y == 1 else 1 - item.p
        unmastered = item.g if y == 1 else 1 - item.g

        M *= mastered
        U *= unmastered
        R *= mastered

        # 3. Restoration occurs AFTER observation.
        restored = U * item.rho

        U -= restored
        R += restored

    return M + U + R


def distribution(items, nu=None):
    items = tuple(items)
    validate(items, nu)

    return {
        answers: sequence_probability(items, answers, nu)
        for answers in product((0, 1), repeat=len(items))
    }


def total_variation(P, Q):
    support = P.keys() | Q.keys()

    return sum(
        (
            abs(P.get(x, F(0)) - Q.get(x, F(0)))
            for x in support
        ),
        F(0)
    ) / 2


def terminal_test(P0, P1, alpha):
    """Exact randomized Neyman-Pearson terminal test.

    Returns alarm probabilities by history,
    false-alarm probability and detection probability.

    P0 and P1 must be valid distributions
    on a common sample space.
    """

    if isinstance(alpha, bool) or not isinstance(alpha, (int, F)):
        raise TypeError("Use a rational alpha")

    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be in [0, 1]")

    support = P0.keys() | P1.keys()

    a = {x: P0.get(x, F(0)) for x in support}
    b = {x: P1.get(x, F(0)) for x in support}

    for dist in (a, b):
        if any(
            isinstance(v, bool)
            or not isinstance(v, (int, F))
            or v < 0
            for v in dist.values()
        ) or sum(dist.values()) != 1:
            raise ValueError(
                "Expected normalized rational distributions"
            )

    rule = dict.fromkeys(support, F(0))
    remaining = F(alpha)

    for x in support:
        if a[x] == 0 and b[x] > 0:
            rule[x] = F(1)

    ranked = sorted(
        (x for x in support if a[x] > 0 and b[x] > 0),
        key=lambda x: (-F(b[x]) / F(a[x]), x)
    )

    for x in ranked:
        rate = min(F(1), remaining / a[x])
        rule[x] = rate
        remaining -= rate * a[x]

    false_alarm = sum(
        (a[x] * rule[x] for x in support),
        F(0)
    )

    power = sum(
        (b[x] * rule[x] for x in support),
        F(0)
    )

    return rule, false_alarm, power


def main():
    items = [
        Item(str(i), F("0.9"), F("0.2"), F("0.5"))
        for i in (1, 2)
    ]

    P0 = distribution(items)
    P1 = distribution(items, nu=1)

    assert list(P0.values()) == [
        F("0.01"), F("0.09"), F("0.09"), F("0.81")
    ]

    assert list(P1.values()) == [
        F("0.36"), F("0.44"), F("0.09"), F("0.11")
    ]

    for nu in (None, 1, 2, 3):
        assert sum(distribution(items, nu).values()) == 1

    assert distribution(items, nu=3) == P0

    identical = [
        Item("a", F(1, 2), F(1, 2), F(1, 3)),
        Item("b", F(1, 2), F(1, 2), F(2, 3))
    ]

    assert (
        distribution(identical)
        == distribution(identical, nu=1)
    )

    restored = [
        Item("a", F(9, 10), F(1, 5), F(1)),
        items[1]
    ]

    for y in (0, 1):
        for z in (0, 1):
            assert (
                sequence_probability(restored, (y, z), 1)
                ==
                sequence_probability(restored[:1], (y,), 1)
                * sequence_probability(restored[1:], (z,))
            )

    try:
        distribution([items[0], items[0]])
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate item was accepted")

    tv = total_variation(P0, P1)
    error = (1 - tv) / 2

    rule, fa, power = terminal_test(P0, P1, F(1, 20))

    assert (tv, error, fa, power) == (
        F(7, 10), F(3, 20), F(1, 20), F(5, 9)
    )

    assert rule[(0, 0)] == 1
    assert rule[(0, 1)] == F(4, 9)

    print("History  P0      P1      Alarm probability")

    for y in P0:
        print(
            f"{''.join(map(str, y)):7} "
            f"{float(P0[y]):.2f}    "
            f"{float(P1[y]):.2f}    {rule[y]}"
        )

    print("Total variation:", tv)
    print("Equal-prior optimal error:", error)
    print("False alarm:", fa)
    print("Detection probability:", power)
    print("Miss probability:", 1 - power)

    print("PASS: exact model benchmark and invariants")


if __name__ == "__main__":
    main()
