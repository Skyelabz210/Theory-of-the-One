"""P2: Ramanujan classes among the primes, partition numbers to N = 1,100,006. Offline exact-integer batch (not a CRAM run)."""
import hashlib, os, sys, time
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as Fr
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, jacobi, kronecker, fisher_two_sided, frac_str, decimal_str

R = Run("P2", "offline exact-integer batch (not a CRAM run)")
N = 1100006
GUARD_NS = 900 * 10 ** 9


def build(n_max, signs=lambda k: 1 if k % 2 else -1, second=True, p0=1, guard=False):
    pos, neg, k = [], [], 1
    while k * (3 * k - 1) // 2 <= n_max:
        (pos if signs(k) > 0 else neg).append(k * (3 * k - 1) // 2)
        if second and k * (3 * k + 1) // 2 <= n_max:
            (pos if signs(k) > 0 else neg).append(k * (3 * k + 1) // 2)
        k += 1
    pos.sort(); neg.sort()
    p = [p0]
    t0 = time.monotonic_ns()
    for n in range(1, n_max + 1):
        t = 0
        for g in pos[:bisect_right(pos, n)]:
            t += p[n - g]
        for g in neg[:bisect_right(neg, n)]:
            t -= p[n - g]
        p.append(t)
        if guard and n % 5000 == 0 and time.monotonic_ns() - t0 > GUARD_NS:
            print("  TIME GUARD FIRED at n = %d of %d (share %s)" % (n, n_max, frac_str(Fr(n, n_max))))
            break
    return p


T = build(N, guard=True)
NE = len(T) - 1
FULL = NE == N
print("table built: N_eff = %d of %d" % (NE, N), flush=True)
P101 = primes_upto(101)
RAM = {(5, 4), (7, 5), (11, 6)}
rule = lambda l: pow(24, -1, l)
cnt = lambda l, d, hi=None: ((NE if hi is None else hi) - d) // l + 1
W = "m <= N_eff = %s" % format(NE, ",")


def stats(tab, l, d, step=None):
    """count, hits, first failing progression index of the class m = d mod step, tested mod l"""
    vals = tab[d::step or l]
    ff, h = None, 0
    for i, v in enumerate(vals):
        if v % l == 0:
            h += 1
        elif ff is None:
            ff = i
    return len(vals), h, ff


# ---- P2.1
R.node("P2.1a", "Table of p(n) by Euler's pentagonal recurrence with stated reference values", W)
R.eq("length", len(T), NE + 1)
R.eq("T[0..10]", T[:11], [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42])
R.eq("p(100)", T[100], 190569292)
for n, v in ((200, 3972999029388), (300, 9253082936723602), (1000, 24061467864032622473692149727991)):
    R.rec("p(%d) = %d, equals reference: %s" % (n, T[n], T[n] == v))
sys.set_int_max_str_digits(0)
h = hashlib.sha256()
for n, v in enumerate(T):
    h.update(b"%d %x\n" % (n, v))
R.rec("p(N_eff) has %d digits, %d bits; sha256 of the stream 'n p(n)' with p(n) in hexadecimal = %s" % (len(str(T[NE])), T[NE].bit_length(), h.hexdigest()))
R.rec("deviation from the prereg text: the fingerprint uses hexadecimal, not decimal, digits (decimal conversion of 1.1 million values is slow); it is a recorded item, not a gate")
R.obs("N_eff = %d, p(100) = %d, p(N_eff) has %d digits" % (NE, T[100], len(str(T[NE]))))

R.node("P2.1b", "Independent dp over parts equals the table", "n <= 300")
dp = [1] + [0] * 300
for part in range(1, 301):
    for s in range(part, 301):
        dp[s] += dp[s - part]
R.eq("equal entries", sum(a == b for a, b in zip(dp, T)), 301)
R.obs("301 of 301 equal: %s" % (dp == T[:301]))

R.node("P2.1c", "n p(n) = sum sigma(k) p(n-k)", "every n in [1,3000] and j*(N_eff//32), j = 1..32, and N_eff")
sig = [0] * (NE + 1)
for d in range(1, NE + 1):
    for m in range(d, NE + 1, d):
        sig[m] += d
from operator import mul


def euler_sum(tab, n):
    return sum(map(mul, sig[1:n + 1], reversed(tab[0:n])))


bad = [n for n in range(1, 3001) if n * T[n] != euler_sum(T, n)]
pts = [j * (NE // 32) for j in range(1, 33)] + [NE]
bad2 = [n for n in pts if n * T[n] != euler_sum(T, n)]
R.eq("n <= 3000 disagreements", bad, [])
R.eq("33 far points disagreements", bad2, [])
R.obs("0 disagreements at 3000 + 33 points: %s; last point n = %d" % (not bad and not bad2, NE))

R.node("P2.1d", "p is positive and nondecreasing, strictly for n >= 1", W)
R.gate("monotone", all(T[n + 1] > T[n] for n in range(1, NE)) and T[1] >= T[0] and min(T) >= 1)
R.obs("%d consecutive comparisons hold" % NE)

R.node("P2.1e", "Five mutants are caught by the oracles", "n <= 300; corruption at m0 = N_eff//2 + 4")
for lab, kw in (("(i) all plus", dict(signs=lambda k: 1)), ("(ii) one family", dict(second=False)), ("(iv) p(0)=2", dict(p0=2))):
    m = build(300, **kw)
    f = next((n for n in range(301) if m[n] != dp[n]), None)
    R.mutant(lab, f is not None, "first disagreement n = %s" % f)
gs = sorted([k * (3 * k - 1) // 2 for k in range(1, 16)] + [k * (3 * k + 1) // 2 for k in range(1, 15)])
m = [1]
for n in range(1, 301):
    m.append(sum((1 if i % 2 == 0 else -1) * m[n - g] for i, g in enumerate(gs) if g <= n))
f = next((n for n in range(301) if m[n] != dp[n]), None)
R.mutant("(iii) alternate every term", f is not None, "first disagreement n = %s" % f)
m0 = NE // 2 + 4
T[m0] += 1
diff = euler_sum(T, NE) - NE * T[NE]
T[m0] -= 1
R.mutant("(v) one entry +1", diff == sig[NE - m0] and diff != 0, "difference %d = sigma(N_eff - m0) = %d" % (diff, sig[NE - m0]))
R.obs("5 of 5 mutants caught")

# ---- P2.2
CL = {}
for l in P101:
    for d in range(l):
        CL[l, d] = stats(T, l, d)
rate = lambda k: Fr(CL[k][1], CL[k][0])

R.node("P2.2a", "The slice statistics equal a direct double loop on all 1,161 classes", "m <= 20,000")
R.eq("classes", len(CL), 1161)
sub = T[:20001]
ok = 0
for l in P101:
    c = [0] * l; hh = [0] * l; first = [None] * l
    for m_ in range(20001):
        q = m_ % l
        if sub[m_] % l == 0:
            hh[q] += 1
        elif first[q] is None:
            first[q] = c[q]
        c[q] += 1
    ok += sum(stats(sub, l, d) == (c[d], hh[d], first[d]) for d in range(l))
R.eq("classes equal", ok, 1161)
R.obs("%d of 1161 classes agree" % ok)

R.node("P2.2b", "Exactly the classes (5,4), (7,5), (11,6) have rate 1", "all 1,161 classes with l <= 101, " + W)
print("  table: l delta count hits rate first_failing_n")
for (l, d), (c, hh, ff) in CL.items():
    print("  C %d %d %d %d %s %s %s" % (l, d, c, hh, frac_str(Fr(hh, c)), decimal_str(Fr(hh, c)), ff))
ones = {k for k in CL if rate(k) == 1}
R.eq("rate-1 classes", sorted(ones), sorted(RAM))
R.obs("rate-1 classes %s of 1161" % sorted(ones))

R.node("P2.2c", "Counts and hits of the three classes in three windows", W + "; m <= 300,000; n = 0..100,000")
if not FULL:
    R.not_run("time guard fired at N_eff = %d of %d; the full-window count and the n = 0..100,000 gates did not run" % (NE, N))
R.eq("full counts = hits", [(CL[k][0], CL[k][1]) for k in sorted(RAM)], [(cnt(*k),) * 2 for k in sorted(RAM)])
if FULL:
    R.eq("predicted counts", [CL[k][0] for k in sorted(RAM)], [220001, 157144, 100001])
R.eq("m <= 300,000", [stats(T[:300001], *k)[:2] for k in sorted(RAM)], [(60000, 60000), (42857, 42857), (27273, 27273)])
if FULL:
    R.eq("n = 0..100,000", [sum(v % l == 0 for v in T[d:l * 100000 + d + 1:l]) for l, d in sorted(RAM)], [100001] * 3)
R.obs("counts %s, all hits" % [CL[k][0] for k in sorted(RAM)])

R.node("P2.2d", "Every other class has a failing index in the window", "1,158 classes")
oth = {k: v[2] for k, v in CL.items() if k not in RAM}
R.eq("classes without a failing index", [k for k, v in oth.items() if v is None], [])
for lab, sel in (("l > 11", [k for k in oth if k[0] > 11]), ("l <= 11", [k for k in oth if k[0] <= 11])):
    mx = max(oth[k] for k in sel)
    R.obs("%s: largest first failing n = %d at %s" % (lab, mx, [k for k in sel if oth[k] == mx]))
R.rec("first failing n histogram: %s" % dict(sorted(Counter(oth.values()).items())))
R.rec("largest failing m_f = l n + delta: %s" % (max((k[0] * v + k[1], k) for k, v in oth.items()),))

first = lambda l, d, v: sum(x % l == 0 for x in T[d::l][:v])
R.node("P2.2e", "The repository's l = 13 figures", "n = 0..199 and n = 0..99")
R.eq("(13,6) over 200", first(13, 6, 200), 21)
got = {d: first(13, d, 100) for d in range(13)}
R.eq("hits per delta over 100", got, {0: 2, 1: 7, 2: 6, 3: 8, 4: 3, 5: 8, 6: 13, 7: 5, 8: 10, 9: 5, 10: 9, 11: 10, 12: 10})
R.eq("T[6] mod 13", (T[6], T[6] % 13), (11, 11))
R.obs("21 of 200 at delta 6; best of 100 is delta 6 with 13")

R.node("P2.2f", "The best delta at l = 13 still has a rate that rounds to 10.5% in the full window", W)
b = max(rate((13, d)) for d in range(13))
bd = [d for d in range(13) if rate((13, d)) == b]
R.gate("in [209/2000, 211/2000)", Fr(209, 2000) <= b < Fr(211, 2000), "best rate %s = %s at delta %s" % (frac_str(b), decimal_str(b), bd))
R.obs("best delta %s, rate %s" % (bd, decimal_str(b)))
for v in (100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, None):
    vv = v or CL[13, 12][0]
    hs = [first(13, d, vv) for d in range(13)]
    R.rec("first %d values: best delta %s with %s; delta 6: %s" % (vv, [d for d in range(13) if hs[d] == max(hs)], decimal_str(Fr(max(hs), vv)), decimal_str(Fr(hs[6], vv))))
for l, nz, tot in ((13, 2109831, 2307692), (17, 1656835, 1764706), (19, 1490135, 1578948), (23, 1239197, 1304348), (29, 398523, 413793), (31, 374345, 387097)):
    q = Fr(tot - nz, tot); c, hh, _ = CL[l, rule(l)]
    z2 = (Fr(hh, c) - q) ** 2 / (q * (1 - q) * (Fr(1, c) + Fr(1, tot)))
    R.rec("l = %d: 30M-entry casebook zero fraction %s; this window, rule class delta = %d: %s; z^2 of the difference %s; chance 1/l %s" % (l, decimal_str(q), rule(l), decimal_str(Fr(hh, c)), decimal_str(z2), decimal_str(Fr(1, l))))

R.node("P2.2g", "Classes (23,1) and (73,70) have 0 hits in the first 20 values", "n = 0..19")
R.eq("hits", (first(23, 1, 20), first(73, 70, 20)), (0, 0))
R.obs("0 and 0 hits")
for l in (23, 73):
    hs = [first(l, d, 20) for d in range(l)]
    R.rec("l = %d best over n = 0..19: %d hits at delta %s" % (l, max(hs), [d for d in range(l) if hs[d] == max(hs)]))

R.node("P2.2h", "The 0% figure holds in the full window", W)
R.eq("rates (23,1), (73,70)", (rate((23, 1)), rate((73, 70))), (0, 0))
R.obs("(23,1): %d of %d = %s; (73,70): %d of %d = %s" % (CL[23, 1][1], CL[23, 1][0], decimal_str(rate((23, 1))), CL[73, 70][1], CL[73, 70][0], decimal_str(rate((73, 70)))))

R.node("P2.2i", "No class with 13 <= l <= 101 comes near rate 1 (largest rate below 1/2)", "1,133 classes as registered; the number found is printed")
big = [k for k in CL if k[0] >= 13]
mx = max(big, key=rate)
R.gate("max rate < 1/2", rate(mx) < Fr(1, 2), "%s at %s; classes with l >= 13: %d" % (decimal_str(rate(mx)), mx, len(big)))
R.obs("largest rate %s at %s over %d classes" % (decimal_str(rate(mx)), mx, len(big)))
edges = [Fr(0), Fr(1, 2), Fr(3, 4), Fr(1), Fr(5, 4), Fr(3, 2), Fr(2)]
hb = Counter(bisect_right(edges, k[0] * rate(k)) - 1 for k in big)
R.rec("rho = l * rate histogram, bins from %s: %s" % ([frac_str(e) for e in edges], [hb[i] for i in range(7)]))
z2 = {k: Fr((k[0] * CL[k][1] - CL[k][0]) ** 2, CL[k][0] * (k[0] - 1)) for k in big}
R.rec("classes with z^2 > 9, 16, 25: %s" % [sum(v > t for v in z2.values()) for t in (9, 16, 25)])
R.rec("ten largest z^2: %s" % [(k, decimal_str(z2[k], 2), "rho " + decimal_str(k[0] * rate(k), 4), "rule class" if k[1] == rule(k[0]) else "") for k in sorted(z2, key=z2.get, reverse=True)[:10]])
for l in P101:
    rs = [rate((l, d)) for d in range(l)]
    allz = Fr(sum(CL[l, d][1] for d in range(l)), NE + 1)
    R.rec("l = %d: min %s, max %s at %s, all m %s, rho %s" % (l, decimal_str(min(rs)), decimal_str(max(rs)), [d for d in range(l) if rs[d] == max(rs)], decimal_str(allz), decimal_str(l * allz)))

R.node("P2.2j", "Classifier mutants do not look Ramanujan", W)
skipped_iii = []
for l, d in sorted(RAM):
    for s in (1, -1):
        v = T[d + s::l]; hh = sum(x % l == 0 for x in v)
        R.mutant("(i) shift %+d of (%d,%d)" % (s, l, d), hh < len(v), "%d of %d" % (hh, len(v)))
    v = T[d::l]; hh = sum(x % (l + 1) == 0 for x in v)
    R.mutant("(ii) (%d,%d) tested mod %d" % (l, d, l + 1), hh < len(v), "%d of %d" % (hh, len(v)))
    m1 = 500000 + (d - 500000) % l
    if m1 > NE:                                   # the time guard cut the table below this mutant's index: skip it, say so (reviewer finding on PR 40)
        skipped_iii.append(m1)
        continue
    T[m1] += 1
    now = {(a, e) for a in (5, 7, 11) for e in range(a) if stats(T, a, e)[2] is None}
    T[m1] -= 1
    R.mutant("(iii) one entry of (%d,%d)" % (l, d), now == RAM - {(l, d)}, "rate-1 set becomes %s" % sorted(now))
now = [(l, d) for l in (2, 3, 5, 7, 11, 13) for d in range(l) if all((x + 1) % l == 0 for x in T[d::l])]
R.mutant("(iv) table + 1", now == [], "rate-1 classes %s" % now)
if skipped_iii:
    R.not_run("N_eff = %d: mutant (iii) needs table indices %s and was skipped" % (NE, skipped_iii))
R.obs("%d mutant checks made" % (13 - len(skipped_iii)))


def survivors(l):
    out, hist, mx_ = [], Counter(), (-1, None)
    for d in range(l):
        n = 0
        while l * n + d <= NE and T[l * n + d] % l == 0:
            n += 1
        if l * n + d > NE:
            out.append((l, d))
        else:
            hist[n] += 1
            mx_ = max(mx_, (n, (l, d)))
    return out, hist, mx_


R.node("P2.2k", "No first-order class with 101 < l <= 10,000 has rate 1", "every delta, " + W)
S_, H_, M_, nc, ps = [], Counter(), (-1, None), 0, [l for l in primes_upto(10000) if l > 101]
for l in ps:
    s, hi, mx_ = survivors(l); S_ += s; H_ += hi; M_ = max(M_, mx_); nc += l
R.eq("survivors", S_, [])
R.eq("positive control l = 5, 7, 11", [k for l in (5, 7, 11) for k in survivors(l)[0]], sorted(RAM))
R.obs("%d primes, %d classes searched, %d survivors, largest first failing n = %s" % (len(ps), nc, len(S_), M_))
R.rec("first failing n histogram %s" % dict(sorted(H_.items())))

# ---- P2.3
full1 = {l for l, d in ones}
R.node("P2.3a", "Lanes of S6 with a rate-1 class are 5, 7, 11; lanes 2, 3, 13 and 17, 19, 23 have none", W)
R.eq("S6 lanes", [l for l in (2, 3, 5, 7, 11, 13) if l in full1], [5, 7, 11])
R.eq("17, 19, 23", [l for l in (17, 19, 23) if l in full1], [])
for l in (2, 3, 5, 7, 11, 13, 17, 19, 23):
    rs = [rate((l, d)) for d in range(l)]
    rd = rule(l) if l > 3 else None
    R.rec("lane %d: rule delta %s rate %s; best %s rate %s; %s%s" % (l, rd, decimal_str(rs[rd]) if rd is not None else "-", [d for d in range(l) if rs[d] == max(rs)], frac_str(max(rs)), "class with rate 1 in window" if l in full1 else "none", " ; every delta " + str([decimal_str(x) for x in rs]) if l < 5 else ""))
R.obs("lanes with a rate-1 class: [5, 7, 11]")
R.node("P2.3b", "Tiers and groupings against the rate-1 lanes", "computed from P2.3a")
for lab, grp, want in (("measurement {5,7,11}", (5, 7, 11), [5, 7, 11]), ("fabric {2,3}", (2, 3), []), ("boundary {13}", (13,), []), ("transport core", (3, 7, 11, 13), [7, 11]), ("parking {2,5}", (2, 5), [5])):
    R.eq(lab, [l for l in grp if l in full1], want)
R.rec("pairs: " + ", ".join("%s: %s" % (p, [l for l in p if l in full1]) for p in ((5, 7), (7, 11), (11, 13), (3, 5))))
R.obs("measurement tier = rate-1 lanes; transport core holds 7 and 11; parking holds 5")

# ---- P2.4
odd = [l for l in P101 if l > 2]
R.node("P2.4a", "-1 is a square mod l exactly for l = 1 mod 4", "odd primes l <= 101")
R.eq("skill table", {l: (l % 4, "yes" if jacobi(-1, l) == 1 else "no") for l in (5, 7, 11, 13)}, {5: (1, "yes"), 7: (3, "no"), 11: (3, "no"), 13: (1, "yes")})
R.eq("three routes disagree at", [l for l in odd if not (jacobi(-1, l) == (1 if any((x * x + 1) % l == 0 for x in range(l)) else -1) == (-1) ** ((l - 1) // 2) == (1 if l % 4 == 1 else -1))], [])
R.obs("%d odd primes agree by three routes; l = 2 is degenerate (Kronecker (-1/2) = %d)" % (len(odd), kronecker(-1, 2)))
R.node("P2.4b", "Contingency table of rate-1 status against l mod 4", "primes 5 <= l <= 101")
p5 = [l for l in P101 if l >= 5]
tb = [[sum((l in full1) == r and l % 4 == q for l in p5) for q in (3, 1)] for r in (True, False)]
R.eq("table", tb, [[2, 1], [10, 11]])
pv = fisher_two_sided(*tb[0], *tb[1])
R.obs("table %s, exact two-sided Fisher p = %s; three positives give almost no power" % (tb, frac_str(pv)))
R.node("P2.4c", "l mod 4 does not decide rate-1 status in either direction", "primes l <= 101")
R.eq("3 mod 4 without", [l for l in P101 if l % 4 == 3 and l not in full1], [3, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83])
R.eq("1 mod 4 without", [l for l in P101 if l % 4 == 1 and l not in full1], [13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101])
R.gate("5 is 1 mod 4 with", 5 in full1)
R.obs("both lists as registered; 5 = 1 mod 4 has a rate-1 class")
R.node("P2.4d", "(1-24d | l) = (-1 | l)(24d-1 | l)", "every delta, primes 5 <= l <= 101")
R.eq("exceptions", [(l, d) for l in p5 for d in range(l) if jacobi(1 - 24 * d, l) != jacobi(-1, l) * jacobi(24 * d - 1, l)], [])
for l in p5:
    g = {1: [0, 0], -1: [0, 0], 0: [0, 0]}
    for d in range(l):
        e = jacobi(24 * d - 1, l); g[e][0] += CL[l, d][0]; g[e][1] += CL[l, d][1]
    R.rec("l = %d (%d mod 4): rho(e=0) %s, rho(+1) %s, rho(-1) %s" % (l, l % 4, *(decimal_str(Fr(l * g[e][1], g[e][0]), 4) for e in (0, 1, -1))))
R.obs("0 exceptions in %d pairs" % sum(p5))
R.node("P2.4e", "Mutant rule '(-1|l) = +1 iff l = 3 mod 4' is refused", "odd primes l <= 101")
f = [l for l in odd if (jacobi(-1, l) == 1) != (l % 4 == 3)]
R.mutant("swapped rule", 5 in f, "disagrees at %d primes, 5 among them" % len(f))
R.obs("%d disagreements" % len(f))


# ---- P2.5
def val(x, l):
    v = 0
    while x % l == 0:
        x //= l; v += 1
    return v


R.node("P2.5a", "p(25n+24), p(49n+47), p(121n+116) vanish mod 25, 49, 121", W)
for q, d in ((25, 24), (49, 47), (121, 116)):
    v = T[d::q]
    R.eq("mod %d" % q, sum(x % q == 0 for x in v), len(v))
R.obs("counts %s all hits" % [len(T[d::q]) for q, d in ((25, 24), (49, 47), (121, 116))])
R.node("P2.5b", "Towers l^a, a = 1..4, hold with exponent a for 5 and 11 and floor(a/2)+1 for 7", W)
printed = {}
for l in (5, 7, 11):
    for a in range(1, 5):
        q = l ** a; d = pow(24, -1, q); v = T[d::q]; mn = min(val(x, l) for x in v)
        e = a if l != 7 else a // 2 + 1
        printed[l, a] = mn >= a
        R.gate("(%d,%d)" % (l, a), mn >= e, "class %d mod %d, %d values, least valuation %d, needed %d" % (d, q, len(v), mn, e))
R.obs("12 of 12 classes checked")
R.node("P2.5c", "The printed form (modulus l^a) holds for all 12 classes", W)
R.eq("classes where it does not hold", [k for k, v in printed.items() if not v], [])
R.obs("holds at %d of 12; not at %s" % (sum(printed.values()), [k for k, v in printed.items() if not v]))
R.node("P2.5d", "Shifted classes and one-higher powers are refused", W)
for l, q, d in ((5, 25, 24), (7, 49, 47), (11, 121, 116)):
    for lab, v, mod in (("shift +1", T[d + 1::q], q), ("shift -1", T[d - 1::q], q), ("mod l^3", T[d::q], l ** 3)):
        hh = sum(x % mod == 0 for x in v)
        R.mutant("%d %s" % (q, lab), hh < len(v), "%d of %d" % (hh, len(v)))
R.obs("9 of 9 checked")

# ---- P2.6
R.node("P2.6a", "24*4, 24*5, 24*6 = 1 mod 5, 7, 11 and 13; the rule class by two routes", "primes 5 <= l <= 101")
R.eq("residues", (96 % 5, 120 % 7, 144 % 11, 144 % 13), (1, 1, 1, 1))
R.eq("routes disagree at", [l for l in p5 if [d for d in range(l) if 24 * d % l == 1] != [rule(l)]], [])
R.eq("24 is a unit mod 2, 3", (gcd(24, 2) == 1, gcd(24, 3) == 1), (False, False))
R.obs("144 = 11*13 + 1 gives delta 6 for both 11 and 13")
R.node("P2.6b", "Every rate-1 class satisfies 24 delta = 1 mod l", W)
R.eq("exceptions", [k for k in ones if 24 * k[1] % k[0] != 1], [])
R.obs("3 of 3")
R.node("P2.6c", "The rule class is not rate 1 for 13 <= l <= 101", W)
R.eq("rate-1 rule classes", [l for l in p5 if l >= 13 and rate((l, rule(l))) == 1], [])
R.obs("0 of %d" % len([l for l in p5 if l >= 13]))
R.node("P2.6d", "Table of the rule class for every prime is complete", "primes l <= 101")
rows = 0
for l in p5:
    rs = [rate((l, d)) for d in range(l)]; r = rs[rule(l)]; rk = 1 + sum(x > r for x in rs)
    R.rec("l = %d delta_rule %d rate %s rho %s rank %d of %d unique best %s" % (l, rule(l), decimal_str(r), decimal_str(l * r, 4), rk, l, rk == 1 and rs.count(r) == 1)); rows += 1
R.eq("rows", rows, 24)
R.obs("24 rows; rule class is the unique best at l = %s" % [l for l in p5 if sum(rate((l, d)) >= rate((l, rule(l))) for d in range(l)) == 1])
R.node("P2.6e", "At l = 13 the rule delta 6 is the unique best delta", W)
R.eq("best deltas", bd, [6])
R.obs("best %s" % bd)
R.node("P2.6f", "Mutants of the rule are refused", W)
for l in (5, 7, 11):
    for lab, d in (("-24^-1", -rule(l) % l), ("12^-1", pow(12, -1, l))):
        R.mutant("l = %d %s: delta %d" % (l, lab, d), rate((l, d)) < 1, decimal_str(rate((l, d))))
R.obs("6 of 6 checked")

# ---- P2.7
want = {35: 19, 55: 39, 77: 61, 385: 369}
R.node("P2.7a", "Composite classes 35, 55, 77, 385", W)
for q, d in want.items():
    f = [x for x in range(q) if all(x % l == e for l, e in RAM if q % l == 0)]
    v = T[d::q]
    R.eq("offset mod %d" % q, f, [d])
    R.eq("hits mod %d" % q, sum(x % q == 0 for x in v), len(v))
R.obs("offsets %s, counts %s, all hits" % (list(want.values()), [len(T[d::q]) for q, d in want.items()]))
R.node("P2.7b", "Mutants of 385 are refused", W)
for lab, d, q in (("shift +1", 370, 385), ("shift -1", 368, 385), ("mod 5005", 369, 5005)):
    v = T[d::385]; hh = sum(x % q == 0 for x in v)
    R.mutant(lab, hh < len(v), "%d of %d" % (hh, len(v)))
R.obs("3 of 3 checked")
R.node("P2.7c", "In 65 and 91 the misses are carried by lane 13 alone", W)
for q, d in ((65, 19), (65, 24), (91, 19)):
    v = T[d::q]; a = sum(x % q == 0 for x in v); b13 = sum(x % 13 == 0 for x in v)
    R.gate("(%d,%d)" % (q, d), a == b13 < len(v), "hits mod %d: %d, hits mod 13: %d, of %d; first 50: %d" % (q, a, b13, len(v), sum(x % q == 0 for x in v[:50])))
R.eq("repository 8/50 at (65,24), (91,19)", [sum(x % q == 0 for x in T[d::q][:50]) for q, d in ((65, 24), (91, 19))], [8, 8])
R.obs("hits mod 65 / 91 equal hits mod 13 in all three classes")

# ---- P2.8
dimM = lambda k: 0 if k % 2 or k < 4 else (k // 12 if k % 12 == 2 else k // 12 + 1)
dimS = lambda k: max(0, dimM(k) - 1)
mono = lambda k: sum(1 for a in range(k // 4 + 1) if (k - 4 * a) % 6 == 0)
R.node("P2.8a", "dim S_{l-1} = 0 exactly at the rate-1 primes", "primes 5 <= l <= 101")
R.eq("sets", [l for l in p5 if dimS(l - 1) == 0], sorted(full1))
R.obs("both sets are [5, 7, 11]; l = 2, 3 have dim 0 and no rate-1 class (outside l >= 5)")
R.node("P2.8b", "dim S_k closed form equals the E4, E6 monomial count minus 1", "k <= 100")
R.eq("disagreements", [k for k in range(3, 101) if dimS(k) != (max(0, mono(k) - 1) if k >= 4 else 0)], [])
R.obs("0 disagreements")
R.node("P2.8c", "Mutant floor(k/12) is refused", "4 <= k <= 100, k even")
f = [k for k in range(4, 101, 2) if k // 12 != max(0, mono(k) - 1)]
R.mutant("floor(k/12)", bool(f), "disagrees at k = %s" % f[:8])
R.obs("first disagreement k = %s" % f[0])
R.finish()
