"""Direct check of the mod 4 law found for the fifth order psi0, psi1 (and through Wang's Thm 5.5, F0, F1).
Statement checked, for M = 60n-1 (psi0) or 60n+11 (psi1):
  c odd        <=> M = p^(4a+1) m^2                         (published, Wang 2021)
  c = 2 mod 4  <=> M = p1^(4a+1) p2^(4b+1) m^2, (m,p1p2)=1, and (p1/p2) = -eps(p2),
                   eps(p) = -1 if (3/p) = (5/p) = -1  (i.e. p = 7,17,43,53 mod 60), else +1
  c = 0 mod 4  otherwise.
Control: the same with 24n-1, eps(p) = -1 iff (2/p) = (3/p) = -1 (p = 5,19 mod 24) is Chen-Garvan Thm 4.13 for psi.
Integers only."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mock import psi0, psi1, psi3, F0, F1
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000

def factorint(m):
    f, d = {}, 2
    while d * d <= m:
        while m % d == 0: f[d] = f.get(d, 0) + 1; m //= d
        d += 1 if d == 2 else 2
    if m > 1: f[m] = f.get(m, 0) + 1
    return f
def leg(a, p):
    r = pow(a % p, (p - 1) // 2, p); return -1 if r == p - 1 else r
def odd_part(m):
    return [(p, e) for p, e in factorint(m).items() if e % 2]
def eps_from(chars):
    return lambda p: -1 if all(leg(c, p) == -1 for c in chars) else 1
def predict(M, eps):
    op = odd_part(M)
    if len(op) == 1 and op[0][1] % 4 == 1: return "odd"
    if len(op) == 2 and all(e % 4 == 1 for _, e in op):
        (p1, _), (p2, _) = op
        return 2 if leg(p1, p2) == -eps(p2) else 0
    return 0
def actual(c):
    return "odd" if c % 2 else c % 4

lines = []
P = lambda s: (print(s), lines.append(s))
P(f"depth q^{N}")
cases = [("psi  [24n-1], eps from (2/p),(3/p)  -- control, Chen-Garvan", psi3(N), 24, -1, 1, (2, 3), lambda n: n),
         ("psi0 [60n-1], eps from (3/p),(5/p)", psi0(N), 60, -1, 1, (3, 5), lambda n: n),
         ("psi1 [60n+11], eps from (3/p),(5/p)", psi1(N), 60, 11, 0, (3, 5), lambda n: n)]
for name, seq, A, B, n0, ch, _ in cases:
    eps = eps_from(ch); miss = [n for n in range(n0, N + 1) if predict(A * n + B, eps) != actual(seq[n])]
    P(f"{name}: agrees {N + 1 - n0 - len(miss)} of {N + 1 - n0}; misses {miss[:5]}")
# F0, F1 directly (their own coefficients), through 120n-1 and 120n+71
M = N // 2
F0s, F1s = F0(M), F1(M); eps = eps_from((3, 5))
m0 = [n for n in range(1, M + 1) if predict(120 * n - 1, eps) != actual(F0s[n])]
m1 = [n for n in range(0, M + 1) if predict(120 * n + 71, eps) != actual(F1s[n])]
P(f"F0 [120n-1]: agrees {M - len(m0)} of {M}; misses {m0[:5]}")
P(f"F1 [120n+71]: agrees {M + 1 - len(m1)} of {M + 1}; misses {m1[:5]}")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"mod4_law_check_N{N}.txt"), "w").write("\n".join(lines) + "\n")
