# d8_explore_values.py (latticeD8): EXPLORATORY, not a node.  Value-level look at Q:f at star indices, zero shares by class, and mean divisor counts of the stars
# against the bucket-matched expectations, with the norm-form relatives S_k + c (c = -12, -24, -60, -84).  Deterministic, exact integers and Fractions, no random numbers.
import math
import numpy as np
from collections import Counter
from fractions import Fraction
N4 = 4000000
def dec(fr, d=3):
    q = (fr.numerator * 10 ** d) // fr.denominator
    return f'{q // 10 ** d}.{q % 10 ** d:0{d}d}'
lift = np.load('/home/claude/agents/latticeD8/lift_rows_int64.npy', mmap_mode='r')
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
S = [6 * k * (k - 1) + 1 for k in range(0, 818)]
f_lift = np.asarray(lift[0]); row0 = np.asarray(mm[0]).astype(np.int64); f4 = np.where(row0 > 15015, row0 - 30030, row0)
print('Q:f read as a symmetric small integer from the mod-30030 row (exact where |value| < 15015); largest |Q:f(n)| over n = 0..4,000,000:', int(np.abs(f4).max()))
print('symmetric read versus the exact lifted integers, n = 0..1,400,000: entries that differ:', int(np.count_nonzero(f4[:1400001] != f_lift)))
cnt = Counter(int(f_lift[S[k]]) for k in range(1, 484))
print('Q:f at the 483 star indices S_1..S_483 (exact lifted integers): value -> count', sorted(cnt.items()))
cnt816 = Counter(int(f4[S[k]]) for k in range(1, 817))
print('Q:f at the 816 star indices S_1..S_816 (symmetric read): value -> count', sorted(cnt816.items()))
isp = np.ones(N4 + 1, dtype=bool); isp[:2] = False
for q in range(2, math.isqrt(N4) + 1):
    if isp[q]: isp[q * q::q] = False
primes = np.nonzero(isp)[0]; badp = primes[(primes % 12 != 1) & (primes % 12 != 11)]
bad = np.zeros(N4 + 1, dtype=bool)
for q in badp.tolist(): bad[q::q] = True
good = ~bad; good[0] = False
cls = np.arange(1, N4 + 1, 12); split = cls[good[cls]]; nonsplit = cls[~good[cls]]
tau = np.zeros(N4 + 1, dtype=np.int32)
for d in range(1, math.isqrt(N4) + 1):
    tau[d * d::d] += 2; tau[d * d] -= 1
ok = all(int(tau[n]) == sum(1 for d in range(1, n + 1) if n % d == 0) for n in range(1, 2001))
print('divisor-count sieve checked against direct counting for n = 1..2000:', ok, '; tau(12) =', int(tau[12]), ', tau(1) =', int(tau[1]), ', tau(4000000) =', int(tau[4000000]))
def zs(idx):
    idx = np.asarray(idx); return int(np.count_nonzero(f4[idx] == 0)), len(idx)
for name, idx in [('all n = 1..4,000,000', np.arange(1, N4 + 1)), ('n = 1 mod 12 (class)', cls), ('n = 1 mod 12 with every prime factor 1 or 11 mod 12 (split class)', split), ('n = 1 mod 12 with some prime factor 5 or 7 mod 12', nonsplit), ('star indices S_1..S_816', [S[k] for k in range(1, 817)])]:
    z, t = zs(idx); print(f'Q:f(n) = 0 for {z} of {t} = {dec(Fraction(z, t), 4)} : {name}')
mean_tau = lambda idx: Fraction(int(tau[np.asarray(idx)].sum()), len(idx))
print('mean divisor count tau(n): all n =', dec(mean_tau(np.arange(1, N4 + 1)), 3), '; class =', dec(mean_tau(cls), 3), '; split class =', dec(mean_tau(split), 3), '; non-split class =', dec(mean_tau(nonsplit), 3))
I0 = 15
Bfull = {}; Bsp = {}
for i in range(I0, 817):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bfull[i] = B; Bsp[i] = B[good[B]]
nI = 817 - I0
ez_class = sum(Fraction(int(np.count_nonzero(f4[Bfull[i]] == 0)), len(Bfull[i])) for i in range(I0, 817))
ez_split = sum(Fraction(int(np.count_nonzero(f4[Bsp[i]] == 0)), len(Bsp[i])) for i in range(I0, 817))
et_class = sum(Fraction(int(tau[Bfull[i]].sum()), len(Bfull[i])) for i in range(I0, 817))
et_split = sum(Fraction(int(tau[Bsp[i]].sum()), len(Bsp[i])) for i in range(I0, 817))
print(f'positions i = {I0}..816 ({nI} of them); bucket-matched expectations (exact, mean over one uniformly drawn position per bucket):')
print(f'  expected number with Q:f = 0: class jitter {dec(ez_class, 1)} of {nI}, split-class jitter {dec(ez_split, 1)} of {nI}')
print(f'  expected mean divisor count: class jitter {dec(et_class / nI, 3)}, split-class jitter {dec(et_split / nI, 3)}')
print('observed for the sets S_i + c, i = %d..816 (c = 0 is the star set; S_i - 60 and S_i - 84 have every prime factor 1 or 11 mod 12; S_i - 12 and S_i - 24 may contain the primes 5 and 7):' % I0)
for c in (0, -12, -24, -60, -84):
    pos = np.array([S[i] + c for i in range(I0, 817)]); assert (pos % 12 == 1).all() and pos.min() >= 1
    z, t = zs(pos); sp = int(np.count_nonzero(good[pos]))
    inb = all(int(S[i] + c) >= int(-((-(S[i - 1] + S[i])) // 2)) for i in range(I0, 817))
    print(f'  c = {c:4d}: Q:f = 0 for {z} of {t}; mean divisor count {dec(mean_tau(pos), 3)}; positions with every prime factor 1 or 11 mod 12: {sp} of {t}; all inside their own bucket range: {inb}')
print('done')
