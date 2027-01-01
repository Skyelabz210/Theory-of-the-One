"""CY8: four-prime square shells on the 36 | 37 cylinder. Offline exact-integer batch (an exact primality oracle by trial division, run as block gcds against exact products of consecutive primes; no Fermat test, no random bases; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
The shell is H = 36k^2; on the cylinder r = H mod 36 = 0 and the winding is read as K = (r - s) mod 37 with s = H mod 37.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte. Exact integers and rationals only."""
import hashlib, os, sys
from collections import Counter
from fractions import Fraction
from itertools import compress
from math import gcd, isqrt, prod
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY8"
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


def sha(lst):
    return hashlib.sha256(",".join(map(str, lst)).encode()).hexdigest()


def signed(c, n):
    return c if 2 * c < n else c - n


# ---- the exact oracle: trial division by every prime up to the square root, as block gcds ----
LIM = 8600000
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
PRIM = prod(W)


def four(k):
    h = 36 * k * k
    return (h + 1, 2 * h + 1, h + 5, h + 7)


def fourh(n):
    h = 6 * n * (n - 1)
    return (h + 1, 2 * h + 1, h + 5, h + 7)


def wheel_survivors(Wset, kmax, masks):
    return [k for k in range(1, kmax + 1) if k == 1 or all(k % p in masks[p] for p in Wset)]


ALLOWED17 = [0, 3, 4, 9, 10, 11, 12, 16, 21, 25, 26, 27, 28, 30, 33, 34, 36]
HITS5 = [1, 6, 629, 4489, 5854, 7079, 7981, 9451, 15871, 16246, 18929, 20151, 31051, 33616, 34431, 34579, 36976, 41014, 42174, 44211, 47101, 56484, 65529, 76824, 79899, 83694, 84986, 90011, 93799, 95479, 96559, 99104]
masks = {p: {k for k in range(p) if all(v % p for v in four(k))} for p in W}

# ============================================================ CY8.1
node("CY8.1")
TABLE = {1: (36, (37, 73, 41, 43), 1), 6: (1296, (1297, 2593, 1301, 1303), 36),
         629: (14243076, (14243077, 28486153, 14243081, 14243083), 0),
         4489: (725440356, (725440357, 1450880713, 725440361, 725440363), 33),
         5854: (1233695376, (1233695377, 2467390753, 1233695381, 1233695383), 27)}
nprime = 0
phases = []
for k, (H, vals, K) in TABLE.items():
    Hk = 36 * k * k
    r, s = Hk % 36, Hk % 37
    kread = (r - s) % 37
    ok = [is_prime(v) for v in four(k)]
    nprime += sum(ok)
    phases.append(kread)
    R.eq("k = %d: H, the four values as printed, all prime, the two-lane reading K = (r - s) mod 37 and k^2 mod 37" % k, (Hk, four(k), all(ok), kread, k * k % 37), (H, vals, True, K, K))
R.eq("the twenty values that are prime", nprime, 20)
R.eq("the signed readings of the first three phases (the paper's +1, -1, 0) and the fourth and fifth", [signed(p, 37) for p in phases], [1, -1, 0, -4, -10])
R.gate("the first four phases are four different values (no repeating three-state law)", len(set(phases[:4])) == 4, "%s" % phases[:4])
R.eq("neighbours of the shell k = 6: 1,299 = 3 * 433, 1,307 and 1,305", (is_prime(1299), 3 * 433 == 1299 and is_prime(433), is_prime(1307), is_prime(1305)), (False, True, True, False))
R.obs("the five shells H = 36, 1,296, 14,243,076, 725,440,356, 1,233,695,376 have all four values prime (20 of 20); the winding read from the two lanes is 1, 36, 0, 33, 27 (signed 1, -1, 0, -4, -10); the first four are four different phases")

