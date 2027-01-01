# pilot for CY10 (37-adic tower and depth): exact integers only
import time
from math import gcd, isqrt
from itertools import compress
t0 = time.time()
A = 37
# 1. the fixed pair: minimal period of O(X) = (X mod 36, X mod 37)
def O(X): return (X % 36, X % 37)
per = [d for d in range(1, 1333) if all(O(X + d) == O(X) for X in range(-1500, 1500))]
print("periods d<=1332 of O over X in [-1500,1500):", per)
def K0(X): return X // 36
# which moduli m make K0 mod m constant on the fibers of O (X, X+1332 n)
const = [m for m in range(2, 2001) if all((K0(X + 1332*n) - K0(X)) % m == 0 for X in range(-1332, 1332) for n in (1, 2, -1))]
print("moduli m in 2..2000 with K0 mod m fiber-constant (pair, t=0):", const)
# t=0 read
print("K0 mod 37 == (r - s) mod 37 for X in [-2664, 2664):", all(K0(X) % 37 == (X % 36 - X % 37) % 37 for X in range(-2664, 2664)))
# K1 not a function of O
print("K1(0), K1(1332):", K0(0)//37, K0(1332)//37, "O equal:", O(0) == O(1332))
# 2. tower
def tower_check(t, k, r):
    q = A**t; H = 36*q; An = 37*q
    X = H*k + r
    rt, st = X % H, X % An
    delta = rt - st
    return delta % q == 0 and (delta // q) % 37 == k % 37
cnt = 0; bad = 0
for t in range(13):
    q = A**t; H = 36*q
    for k in range(-74, 111):
        for r in (0, 1, H-1, H//2, (982451653*(t+1)) % H):
            cnt += 1
            if not tower_check(t, k, r): bad += 1
print("tower checks:", cnt, "failures:", bad)
cnt1 = 0; bad1 = 0
for t in range(7):
    q = A**t; H = 36*q
    for k in range(37):
        for r in (0, 1, H-1, H//2):
            cnt1 += 1
            if not tower_check(t, k, r): bad1 += 1
print("owner's 1,036:", cnt1, bad1)
# mutants
def mut_s_plus1(t, k, r):
    q = A**t; H = 36*q; An = 37*q
    X = H*k + r
    rt, st = X % H, (X % An) + 1
    delta = rt - st
    return (delta % q == 0), ((delta // q) % 37 if delta % q == 0 else None)
m1_t0 = [(mut_s_plus1(0, k, r)[0], mut_s_plus1(0, k, r)[1] == (k - 1) % 37) for k in range(37) for r in (0, 1, 35, 18)]
print("m1 at t=0: all undetected & digit shifted by -1:", all(a and b for a, b in m1_t0), len(m1_t0))
m1_t1 = [mut_s_plus1(t, k, r)[0] for t in range(1, 8) for k in range(-20, 21) for r in (0, 1, 36*37**t-1, 36*37**t//2)]
print("m1 at t>=1: detected count", sum(1 for x in m1_t1 if not x), "of", len(m1_t1))
# general perturbation: delta multiple of q undetected, digit shift -delta/q
ok = True; und = det = 0
for t in (1, 2):
    q = A**t; H = 36*q; An = 37*q
    for X in (0, 12345, -98765, 36*q*5 + 17):
        rt, st0 = X % H, X % An
        for d in range(-3*q, 3*q + 1):
            delta = rt - (st0 + d)
            lock = delta % q == 0
            if lock:
                und += 1
                if (delta // q) % 37 != ((X // H) - d // q) % 37: ok = False
                if d % q != 0: ok = False
            else:
                det += 1
                if d % q == 0: ok = False
print("perturbation law: undetected iff q | d, shift -d/q:", ok, "undetected", und, "detected", det)
# m2 wrong divisor
m2 = sum(1 for t in range(1, 5) for k in range(37) if ((( (36*A**t*k) % (36*A**t) - ((36*A**t*k) % (37*A**t))) // A**(t-1)) % 37) != k)
print("m2 divisor 37^(t-1): mismatches over t=1..4, k 0..36 (r=0):", m2, "of", 4*37)
# 3. K_t = floor(K_{t-1}/37), digits, trailing-zero depth
okf = all((X // (36*37**t)) == (X // (36*37**(t-1))) // 37 for X in range(-100000, 100000, 997) for t in range(1, 8))
print("K_t = floor(K_{t-1}/37):", okf)
def digits_from_levels(X, T):
    ds = []
    for t in range(T + 1):
        q = 37**t; H = 36*q; An = 37*q
        rt, st = X % H, X % An
        ds.append(((rt - st)//q) % 37)
    return ds
X = 36*(5 + 7*37 + 11*37**2 + 0*37**3 + 13*37**4) + 17
print("digits:", digits_from_levels(X, 5), "expect [5,7,11,0,13,0]")
for j in range(5):
    Xj = 36 * (37**j * 5) + 11
    print("trailing zero depth j", j, digits_from_levels(Xj, 6))
# fiber-constant moduli per level t
for t in range(4):
    P = 36 * 37**(t+1)
    cm = [m for m in range(2, 2001) if all((K0(X + P*n) - K0(X)) % m == 0 for X in range(0, 5000, 37) for n in (1, 2, -1))]
    print("level", t, "fiber-constant moduli m<=2000:", cm)
# level-t observation determines K0 mod 37^(t+1): K0 = (s_t - r_0) * 36^-1 mod 37^(t+1)
okk = True
for t in range(0, 5):
    mod = 37**(t+1); inv = pow(36, -1, mod)
    for X in range(-3000, 3000, 7):
        r0 = X % 36; st = X % mod
        if ((st - r0) * inv) % mod != (X // 36) % mod: okk = False
print("K0 mod 37^(t+1) from (r0, s_t) with the inverse of 36:", okk, " inverse of 36 mod 37^2:", pow(36, -1, 37**2), "= -(1+37) mod 37^2:", (-(1 + 37)) % 37**2)
# 4. contract tie: K_overlap
def k_overlap(H, An, r, s):
    d = gcd(H, An); m = H // d; a = An // d
    if (s - r) % d: return None
    return (((s - r)//d) * pow(m, -1, a)) % a if a > 1 else 0
okc = True; cc = 0
for t in range(13):
    q = 37**t; H = 36*q; An = 37*q
    for k in range(-74, 111):
        for r in (0, 1, H-1, H//2):
            X = H*k + r
            cc += 1
            if k_overlap(H, An, X % H, X % An) != k % 37 or gcd(H, An) != q: okc = False
print("contract K_overlap equals the paper's digit:", okc, cc)
# lock refusal counts for foreign splices
for t in range(0, 4):
    q = 37**t; H = 36*q; An = 37*q
    d = gcd(H, An)
    # pairs (X, X') over one period of 36*37 (t=0,1) or sample for t=2,3
    if t <= 1:
        Xs = range(0, 36*37)
        adm = sum(1 for X in Xs for Y in Xs if (X % H - Y % An) % d == 0)
        tot = len(Xs)**2
    else:
        Xs = range(0, 36*37**2, 7); Ys = range(0, 36*37**2, 11)
        adm = sum(1 for X in Xs for Y in Ys if (X % H - Y % An) % d == 0); tot = len(Xs)*len(Ys)
    print("t", t, "d", d, "admitted", adm, "of", tot, "fraction", adm/tot, "refused", tot - adm)
# 5. valuation ladder
def val(n, p):
    v = 0
    while n % p == 0: n //= p; v += 1
    return v
for P0 in (36, 30030):
    P = P0; vs = []
    for t in range(13):
        vs.append(val(P, 37)); P = P*(P+1)
    print("P0", P0, "v_37:", vs)
# prime sieve to 1e5
LIM = 10**5
sv = bytearray(b"\x01")*(LIM+1); sv[0] = sv[1] = 0
for i in range(2, isqrt(LIM)+1):
    if sv[i]: sv[i*i::i] = bytes(len(range(i*i, LIM+1, i)))
primes = list(compress(range(LIM+1), sv))
print("primes <= 1e5:", len(primes))
for P0 in (36, 30030):
    Ps = []
    P = P0
    for t in range(9):
        Ps.append(P); P = P*(P+1)
    frozen = 0; firsts = {}
    bad = []
    for p in primes:
        seq = [val(Pt, p) for Pt in Ps]
        # form [0..0, v, v, v...]
        nz = [i for i, v in enumerate(seq) if v]
        if nz:
            s = nz[0]
            if all(v == seq[s] for v in seq[s:]) and all(v == 0 for v in seq[:s]):
                frozen += 1; firsts.setdefault(s, []).append((p, seq[s]))
            else:
                bad.append((p, seq))
        else:
            frozen += 1
    print("P0", P0, "primes <=1e5 with frozen valuation sequences:", frozen, "bad:", bad[:5], "first-rung census:", {s: len(v) for s, v in sorted(firsts.items())}, "rung0:", firsts.get(0), "rung1:", firsts.get(1), "rung2:", firsts.get(2))
# mutants: squaring ladder and P(P+2)
def ladder(P0, step, n):
    out = [P0]
    for _ in range(n): out.append(step(out[-1]))
    return out
sq = ladder(36, lambda P: P*P, 8)
print("squaring ladder v_2, v_3, v_37 of P0=36 squared:", [val(P, 2) for P in sq], [val(P, 3) for P in sq])
sq6 = ladder(6, lambda P: P*P, 4)
print("S_t = 6^(2^t):", sq6)
pp = ladder(36, lambda P: P*(P+2), 8)
print("P(P+2) ladder v_2:", [val(P, 2) for P in pp], "v_3:", [val(P, 3) for P in pp], "v_37:", [val(P, 37) for P in pp])
# 6. Fermat ladder
def trial_factor(n, lim=3*10**6):
    f = []
    d = 2
    while d * d <= n and d <= lim:
        while n % d == 0:
            f.append(d); n //= d
        d += 1 if d == 2 else 2
    if n > 1: f.append(n)
    return f
S = [6**(2**t) for t in range(0, 5)]
F = [s + 1 for s in S]
print("S:", S[:4], "F:", F)
for t in range(0, 5):
    fs = trial_factor(F[t])
    print("F_%d =" % t, F[t], "factors by trial division to the square root:", fs, "sqrt:", isqrt(F[t]))
print("98801 prime:", all(98801 % d for d in range(2, isqrt(98801)+1)), "17*98801 =", 17*98801)
Fs = [6**(2**t) + 1 for t in range(0, 11)]
print("pairwise gcd 1 (t<=10):", all(gcd(Fs[i], Fs[j]) == 1 for i in range(11) for j in range(i)), "F_t mod F_s == 2 for t>s:", all(Fs[t] % Fs[s] == 2 for t in range(11) for s in range(t)))
print("S_2 = 1296 = 36*6^2 (k=6), S_3 = 1679616 = 36*216^2 (k=216):", 36*6**2, 36*216**2, "3 anchors:", [36*k*k + 1 for k in (1, 6, 216)])
print("time", round(time.time() - t0, 1))
