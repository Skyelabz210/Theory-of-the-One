"""The mod 4 law for psi0 (M = 60m-1) and psi1 (M = 60m+11), checked for every m up to N.
F0 and F1 are read off exactly through Wang's Thm 5.5: c(F0;n) = c(psi0;2n), c(F1;n) = c(psi1;2n+1)
(coefficient identities from Lost Notebook Entries 3.4.4, 3.4.8), so they are the even / odd m here.
Law:  c odd        <=> M = p^(4a+1) t^2
      c == 2 mod 4 <=> M = p1^(4a+1) p2^(4b+1) t^2, (t, p1 p2) = 1, (p1/p2) = -eps(p2)
      c == 0 mod 4 otherwise;  eps(p) = -1 iff (3/p) = (5/p) = -1, else +1.
Integers only."""
import sys, time
from math import isqrt
import numpy as np
from fast_mod4 import c_mod4
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000000
t0 = time.time()
L = 60 * N + 12
spf = np.zeros(L + 1, dtype=np.int32)
for p in range(2, isqrt(L) + 1):
    if spf[p] == 0:
        blk = spf[p * p::p]; blk[blk == 0] = p; spf[p * p::p] = blk
spf_l = spf  # 0 means prime
def factor(n):
    f = {}
    while n > 1:
        p = int(spf_l[n]) or n
        while n % p == 0: n //= p; f[p] = f.get(p, 0) + 1
    return f
def leg(a, p):
    r = pow(a % p, (p - 1) // 2, p); return -1 if r == p - 1 else r
def eps(p): return -1 if (leg(3, p) == -1 and leg(5, p) == -1) else 1
def predict(M):
    op = [(p, e) for p, e in factor(M).items() if e % 2]
    if len(op) == 1 and op[0][1] % 4 == 1: return 'odd'
    if len(op) == 2 and all(e % 4 == 1 for _, e in op):
        (p1, _), (p2, _) = op
        return 2 if leg(p1, p2) == -eps(p2) else 0
    return 0
out = []
for which, B, m0, name in ((0, -1, 1, 'psi0 [60m-1]'), (1, 11, 0, 'psi1 [60m+11]')):
    c = c_mod4(N, which)
    miss = []; counts = {'odd': 0, 0: 0, 2: 0}
    for m in range(m0, N + 1):
        a = int(c[m]); act = 'odd' if a % 2 else a
        pr = predict(60 * m + B); counts[act] += 1
        if pr != act: miss.append(m)
    out.append(f"{name}: m = {m0}..{N}: agrees {N + 1 - m0 - len(miss)} of {N + 1 - m0}; misses {miss[:10]}; odd {counts['odd']}, 2 mod 4 {counts[2]}, 0 mod 4 {counts[0]}")
    if which == 0:
        ev = [m for m in miss if m % 2 == 0]
        out.append(f"   F0 [120n-1] (even m = 2n, n = 1..{N//2}): misses {ev[:10]}")
    else:
        od = [m for m in miss if m % 2 == 1]
        out.append(f"   F1 [120n+71] (odd m = 2n+1, n = 0..{(N-1)//2}): misses {od[:10]}")
    print(out[-2]); print(out[-1]); sys.stdout.flush()
out.append(f"time {int(time.time() - t0)} s")
open(f"law_check_big_N{N}.txt", "w").write("\n".join(out) + "\n")
print(out[-1])
