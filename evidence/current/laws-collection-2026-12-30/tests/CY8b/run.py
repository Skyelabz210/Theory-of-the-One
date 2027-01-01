"""CY8b: follow-up to CY8. Offline exact-integer batch (an exact primality oracle by trial division, run as block gcds against exact products of consecutive primes; no Fermat test, no random bases; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte. Exact integers and rationals only."""
import hashlib, os, sys
from collections import Counter
from fractions import Fraction
from itertools import compress
from math import comb, gcd, isqrt, prod
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY8b"
R = Run(TID, "offline exact-integer batch (no Safe Basis lane or sister loaded)")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}


def node(nid):
    R.node(nid, N[nid][1], N[nid][2])


def f(n):
    return "{:,}".format(n)


def frac(x):
    return "%d/%d" % (x.numerator, x.denominator)


def dec3(x):
    """x >= 0 as a decimal with three places, from exact integers."""
    t = (x.numerator * 1000) // x.denominator
    return "%d.%03d" % (t // 1000, t % 1000)


def sha(lst):
    return hashlib.sha256(",".join(map(str, lst)).encode()).hexdigest()


# ---- the exact oracle: trial division by every prime up to the square root, as block gcds ----
LIM = 17400000
sv = bytearray(b"\x01") * (LIM + 1)
sv[0] = sv[1] = 0
for i in range(2, isqrt(LIM) + 1):
    if sv[i]:
        sv[i * i::i] = bytes(len(range(i * i, LIM + 1, i)))
plist = list(compress(range(LIM + 1), sv))
BLK = 500
blocks = [(plist[i], prod(plist[i:i + BLK])) for i in range(0, len(plist), BLK)]


def is_prime(n):
    if n <= LIM:
        return n >= 2 and bool(sv[n])
    r = isqrt(n)
    if r > LIM:
        raise SystemExit("oracle range exceeded at %d" % n)
    for first, b in blocks:
        if first > r:
            break
        if gcd(n, b) != 1:
            return False
    return True


def weak_is_prime(n):
    """Mutant oracle: trial division by the 168 primes below 1,000 only."""
    if n <= LIM:
        return n >= 2 and bool(sv[n])
    for p in plist[:168]:
        if n % p == 0:
            return False
    return True


W = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)


def valsq(k):
    h = 36 * k * k
    return (h + 1, 2 * h + 1, h + 5, h + 7)


def valsh(n):
    h = 6 * n * (n - 1)
    return (h + 1, 2 * h + 1, h + 5, h + 7)


def allowed_res(valsfn, sel, p):
    return {r for r in range(p) if all(v % p for v in valsfn(r)[sel])}


def allowed_array(nmax, valsfn, sel):
    arr = bytearray(b"\x01") * (nmax + 1)
    for p in W:
        ok = allowed_res(valsfn, sel, p)
        for r in range(p):
            if r not in ok:
                arr[r::p] = bytes(len(range(r, nmax + 1, p)))
    return arr


SEL_A, SEL_B, SEL_ALL = slice(0, 2), slice(2, 4), slice(0, 4)

# ============================================================ CY8b.1
node("CY8b.1")
SP = [p for p in plist if p <= 997]


def local_counts(p):
    nA = nB = nAB = 0
    for k in range(p):
        v = valsq(k)
        a = any(x % p == 0 for x in v[:2])
        b = any(x % p == 0 for x in v[2:])
        nA += a
        nB += b
        nAB += (a or b)
    return nA, nB, nAB


S97 = S = Fraction(1)
overlap_free = True
f23 = []
for p in SP:
    nA, nB, nAB = local_counts(p)
    if p in (2, 3):
        f23.append((nA, nB, nAB))
        continue
    if nAB != nA + nB:
        overlap_free = False
    fp = Fraction(p - nAB, p) / (Fraction(p - nA, p) * Fraction(p - nB, p))
    S *= fp
    if p <= 97:
        S97 *= fp
