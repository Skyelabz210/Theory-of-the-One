"""P4: prime gaps, family pairs, uniqueness statements, gap corridors of the transport core. Offline exact-integer batch (not a CRAM run)."""
import os, sys
from bisect import bisect_right
from fractions import Fraction as Fr
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, decimal_str

R = Run("P4", "offline exact-integer batch (not a CRAM run)")
X = 10 ** 6
PR = primes_upto(X + 100)
IS = bytearray(X + 101)
for p in PR:
    IS[p] = 1
S_R = {5, 7, 11}
T = [3, 7, 11, 13]
S6 = [2, 3, 5, 7, 11, 13]


def nxt(p):
    return PR[bisect_right(PR, p)]


def mean_gap(ps):
    return Fr(sum(nxt(p) - p for p in ps), len(ps))


def tele(ps):
    return Fr(nxt(ps[-1]) - ps[0], len(ps))


def upto(x):
    return PR[:bisect_right(PR, x)]


def window(a, b):
    return PR[bisect_right(PR, a):bisect_right(PR, b)]


D = lambda f: decimal_str(f, 6)

# ---- P4.1
lo = upto(11)
R.node("P4.1a", "Repository windows: 2..11 mean 11/5, (11,100] mean 22/5, ratio 2; 19..37 mean 22/5; telescoping", "primes <= 101")
R.eq("gaps after 2..11", [nxt(p) - p for p in lo], [1, 2, 2, 4, 2])
R.eq("mean <= 11", mean_gap(lo), Fr(11, 5))
hi = window(11, 100)
R.eq("count (11,100]", len(hi), 20)
R.eq("mean (11,100]", mean_gap(hi), Fr(22, 5))
R.eq("ratio", mean_gap(hi) / mean_gap(lo), 2)
R.eq("mean 19..37", mean_gap([19, 23, 29, 31, 37]), Fr(22, 5))
R.eq("telescoping", [mean_gap(w) == tele(w) for w in (lo, hi, [19, 23, 29, 31, 37])], [True, True, True])
R.obs("mean <= 11 = %s; mean (11,100] = %s over %d primes; ratio %s; 19..37 mean %s" % (mean_gap(lo), mean_gap(hi), len(hi), mean_gap(hi) / mean_gap(lo), mean_gap([19, 23, 29, 31, 37])))

R.node("P4.1b", "Windows (<= 11, (11, x]) for x = 10^2..10^6", "x <= 10^6")
rows = []
for x in (100, 1000, 10 ** 4, 10 ** 5, 10 ** 6):
    w = window(11, x)
    r = tele(w) / Fr(11, 5)
    rows.append((x, len(w), tele(w), r))
    print("   x = %7d: %6d primes, mean %s = %s, ratio %s = %s" % (x, len(w), tele(w), D(tele(w)), r, D(r)))
R.eq("exactly 2 at", [x for x, _, _, r in rows if r == 2], [100])
R.obs("ratios " + ", ".join("x=%d: %s" % (x, D(r)) for x, _, _, r in rows))

R.node("P4.1c", "Every x in [13, 10^6] where (11, x] gives ratio exactly 2", "13 <= x <= 10^6")
iv = []
for k in range(bisect_right(PR, 11), bisect_right(PR, X)):
    p = PR[k]
    cnt = k - 4
    if 5 * (PR[k + 1] - 13) == 22 * cnt:
        iv.append((p, PR[k + 1] - 1))
R.eq("contains [97, 100]", (97, 100) in iv, True)
R.rec("intervals: %s" % iv)
R.obs("%d intervals: %s" % (len(iv), iv[:20]))

R.node("P4.1d", "First n primes against the next n primes, n = 1..200", "first 401 primes")
rat = {n: Fr(PR[2 * n] - PR[n], PR[n] - 2) for n in range(1, 201)}
for n in list(range(1, 31)) + list(range(40, 201, 10)):
    print("   n = %3d ratio %s = %s" % (n, rat[n], D(rat[n])))
