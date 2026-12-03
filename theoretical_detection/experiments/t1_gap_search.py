"""Reproducible, exact T1 experiments; synthetic data only.

Run from theoretical_detection: python -m experiments.t1_gap_search
Writes CSV and JSON to results/t1_gap_search (or --output).
No network, quiz dependencies, or third-party packages.
"""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import csv
import json

from src.model import Item, sequence_probability
from src.impossibility import polynomial_bound, coupling_bound, exact_adaptive_overlap

SEED = 20261203
WEIGHTS = (F(0), F(1, 2), F(1), F(2), F(44, 9), F(10))
ALPHAS = (F(1, 20), F(1, 5), F(1, 2))


def bank_record(bank):
    return [[i.item_id, str(i.p), str(i.g), str(i.rho)] for i in bank]


def gap_row(bank, k, group, index):
    b, witness = polynomial_bound(bank, k)
    e = exact_adaptive_overlap(bank, k)
    assert b == coupling_bound(bank, k)
    assert 0 <= b <= e <= 1
    return dict(group=group, bank_index=index, n=len(bank), k=k,
                parameters=json.dumps(bank_record(bank)), witness=' '.join(witness),
                B=str(b), E1=str(e), gap=str(e-b), gap_decimal=float(e-b))


def gap_experiment(rng, per_size):
    rows = []
    for n, eps in enumerate((F(1, 10), F(1, 100), F(1, 1000), F(1, 10000))):
        bank = tuple(Item(str(i), 1-eps, F(1, 5), F(1, 2)) for i in range(2))
        row = gap_row(bank, 2, 'homogeneous_boundary_path', n)
        # Independent formula: for these eps, overlap = 1-p^2 + g*(rho*p+(1-rho)*g).
        expected = 1-(1-eps)**2 + F(1, 5)*(F(1, 2)*(1-eps)+F(1, 10))
        assert F(row['E1']) == expected
        rows.append(row)
        print(f"epsilon={eps}: B={row['B']} E1={row['E1']} gap={row['gap']}")
    interior = tuple(F(i, 10) for i in range(1, 10))
    near = tuple(1-F(1, d) for d in (100, 1000, 10000))
    for group in ('interior', 'near_boundary'):
        for n in (3, 4, 5):
            for index in range(per_size):
                # Independently sample p, g, rho, subject to p>g and heterogeneous triples.
                while True:
                    triples = []
                    for _ in range(n):
                        p = rng.choice(interior if group == 'interior' else near)
                        g = rng.choice(tuple(x for x in interior if x < p)) if p > interior[0] else None
                        if g is None:
                            break
                        triples.append((p, g, rng.choice(interior)))
                    if len(triples) == n and len(set(triples)) > 1:
                        break
                bank = tuple(Item(str(i), *v) for i, v in enumerate(triples))
                for k in (1, 2, 3):
                    rows.append(gap_row(bank, k, group, index))
    return rows


def all_trees(bank, k):
    """All deterministic full-depth observation trees, no item reuse per path."""
    if k == 0:
        yield None
        return
    for i, item in enumerate(bank):
        rest = bank[:i]+bank[i+1:]
        for left in all_trees(rest, k-1):
            for right in all_trees(rest, k-1):
                yield item, left, right


def prefix_masses(tree, starts):
    """Independent evaluation via model.sequence_probability for each prefix.

    Tree chooses item from earlier answers only. A complete prefix table
    includes the null and each forced-onset alternative. None denotes null.
    """
    masses = {(): tuple(F(1) for _ in (None, *starts))}
    def walk(node, seq=(), history=()):
        if node is None:
            return
        item, left, right = node
        for y, child in enumerate((left, right)):
            h = history+(y,)
            s = seq+(item,)
            masses[h] = tuple(sequence_probability(s, h, nu) for nu in (None, *starts))
            assert all(x >= 0 for x in masses[h])
            walk(child, s, h)
        for j, v in enumerate(masses[history]):
            assert v == masses[history+(0,)][j]+masses[history+(1,)][j]
    walk(tree)
    return masses


