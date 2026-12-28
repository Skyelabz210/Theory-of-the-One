"""Fit the mod 4 rule on the two-prime shape for psi0 (60n-1), psi1 (60n+11), and psi (24n-1) as control.
For each unordered pair of residue classes {p1 mod A, p2 mod A} and Legendre symbol (p1/p2), record c mod 4.
Then look for eps on classes mod A with:  c = 2 mod 4  <=>  (p1/p2) = -eps(p2)  (Chen-Garvan form).
Integers only."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mock import psi0, psi1, psi3
from collections import defaultdict
from itertools import product

N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
def factorint(m):
    f, d = {}, 2
    while d * d <= m:
        while m % d == 0: f[d] = f.get(d, 0) + 1; m //= d
        d += 1 if d == 2 else 2
    if m > 1: f[m] = f.get(m, 0) + 1
    return f
def two_prime(m):
    op = [(p, e) for p, e in factorint(m).items() if e % 2]
    return (op[0][0], op[1][0]) if len(op) == 2 and all(e % 4 == 1 for _, e in op) else None
def leg(a, p):
    r = pow(a % p, (p - 1) // 2, p); return -1 if r == p - 1 else r

lines = []
P = lambda s: (print(s), lines.append(s))
for name, seq, A, B, n0 in (("psi (24n-1)", psi3(N), 24, -1, 1), ("psi0 (60n-1)", psi0(N), 60, -1, 1), ("psi1 (60n+11)", psi1(N), 60, 11, 0)):
    obs = []   # (p1, p2, c mod 4)
    for n in range(n0, N + 1):
        tp = two_prime(A * n + B)
        if tp: obs.append((tp[0], tp[1], seq[n] % 4))
    units = sorted({p % A for p, q, c in obs} | {q % A for p, q, c in obs})
    # brute force eps: units -> {+1,-1}; condition must hold with either ordering (check both orders)
    sols = []
    for signs in product((1, -1), repeat=len(units)):
        e = dict(zip(units, signs))
        if all(((c == 2) == (leg(p, q) == -e[q % A])) and ((c == 2) == (leg(q, p) == -e[p % A])) for p, q, c in obs):
            sols.append(e)
    P(f"{name}: two-prime cases {len(obs)}, classes seen mod {A}: {units}")
    P(f"   eps functions fitting every case in both orders: {len(sols)}")
    for e in sols[:4]:
        P(f"   eps = -1 on {[u for u in units if e[u] == -1]}, +1 on {[u for u in units if e[u] == 1]}")
    # also: c in {0,2} only on two-prime cases?
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"mod4_rule_fit_N{N}.txt"), "w").write("\n".join(lines) + "\n")