# ============================================================ CY8.2
node("CY8.2")
hits5 = [k for k in range(1, 100001) if all(is_prime(v) for v in four(k))]
R.eq("alignments over k = 1 .. 100,000 with no wheel", (len(hits5), hits5 == HITS5), (32, True))
R.eq("sha256 of the comma-joined list", sha(hits5), "3f5241429b1a2f02b734b6d7df033c980a3dbca0098faaf867e1453740ef0fb9")
surv_mask = wheel_survivors(W, 100000, masks)
surv_dir = [k for k in range(1, 100001) if k == 1 or gcd(PRIM, prod(four(k))) == 1]
R.eq("the owner's wheel (residue masks of the primes 5 .. 97, k = 1 kept): survivors", len(surv_mask), 2005)
R.eq("the direct predicate (no value shares a factor with the product of 5 .. 97) gives the same survivors", surv_dir == surv_mask, True)
R.gate("all 32 alignments are among the survivors", set(hits5) <= set(surv_mask), "%d of %d" % (len(set(hits5) & set(surv_mask)), len(hits5)))
ph5 = sorted({k * k % 37 for k in hits5 if k >= 2})
R.eq("distinct phases k^2 mod 37 of the 31 alignments with k >= 2, and how many of the 17 allowed", (ph5, len(ph5)), ([0, 3, 4, 9, 10, 11, 16, 21, 26, 27, 28, 30, 33, 34, 36], 15))
R.eq("allowed phases not observed in this window", [q for q in ALLOWED17 if q not in ph5], [12, 25])
s37 = len(wheel_survivors(tuple(p for p in W if p != 37), 100000, masks))
s5 = len(wheel_survivors(tuple(p for p in W if p != 5), 100000, masks))
R.mutant("m1: the wheel without the prime 37 leaves 2,233 survivors", s37 == 2233 != 2005, "%d" % s37)
R.mutant("m2: the wheel without the prime 5 leaves 4,984 survivors", s5 == 4984 != 2005, "%d" % s5)
w_hits = [k for k in range(1, 100001) if all(weak_is_prime(v) for v in four(k))]
R.mutant("m3: an oracle that trial-divides only by the 168 primes below 1,000 reports 442 alignments, 410 of them false", (len(w_hits), len(w_hits) - len(HITS5)) == (442, 410) and set(HITS5) <= set(w_hits), "%d reported, %d false" % (len(w_hits), len(w_hits) - 32))
R.obs("32 alignments up to k = 100,000 (list and sha256 as registered), 2,005 wheel survivors by two implementations, all alignments among them; 15 of the 17 allowed phases occur (12 and 25 do not in this window); the three mutants refused")

# ============================================================ CY8.3
node("CY8.3")
R.eq("prime 5: the classes of H modulo 5 at which H + 1, H + 5, H + 7, 2H + 1 are divisible by 5", ([h for h in range(5) if (h + 1) % 5 == 0], [h for h in range(5) if (h + 5) % 5 == 0], [h for h in range(5) if (h + 7) % 5 == 0], [h for h in range(5) if (2 * h + 1) % 5 == 0]), ([4], [0], [3], [2]))
gen5 = [h for h in range(5) if all(v % 5 for v in (h + 1, 2 * h + 1, h + 5, h + 7))]
R.eq("all four can be prime only at H = 1 (mod 5), where 4H + 1 = 0 (mod 5); for square shells k = 1 or 4 (mod 5)", (gen5, (4 * gen5[0] + 1) % 5, sorted(masks[5])), ([1], 0, [1, 4]))
R.eq("prime 37: classes of k modulo 37 at which 37 divides H + 1, 2H + 1, H + 5, H + 7", [sorted(k for k in range(37) if v(k) % 37 == 0) for v in (lambda k: 36 * k * k + 1, lambda k: 72 * k * k + 1, lambda k: 36 * k * k + 5, lambda k: 36 * k * k + 7)], [[1, 36], [], [], [9, 28]])
sq37 = {x * x % 37 for x in range(37)}
R.eq("1/2 = 19 and 5 are non-residues modulo 37", (pow(2, -1, 37), 19 in sq37, 5 in sq37), (19, False, False))
R.eq("33 of 37 classes of k remain, excluded 1, 9, 28, 36; the phase k^2 mod 37 takes 17 values (19 squares except 1 and 7)", (len(masks[37]), sorted(set(range(37)) - masks[37]), sorted({k * k % 37 for k in masks[37]}), len(sq37), sorted(sq37 - {k * k % 37 for k in masks[37]})), (33, [1, 9, 28, 36], ALLOWED17, 19, [1, 7]))
gen7 = [h for h in range(7) if all(v % 7 for v in (h + 1, 2 * h + 1, h + 5, h + 7))]
R.eq("prime 7: allowed H modulo 7 in general; for square shells k modulo 7 and the values of H = 36k^2 modulo 7", (gen7, sorted(masks[7]), sorted({36 * k * k % 7 for k in masks[7]})), ([1, 4, 5], [1, 2, 5, 6], [1, 4]))
inside = all(k % 5 in (1, 4) and k % 7 in (1, 2, 5, 6) and (k % 37 in masks[37] or k == 1) for k in HITS5)
R.eq("all 32 alignments satisfy the three filters (k = 1 is the exceptional shell whose H + 1 equals 37)", inside, True)
chain = [(4 * 36 * k * k + 1) % 5 == 0 and 4 * 36 * k * k + 1 > 5 and not is_prime(4 * 36 * k * k + 1) for k in HITS5]
R.eq("for every alignment 4H + 1 is divisible by 5, larger than 5 and composite (the chain of the second kind stops at length 2)", (all(chain), len(chain)), (True, 32))
m1 = sum(1 for k in HITS5 if k >= 2 and k % 5 in (2, 3))
R.mutant("m1: a mask that lets H = 4 (mod 5) through is refused: no alignment has k = 2 or 3 (mod 5)", m1 == 0 and all(((36 * k * k) % 5 == 4) for k in range(2, 100001) if k % 5 in (2, 3)), "%d alignments in those classes" % m1)
hx12 = fourh(2)
R.mutant("m2: the general mod-7 set {1, 4, 5} is needed: the square shells reach 2 of 3 and the hexagram shell n = 2 (H = 12) reaches 5", gen7 == [1, 4, 5] and sorted({36 * k * k % 7 for k in masks[7]}) == [1, 4] and 12 % 7 == 5 and all(v % 7 for v in hx12), "H = 12 = 5 (mod 7), values %s" % (hx12,))
R.obs("prime 5 forces H = 1 (mod 5) and 4H + 1 = 0 (mod 5); prime 37 removes 4 of 37 classes of k and the phases 1 and 7 (17 remain); prime 7 allows H = 1, 4, 5 (square shells 1, 4); all 32 alignments obey them and every chain stops at length 2")