def alarm_rules(K):
    """All prefix-free sets of first-alarm histories, no alarm before probe 1.

    An early stop without alarm is equivalent to never alarming on its
    descendant paths, and is included. Policies act on padded histories.
    """
    def subtree(h):
        yield (h,)
        if len(h) == K:
            yield ()
        else:
            for a in subtree(h+(0,)):
                for b in subtree(h+(1,)):
                    yield a+b
    for a in subtree((0,)):
        for b in subtree((1,)):
            yield a+b


def sampled_rules(K, rng, count):
    """Include no alarm, immediate alarm, individual leaves, random early stops."""
    yield ()
    yield ((0,), (1,))
    for h in product((0, 1), repeat=K):
        yield (h,)
    def walk(h):
        r = rng.randrange(5)
        if r == 0:
            return (h,)
        if r == 1 or len(h) == K:
            return ()
        return walk(h+(0,))+walk(h+(1,))
    for _ in range(count):
        yield walk((0,))+walk((1,))


def risks(masses, alarms, starts, m):
    fa = sum((masses[h][0] for h in alarms), F(0))
    timely = tuple(sum((masses[h][j+1] for h in alarms
                         if nu <= len(h) < nu+m), F(0))
                   for j, nu in enumerate(starts))
    window_fa = tuple(sum((masses[h][0] for h in alarms
                           if nu <= len(h) < nu+m), F(0)) for nu in starts)
    assert 0 <= fa <= 1 and sum(window_fa) <= fa
    assert all(0 <= v <= 1 for v in timely)
    return fa, timely, window_fa


def check_risks(fa, timely, window_fa, certificates, counts):
    """Test local weighted inequalities, their average and budget version.

    Also test randomized policy mixtures with the never-alarm rule, which
    attain alpha exactly when a deterministic rule exceeds that ceiling.
    """
    J = len(timely)
    def check(fa, timely, window_fa, alpha):
        assert fa <= alpha
        failures = tuple(1-x for x in timely)
        for w, E in certificates.items():
            assert all(e+w*a >= E for e, a in zip(failures, window_fa))
            assert sum(failures)+w*fa >= J*E
            assert max(failures) >= max(F(0), E-w*alpha/J)
            counts['weighted_checks'] += 1
    check(fa, timely, window_fa, fa)
    counts['deterministic_rules'] += 1
    for alpha in ALPHAS:
        if fa <= alpha:
            check(fa, timely, window_fa, alpha)
            counts['budget_feasible_rules'] += 1
        elif fa:
            z = alpha/fa
            check(z*fa, tuple(z*x for x in timely), tuple(z*x for x in window_fa), alpha)
            counts['randomized_rules'] += 1


def best_alarm_reward(masses, K, starts, m, w, selected=None):
    """Optimize exactly over every first-alarm rule for ONE observation tree.

    Reward = sum timely probabilities - w*null probability of alarm in
    selected windows. With selected=None use all disjoint windows; otherwise
    use only one onset. Dynamic program is independent of the overlap oracle.
    """
    chosen = range(len(starts)) if selected is None else (selected,)
    def rec(h):
        reward = sum((masses[h][j+1]-w*masses[h][0]
                      for j in chosen if starts[j] <= len(h) < starts[j]+m), F(0))
        if len(h) == K:
            return max(F(0), reward)
        return max(F(0), reward, rec(h+(0,))+rec(h+(1,)))
    return rec((0,))+rec((1,))


