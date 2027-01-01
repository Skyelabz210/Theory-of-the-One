# pilot 2 for CY8b: wheel densities, ranges, group weights (formula-only; no scan of the hold-out ranges)
from fractions import Fraction
from math import isqrt, prod
W = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
def four(k):
    h = 36*k*k; return (h+1, 2*h+1, h+5, h+7)
def fourh(n):
    h = 6*n*(n-1); return (h+1, 2*h+1, h+5, h+7)
def maskcount(fn, p): return sum(1 for k in range(p) if all(v % p for v in fn(k)))
D_sq = prod(Fraction(maskcount(four, p), p) for p in W)
D_hex = prod(Fraction(maskcount(fourh, p), p) for p in W)
print("D_sq =", D_sq, "=", float(D_sq), " check 999999*D_sq =", float(999999*D_sq))
print("D_hex =", D_hex, "=", float(D_hex))
print("D_hex registered fraction match:", D_hex == Fraction(13049020651371705000, 2440329979107120790847))
NMAX = 5_000_000
HMAX = 6*NMAX*(NMAX-1)
KMAX = isqrt(HMAX // 36)
print("HMAX =", HMAX, "KMAX =", KMAX, "36*KMAX^2 =", 36*KMAX*KMAX, "<= HMAX:", 36*KMAX*KMAX <= HMAX, "36*(KMAX+1)^2 > HMAX:", 36*(KMAX+1)**2 > HMAX)
print("max 2H+1 =", 2*HMAX+1, "isqrt =", isqrt(2*HMAX+1))
print("expected survivors squares in (1e6, KMAX]:", float((KMAX - 10**6)*D_sq))
print("expected survivors hexagram in (1e6, 5e6]:", float((NMAX - 10**6)*D_hex))
# two-value wheel densities for A and B at squares
def forbA(p): return sum(1 for k in range(p) if any(v % p == 0 for v in four(k)[:2]))
def forbB(p): return sum(1 for k in range(p) if any(v % p == 0 for v in four(k)[2:]))
DA = prod(Fraction(p - forbA(p), p) for p in W)
DB = prod(Fraction(p - forbB(p), p) for p in W)
print("DA =", float(DA), "DB =", float(DB), "expected A-survivors at k<=1e6:", float(10**6*DA), "B-survivors:", float(10**6*DB))
# class weights for hexagram phases
def classes():
    allowed37 = [n for n in range(37) if all(v % 37 for v in fourh(n))]
    cnt = {}
    for n3 in range(3):
        r = 0 if n3 in (0, 1) else 12
        for n37 in allowed37:
            s = (6*n37*(n37-1)) % 37
            K = (r - s) % 37
            cnt[K] = cnt.get(K, 0) + 1
    return cnt
cnt = classes()
groups = {}
for K, w in cnt.items(): groups.setdefault(w, []).append(K)
print("groups by weight:", {w: (sorted(v), len(v)*w) for w, v in sorted(groups.items(), reverse=True)})
print("total classes:", sum(cnt.values()))
# r split weights
print("P(r=12) = 1/3: classes with r=12:", sum(1 for _ in range(1)), "(n mod 3 = 2)")
# exact fisher helper sanity
from math import comb
def fisher_two_sided(a1, n1, a2, n2):
    m = a1 + a2; N = n1 + n2
    tot = comb(N, m)
    obs = comb(n1, a1)*comb(n2, a2)
    s = 0
    for x in range(max(0, m - n2), min(n1, m) + 1):
        pr = comb(n1, x)*comb(n2, m - x)
        if pr <= obs: s += pr
    return Fraction(s, tot)
print("fisher example 50/5314 vs 90/8100:", float(fisher_two_sided(50, 5314, 90, 8100)))
print("fisher gross example 20/7000 vs 80/6700:", float(fisher_two_sided(20, 7000, 80, 6700)))
# guard check: z^2 for S=1/2 vs 1 predicted at C=133 with X=A_w B_w/K sum ~ 171 (illustration only)
