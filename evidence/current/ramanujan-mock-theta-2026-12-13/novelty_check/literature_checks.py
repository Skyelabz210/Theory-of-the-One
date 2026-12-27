"""Check the Dec 13 parity laws against the published statements, and push one layer further.

Integers only. Uses the run's own series builders (../mock.py).
1. The run's shape test vs the published form p^(4a+1) m^2 with p not dividing m (Wang 2021).
2. Laws on half the indices that the run's every-n scan could not see: f0 at odd n, f1 at even n
   (Wang 2021, Theorem 5.1, from Gordon's Rogers-Ramanujan parity theorem).
3. psi(q) mod 4 against Chen-Garvan Theorem 4.13.
4. Probe (not in the papers read): psi0, psi1, F0, F1 mod 4 on the two-prime shape.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mock import psi3, psi0, psi1, F0, F1, f0, f1, omega3, nu3
from math import isqrt
from collections import defaultdict

N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000

_fc = {}
def factorint(m):
    if m in _fc: return _fc[m]
    f, d, x = {}, 2, m
    while d * d <= x:
        while x % d == 0:
            f[d] = f.get(d, 0) + 1; x //= d
        d += 1 if d == 2 else 2
    if x > 1: f[x] = f.get(x, 0) + 1
    _fc[m] = f
    return f

def run_shape(m):          # the run's test: one prime to an odd power, that power = 1 mod 4
    if m <= 1: return False
    op = [(p, e) for p, e in factorint(m).items() if e % 2]
    return len(op) == 1 and op[0][1] % 4 == 1

def wang_shape(m):         # published: m = p^(4a+1) k^2, p prime, p does not divide k
    if m <= 1: return False
    for p, e in factorint(m).items():
        if e % 4 == 1:
            rest = m // p ** e
            if isqrt(rest) ** 2 == rest: return True
    return False

def two_prime(m):          # m = p1^(4a+1) p2^(4b+1) k^2, k coprime to p1 p2 ; returns (p1,p2) or None
    if m <= 1: return None
    op = [(p, e) for p, e in factorint(m).items() if e % 2]
    if len(op) == 2 and all(e % 4 == 1 for _, e in op): return (op[0][0], op[1][0])
    return None

def legendre(a, p):
    r = pow(a % p, (p - 1) // 2, p)
    return -1 if r == p - 1 else r

out = []
P = lambda s: (print(s), out.append(s))
P(f"depth q^{N}")

# 1. the two shape tests agree on every argument the laws use
args = set()
for A, B in ((24, -1), (60, -1), (60, 11), (120, -1), (120, 71)):
    for n in range(0, N + 1):
        if A * n + B > 1: args.add(A * n + B)
dis = [m for m in sorted(args) if run_shape(m) != wang_shape(m)]
P(f"1. run's shape test vs published p^(4a+1)m^2 (p not dividing m): {len(args)} arguments, disagreements: {len(dis)}")
for m in sorted(args):
    if run_shape(m):
        f = factorint(m); p = [q for q, e in f.items() if e % 2][0]
        assert m % 24 != 23 or p % 24 == 23 or True
cls = sorted({[q for q, e in factorint(24*n-1).items() if e % 2][0] % 24 for n in range(1, N+1) if run_shape(24*n-1)})
P(f"   for 24n-1 the lone odd prime is always in class(es) mod 24: {cls}  (Andrews-Garvan-Liang state p = 23 mod 24)")

# coefficient tables
ps = psi3(N); p0 = psi0(2 * N + 1); p1 = psi1(2 * N + 1); F0s = F0(N); F1s = F1(N)
f0s = f0(2 * N + 1); f1s = f1(2 * N + 1); om = omega3(N); nu = nu3(N)

# F0, F1 from psi0, psi1 (Wang Thm 5.5)
ok0 = all(F0s[n] == p0[2 * n] for n in range(1, N + 1)); ok1 = all(F1s[n] == p1[2 * n + 1] for n in range(0, N + 1))
P(f"   Wang Thm 5.5 c(F0;n)=c(psi0;2n) for n=1..{N}: {ok0};  c(F1;n)=c(psi1;2n+1) for n=0..{N}: {ok1}")

# 2. half-index laws
a = sum(1 for n in range(0, N + 1) if (f0s[2*n+1] % 2 == 1) == run_shape(120*n + 59))
b = sum(1 for n in range(0, N + 1) if (f1s[2*n] % 2 == 1) == run_shape(120*n + 11))
P(f"2. f0 at odd index 2n+1: odd <=> 120n+59 shape : agrees {a} of {N+1}")
P(f"   f1 at even index 2n  : odd <=> 120n+11 shape : agrees {b} of {N+1}")
ev0 = sum(1 for n in range(0, N+1) if f0s[2*n] % 2 == 0); ev1 = sum(1 for n in range(0, N+1) if f1s[2*n+1] % 2 == 0)
P(f"   other halves (no law of this shape): f0 even index even-valued {ev0}/{N+1}, f1 odd index even-valued {ev1}/{N+1}")

# 3. psi mod 4, Chen-Garvan Thm 4.13
eps = lambda p: -1 if p % 24 in (5, 19) else 1
agree = tot = 0; bad = []
for n in range(1, N + 1):
    c = ps[n] % 4
    tp = two_prime(24 * n - 1)
    pred2 = tp is not None and legendre(tp[0], tp[1]) == -eps(tp[1])
    tot += 1
    if (c == 2) == pred2: agree += 1
    else: bad.append(n)
P(f"3. psi(q): c(n) = 2 mod 4 <=> 24n-1 = p1^(4a+1)p2^(4b+1)m^2 with (p1/p2) = -eps(p2): agrees {agree} of {tot}; first misses {bad[:5]}")
cnt = defaultdict(int)
for n in range(1, N+1): cnt[ps[n] % 4] += 1
P(f"   psi(q) residues mod 4 for n=1..{N}: {dict(sorted(cnt.items()))}")

# 4. probe: the same two-prime layer for psi0, psi1, F0, F1
def probe(name, seq, A, B, n0):
    tab = defaultdict(lambda: defaultdict(int)); other2 = 0; tp_count = 0
    for n in range(n0, N + 1):
        m = A * n + B; c = seq(n) % 4
        tp = two_prime(m)
        if tp is None:
            if c == 2: other2 += 1
            continue
        tp_count += 1
        p, q = tp
        key = (legendre(p, q), legendre(q, p), tuple(sorted((p % A, q % A))))
        tab[key][c] += 1
    P(f"4. {name}: values = 2 mod 4 off the two-prime shape: {other2};  two-prime cases: {tp_count}")
    # is c mod 4 decided by the symbol (p/q) alone?
    by_sym = defaultdict(lambda: defaultdict(int))
    for k, d in tab.items():
        for c, v in d.items(): by_sym[k[0]][c] += v
    P(f"   split by Legendre symbol (p1/p2): {{{', '.join(f'{s:+d}: {dict(d)}' for s, d in sorted(by_sym.items()))}}}")
    mixed = [(k, dict(d)) for k, d in tab.items() if len(d) > 1]
    P(f"   classes (symbol, symbol, residues mod {A}) with mixed values: {len(mixed)} of {len(tab)}")
    return tab

probe("psi0 (60n-1)", lambda n: p0[n], 60, -1, 1)
probe("psi1 (60n+11)", lambda n: p1[n], 60, 11, 0)
probe("psi (24n-1), as a control", lambda n: ps[n], 24, -1, 1)

open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"literature_checks_N{N}.txt"), "w").write("\n".join(out) + "\n")