def weighted_experiment(rng):
    grid = tuple(F(i, 10) for i in range(1, 10))
    def make(n):
        return tuple(Item(str(i), *(rng.choice(grid) for _ in range(3))) for i in range(n))
    cases = [('heterogeneous_K2', make(3), 2, 1),
             ('heterogeneous_K3', make(3), 3, 1),
             ('heterogeneous_K4', make(4), 4, 2),
             ('homogeneous_K4', tuple(Item(str(i), F(9,10), F(1,5), F(1,2)) for i in range(4)), 4, 2)]
    reports = []
    counts = dict(trees=0, deterministic_rules=0, weighted_checks=0,
                  budget_feasible_rules=0, randomized_rules=0, exact_dp_checks=0)
    for name, bank, K, m in cases:
        starts = tuple(range(1, K-m+2, m)); J = len(starts)
        cert = {w: exact_adaptive_overlap(bank, m, null_weight=w) for w in WEIGHTS}
        local_min = {w: [F(1)]*J for w in WEIGHTS}
        sum_min = {w: F(J) for w in WEIGHTS}
        ntrees = 0
        for tree in all_trees(bank, K):
            ntrees += 1
            masses = prefix_masses(tree, starts)
            # This DP covers ALL alarm rules, even for K=4 where explicit
            # enumeration would be expensive. Probe trees are all enumerated.
            for w, E in cert.items():
                total_risk = J-best_alarm_reward(masses, K, starts, m, w)
                assert total_risk >= J*E
                sum_min[w] = min(sum_min[w], total_risk)
                counts['exact_dp_checks'] += 1
                for j in range(J):
                    risk = 1-best_alarm_reward(masses, K, starts, m, w, j)
                    assert risk >= E
                    local_min[w][j] = min(local_min[w][j], risk)
                    counts['exact_dp_checks'] += 1
            # Explicitly enumerate every rule at K=2,3; for K=4 sample
            # additional rules on the first eight trees for each bank.
            rules = alarm_rules(K) if K <= 3 else (sampled_rules(K, rng, 20) if ntrees <= 8 else ())
            for alarms in rules:
                check_risks(*risks(masses, alarms, starts, m), cert, counts)
        counts['trees'] += ntrees
        print(f'{name}: {ntrees} adaptive trees, {J} disjoint windows; exact stopping DP passed')
        reports.append(dict(case=name, parameters=bank_record(bank), K=K, m=m,
            starts=starts, trees=ntrees,
            weights=[dict(w=str(w), E=str(E), exact_min_sum_risk=str(sum_min[w]),
                          exact_min_local_risks=list(map(str, local_min[w])),
                          worst_failure_certificate_alpha_005=str(max(F(0), E-w*F(1,20)/J)))
                     for w,E in cert.items()]))
    return reports, counts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--per-size', type=int, default=20, help='banks per group and size')
    parser.add_argument('--seed', type=int, default=SEED)
    parser.add_argument('--output', type=Path, default=Path('results/t1_gap_search'))
    args = parser.parse_args()
    if args.per_size < 1:
        parser.error('--per-size must be positive')
    rng = Random(args.seed)
    rows = gap_experiment(rng, args.per_size)
    # Separate seed makes stopping audit independent of gap sample size.
    weighted, counts = weighted_experiment(Random(args.seed+1))
    summary = {}
    for group in ('interior', 'near_boundary', 'homogeneous_boundary_path'):
        rr = [r for r in rows if r['group'] == group]
        # k=1 is trivially tight, so summarize nontrivial horizons separately.
        rr2 = [r for r in rr if r['k'] >= 2]
        lo = min(rr2, key=lambda x: F(x['gap'])); hi = max(rr2, key=lambda x: F(x['gap']))
        summary[group] = dict(rows=len(rr), nontrivial_rows=len(rr2), min_gap=lo, max_gap=hi,
                              equal_nontrivial=sum(F(r['gap']) == 0 for r in rr2))
        print(f'{group}: {len(rr)} cases, k>=2 gap min={lo["gap"]}, max={hi["gap"]}')
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output/'gaps.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    result = dict(seed=args.seed, banks_per_group_per_size=args.per_size,
                  gap_cases=len(rows), gap_summary=summary, weighted_counts=counts,
                  weighted_cases=weighted,
                  limitations='Finite synthetic search; weighted DP is over enumerated probe trees and stopping rules, not the globally constrained minimax oracle. No novelty or universal proof inferred from tests.')
    (args.output/'summary.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(counts, sort_keys=True))
    print(f'PASS: exact gap search and weighted-window audit; results in {args.output}')


if __name__ == '__main__':
    main()
