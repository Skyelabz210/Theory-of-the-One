"""P2 run.py: Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of S_R = {5,7,11} in the tested window.
Registered preregistration: tests/P2/prereg.md (unchanged). Run kind: offline exact-integer batch (not a CRAM run): no S6 lanes or sisters are
loaded through the contract module, so there is no cram_preflight. Exact integers and Fractions only; no floats, no random module, no numpy,
no python-flint, no mpmath, no reconstruction formula, no Fermat inverse (inverses are pow(24, -1, m), extended Euclid, cross-checked by brute force).
One process. Every sweep is exhaustive over the window it prints.
"""
import hashlib, os, sys, time
from bisect import bisect_right
from fractions import Fraction
from math import gcd

sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt

T0 = time.monotonic_ns()
N = 1100006
GUARD_S = 900
RES = []          # (node, status, summary)


def P(*a):
    print(" ".join(str(x) for x in a))
    sys.stdout.flush()


def fmt(n):
    return "{:,}".format(n)


def secs():
    return (time.monotonic_ns() - T0) // 10 ** 9


def fr(x):
    x = Fraction(x)
    return "%d/%d" % (x.numerator, x.denominator)


def dec(x):
    return nt.decimal_str(Fraction(x), 6)


class Node:
    def __init__(self, nid, title, need=0):
        self.nid, self.gates, self.notrun = nid, [], None
        P("")
        P("== %s [offline exact-integer batch] == %s" % (nid, title))
        if NEFF < need:
            self.notrun = "window reduced to N_eff = %s, share = %s of the target N = %s; this node needs N_eff >= %s" % (fmt(NEFF), fr(Fraction(NEFF, N)), fmt(N), fmt(need))

    def gate(self, label, got, want, ok=None):
        if ok is None:
            ok = got == want
        self.gates.append((label, bool(ok)))
        P("  gate %s got %s | want %s | %s" % (label, got, want, "OK" if ok else "MISMATCH"))
        return ok

    def rec(self, text):
        P("  recorded " + text)

    def done(self, summary):
        if self.notrun:
            st = "NOT_RUN(%s)" % self.notrun
        else:
            bad = [l for l, ok in self.gates if not ok]
            st = "PASS" if not bad else "FAIL"
            if bad:
                summary += " | mismatching gates: %s" % bad
        RES.append((self.nid, st, summary))
        P("RESULT %s %s | %s" % (self.nid, st, summary))
        P("  (run time so far %d s)" % secs())


P("P2 run: Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of S_R = {5,7,11} in the tested window.")
P("Run kind: offline exact-integer batch (not a CRAM run): no S6 lanes, no sisters, no contract module, no cram_preflight.")
P("Target window: m = 0..%s (N = 11*100,000 + 6 = 121*9,090 + 116). Exact integers and Fractions only; one process; time guard %d s on the table build." % (fmt(N), GUARD_S))

# ------------------------------------------------------------------------------------------------ the table
PL, MI = [], []
k = 1
while True:
    a, b = k * (3 * k - 1) // 2, k * (3 * k + 1) // 2
    if a > N:
        break
    (PL if k % 2 else MI).append(a)
    if b <= N:
        (PL if k % 2 else MI).append(b)
    k += 1
PL.sort()
MI.sort()
tb = time.monotonic_ns()
T = [1]
GUARD = False
for n in range(1, N + 1):
    cp = bisect_right(PL, n)
    cm = bisect_right(MI, n)
    T.append(sum([T[n - g] for g in PL[:cp]]) - sum([T[n - g] for g in MI[:cm]]))
    if n % 5000 == 0:
        el = (time.monotonic_ns() - tb) // 10 ** 9
        if n % 100000 == 0:
            P("  table progress n = %s, %d s" % (fmt(n), el))
        if el >= GUARD_S and n < N:
            GUARD = True
            break
NEFF = len(T) - 1
TB = (time.monotonic_ns() - tb) // 10 ** 9
if GUARD:
    P("!!!!! TIME GUARD FIRED: table stopped at N_eff = %s after %d s (share %s of N = %s). Nodes that need more print NOT_RUN. !!!!!" % (fmt(NEFF), TB, fr(Fraction(NEFF, N)), fmt(N)))
else:
    P("  table built: N_eff = %s = N (guard not fired), %d s" % (fmt(NEFF), TB))

# residues of T for every prime l <= 101
PR101 = nt.primes_upto(101)
RL = {l: [t % l for t in T] for l in PR101}
P("  residue lists mod the %d primes <= 101 built, %d s" % (len(PR101), secs()))


def cls(l, d, R=None, lim=None, nmax=None):
    """count, hits, first failing n of the class m = d (mod l), m <= lim (default N_eff), n <= nmax: slice method"""
    R = RL[l] if R is None else R
    s = R[d:(lim if lim is not None else NEFF) + 1:l]
    if nmax is not None:
        s = s[:nmax + 1]
    h = s.count(0)
    ff = next((i for i, v in enumerate(s) if v), None)
    return len(s), h, ff


def cls_mod(mod, d, q, lim=None, nmax=None, shift=0):
    """class m = mod*n + d + shift (n >= 0, m <= lim) tested modulo q on the exact table"""
    lim = NEFF if lim is None else lim
    st = d + shift
    ms = range(st, lim + 1, mod)
    if nmax is not None:
        ms = ms[:nmax + 1]
    c = len(ms)
    h = 0
    ff = None
    for i, m in enumerate(ms):
        if T[m] % q == 0:
            h += 1
        elif ff is None:
            ff = i
    return c, h, ff