# ============================================================ CY8.4
node("CY8.4")
dens = Fraction(1)
for p in W:
    dens *= Fraction(len(masks[p]), p)
surv6 = [k for k in range(2, 1000001) if gcd(PRIM, prod(four(k))) == 1]
exp6 = dens * 1000000
R.eq("wheel survivors with k >= 2 up to 1,000,000", len(surv6), 20085)
R.gate("the survivors are within 2 percent of the exact expectation from the product of the local densities", abs(Fraction(len(surv6)) - exp6) * 50 <= exp6, "difference %s per mille of the expectation" % frac(abs(Fraction(len(surv6)) - exp6) / exp6 * 1000))
hits6 = [1] + [k for k in surv6 if all(is_prime(v) for v in four(k))]
R.eq("alignments up to k = 1,000,000 (k = 1 included)", len(hits6), 165)
R.eq("alignments in the ten consecutive windows of 100,000 and the sha256 of the comma-joined list", ([sum(1 for k in hits6 if 100000 * i < k <= 100000 * (i + 1)) for i in range(10)], sha(hits6)), ([32, 17, 19, 20, 10, 20, 13, 14, 8, 12], "bd7dfd30df054a9cdfaf451cc193dd51d9097568ba989e402e872579a00c520d"))
R.eq("the first 32 of them are the 32 of CY8.2", [k for k in hits6 if k <= 100000] == HITS5, True)
R.eq("residues of k modulo 5 (classes 1 and 4) and modulo 7 (classes 1, 2, 5, 6) among the 165", (sorted(Counter(k % 5 for k in hits6).items()), sorted(Counter(k % 7 for k in hits6).items())), ([(1, 78), (4, 87)], [(1, 41), (2, 43), (5, 37), (6, 44)]))
R.eq("4H + 1 is divisible by 5 and larger than 5 at all 165", all((144 * k * k + 1) % 5 == 0 and 144 * k * k + 1 > 5 for k in hits6), True)
pc = Counter(k * k % 37 for k in hits6 if k >= 2)
want = {0: 8, 3: 14, 4: 9, 9: 7, 10: 9, 11: 12, 12: 8, 16: 11, 21: 10, 25: 3, 26: 4, 27: 9, 28: 13, 30: 12, 33: 14, 34: 13, 36: 8}
R.eq("phase counts among the 164 alignments with k >= 2", dict(sorted(pc.items())), want)
R.eq("no alignment with k >= 2 has phase 1 or 7; all 17 allowed phases occur", (pc[1], pc[7], sorted(pc)), (0, 0, ALLOWED17))
Ntot = sum(pc.values())
exp37 = {q: (Fraction(Ntot, 33) if q == 0 else Fraction(2 * Ntot, 33)) for q in ALLOWED17}
chi = sum((Fraction(pc[q]) - exp37[q]) ** 2 / exp37[q] for q in ALLOWED17)
R.eq("chi-square of the 17 phase counts against the class-uniform expectation, exactly", chi, Fraction(1501, 82))
R.gate("the chi-square does not exceed the rational bound 40", chi <= 40, "%s <= 40" % frac(chi))
e17 = Fraction(Ntot, 17)
chi17 = sum((Fraction(pc[q]) - e17) ** 2 / e17 for q in ALLOWED17)
syn = (Fraction(Ntot) - exp37[0]) ** 2 / exp37[0] + sum(exp37[q] for q in ALLOWED17 if q != 0)
R.gate("vacuity: the statistic on a synthetic vector with all 164 alignments in the phase 0 is far above 40", syn > 40, "%s" % frac(syn))
R.eq("the chi-square against the equal-weight null on the 17 phases (printed; it does not separate the two nulls)", (chi17, chi17 < 40), (Fraction(705, 41), True))
R.obs("%s alignments up to k = 1,000,000 (windows 32, 17, 19, 20, 10, 20, 13, 14, 8, 12); %s wheel survivors against the density expectation; all 17 allowed phases occur (12: %d times, 25: %d times); chi-square %s against the class-uniform expectation and %s against the equal-weight null" % (f(len(hits6)), f(len(surv6)), pc[12], pc[25], frac(chi), frac(chi17)))

