"""Private AI-assisted diagnostic of the original mixture-alarm gate.
Exact rational arithmetic; no quiz, research repository, or network access.
This tests a mathematical example, not the actual two-step planner.
"""
from fractions import Fraction as F
from math import comb
from collections import defaultdict


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reference_count_tail(ell, h, wrong_u, wrong_m, rho):
    mass = {(False, 0): F(1)}  # False = not yet restored
    for _ in range(ell):
        nxt = defaultdict(F)
        for (restored, count), prob in mass.items():
            q = wrong_m if restored else wrong_u
            for wrong, weight in ((0, 1-q), (1, q)):
                if restored:
                    nxt[True, count+wrong] += prob * weight
                else:
                    nxt[False, count+wrong] += prob * weight * (1-rho)
                    nxt[True, count+wrong] += prob * weight * rho
        mass = nxt
    require(sum(mass.values()) == 1, 'reference probability mass mismatch')
    return sum(v for (_, count), v in mass.items() if count >= h)


def main():
    K, m, ell, h = 12, 5, 5, 3
    p, g, rho, alpha = F(97,100), F(1,10), F(1,50), F(1,20)
    f = F(1,10**18)  # intentionally tiny positive prior; not calibrated
    z = max(g/p, (1-g)/(1-p))
    threshold = 1/alpha
    # Universal loose bound: favorable likelihood composition <= z**length.
    loose = 1 + K*f*(z**K-1)
    require(loose < threshold, 'loose bound does not exclude alarms')
    # On a homogeneous bank, compute the exact maximum at each time.
    favorable = [F(1)]
    for _ in range(K):
        favorable.append(z*(rho+(1-rho)*favorable[-1]))
    maxima = []
    for t in range(1,K+1):
        maximum = (1-f)**t + sum(
            f*(1-f)**(nu-1)*favorable[t-nu+1]
            for nu in range(1,t+1))
        require(maximum <= loose and maximum < threshold, 'gate bound failed')
        maxima.append(maximum)
    # Same bank, but the original gate is not imposed on the rolling-count policy.
    q = 1-p
    A = (K-ell+1)*sum(F(comb(ell,k))*q**k*(1-q)**(ell-k)
                       for k in range(h,ell+1))
    B = reference_count_tail(ell,h,1-g,q,rho)
    guaranteed_power = (1-A)*B
    require(A <= alpha and guaranteed_power > F(9,10), 'scan guarantee not met')
    print('K=',K,'m=',m,'p=',p,'g=',g,'rho=',rho,'f=',f,'alpha=',alpha)
    print('Likelihood ratio gate:',threshold)
    print('Uniform loose likelihood-ratio bound:',loose, '=', float(loose))
    print('Exact maximum over homogeneous paths and times:',float(max(maxima)))
    print('Gate-constrained timely detection: 0 (all onsets, all item selectors)')
    print('Scan FA upper bound:',A,'=',float(A))
    print('Scan reference count tail:',float(B))
    print('Scan certified timely power:',guaranteed_power,'=',float(guaranteed_power))
    print('PASS: exact gate obstruction and separate qualified-scan certificate')

if __name__ == '__main__':
    main()