# ------------------------------------------------------------------------------------------------ P2.1
nd = Node("P2.1a", "the exact table")
ok = nd.gate("len(T) = N_eff + 1", len(T), NEFF + 1)
nd.gate("T[0..10]", T[:11], [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42])
nd.gate("T[100]", fmt(T[100]), "190,569,292")
P("  printed (not gated): p(200) = %s (match %s), p(300) = %s (match %s), p(1000) = %s (match %s)" % (
    fmt(T[200]), T[200] == 3972999029388, fmt(T[300]), T[300] == 9253082936723602, fmt(T[1000]), T[1000] == 24061467864032622473692149727991))
h = hashlib.sha256()
for n in range(NEFF + 1):
    h.update(("%d %d\n" % (n, T[n])).encode())
P("  printed: p(N_eff) has %s digits and bit length %s; sha256 of the stream 'n p(n)\\n', n = 0..N_eff: %s" % (fmt(len(str(T[NEFF]))), fmt(T[NEFF].bit_length()), h.hexdigest()))
nd.done("len %s; T[0..10] as stated; T[100] = 190,569,292; p(N_eff) %s digits; table %d s" % (fmt(len(T)), fmt(len(str(T[NEFF]))), TB))

nd = Node("P2.1b", "second method: partitions into parts 1..300")
dp = [1] + [0] * 300
for part in range(1, 301):
    for s in range(part, 301):
        dp[s] += dp[s - part]
eq = sum(1 for n in range(301) if dp[n] == T[n])
nd.gate("dp = T on n <= 300", eq, 301)
nd.done("dp table equals T on %d of 301 values" % eq)

nd = Node("P2.1c", "third method: n p(n) = sum sigma(k) p(n-k)")
SIG = [0] * (NEFF + 1)
for d in range(1, NEFF + 1):
    for m in range(d, NEFF + 1, d):
        SIG[m] += d


def euler_id(n, TT):
    return n * TT[n] == sum(SIG[k] * TT[n - k] for k in range(1, n + 1))