# ============================================================ CY8.5
node("CY8.5")
R.eq("H = 576: the anchors 577 and 1,153 and the values 581 and 583", (is_prime(577), is_prime(1153), is_prime(581), is_prime(583)), (True, True, False, False))
R.eq("581 = 7 * 83 and 583 = 11 * 53 with prime factors", (7 * 83 == 581 and is_prime(83), 11 * 53 == 583 and is_prime(53)), (True, True))
A = Bc = C = 0
for k in range(1, 100001):
    v = four(k)
    a = is_prime(v[0]) and is_prime(v[1])
    b = is_prime(v[2]) and is_prime(v[3])
    A += a
    Bc += b
    C += a and b
R.eq("shells with the anchor pair prime (A), the twin pair prime (B) and both (C) over k = 1 .. 100,000", (A, Bc, C), (1963, 1959, 32))
R.eq("anchor pair without the twin pair, and twin pair without the anchor pair", (A - C, Bc - C), (1931, 1927))
R.eq("the ratio C * 100,000 / (A * B), exactly", Fraction(C * 100000, A * Bc), Fraction(3200000, 3845517))
R.gate("vacuity: neither condition implies the other (B != C and A != C)", Bc != C and A != C, "A - C = %d, B - C = %d" % (A - C, Bc - C))
R.obs("the negative control H = 576 holds (577, 1,153 prime; 581 = 7 * 83, 583 = 11 * 53); A, B, C = 1,963, 1,959, 32: the twin condition carries separate information; C * 100,000 / (A * B) = %s" % frac(Fraction(C * 100000, A * Bc)))

# ============================================================ CY8.6
node("CY8.6")
LIST27 = [3, 8, 11, 13, 20, 23, 31, 36, 43, 46, 48, 66, 68, 75, 78, 96, 98, 105, 110, 118, 121, 131, 135, 153, 160, 173, 190]
R.eq("the centred hexagram numbers 6n(n-1) + 1 for n = 1 .. 6", [6 * n * (n - 1) + 1 for n in range(1, 7)], [1, 13, 37, 73, 121, 181])
R.eq("n = 2, H = 12: the anchors 13 and 25 = 5^2", (6 * 2 * 1, is_prime(13), is_prime(25), 25 == 5 * 5), (12, True, False, True))
both = [n for n in range(2, 201) if is_prime(6 * n * (n - 1) + 1) and is_prime(12 * n * (n - 1) + 1)]
R.eq("the first n with both anchors prime, and the anchors there", (both[0], 6 * both[0] * (both[0] - 1) + 1, 12 * both[0] * (both[0] - 1) + 1), (3, 37, 73))
R.eq("the shells n = 2 .. 200 with both anchors prime", (len(both), both), (27, LIST27))
R.eq("37 and 73 are consecutive centred hexagram numbers (n = 3 and 4), and H = 36 is both a hexagram (n = 3) and a square (k = 1) shell", (6 * 3 * 2 + 1, 6 * 4 * 3 + 1, 6 * 3 * 2, 36 * 1 * 1), (37, 73, 36, 36))
res = {6 * n * (n - 1) % 36 for n in range(2, 1001)}
R.eq("the residue r = H mod 36 of hexagram shells for n = 2 .. 1,000", sorted(res), [0, 12])
R.gate("r = 0 when 3 divides n(n-1) and 12 otherwise (all n = 2 .. 1,000)", all((6 * n * (n - 1) % 36 == 0) == ((n * (n - 1)) % 3 == 0) for n in range(2, 1001)), "1,000 - 1 shells")
R.gate("vacuity: the square shells have r = 0 always, so the residue 12 distinguishes the families", all(36 * k * k % 36 == 0 for k in range(1, 1001)) and 12 in res, "r = 12 at n = 2")
R.obs("n = 2 fails (13, 25) and n = 3 is the first hexagram shell with both anchors prime (37, 73); 27 such shells up to n = 200; 37 and 73 are consecutive centred hexagram numbers; the shell residue is 0 or 12")

