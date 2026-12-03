"""AI-assisted reference: exact homogeneous suffix covering recurrence.

Standalone synthetic theory exercise. No operational quiz dependencies.
"""

from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def suffix_coefficients(m, z, rho):
    """Return (c_1, ..., c_m), earliest to latest onset."""

    if type(m) is not int or m < 1:
        raise ValueError("m must be a positive integer")

    if any(type(v) not in (int, F) for v in (z, rho)):
        raise TypeError("Use integer or Fraction parameters")

    z, rho = F(z), F(rho)

    if z < 1 or not 0 <= rho <= 1:
        raise ValueError("Require z >= 1 and 0 <= rho <= 1")

    value = F(1)
    coefficients = []

    for _ in range(m):
        value = z * (rho + (1 - rho) * value)
        coefficients.append(value)

    return tuple(reversed(coefficients))


def primal_vector(J, c):
    """Forward covering recurrence."""

    x = [F(0)] * J

    for j in range(J):

        inherited = sum(
            (c[d] * x[j - d]
             for d in range(1, min(len(c) - 1, j) + 1)),
            F(0),
        )

        x[j] = (1 - inherited) / c[0]

    return tuple(x)


def dual_vector(J, c):
    """Backward covering recurrence."""

    y = [F(0)] * J

    for j in range(J - 1, -1, -1):

        future = sum(
            (c[d] * y[j + d]
             for d in range(
                 1, min(len(c) - 1, J - 1 - j) + 1
             )),
            F(0),
        )

        y[j] = (1 - future) / c[0]

    return tuple(y)


def verify_certificate(K, c, x, y):
    """Build the covering matrix independently of the recurrences."""

    J = K - len(c) + 1

    require(
        len(x) == len(y) == J,
        "Incorrect vector lengths"
    )

    require(
        all(v >= 0 for v in x),
        "Negative primal weight"
    )

    require(
        all(v >= 0 for v in y),
        "Negative dual weight"
    )

    # Construct the covering matrix A.

    A = tuple(
        tuple(
            c[i - j] if 0 <= i - j < len(c) else F(0)
            for j in range(J)
        )
        for i in range(J)
    )

    # Compute A*x.

    coverage = tuple(
        sum(
            (A[i][j] * x[j] for j in range(J)),
            F(0)
        )
        for i in range(J)
    )

    # Compute transpose(A)*y.

    prices = tuple(
        sum(
            (A[i][j] * y[i] for i in range(J)),
            F(0)
        )
        for j in range(J)
    )

    # Verify primal and dual feasibility.

    require(
        all(v >= 1 for v in coverage),
        "Primal infeasible"
    )

    require(
        all(v <= 1 for v in prices),
        "Dual infeasible"
    )

    # Verify complementary slackness.

    require(
        all(
            y[i] * (coverage[i] - 1) == 0
            for i in range(J)
        ),
        "Primal complementary slackness failed"
    )

    require(
        all(
            x[j] * (1 - prices[j]) == 0
            for j in range(J)
        ),
        "Dual complementary slackness failed"
    )

    primal = sum(x, F(0))
    dual = sum(y, F(0))

    # Verify exact equality of the objectives.

    require(
        primal == dual and primal > 0,
        "Objective mismatch"
    )

    return primal, coverage, prices


def solve(K, m, z, rho):

    if (
        type(K) is not int
        or type(m) is not int
        or not 1 <= m <= K
    ):
        raise ValueError("Require integers 1 <= m <= K")

    J = K - m + 1

    c = suffix_coefficients(m, z, rho)

    require(
        all(a >= b for a, b in zip(c, c[1:])),
        "Suffix coefficients are not monotone"
    )

    x = primal_vector(J, c)
    y = dual_vector(J, c)

    Z, coverage, prices = verify_certificate(K, c, x, y)

    return {
        "J": J,
        "c": c,
        "x": x,
        "y": y,
        "coverage": coverage,
        "prices": prices,
        "primal": Z,
        "dual": sum(y, F(0)),
        "slope": 1 / Z,
    }


def display_vector(values):
    return "(" + ", ".join(map(str, values)) + ")"


def main():

    cases = (
        (
            "Manual benchmark",
            4, 2, F(4), F(1, 2),
            F(250, 59)
        ),
        (
            "Certain restoration",
            4, 2, F(4), F(1),
            F(2)
        ),
        (
            "No restoration",
            4, 2, F(4), F(0),
            F(256, 41)
        ),
        (
            "Single-probe window",
            5, 1, F(4), F(1, 2),
            F(4, 5)
        ),
        (
            "Three-probe window",
            12, 3, F(8), F(1, 2),
            F(
                19234337489671396,
                1028920188239325
            )
        ),
    )

    for name, K, m, z, rho, expected in cases:

        result = solve(K, m, z, rho)

        require(
            result["slope"] == expected,
            f"Unexpected slope: {name}"
        )

        if name == "Manual benchmark":

            require(
                result["x"] == (
                    F(1, 10),
                    F(3, 50),
                    F(19, 250)
                ),
                "Unexpected benchmark primal vector"
            )

            require(
                result["y"] == (
                    F(19, 250),
                    F(3, 50),
                    F(1, 10)
                ),
                "Unexpected benchmark dual vector"
            )

        print(f"\n{name}: K={K}, m={m}, J={result['J']}")
        print("z =", z, "rho =", rho)

        print(
            "Coefficients:",
            display_vector(result["c"])
        )

        print(
            "Primal x:",
            display_vector(result["x"])
        )

        print(
            "Dual y:",
            display_vector(result["y"])
        )

        print(
            "Row coverage:",
            display_vector(result["coverage"])
        )

        print(
            "Column prices:",
            display_vector(result["prices"])
        )

        print("Primal objective:", result["primal"])
        print("Dual objective:", result["dual"])
        print("Optimal slope:", result["slope"])

        print(
            "Decimal slope:",
            f"{float(result['slope']):.10f}"
        )

        print("PASS: exact primal-dual certificate")

    print("\nPASS: all five homogeneous recurrence cases")


if __name__ == "__main__":
    main()