R.eq("n = 5", rat[5], Fr(18, 11))
h2 = [n for n in rat if rat[n] == 2]
R.rec("n with ratio exactly 2: %s" % h2)
R.obs("n = 5 ratio %s; exact-2 n: %s" % (rat[5], h2))

R.node("P4.1e", "All consecutive equal-length window pairs in the first 200 primes", "start i >= 1, i + 2n <= 201")
F200 = PR[:201]
pref = [0]
for i in range(200):
    pref.append(pref[-1] + (PR[i + 1] - PR[i]))
hits_a, hits_b = [], []
for i in range(1, 201):
    for n in range(1, (201 - i) // 2 + 1):
        a = pref[i - 1 + n] - pref[i - 1]; b = pref[i - 1 + 2 * n] - pref[i - 1 + n]
        if b == 2 * a:
            hits_a.append((i, n))
        if PR[i - 1 + 2 * n] - PR[i - 1 + n] == 2 * (PR[i - 1 + n] - PR[i - 1]):
            hits_b.append((i, n))
R.eq("direct = telescoped", hits_a, hits_b)
R.rec("exact-2 hits: %d; starting at i = 1: %s" % (len(hits_a), [h for h in hits_a if h[0] == 1]))
R.obs("%d exact-2 window pairs; at i = 1: %s" % (len(hits_a), [h for h in hits_a if h[0] == 1]))

# ---- P4.2
R.node("P4.2a", "Triples {5,7,11} and {13,23,73}: following gaps, means 8/3 and 16/3, ratio 2", "the six primes")
fa = [nxt(p) - p for p in (5, 7, 11)]; fb = [nxt(p) - p for p in (13, 23, 73)]
prv = lambda p: p - PR[bisect_right(PR, p) - 2]
R.eq("{5,7,11}", fa, [2, 4, 2]); R.eq("{13,23,73}", fb, [4, 6, 6])
R.eq("ratio", Fr(sum(fb), 3) / Fr(sum(fa), 3), 2)
R.rec("preceding gaps %s and %s" % ([prv(p) for p in (5, 7, 11)], [prv(p) for p in (13, 23, 73)]))
R.obs("means %s and %s = %s; ratio %s; preceding %s, %s" % (Fr(sum(fa), 3), Fr(sum(fb), 3), D(Fr(sum(fb), 3)), Fr(sum(fb), sum(fa)), [prv(p) for p in (5, 7, 11)], [prv(p) for p in (13, 23, 73)]))

R.node("P4.2b", "S_R against the other primes <= 101; larger windows recorded", "x <= 10^6")
u = upto(101); rest = [p for p in u if p not in S_R]
R.eq("S_R mean", mean_gap(sorted(S_R)), Fr(8, 3))
R.eq("rest mean", mean_gap(rest), Fr(93, 23))
for x in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6):
    rr = [p for p in upto(x) if p not in S_R]
    print("   x = %7d: rest mean %s, x / pi(x) = %s" % (x, D(mean_gap(rr)), D(Fr(x, len(upto(x))))))
R.obs("S_R mean 8/3; rest (23 primes) mean %s = %s; at 10^6 rest mean %s" % (mean_gap(rest), D(mean_gap(rest)), D(mean_gap([p for p in upto(X) if p not in S_R]))))

# ---- P4.3
R.node("P4.3a", "Sieve against trial division, n <= 20000", "n <= 20000")