R.eq("p = 2 and p = 3: none of the four values has a root (f = 1)", f23, [(0, 0, 0), (0, 0, 0)])
R.eq("the roots of the two pairs never overlap at the primes 5 .. 997", overlap_free, True)
R.eq("S over 5 <= p <= 97, exactly", frac(S97), "376893503814914877497861/491289187903882614528750")
R.gate("S over 5 <= p <= 997 lies in [76213/100000, 76214/100000)", Fraction(76213, 100000) <= S < Fraction(76214, 100000), "S = %s (%d in units of 10^-9)" % (dec3(S), (S.numerator * 10 ** 9) // S.denominator))
R.eq("the tail factor bound 1 - 16/993", 1 - Fraction(16, 993), Fraction(977, 993))

KM = 1000000
okA = allowed_array(KM, valsq, SEL_A)
okB = allowed_array(KM, valsq, SEL_B)
passA, passB = sum(okA[2:]), sum(okB[2:])
DA = prod(Fraction(len(allowed_res(valsq, SEL_A, p)), p) for p in W)
DB = prod(Fraction(len(allowed_res(valsq, SEL_B, p)), p) for p in W)
eA, eB = (KM - 1) * DA, (KM - 1) * DB
R.gate("the numbers of k = 2 .. 1,000,000 that pass the two-value wheels (A and B) lie within 2 percent of their exact expectations", abs(passA - eA) * 50 <= eA and abs(passB - eB) * 50 <= eB,
       "A: %s against %s; B: %s against %s" % (f(passA), dec3(eA), f(passB), dec3(eB)))
aflag = bytearray(KM + 1)
bflag = bytearray(KM + 1)
for k in range(2, KM + 1):
    if okA[k]:
        h = 36 * k * k
        if is_prime(h + 1) and is_prime(2 * h + 1):
            aflag[k] = 1
    if okB[k]:
        h = 36 * k * k
        if is_prime(h + 5) and is_prime(h + 7):
            bflag[k] = 1
aflag[1] = 1 if (is_prime(37) and is_prime(73)) else 0
bflag[1] = 1 if (is_prime(41) and is_prime(43)) else 0
hits = [k for k in range(1, KM + 1) if aflag[k] and bflag[k]]
hits5 = [k for k in hits if k <= 100000]
A5, B5 = sum(aflag[1:100001]), sum(bflag[1:100001])
R.eq("oracle fidelity at k <= 100,000: A, B, C and the sha256 of the 32 alignments", (A5, B5, len(hits5), sha(hits5)), (1963, 1959, 32, "3f5241429b1a2f02b734b6d7df033c980a3dbca0098faaf867e1453740ef0fb9"))
R.eq("oracle fidelity at k <= 1,000,000: the number of alignments and the sha256 of the list", (len(hits), sha(hits)), (165, "bd7dfd30df054a9cdfaf451cc193dd51d9097568ba989e402e872579a00c520d"))


def wsum(lo, hi, width):
    tot = Fraction(0)
    for L in range(lo, hi, width):
        a = sum(aflag[L + 1:L + width + 1])
        b = sum(bflag[L + 1:L + width + 1])
        tot += Fraction(a * b, width)
    return tot


X1, X2 = wsum(10000, 100000, 10000), wsum(100000, 1000000, 10000)
C1 = sum(1 for k in hits if 10000 < k <= 100000)
C2 = sum(1 for k in hits if 100000 < k <= 1000000)
P1, P2 = S * X1, S * X2
ok1 = (C1 - P1) ** 2 <= 9 * P1
ok2 = (C2 - P2) ** 2 <= 9 * P2
R.gate("range (10,000, 100,000]: (C - C_pred)^2 <= 9 C_pred", ok1, "C = %d, C_pred = %s, the sum of A_w B_w / K_w = %s" % (C1, dec3(P1), dec3(X1)))
R.gate("range (100,000, 1,000,000]: (C - C_pred)^2 <= 9 C_pred", ok2, "C = %d, C_pred = %s, the sum of A_w B_w / K_w = %s" % (C2, dec3(P2), dec3(X2)))
half2 = Fraction(1, 2) * X2
R.mutant("m1: the exclusion model S = 1/2 fails the gate in the range (100,000, 1,000,000]", (C2 - half2) ** 2 > 9 * half2, "C_pred would be %s against C = %d" % (dec3(half2), C2))
A_weak = 1
for k in range(2, 100001):
    if okA[k]:
        h = 36 * k * k
        if weak_is_prime(h + 1) and weak_is_prime(2 * h + 1):
            A_weak += 1
R.mutant("m2: the oracle that trial-divides only by the primes below 1,000 counts a different A at k <= 100,000 than 1,963", A_weak != 1963, "it counts %d" % A_weak)
naive2 = (C2 - X2) ** 2 / X2
R.obs("S over 5 .. 97 is 376893503814914877497861 / 491289187903882614528750 and S over 5 .. 997 is %s; A = %d, B = %d, C = %d for k <= 1,000,000 (head k <= 10,000: A = %d, B = %d, C = %d); range (10,000, 100,000]: C = %d against C_pred = %s; range (100,000, 1,000,000]: C = %d against C_pred = %s (statistic %s; the naive S = 1 would give %s against the same C and statistic %s, reported only)" % (
    dec3(S), sum(aflag[1:]), sum(bflag[1:]), len(hits), sum(aflag[1:10001]), sum(bflag[1:10001]), sum(1 for k in hits if k <= 10000), C1, dec3(P1), C2, dec3(P2), dec3((C2 - P2) ** 2 / P2), dec3(X2), dec3(naive2)))

# ============================================================ CY8b.2
node("CY8b.2")
allowed37 = [n for n in range(37) if all(v % 37 for v in valsh(n))]
R.eq("the residues n mod 37 removed by the prime 37", [n for n in range(37) if n not in allowed37], [3, 6, 7, 31, 32, 35])
tab = {0: set(), 12: set()}
cnt = Counter()
for n3 in range(3):
    r = 12 if n3 == 2 else 0
    for n37 in allowed37:
        s = (6 * n37 * (n37 - 1)) % 37
        K = (r - s) % 37
        tab[r].add(K)
        cnt[K] += 1
union = tab[0] | tab[12]
R.eq("the phases reached with r = 0 and with r = 12", (sorted(tab[0]), sorted(tab[12])), ([0, 2, 3, 6, 12, 14, 15, 18, 20, 22, 25, 26, 28, 33, 34, 35], [0, 1, 3, 8, 9, 10, 12, 14, 15, 18, 24, 26, 27, 30, 32, 34]))
R.eq("the union (24 phases) and the 13 phases never reached", (len(union), [K for K in range(37) if K not in union]), (24, [4, 5, 7, 11, 13, 16, 17, 19, 21, 23, 29, 31, 36]))
grp = {6: [0, 3, 12, 14, 15, 18, 26, 34], 4: [2, 6, 22, 25, 28, 33, 35], 2: [1, 8, 9, 10, 20, 24, 27, 30], 1: [32]}
R.eq("the class counts per phase, grouped by weight, with the classes in each group (of 93)", ({w: sorted(K for K in cnt if cnt[K] == w) for w in (6, 4, 2, 1)}, {w: w * len(v) for w, v in grp.items()}, sum(cnt.values())), (grp, {6: 48, 4: 28, 2: 16, 1: 1}, 93))
cnt2 = Counter()
for n in range(1, 112):
    if all(x % 37 for x in valsh(n)):
        h = 6 * n * (n - 1)
        cnt2[(h % 36 - h % 37) % 37] += 1
R.mutant("m2: the table recomputed from n directly over one full period (n = 1 .. 111) gives the same 93 classes, 24 phases and class counts", cnt2 == cnt and len(cnt2) == 24 and sum(cnt2.values()) == 93, "%d classes, %d phases" % (sum(cnt2.values()), len(cnt2)))

NMAX = 5000000
D_hex = prod(Fraction(len(allowed_res(valsh, SEL_ALL, p)), p) for p in W)
R.eq("the exact wheel density of the hexagram shells", D_hex, Fraction(13049020651371705000, 2440329979107120790847))
okH = allowed_array(NMAX, valsh, SEL_ALL)
surv_h = [n for n in compress(range(NMAX + 1), okH) if n >= 5]
hits_h = [3] if all(is_prime(v) for v in valsh(3)) else []
hits_h += [n for n in surv_h if all(is_prime(v) for v in valsh(n))]
old = [n for n in hits_h if n <= 1000000]
new = [n for n in hits_h if n > 1000000]
s_old = sum(1 for n in surv_h if n <= 1000000)
s_new = len(surv_h) - s_old
e_new = 4000000 * D_hex
R.eq("hexagram census up to n = 1,000,000: survivors (n >= 5), alignments, the first twelve alignments", (s_old, len(old), old[:12]), (5314, 50, [3, 453, 663, 1948, 17768, 22893, 31373, 43948, 47498, 47928, 79883, 84643]))
R.gate("the wheel survivors in n = 1,000,001 .. 5,000,000 lie within 3 percent of 4,000,000 times the exact density", abs(s_new - e_new) * 100 <= 3 * e_new, "%s against %s" % (f(s_new), dec3(e_new)))


def phase_of(n):
    h = 6 * n * (n - 1)
    return h % 36, (h % 36 - h % 37) % 37


struct_ok = True
bad_struct = []
for n in hits_h:
    r, K = phase_of(n)
    h = 6 * n * (n - 1)
    if n == 3:
        if not (r == 0 and K == 1 and K in union and K not in tab[0]):
            struct_ok = False
        continue
    good = (K in union) and (r == (12 if n % 3 == 2 else 0)) and (K in tab[r]) and ((4 * h + 1) % 5 == 0 and 4 * h + 1 > 5)
    if not good:
        struct_ok = False
        bad_struct.append(n)
R.gate("every alignment with n >= 5 (old and new) has its phase among the 24, r = 12 exactly when n = 2 (mod 3), its phase in its own r list, and 4H + 1 divisible by 5 and larger than 5; the shell n = 3 is the exception (phase 1, r = 0)", struct_ok, "violations: %s" % bad_struct[:5])
old_ph = {phase_of(n)[1] for n in old}
R.eq("the 50 old alignments occupy 22 phases, all among the 24; the reachable phases not observed; the 15 unoccupied phases are the 13 excluded and these two", (len(old_ph), old_ph <= union, sorted(union - old_ph), sorted(set(range(37)) - old_ph) == sorted([K for K in range(37) if K not in union] + sorted(union - old_ph))), (22, True, [10, 30], True))
newK = [phase_of(n)[1] for n in new]
Nn = len(new)
Og = [sum(1 for K in newK if K in grp[w]) for w in (6, 4, 2, 1)]
Eg = [Fraction(Nn * wt, 93) for wt in (48, 28, 16, 1)]
chi4 = sum((Fraction(o) - e) ** 2 / e for o, e in zip(Og, Eg))
R.gate("the 4-group chi-square of the new alignments against the class-uniform expectation does not exceed 17", Nn > 0 and chi4 <= 17, "N = %d, counts %s against %s, chi-square %s" % (Nn, Og, [dec3(e) for e in Eg], dec3(chi4)))
al5 = [n for n in hits_h if n >= 5]
o12 = sum(1 for n in al5 if n % 3 == 2)
o0 = len(al5) - o12
E12, E0 = Fraction(len(al5), 3), Fraction(2 * len(al5), 3)
chir = (o12 - E12) ** 2 / E12 + (o0 - E0) ** 2 / E0
R.gate("the split of all alignments with n >= 5 between r = 0 and r = 12 has a chi-square against the weights 2/3 and 1/3 not above 11", chir <= 11, "r = 0: %d, r = 12: %d (of %d), chi-square %s" % (o0, o12, len(al5), dec3(chir)))
synth = [100, 0, 0, 0]
Es = [Fraction(100 * wt, 93) for wt in (48, 28, 16, 1)]
chis = sum((Fraction(o) - e) ** 2 / e for o, e in zip(synth, Es))
R.mutant("m1: a synthetic vector that puts 100 alignments on the weight-6 group has a 4-group chi-square far above 17", chis > 17, "chi-square %s" % dec3(chis))
cell = {K: 0 for K in union}
for K in newK:
    cell[K] += 1
chi24 = sum((Fraction(cell[K]) - Fraction(Nn * cnt[K], 93)) ** 2 / Fraction(Nn * cnt[K], 93) for K in union) if Nn else Fraction(0)
winc = [sum(1 for n in new if lo < n <= lo + 1000000) for lo in (1000000, 2000000, 3000000, 4000000)]
missing = sorted(union - {phase_of(n)[1] for n in hits_h if n >= 5})
R.obs("OPEN, reported: %d alignments on the hexagram shells n = 1,000,001 .. 5,000,000 (%s survivors), per window of 1,000,000: %s; all alignments with n >= 5: %d (r = 0: %d, r = 12: %d); the 24-cell chi-square of the new phases (not gated): %s; reachable phases not observed among all alignments with n >= 5: %s; the last alignments: %s" % (Nn, f(s_new), winc, len(al5), o0, o12, dec3(chi24), missing, new[-5:]))

# ============================================================ CY8b.3
node("CY8b.3")
HMAX = 6 * NMAX * (NMAX - 1)
KMAX = isqrt(HMAX // 36)
R.eq("the height of n = 5,000,000, the largest k with 36 k^2 below it, and the bracket", (HMAX, KMAX, 36 * KMAX * KMAX <= HMAX < 36 * (KMAX + 1) ** 2), (149999970000000, 2041241, True))
D_sq = prod(Fraction(len(allowed_res(valsq, SEL_ALL, p)), p) for p in W)
R.eq("the exact wheel density of the square shells", D_sq, Fraction(451369414469718360, 22526504269303857419))
okS = allowed_array(KMAX, valsq, SEL_ALL)
surv_s = [k for k in compress(range(KMAX + 1), okS) if k >= 2]
hits_s = [k for k in surv_s if all(is_prime(v) for v in valsq(k))]
R.eq("two implementations agree on k = 2 .. 1,000,000: the alignments from the pair flags (CY8b.1) and from the four-value wheel", [k for k in hits if k >= 2], [k for k in hits_s if k <= 1000000])
s_sq_new = sum(1 for k in surv_s if k > 1000000)
e_sq_new = (KMAX - 1000000) * D_sq
R.gate("the square survivors in k = 1,000,001 .. 2,041,241 lie within 3 percent of their exact expectation", abs(s_sq_new - e_sq_new) * 100 <= 3 * e_sq_new, "%s against %s" % (f(s_sq_new), dec3(e_sq_new)))


def fisher2(a1, n1, a2, n2):
    m = a1 + a2
    tot = comb(n1 + n2, m)
    obs = comb(n1, a1) * comb(n2, a2)
    s = 0
    for x in range(max(0, m - n2), min(n1, m) + 1):
        pr = comb(n1, x) * comb(n2, m - x)
        if pr <= obs:
            s += pr
    return Fraction(s, tot)


a_sq, n_sq = len(hits_s), len(surv_s)
a_hx, n_hx = len(al5), len(surv_h)
pF = fisher2(a_sq, n_sq, a_hx, n_hx)
R.gate("the two-sided exact Fisher p-value of the 2 x 2 table (alignments and non-alignments among the survivors of each family) is at least 1/100", pF >= Fraction(1, 100), "squares %d of %s survivors (rate %s per thousand), hexagram %d of %s (rate %s per thousand), p = %s" % (a_sq, f(n_sq), dec3(Fraction(1000 * a_sq, n_sq)), a_hx, f(n_hx), dec3(Fraction(1000 * a_hx, n_hx)), dec3(pF)))
pg = fisher2(20, 7000, 80, 6700)
R.mutant("m1: the same Fisher computation on the table 20 of 7,000 against 80 of 6,700 has p below 10^-9", pg < Fraction(1, 10 ** 9), "p = %s" % (frac(pg) if pg.denominator < 10 ** 12 else "below 1/10^9 (%d digits in the denominator)" % len(str(pg.denominator))))
msq = {p: len(allowed_res(valsq, SEL_ALL, p)) for p in W}
mhx = {p: len(allowed_res(valsh, SEL_ALL, p)) for p in W}
same = [p for p in W if msq[p] == mhx[p]]
R.mutant("m2: the hexagram and square wheel masks have different sizes at 18 of the 23 primes (equal at 7, 13, 17, 73, 79)", len(W) - len(same) == 18 and same == [7, 13, 17, 73, 79], "equal at %s" % same)
R.obs("at equal height H <= 149,999,970,000,000: squares k = 2 .. 2,041,241 have %s survivors and %d alignments (%d new beyond k = 1,000,000), hexagram n = 5 .. 5,000,000 have %s survivors and %d alignments (%d new); exact two-sided Fisher p = %s" % (f(n_sq), a_sq, sum(1 for k in hits_s if k > 1000000), f(n_hx), a_hx, len(new), dec3(pF)))

R.finish()