# ============================================================ CY8.7
node("CY8.7")
hmask = {p: [n for n in range(p) if all(v % p for v in fourh(n))] for p in W}
R.eq("the numbers of allowed residues of n modulo the primes 5 .. 97", [len(hmask[p]) for p in W], [1, 4, 6, 11, 13, 13, 15, 25, 29, 31, 37, 39, 41, 51, 55, 59, 65, 63, 69, 77, 81, 87, 91])
R.eq("the allowed residues of n modulo 5, 7, 11", (hmask[5], hmask[7], hmask[11]), ([3], [2, 3, 5, 6], [0, 1, 2, 3, 9, 10]))
hd = Fraction(1)
for p in W:
    hd *= Fraction(len(hmask[p]), p)
R.eq("the wheel density, exactly", hd, Fraction(13049020651371705000, 2440329979107120790847))
survH = [n for n in range(5, 1000001) if gcd(PRIM, prod(fourh(n))) == 1]
expH = hd * (1000000 - 4)
R.gate("the observed number of wheel survivors among n = 5 .. 1,000,000 is within 3 percent of the exact expectation", abs(Fraction(len(survH)) - expH) * 100 <= 3 * expH, "%s survivors against %s, difference %s per mille" % (f(len(survH)), frac(expH), frac(abs(Fraction(len(survH)) - expH) / expH * 1000)))
nsh = sum(1 for n in range(5, 20001) if gcd(PRIM, prod(fourh(n))) != 1 and all(is_prime(v) for v in fourh(n)))
R.eq("wheel exclusion is exact: alignments among the excluded shells n = 5 .. 20,000", nsh, 0)
hx = [n for n in (2, 3, 4) if all(is_prime(v) for v in fourh(n))] + [n for n in survH if all(is_prime(v) for v in fourh(n))]
okn = [n % 5 == 3 and n % 7 in (2, 3, 5, 6) and 6 * n * (n - 1) % 36 in (0, 12) and (24 * n * (n - 1) + 1) % 5 == 0 and 24 * n * (n - 1) + 1 > 5 and not is_prime(24 * n * (n - 1) + 1) for n in hx]
R.eq("every alignment found has n = 3 (mod 5), n = 2, 3, 5, 6 (mod 7), H = 0 or 12 (mod 36) and 4H + 1 divisible by 5, larger than 5 and composite", (all(okn), len(okn) > 0), (True, True))
hw = [sum(1 for n in hx if 100000 * i < n <= 100000 * (i + 1)) for i in range(10)]
rc = Counter(6 * n * (n - 1) % 36 for n in hx)
kph = Counter(((6 * n * (n - 1)) % 36 - (6 * n * (n - 1)) % 37) % 37 for n in hx)
R.eq("the hexagram masks differ from the square-shell masks at 18 of the 23 wheel primes (equal at 7, 13, 17, 73, 79)", ([p for p in W if len(hmask[p]) == len(masks[p])], sum(1 for p in W if len(hmask[p]) != len(masks[p]))), ([7, 13, 17, 73, 79], 18))
R.obs("OPEN, reported: %d alignments on the hexagram shells n = 2 .. 1,000,000 (%s survivors); the first %s; per window of 100,000: %s; shell residue r = H mod 36 counts %s; phases K = (r - s) mod 37 occupied: %d of 37 (not observed: %s)" % (len(hx), f(len(survH)), hx[:12], hw, sorted(rc.items()), len(kph), [q for q in range(37) if q not in kph]))

R.finish()