def td(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


R.eq("disagreements", [n for n in range(20001) if bool(IS[n]) != td(n)], [])
R.obs("0 disagreements over 20001 integers")

isp = lambda n: 0 <= n <= X + 100 and IS[n] == 1
pX = upto(X)
flags = {"twin-lower": lambda p: isp(p + 2), "twin-upper": lambda p: isp(p - 2), "cousin-lower": lambda p: isp(p + 4), "cousin-upper": lambda p: isp(p - 4),
         "sexy-lower": lambda p: isp(p + 6), "sexy-upper": lambda p: isp(p - 6), "SG": lambda p: 2 * p + 1 <= X + 100 and isp(2 * p + 1), "safe": lambda p: p % 2 == 1 and isp((p - 1) // 2)}
R.node("P4.3b", "Flag and pair counts, p <= 10^6; twin pairs = 8169", "p <= 10^6")
fc = {k: sum(1 for p in pX if f(p)) for k, f in flags.items()}
pairs = {g: sum(1 for p in pX if p + g <= X and isp(p + g)) for g in (2, 4, 6)}
sgp = sum(1 for p in pX if 2 * p + 1 <= X and isp(2 * p + 1))
R.eq("twin pairs", pairs[2], 8169)
R.rec("flags %s; pairs g=2,4,6: %s; SG pairs with 2p+1 <= 10^6: %d" % (fc, pairs, sgp))
R.obs("twin %d, cousin %d, sexy %d, SG %d pairs; pi(10^6) = %d" % (pairs[2], pairs[4], pairs[6], sgp, len(pX)))

R.node("P4.3c", "Flag table for 2..23", "S6 and 17, 19, 23")
E = [2, 3, 5, 7, 11, 13, 17, 19, 23]
for p in E:
    print("   %2d %s" % (p, " ".join(k for k, f in flags.items() if f(p))))
R.eq("twin-lower", [p for p in E if flags["twin-lower"](p)], [3, 5, 11, 17])
R.eq("cousin-lower", [p for p in E if flags["cousin-lower"](p)], [3, 7, 13, 19])
R.eq("sexy-lower", [p for p in E if flags["sexy-lower"](p)], [5, 7, 11, 13, 17, 23])
R.eq("SG", [p for p in E if flags["SG"](p)], [2, 3, 5, 11, 23])
R.obs("twin-lower %s; cousin-lower %s; sexy-lower %s; SG %s" % ([p for p in E if flags["twin-lower"](p)], [p for p in E if flags["cousin-lower"](p)], [p for p in E if flags["sexy-lower"](p)], [p for p in E if flags["SG"](p)]))

R.node("P4.3d", "Twin midpoints = 0 mod 6 beyond (3,5); SG r > 3 has r = 2 mod 3; SG r > 5 has r mod 5 in {1,3,4}", "p <= 10^6")
tw = [p for p in pX if p > 3 and p + 2 <= X and isp(p + 2)]
R.eq("twin midpoints not 0 mod 6", [p for p in tw if (p + 1) % 6], [])
sg = [p for p in pX if 2 * p + 1 <= X and isp(2 * p + 1)]
R.eq("SG r > 3 not 2 mod 3", [p for p in sg if p > 3 and p % 3 != 2], [])
R.eq("SG r > 5 with r mod 5 not in {1,3,4}", [p for p in sg if p > 5 and p % 5 not in (1, 3, 4)], [])
R.obs("%d twin pairs, %d SG primes checked; r = 3 is the SG prime with r = 0 mod 3" % (len(tw), len(sg)))


# ---- P4.4
def memb(pairs_):
    out = {0: [], 1: [], 2: []}
    for a, b in pairs_:
        c = (a in S_R) + (b in S_R)
        out[c].append((a, b))
    return out


R.node("P4.4a", "Twin pairs with members in S_R: (3,5) one, (5,7) two, (11,13) one", "p + 2 <= 10^6")
m2 = memb([(p, p + 2) for p in pX if p + 2 <= X and isp(p + 2)])
R.eq("one", m2[1], [(3, 5), (11, 13)]); R.eq("two", m2[2], [(5, 7)])
R.obs("exactly one: %s; both: %s; with both members >= 5, exactly one: %s" % (m2[1], m2[2], [q for q in m2[1] if q[0] >= 5]))

R.node("P4.4b", "Cousin pairs: both only (7,11); exactly one only (3,7)", "p + 4 <= 10^6")
m4 = memb([(p, p + 4) for p in pX if p + 4 <= X and isp(p + 4)])
R.eq("both", m4[2], [(7, 11)]); R.eq("one", m4[1], [(3, 7)])
R.obs("both: %s; exactly one: %s" % (m4[2], m4[1]))

R.node("P4.4c", "Sexy and SG pairs by members in S_R", "p + 6 <= 10^6; 2p + 1 <= 10^6")
m6 = memb([(p, p + 6) for p in pX if p + 6 <= X and isp(p + 6)])
mS = memb([(p, 2 * p + 1) for p in pX if 2 * p + 1 <= X and isp(2 * p + 1)])
R.eq("sexy both", m6[2], [(5, 11)]); R.eq("sexy one", m6[1], [(7, 13), (11, 17)])
R.eq("SG both", mS[2], [(5, 11)]); R.eq("SG one", mS[1], [(2, 5), (3, 7), (11, 23)])
R.obs("sexy both %s, one %s; SG both %s, one %s" % (m6[2], m6[1], mS[2], mS[1]))


# ---- P4.5
def corridor(mod, ps, g):
    units = [r for r in range(mod) if gcd(r, mod) == 1]
    us = set(units)
    direct = sum(1 for r in units if (r + g) % mod in us)
    f = Fr(len(units))
    for p in ps:
        f *= 1 if g % p == 0 else Fr(p - 2, p - 1)
    return direct, f, len(units)


G = list(range(2, 31, 2))
R.node("P4.5a", "Corridor counts equal the product formula on 3003 (T) and 30030 (S6)", "even g in [2,30]")
cT = {g: corridor(3003, T, g) for g in G}
cM = {g: corridor(30030, S6, g) for g in G}
R.eq("T matches", sum(cT[g][0] == cT[g][1] for g in G), 15)
R.eq("S6 matches", sum(cM[g][0] == cM[g][1] for g in G), 15)
for g in G:
    print("   g = %2d: core %4d/1440 = %s ; S6 %4d/5760 = %s" % (g, cT[g][0], Fr(cT[g][0], 1440), cM[g][0], Fr(cM[g][0], 5760)))
R.obs("15 of 15 on 3003 and 15 of 15 on 30030; core g=2: %d, g=30: %d; S6 g=2: %d, g=30: %d" % (cT[2][0], cT[30][0], cM[2][0], cM[30][0]))

R.node("P4.5b", "Tie classes on the transport core; S6 ordering recorded", "even g in [2,30]")
cls = {}
for g in G:
    cls.setdefault(cT[g][0], []).append(g)
R.eq("only 3 | g class", [c for c in cls.values() if 6 in c][0], [6, 12, 18, 24, 30])
R.eq("no prime of T class", [c for c in cls.values() if 2 in c][0], [2, 4, 8, 10, 16, 20])
best = max(cM[g][0] for g in G)
R.rec("S6: strongest g = %s; weakest g = %s; core classes %s" % ([g for g in G if cM[g][0] == best], [g for g in G if cM[g][0] == min(cM[h][0] for h in G)], sorted(cls.values())))
R.obs("core classes %s; S6 strongest %s, weakest %s" % (sorted(cls.values()), [g for g in G if cM[g][0] == best], [g for g in G if cM[g][0] == min(cM[h][0] for h in G)]))

R.node("P4.5c", "Prime pairs (p, p+g), p + g <= 10^6: largest at 30, four smallest at {2,4,8,16}", "p + g <= 10^6")
pc = {g: sum(1 for p in pX if p + g <= X and IS[p + g]) for g in G}
order = sorted(G, key=lambda g: pc[g])
R.eq("largest", max(G, key=lambda g: pc[g]), 30)
R.eq("four smallest", sorted(order[:4]), [2, 4, 8, 16])
for g in G:
    print("   g = %2d: %6d pairs, share of pi(10^6) = %s%%" % (g, pc[g], decimal_str(Fr(100 * pc[g], len(pX)), 2)))
R.obs("counts %s; order ascending %s" % (pc, order))

R.node("P4.6a", "Skill tables and percentages re-read from the skill text", "uploads")
R.blocked("the skill text and Prime_family_forced are not present in this session")
R.obs("not run: inputs absent")
R.finish()
