import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from eisenstein_fit import decompose, bernoulli, euler_numbers
from math import gcd
def factor(n):
    n = abs(n); f = {}; p = 2
    while p*p <= n and p < 10**6:
        while n % p == 0: f[p] = f.get(p, 0)+1; n //= p
        p += 1
    if n > 1: f[n] = f.get(n, 0)+1
    return f
rows = {}
for s in range(5, 62):
    N = 4*((s-1)//4) + 40
    r = decompose(s, N)
    assert r['verified_to_q^N']
    d = r['d']; kd = r['k'][-1]
    if s % 2:
        E = euler_numbers(s)[(s-1)//2]
        pred = Fraction((-1)**(d+1)*2**s, abs(E)) if s % 4 == 1 else Fraction((-1)**(d+1)*2**(s-6)*(3**(s-1)-1), abs(E))
        rows[s] = {'d': d, 'k_d': str(kd), 'paper_norm_k_d': str(kd*abs(E)/2), 'pred': str(pred), 'ok': pred == kd,
                   'factor_paper_norm': factor(int(kd*abs(E)/2)) if (kd*abs(E)/2).denominator == 1 else None}
    else:
        B = bernoulli(s)[s]
        rows[s] = {'d': d, 'k_d': str(kd), 'k_d*(2^s-1)*B_s/(2s)': str(kd*(2**s-1)*B/(2*s)), 'factor_num': factor(kd.numerator), 'den': kd.denominator}
    print(s, rows[s], flush=True)
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'top_coefficient.json'), 'w'), indent=1, default=str)
