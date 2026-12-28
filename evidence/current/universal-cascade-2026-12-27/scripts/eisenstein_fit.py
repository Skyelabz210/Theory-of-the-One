"""theta^{2s} = Eis_s + sum_{n=1}^{d} k_n A^s t^n, solved exactly and verified to O(q^N).
Eisenstein space of M_s(Gamma0(4), chi_{-4}^s) given by explicit divisor series."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from math import comb
from qseries import *

def bernoulli(n):
    B = [Fraction(1)]
    for m in range(1, n+1):
        B.append(-sum(comb(m+1, k)*B[k] for k in range(m))/(m+1))
    return B
def euler_numbers(n):
    E = [1]
    for m in range(1, n//2+1):
        E.append(-sum(comb(2*m, 2*k)*E[k] for k in range(m)))
    return E   # E[m] = E_{2m}
def chi(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def divsum(N, f):
    r = [0]*N
    for d in range(1, N):
        for n in range(d, N, d): r[n] += f(d, n//d)
    return r

def eis_basis(s, N):
    if s % 2 == 0:
        Bs = bernoulli(s)[s]
        sig = divsum(N, lambda d, e: d**(s-1))
        E = [Fraction(1)] + [Fraction(-2*s)*sig[n]/Bs for n in range(1, N)]
        out = []
        for m in (1, 2, 4):
            v = [Fraction(0)]*N
            for n in range(0, N, m): v[n] = E[n//m]
            out.append(v)
        return out
    c = Fraction(euler_numbers(s)[(s-1)//2], 4)            # L(1-s,chi)/2 = E_{s-1}/4
    Ea = divsum(N, lambda d, e: chi(d)*d**(s-1)); Ea = [c] + [Fraction(x) for x in Ea[1:]]
    Eb = divsum(N, lambda d, e: chi(e)*d**(s-1)); Eb = [Fraction(x) for x in Eb]
    return [Ea, Eb]

def solve(M, rhs):
    n = len(M[0]); M = [row[:] + [rhs[i]] for i, row in enumerate(M)]
    rows = len(M); piv = []
    r = 0
    for c in range(n):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]; M[r] = [x/pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f*b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    assert r == n, 'singular'
    for i in range(r, rows): assert M[i][n] == 0, 'inconsistent'
    return [M[i][n] for i in range(n)]

def decompose(s, N):
    A, t = basis(N)
    d = (s-1)//4
    As = pw(A, s, N); target = pw(A, s, N)          # theta^{2s} = A^s
    P = []; cur = As
    for n in range(1, d+1):
        cur = mul(cur, t, N); P.append(cur)
    Eb = eis_basis(s, N) if s >= 3 else []
    cols = Eb + [[Fraction(x) for x in p] for p in P]
    m = len(cols)
    # use first 4*m+10 coefficients for the solve, then verify all N
    rows = list(range(min(N, 4*m+10)))
    x = solve([[cols[j][r] for j in range(m)] for r in rows], [Fraction(target[r]) for r in rows])
    resid = [target[n] - sum(x[j]*cols[j][n] for j in range(m)) for n in range(N)]
    ok = all(v == 0 for v in resid)
    ne = len(Eb)
    return {'s': s, 'd': d, 'N': N, 'eis_coeffs': x[:ne], 'k': x[ne:], 'verified_to_q^N': ok}

if __name__ == '__main__':
    res = {}
    Nsmall = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    Nbig = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    for s in range(3, 41):
        N = Nbig if 19 <= s <= 25 else Nsmall
        r = decompose(s, N); res[s] = r
        print(s, r['d'], r['N'], r['verified_to_q^N'], [str(e) for e in r['eis_coeffs']], [str(k) for k in r['k']], flush=True)
    json.dump({s: {k: (v if not isinstance(v, list) else [str(z) for z in v]) for k, v in r.items()} for s, r in res.items()},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'decomposition.json'), 'w'), indent=1)