small_ok = sum(1 for n in range(1, min(3000, NEFF) + 1) if euler_id(n, T))
pts = sorted(set([j * (NEFF // 32) for j in range(1, 33)] + [NEFF]))
big_ok = sum(1 for n in pts if euler_id(n, T))
nd.gate("identity on [1, 3000]", small_ok, min(3000, NEFF))
nd.gate("identity at the %d points j*(N_eff//32) and N_eff" % len(pts), big_ok, len(pts))
nd.done("Euler's sigma identity holds at %s of 3,000 small n and %d of %d large points (last %s)" % (fmt(small_ok), big_ok, len(pts), fmt(NEFF)))

nd = Node("P2.1d", "monotone sanity")
mono = sum(1 for n in range(NEFF) if not (T[n + 1] > T[n] if n >= 1 else T[n + 1] >= T[n]))
pos = sum(1 for t in T if t < 1)
nd.gate("non-monotone steps", mono, 0)
nd.gate("entries < 1", pos, 0)
nd.done("T strictly increasing from n = 1 and positive: %d violations, %d entries < 1" % (mono, pos))

nd = Node("P2.1e", "mutants of the oracle")


def pent_mutant(kind, nmax=300):
    Tm = [2 if kind == "p0" else 1]
    for n in range(1, nmax + 1):
        s = 0
        k = 1
        idx = 0
        while True:
            a, b = k * (3 * k - 1) // 2, k * (3 * k + 1) // 2
            if a > n:
                break
            for gi, g in enumerate((a, b)):
                if g > n or (kind == "only_a" and gi == 1):
                    continue
                if kind == "allplus":
                    sg = 1
                elif kind == "alt":
                    sg = 1 if idx % 2 == 0 else -1
                else:
                    sg = 1 if k % 2 else -1
                s += sg * Tm[n - g]
                idx += 1
            k += 1
        Tm.append(s)
    return Tm


caught = 0
for kind in ("allplus", "only_a", "alt", "p0"):
    Tm = pent_mutant(kind)
    fd = next((n for n in range(301) if Tm[n] != dp[n]), None)
    caught += fd is not None
    P("  mutant %-8s first disagreement with the dp table at n = %s" % (kind, fd))
m0 = NEFF // 2 + 4
Tc = list(T)
Tc[m0] += 1
cid = euler_id(NEFF, Tc)
diffv = (sum(SIG[k] * Tc[NEFF - k] for k in range(1, NEFF + 1)) - NEFF * Tc[NEFF])
P("  mutant single-entry corruption at m0 = %s: identity at N_eff holds: %s ; difference %s = sigma(N_eff - m0) = %s" % (fmt(m0), cid, fmt(diffv), fmt(SIG[NEFF - m0])))
caught += (not cid) and diffv == SIG[NEFF - m0]
del Tc
nd.gate("mutants caught", caught, 5)
nd.done("%d of 5 mutants caught (four recurrences, one single-entry corruption)" % caught)

# ------------------------------------------------------------------------------------------------ P2.2
STAT = {}
for l in PR101:
    for d in range(l):
        STAT[(l, d)] = cls(l, d)
nd = Node("P2.2a", "instrument oracle: slice method vs direct double loop on m <= 20,000, and the repository's A08 figures")
mism = 0
for l in PR101:
    for d in range(l):
        a = cls(l, d, lim=20000)
        cnt = hits = 0
        ff = None
        i = 0
        for m in range(20001):
            if m % l == d:
                cnt += 1
                if T[m] % l == 0:
                    hits += 1
                elif ff is None:
                    ff = i
                i += 1
        mism += a != (cnt, hits, ff)
nd.gate("classes where slice != direct loop (1,161 classes)", mism, 0)
a08c = cls(13, 6, nmax=199)[1]
a08d = {d: cls(13, d, nmax=99)[1] for d in range(13)}
a08e = (cls(23, 1, nmax=19)[1], cls(73, 70, nmax=19)[1])
nd.gate("A08c (13,6) n <= 199 hits", a08c, 21)
nd.gate("A08d hits per delta n <= 99", a08d, {0: 2, 1: 7, 2: 6, 3: 8, 4: 3, 5: 8, 6: 13, 7: 5, 8: 10, 9: 5, 10: 9, 11: 10, 12: 10})
nd.gate("A08e (23,1), (73,70) n <= 19 hits", a08e, (0, 0))
nd.done("slice = direct loop on all %s classes (%d mismatches); A08c 21 of 200, A08d best 13 of 100 at delta 6, A08e 0 and 0" % (fmt(len(STAT)), mism))

nd = Node("P2.2b", "headline: classes with rate 1 over l <= 101")
nd.gate("number of primes <= 101 and classes", (len(PR101), len(STAT)), (26, 1161))
ones = sorted(k for k, v in STAT.items() if v[0] == v[1])
nd.gate("{(l, delta) : r = 1}", ones, [(5, 4), (7, 5), (11, 6)])
P("  full table: l delta count hits rate decimal first_failing_n")
for (l, d), (c, hh, ff) in sorted(STAT.items()):
    P("  T l=%d d=%d count=%s hits=%s rate=%s dec=%s ff=%s" % (l, d, fmt(c), fmt(hh), fr(Fraction(hh, c)), dec(Fraction(hh, c)), ff))
nd.done("over all 1,161 classes (l <= 101) of the window m <= %s, rate 1 exactly at %s" % (fmt(NEFF), ones))

nd = Node("P2.2c", "the three classes", need=N)
c3 = [STAT[k] for k in ((5, 4), (7, 5), (11, 6))]
nd.gate("(i) counts and hits at N_eff", [(c, hh) for c, hh, _ in c3], [(220001, 220001), (157144, 157144), (100001, 100001)])
sub = [cls(l, d, lim=300000)[:2] for l, d in ((5, 4), (7, 5), (11, 6))]
nd.gate("(ii) m <= 300,000", sub, [(60000, 60000), (42857, 42857), (27273, 27273)])
fst = [cls(l, d, nmax=100000)[:2] for l, d in ((5, 4), (7, 5), (11, 6))]
nd.gate("(iii) n = 0..100,000", fst, [(100001, 100001)] * 3)
nd.done("(5,4) 220,001 of 220,001; (7,5) 157,144 of 157,144; (11,6) 100,001 of 100,001; m <= 300,000: 60,000 / 42,857 / 27,273 all hit; first 100,001 of each all hit")

nd = Node("P2.2d", "first failing index of every other class")
oth = {k: v for k, v in STAT.items() if k not in ((5, 4), (7, 5), (11, 6))}
nofail = [k for k, v in oth.items() if v[2] is None]
nd.gate("classes outside the three with no failing n", len(nofail), 0)
hist = {"0": 0, "1": 0, "2": 0, ">=3": 0}
for k, v in oth.items():
    hist[str(v[2]) if v[2] is not None and v[2] < 3 else ">=3"] += 1
gt = max(((v[2], k) for k, v in oth.items() if k[0] > 11), key=lambda x: x[0])
le = max(((v[2], k) for k, v in oth.items() if k[0] <= 11), key=lambda x: x[0])
nd.rec("first failing n over l > 11: max n_f = %d at %s (m_f = %s); over l <= 11: max n_f = %d at %s (m_f = %s); classes failing at n = 0, 1, 2, >= 3: %s" % (
    gt[0], gt[1], fmt(gt[1][0] * gt[0] + gt[1][1]), le[0], le[1], fmt(le[1][0] * le[0] + le[1][1]), hist))
KILL = max(k[0] * v[2] + k[1] for k, v in oth.items())
nd.rec("kill window: the smallest window excluding every class other than the three for l <= 101 is m <= %s" % fmt(KILL))
nd.done("all 1,158 other classes fail inside the window; max first failing n: %d at %s (l > 11), %d at %s (l <= 11); kill window m <= %s" % (gt[0], gt[1], le[0], le[1], fmt(KILL)))

nd = Node("P2.2e", "the repository's l = 13 figures")
nd.gate("(i) (13,6) over n = 0..199", a08c, 21)
best = max(a08d.values())
nd.gate("(ii) per-delta hits n = 0..99 and the best shift", (a08d, [d for d in a08d if a08d[d] == best], best),
        ({0: 2, 1: 7, 2: 6, 3: 8, 4: 3, 5: 8, 6: 13, 7: 5, 8: 10, 9: 5, 10: 9, 11: 10, 12: 10}, [6], 13))
nd.gate("(iii) T[6] = 11, 11 mod 13", (T[6], T[6] % 13 != 0), (11, True))
P("  FRICTION: the skill's 'best delta gives 10.5%%' is 21/200 = %s, the rate of the class delta = 6 over its first 200 values; 'best shift' is 13/100 = %s over 100 values; the skill gives no window" % (dec(Fraction(21, 200)), dec(Fraction(13, 100))))
nd.done("(13,6) 21 of 200; per-delta hits n <= 99 equal A08d, best delta 6 with 13 of 100; T[6] = 11 not 0 mod 13")

nd = Node("P2.2f", "window dependence of the '10.5%'")
r13 = {d: Fraction(STAT[(13, d)][1], STAT[(13, d)][0]) for d in range(13)}
b13 = max(r13.values())
nd.gate("best-delta rate for l = 13 over the full window in [209/2000, 211/2000)", "%s = %s at %s" % (fr(b13), dec(b13), [d for d in r13 if r13[d] == b13]), "[0.1045, 0.1055)", Fraction(209, 2000) <= b13 < Fraction(211, 2000))
for v in (100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, None):
    rr = {}
    for d in range(13):
        c, hh, _ = cls(13, d, nmax=None if v is None else v - 1)
        rr[d] = Fraction(hh, c)
    bm = max(rr.values())
    nd.rec("l = 13, first %s values of each class: best delta %s rate %s = %s ; rate of delta = 6: %s = %s" % ("all" if v is None else fmt(v), [d for d in rr if rr[d] == bm], fr(bm), dec(bm), fr(rr[6]), dec(rr[6])))
CASE = {13: (2109831, 2307692), 17: (1656835, 1764706), 19: (1490135, 1578948), 23: (1239197, 1304348), 29: (398523, 413793), 31: (374345, 387097), 5: (0, 6000000), 7: (0, 4285714), 11: (0, 2727273)}
for l in sorted(CASE):
    nz, tot = CASE[l]
    zf = Fraction(tot - nz, tot)
    dr = pow(24, -1, l)
    c, hh, _ = STAT[(l, dr)]
    rw = Fraction(hh, c)
    pb = Fraction(tot - nz + hh, tot + c)
    z2 = (zf - rw) ** 2 / (pb * (1 - pb) * (Fraction(1, tot) + Fraction(1, c))) if 0 < pb < 1 else Fraction(0)
    nd.rec("casebook l = %d (30,000,000 entries): zero fraction of class 0 = %s = %s ; this window, class delta_rule = %d: %s = %s ; z2 of the difference %s" % (
        l, fr(zf), dec(zf), dr, fr(rw), dec(rw), dec(z2)))
nd.done("l = 13 best rate over the full window %s = %s (delta %s): the 10.5%% is a small-window value; delta = 6 rate %s" % (fr(b13), dec(b13), [d for d in r13 if r13[d] == b13], dec(r13[6])))

nd = Node("P2.2g", "'23 and 73 give 0%' at n = 0..19")
nd.gate("(23,1), (73,70) hits over n = 0..19", a08e, (0, 0))
for l in (23, 73):
    hh = {d: cls(l, d, nmax=19)[1] for d in range(l)}
    bm = max(hh.values())
    nd.rec("l = %d, n = 0..19: best delta %s with %d of 20" % (l, [d for d in hh if hh[d] == bm], bm))
nd.done("(23,1) and (73,70) 0 of 20 each at n = 0..19")

nd = Node("P2.2h", "window dependence of the '0%'")
s23, s73 = STAT[(23, 1)], STAT[(73, 70)]
nd.gate("full-window rates of (23,1) and (73,70) both exactly 0", (fr(Fraction(s23[1], s23[0])), fr(Fraction(s73[1], s73[0]))), ("0/1", "0/1"))
nd.rec("(23,1): %s of %s = %s ; (73,70): %s of %s = %s" % (fmt(s23[1]), fmt(s23[0]), dec(Fraction(s23[1], s23[0])), fmt(s73[1]), fmt(s73[0]), dec(Fraction(s73[1], s73[0]))))
nd.done("(23,1) %s of %s; (73,70) %s of %s over the full window" % (fmt(s23[1]), fmt(s23[0]), fmt(s73[1]), fmt(s73[0])))

nd = Node("P2.2i", "the maximum non-1 rate over 13 <= l <= 101")
big = {k: v for k, v in STAT.items() if k[0] >= 13}
mx = max(big, key=lambda k: Fraction(big[k][1], big[k][0]))
mxr = Fraction(big[mx][1], big[mx][0])
nd.gate("number of classes", len(big), 1133)
nd.gate("max rate < 1/2", "%s = %s at %s" % (fr(mxr), dec(mxr), mx), "< 1/2", mxr < Fraction(1, 2))
bins = [(Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(3, 4)), (Fraction(3, 4), Fraction(1)), (Fraction(1), Fraction(5, 4)), (Fraction(5, 4), Fraction(3, 2)), (Fraction(3, 2), Fraction(2)), (Fraction(2), None)]
hb = [0] * len(bins)
Z = []
for k, (c, hh, _) in big.items():
    l = k[0]
    rho = Fraction(l * hh, c)
    for i, (a, b) in enumerate(bins):
        if rho >= a and (b is None or rho < b):
            hb[i] += 1
    Z.append((Fraction((l * hh - c) ** 2, c * (l - 1)), k, rho))
for l in [x for x in PR101 if x >= 13]:
    rs = [Fraction(STAT[(l, d)][1], STAT[(l, d)][0]) for d in range(l)]
    zf = Fraction(RL[l].count(0), NEFF + 1)
    nd.rec("l = %d: min rate %s, max rate %s at delta %s, all-m zero fraction %s (rho %s)" % (l, dec(min(rs)), dec(max(rs)), [d for d in range(l) if rs[d] == max(rs)], dec(zf), dec(l * zf)))
nd.rec("histogram of rho over the 1,133 classes, bins [0,1/2) [1/2,3/4) [3/4,1) [1,5/4) [5/4,3/2) [3/2,2) [2,inf): %s" % hb)
Z.sort(key=lambda t: -t[0])
nd.rec("ten largest z2: %s" % ["%s z2=%s rho=%s" % (k, dec(z), dec(r)) for z, k, r in Z[:10]])
nd.rec("classes with z2 > 9: %d %s ; > 16: %d %s ; > 25: %d %s" % tuple(x for t in (9, 16, 25) for x in (sum(1 for z, _, _ in Z if z > t), [k for z, k, _ in Z if z > t][:30])))
nd.done("max rate over 1,133 classes with 13 <= l <= 101 is %s = %s at %s (< 1/2); rho histogram %s" % (fr(mxr), dec(mxr), mx, hb))

nd = Node("P2.2j", "mutants of the classifier", need=500010)
mut = []
for l, d in ((5, 4), (7, 5), (11, 6)):
    for s in (1, -1):
        c, hh, _ = cls_mod(l, d, l, shift=s)
        mut.append(("(%d,%d)%+d" % (l, d, s), Fraction(hh, c)))
for l, d in ((5, 4), (7, 5), (11, 6)):
    c, hh, _ = cls_mod(l, d, l + 1)
    mut.append(("(%d,%d) mod %d" % (l, d, l + 1), Fraction(hh, c)))
for x, r in mut:
    P("  mutant %s rate %s = %s" % (x, fr(r), dec(r)))
ok_i = all(r < 1 for _, r in mut)
corr = []
for l0, d0 in ((5, 4), (7, 5), (11, 6)):
    m = next(m for m in range(500000, NEFF + 1) if m % l0 == d0)
    still = []
    for l, d in ((5, 4), (7, 5), (11, 6)):
        R = list(RL[l])
        R[m] = (T[m] + 1) % l
        c, hh, _ = cls(l, d, R=R)
        if c == hh:
            still.append((l, d))
    corr.append(((l0, d0), m, still))
    P("  corruption +1 at m = %s (first member of (%d,%d) at or above 500,000): rate-1 classes left %s" % (fmt(m), l0, d0, still))
ok_iii = all(still == [x for x in ((5, 4), (7, 5), (11, 6)) if x != c0] for c0, m, still in corr)
plus1 = []
for l in (2, 3, 5, 7, 11, 13):
    R = [(r + 1) % l for r in RL[l]]
    for d in range(l):
        c, hh, _ = cls(l, d, R=R)
        if c == hh:
            plus1.append((l, d))
P("  mutant T + 1: classes with rate 1 for l in S6: %s" % plus1)
nd.gate("(i)+(ii) nine mutants with rate < 1", sum(1 for _, r in mut if r < 1), 9)
nd.gate("(iii) corruption removes exactly its own class", ok_iii, True)
nd.gate("(iv) T + 1 leaves no class with rate 1", plus1, [])
nd.done("6 shifted and 3 wrong-modulus classes all below rate 1; each single-entry corruption removes exactly its class; T + 1 has no rate-1 class")

nd = Node("P2.2k", "primes 101 < l <= 10,000: first-failure search")
P10k = [l for l in nt.primes_upto(10000) if l > 101]
surv = []
hk = {}
mxk = (-1, None)
nchk = 0
for l in P10k:
    for d in range(l):
        n = 0
        f = None
        for m in range(d, NEFF + 1, l):
            nchk += 1
            if T[m] % l:
                f = n
                break
            n += 1
        if f is None:
            surv.append((l, d))
        else:
            hk[f] = hk.get(f, 0) + 1
            if f > mxk[0]:
                mxk = (f, (l, d))
ctrl = []
ctrl_n = 0
for l in (5, 7, 11):
    for d in range(l):
        f = None
        for i, m in enumerate(range(d, NEFF + 1, l)):
            ctrl_n += 1
            if T[m] % l:
                f = i
                break
        if f is None:
            ctrl.append((l, d))
nd.gate("primes searched", len(P10k), 1203)
nd.gate("survivors among %s classes" % fmt(sum(P10k)), surv, [])
nd.gate("positive control l = 5, 7, 11 survivors", ctrl, [(5, 4), (7, 5), (11, 6)])
nd.rec("values checked %s (control %s); histogram of first failing n %s; maximum first failing n %d at %s" % (fmt(nchk), fmt(ctrl_n), dict(sorted(hk.items())), mxk[0], mxk[1]))
nd.done("%s primes 101 < l <= 10,000, %s classes: 0 survivors; control returns (5,4), (7,5), (11,6); max first failing n %d at %s" % (fmt(len(P10k)), fmt(sum(P10k)), mxk[0], mxk[1]))

# ------------------------------------------------------------------------------------------------ P2.3
RAM = sorted({k[0] for k in ones})
nd = Node("P2.3a", "the lane table")
lanes = [2, 3, 5, 7, 11, 13, 17, 19, 23]
stat_l = {}
for l in lanes:
    rs = {d: Fraction(STAT[(l, d)][1], STAT[(l, d)][0]) for d in range(l)}
    bm = max(rs.values())
    dr = pow(24, -1, l) if gcd(24, l) == 1 else None
    st = "Ramanujan class in window" if bm == 1 else "none"
    stat_l[l] = bm == 1
    P("  lane %2d rule delta %s, best delta %s rate %s, rate at rule delta %s, %s%s" % (l, dr, [d for d in rs if rs[d] == bm], fr(bm), fr(rs[dr]) if dr is not None else "-", st,
                                                                         (" ; every delta: %s" % {d: fr(r) for d, r in rs.items()}) if l in (2, 3) else ""))
nd.gate("lanes with a rate-1 class among S6, 17, 19, 23", [l for l in lanes if stat_l[l]], [5, 7, 11])
nd.done("rate-1 classes exist exactly on lanes 5, 7, 11; none on 2, 3, 13, 17, 19, 23")
nd = Node("P2.3b", "tiers and pairs")
tiers = {"measurement {5,7,11}": [5, 7, 11], "fabric {2,3}": [2, 3], "boundary {13}": [13], "transport core {3,7,11,13}": [3, 7, 11, 13], "parking {2,5}": [2, 5]}
got = {k: [l for l in v if stat_l[l]] for k, v in tiers.items()}
nd.gate("Ramanujan lanes per grouping", got, {"measurement {5,7,11}": [5, 7, 11], "fabric {2,3}": [], "boundary {13}": [], "transport core {3,7,11,13}": [7, 11], "parking {2,5}": [5]})
P("  pairs: twin (5,7) %s ; cousin (7,11) %s ; twin (11,13) %s ; twin (3,5) %s (Ramanujan members)" % ([l for l in (5, 7) if stat_l[l]], [l for l in (7, 11) if stat_l[l]], [l for l in (11, 13) if stat_l[l]], [l for l in (3, 5) if stat_l[l]]))
nd.done("measurement tier = the Ramanujan lanes; fabric and boundary none; transport core {7,11}; parking {5}")

# ------------------------------------------------------------------------------------------------ P2.4
nd = Node("P2.4a", "mod-4 class and -1 as a square")
tab = {l: (l % 4, "yes" if nt.jacobi(-1, l) == 1 else "no") for l in (5, 7, 11, 13)}
nd.gate("skill table", tab, {5: (1, "yes"), 7: (3, "no"), 11: (3, "no"), 13: (1, "yes")})
bad = 0
for l in PR101[1:]:
    j = nt.jacobi(-1, l)
    bf = 1 if any((x * x + 1) % l == 0 for x in range(l)) else -1
    eu = 1 if ((l - 1) // 2) % 2 == 0 else -1
    bad += not (j == bf == eu and (j == 1) == (l % 4 == 1))
nd.gate("three computations agree, +1 iff l = 1 mod 4 (25 odd primes)", bad, 0)
P("  l = 2 degenerate: -1 = 1 mod 2, Kronecker (-1/2) = %d, 2 mod 4 = 2" % nt.kronecker(-1, 2))
nd.done("5 (1, yes), 7 (3, no), 11 (3, no), 13 (1, yes); jacobi, brute force and Euler agree on all 25 odd primes <= 101")
nd = Node("P2.4b", "Ramanujan status against l mod 4, primes 5..101")
P5 = [l for l in PR101 if l >= 5]
tb2 = [[sum(1 for l in P5 if stat_l.get(l, l in RAM) and l % 4 == 3), sum(1 for l in P5 if (l in RAM) and l % 4 == 1)],
       [sum(1 for l in P5 if l not in RAM and l % 4 == 3), sum(1 for l in P5 if l not in RAM and l % 4 == 1)]]
tb2[0][0] = sum(1 for l in P5 if l in RAM and l % 4 == 3)
pf = nt.fisher_two_sided(tb2[0][0], tb2[0][1], tb2[1][0], tb2[1][1])
nd.gate("2 x 2 table", tb2, [[2, 1], [10, 11]])
nd.rec("exact two-sided Fisher p = %s ; three positives: the test can only fail to find an association" % fr(pf))
nd.done("table [[2, 1], [10, 11]] over 24 primes; Fisher p = %s" % fr(pf))
nd = Node("P2.4c", "the pattern is not a rule")
nr3 = [l for l in PR101 if l % 4 == 3 and l not in RAM]
nr1 = [l for l in PR101 if l % 4 == 1 and l not in RAM]
nd.gate("non-Ramanujan l = 3 mod 4", nr3, [3, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83])
nd.gate("non-Ramanujan l = 1 mod 4", nr1, [13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101])
nd.gate("a Ramanujan prime = 1 mod 4 exists", [l for l in RAM if l % 4 == 1], [5])
nd.done("Ramanujan 5 is 1 mod 4; non-Ramanujan 3 mod 4: %s" % nr3)
nd = Node("P2.4d", "the Kronecker link")
bad = 0
for l in P5:
    for d in range(l):
        bad += nt.jacobi((1 - 24 * d) % l, l) != nt.jacobi(-1, l) * nt.jacobi((24 * d - 1) % l, l)
nd.gate("identity (1 - 24 delta | l) = (-1 | l)(24 delta - 1 | l)", bad, 0)
for l in P5:
    dr = pow(24, -1, l)
    c, hh, _ = STAT[(l, dr)]
    pp = [STAT[(l, d)] for d in range(l) if nt.jacobi((24 * d - 1) % l, l) == 1]
    mm = [STAT[(l, d)] for d in range(l) if nt.jacobi((24 * d - 1) % l, l) == -1]
    rp = Fraction(sum(x[1] for x in pp), sum(x[0] for x in pp))
    rm = Fraction(sum(x[1] for x in mm), sum(x[0] for x in mm))
    nd.rec("l = %d (l mod 4 = %d): e = 0 class rate %s rho %s ; (+1) %d classes pooled rho %s ; (-1) %d classes pooled rho %s" % (l, l % 4, dec(Fraction(hh, c)), dec(Fraction(l * hh, c)), len(pp), dec(l * rp), len(mm), dec(l * rm)))
nd.done("identity holds for all classes of the 24 primes 5..101 (0 exceptions)")
nd = Node("P2.4e", "mutant rule (-1 | l) = +1 iff l = 3 mod 4")
dis = [l for l in PR101[1:] if (nt.jacobi(-1, l) == 1) != (l % 4 == 3)]
nd.gate("mutant disagrees at some l (first)", dis[:1], [3] if dis and dis[0] == 3 else dis[:1], bool(dis))
nd.done("mutant disagrees at %d primes, first %s" % (len(dis), dis[:3]))

# ------------------------------------------------------------------------------------------------ P2.5
nd = Node("P2.5a", "p(25n+24) mod 25, p(49n+47) mod 49, p(121n+116) mod 121")
w = [cls_mod(25, 24, 25), cls_mod(49, 47, 49), cls_mod(121, 116, 121)]
nd.gate("hits = count", [(c, hh) for c, hh, _ in w], [(c, c) for c, _, _ in w])
P("  counts %s (at N: 44,000; 22,449; 9,091)" % [fmt(c) for c, _, _ in w])
nd.done("all hit: %s / %s / %s values" % tuple(fmt(c) for c, _, _ in w))


def val(x, l):
    v = 0
    while x % l == 0:
        x //= l
        v += 1
    return v


nd = Node("P2.5b", "the tower l^a, a = 1..4, with the Watson exponent")
WAT = {}
for l in (5, 7, 11):
    for a in range(1, 5):
        q = l ** a
        d = pow(24, -1, q)
        ms = range(d, NEFF + 1, q)
        mv = min(val(T[m], l) for m in ms)
        ew = a if l != 7 else a // 2 + 1
        ra = Fraction(sum(1 for m in ms if T[m] % q == 0), len(ms))
        rw = Fraction(sum(1 for m in ms if T[m] % (l ** ew) == 0), len(ms))
        WAT[(l, a)] = (len(ms), mv, ra, ew, rw, d)
        P("  l = %d a = %d delta_a = %d count %s min valuation %d ; rate mod l^a %s ; Watson exponent %d rate %s" % (l, a, d, fmt(len(ms)), mv, fr(ra), ew, fr(rw)))
nd.gate("Watson-exponent rates all 1 (12 classes)", sum(1 for v in WAT.values() if v[4] == 1), 12)
nd.done("with the Watson exponent all 12 classes have rate 1")
nd = Node("P2.5c", "the printed form l^a for all 12 classes")
okc = sorted(k for k, v in WAT.items() if v[2] == 1)
notc = sorted(k for k, v in WAT.items() if v[2] != 1)
nd.gate("all 12 printed-form classes rate 1", len(okc), 12)
P("  printed form holds at %s; does not hold at %s (min valuations %s); FRICTION replicated: the register's own note (p(243) has 7-adic valuation %d)" % (okc, notc, {k: WAT[k][1] for k in notc}, val(T[243], 7)))
nd.done("printed form l^a holds at %d of 12; not at %s" % (len(okc), notc))
nd = Node("P2.5d", "mutants of the prime-power forms")
mm = []
for q, d in ((25, 24), (49, 47), (121, 116)):
    for s in (1, -1):
        c, hh, _ = cls_mod(q, d, q, shift=s)
        mm.append(("%d n + %d" % (q, d + s), Fraction(hh, c)))
for q, d, q3 in ((25, 24, 125), (49, 47, 343), (121, 116, 1331)):
    c, hh, _ = cls_mod(q, d, q3)
    mm.append(("p(%dn+%d) mod %d" % (q, d, q3), Fraction(hh, c)))
for x, r in mm:
    P("  mutant %s rate %s" % (x, fr(r)))
nd.gate("nine mutants with rate < 1", sum(1 for _, r in mm if r < 1), 9)
nd.done("9 of 9 prime-power mutants below rate 1")

# ------------------------------------------------------------------------------------------------ P2.6
nd = Node("P2.6a", "the rule 24 delta = 1")
ids = (96 % 5, 120 % 7, 144 % 11, 144 % 13)
nd.gate("24*4, 24*5, 24*6 mod 5, 7, 11, 13", ids, (1, 1, 1, 1))
bfb = sum(1 for l in P5 if pow(24, -1, l) != next(d for d in range(l) if (24 * d) % l == 1))
nd.gate("pow(24, -1, l) = brute force for 24 primes", bfb, 0)
noinv = []
for l in (2, 3):
    try:
        pow(24, -1, l)
    except ValueError:
        noinv.append(l)
nd.gate("no inverse mod 2, 3", noinv, [2, 3])
nd.done("96, 120, 144, 144 are 1 mod 5, 7, 11, 13; inverse = brute force on 24 primes; none mod 2, 3")
nd = Node("P2.6b", "necessity in the window")
nd.gate("every rate-1 class has 24 delta = 1 mod l", all((24 * d) % l == 1 for l, d in ones), True)
nd.done("the three rate-1 classes all satisfy 24 delta = 1")
nd = Node("P2.6c", "sufficiency fails in the window for 13 <= l <= 101")
suf = [(l, pow(24, -1, l), Fraction(STAT[(l, pow(24, -1, l))][1], STAT[(l, pow(24, -1, l))][0])) for l in P5 if l >= 13]
nd.gate("rule classes with rate < 1", sum(1 for _, _, r in suf if r < 1), len(suf))
nd.done("all %d rule classes (13 <= l <= 101) have rate < 1; l = 13: T[6] = 11" % len(suf))
nd = Node("P2.6d", "the rule-delta table")
rows = 0
for l in P5:
    dr = pow(24, -1, l)
    rs = {d: Fraction(STAT[(l, d)][1], STAT[(l, d)][0]) for d in range(l)}
    rk = 1 + sum(1 for d in rs if rs[d] > rs[dr])
    bm = max(rs.values())
    nb = [d for d in rs if rs[d] == bm]
    P("  l = %d delta_rule %d rate %s rank %d unique best %s among best %s" % (l, dr, dec(rs[dr]), rk, nb == [dr], dr in nb))
    rows += 1
nd.gate("rows (primes 5..101)", rows, 24)
nd.done("table complete: 24 rows")
nd = Node("P2.6e", "l = 13: is the rule delta the unique best delta")
b13d = [d for d in r13 if r13[d] == b13]
nd.gate("best deltas of l = 13 over the full window", b13d, [6])
nd.done("best delta set for l = 13 over the full window: %s (rate %s)" % (b13d, dec(b13)))
nd = Node("P2.6f", "mutants of the rule")
mr = [((l, d), Fraction(STAT[(l, d)][1], STAT[(l, d)][0])) for l, d in ((5, 1), (7, 2), (11, 5), (5, 3), (7, 3), (11, 1))]
chk = [(-pow(24, -1, l)) % l for l in (5, 7, 11)] + [pow(12, -1, l) for l in (5, 7, 11)]
P("  -24^-1 and 12^-1 for 5, 7, 11: %s ; rates %s" % (chk, [(k, fr(r)) for k, r in mr]))
nd.gate("classes match the formulas and all rates < 1", (chk, sum(1 for _, r in mr if r < 1)), ([1, 2, 5, 3, 3, 1], 6))
nd.done("six rule mutants all below rate 1")

# ------------------------------------------------------------------------------------------------ P2.7
nd = Node("P2.7a", "the composite package 385")
DEL = {}
for Mo in (35, 55, 77, 385):
    DEL[Mo] = [x for x in range(Mo) if all(x % l == {5: 4, 7: 5, 11: 6}[l] for l in (5, 7, 11) if Mo % l == 0)]
nd.gate("CRT offsets by search", [DEL[m] for m in (35, 55, 77, 385)], [[19], [39], [61], [369]])
pk = []
for Mo in (35, 55, 77, 385):
    c, hh, _ = cls_mod(Mo, DEL[Mo][0], Mo)
    pk.append((Mo, c, hh))
nd.gate("p(Mn + Delta) = 0 mod M for every n", [(m, c == hh) for m, c, hh in pk], [(35, True), (55, True), (77, True), (385, True)])
nd.done("offsets 19, 39, 61, 369; all hit: %s" % ["%d: %s" % (m, fmt(c)) for m, c, _ in pk])
nd = Node("P2.7b", "mutants of the package")
mb = [cls_mod(385, 369, 385, shift=1), cls_mod(385, 369, 385, shift=-1), cls_mod(385, 369, 5005)]
nd.gate("three mutants with rate < 1", sum(1 for c, hh, _ in mb if hh < c), 3)
nd.done("Delta + 1, Delta - 1 and modulus 5,005 rates %s" % [fr(Fraction(hh, c)) for c, hh, _ in mb])
nd = Node("P2.7c", "the 13-composites are carried by lane 13")
rr = []
for Mo, d in ((65, 19), (65, 24), (91, 19)):
    c, h1, _ = cls_mod(Mo, d, Mo)
    _, h2, _ = cls_mod(Mo, d, 13)
    _, h50, _ = cls_mod(Mo, d, Mo, nmax=49)
    rr.append(((Mo, d), c, h1, h2, h50))
    P("  class (%d,%d): count %s, hits mod %d %s, hits mod 13 %s, n = 0..49: %d of 50" % (Mo, d, fmt(c), Mo, fmt(h1), fmt(h2), h50))
nd.gate("hits mod M = hits mod 13, rate < 1", [(k, h1 == h2, h1 < c) for k, c, h1, h2, _ in rr], [((65, 19), True, True), ((65, 24), True, True), ((91, 19), True, True)])
nd.gate("A08i 8/50 for (65,24) and (91,19)", (rr[1][4], rr[2][4]), (8, 8))
nd.done("13-composite hits equal their lane-13 hits; A08i 8 of 50 for (65,24) and (91,19) reproduced")

# ------------------------------------------------------------------------------------------------ P2.8


def dimS(kk):
    if kk % 2 or kk < 4:
        return 0
    return kk // 12 - 1 if kk % 12 == 2 else kk // 12


def dimS_or(kk):
    c = sum(1 for a in range(kk // 4 + 1) for b in range(kk // 6 + 1) if 4 * a + 6 * b == kk)
    return max(0, c - 1)


nd = Node("P2.8a", "cusp-form dimension next to the classification")
zero = [l for l in P5 if dimS(l - 1) == 0]
nd.gate("{l : dim S_(l-1) = 0} = Ramanujan primes", (zero, RAM), ([5, 7, 11], [5, 7, 11]))
nd.rec("l = 2, 3: dim S_1 = %d, dim S_2 = %d, no rate-1 class; the equivalence is not claimed there" % (dimS(1), dimS(2)))
nd.done("dim S_(l-1) = 0 exactly for l in {5, 7, 11} = the rate-1 primes")
nd = Node("P2.8b", "dimension oracle")
db = [kk for kk in range(0, 101) if dimS(kk) != dimS_or(kk)]
nd.gate("closed formula = monomial count for k <= 100", db, [])
nd.done("closed formula equals the E4^a E6^b count on all k <= 100")
nd = Node("P2.8c", "mutant dimension formula")
dm = [kk for kk in range(4, 101) if (kk // 12) != dimS_or(kk)]
nd.gate("floor(k/12) disagrees at some k", bool(dm), True)
nd.done("mutant floor(k/12) disagrees at %d values of k, first %s" % (len(dm), dm[:3]))

# ------------------------------------------------------------------------------------------------ summary
P("")
P("##### SUMMARY #####")
for nid, st, s in RES:
    P("NODE %s %s | %s" % (nid, st, s))
c = {}
for _, st, _ in RES:
    k = st.split("(")[0]
    c[k] = c.get(k, 0) + 1
P("TOTAL nodes %d: %s ; N_eff = %s ; run time %d s" % (len(RES), c, fmt(NEFF), secs()))
sys.exit(1 if c.get("FAIL") else 0)
