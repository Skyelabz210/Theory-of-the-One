"""CY6: twin products on the 36 | 37 cylinder. Offline exact-integer batch (an exact sieve of Eratosthenes; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
A twin product X = (6k-1)(6k+1) is read as the pair r = X mod 36, s = X mod 37; its winding K = floor(X/36) is read as (r - s) mod 37 and is not stored.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte. Exact integers and rationals only."""
import hashlib, os, sys
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY6"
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


def sieve(n):
    sv = bytearray(b"\x01") * (n + 1)
    sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]:
            sv[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return sv


PAPER = [0, 2, 3, 6, 8, 9, 10, 11, 15, 20, 24, 25, 26, 27, 29, 32, 33, 36]
CRIT = Fraction(261, 4)           # 65.25: the 0.1% point of 34 degrees of freedom, rounded up
SQ0 = sorted({x * x % 37 for x in range(37)})

# ============================================================ CY6.1
node("CY6.1")
bad = 0
for k in range(1, 200001):
    X = (6 * k - 1) * (6 * k + 1)
    if (X != 36 * k * k - 1 or X % 36 != 35 or X // 36 != k * k - 1 or (35 - X % 37) % 37 != (k * k - 1) % 37
            or (X + 1) % 36 != 0 or (X + 1) // 36 != k * k):
        bad += 1
R.eq("failures of r = 35, K = k^2 - 1, s = -k^2 - 1 (mod 37), X + 1 = 36k^2 over k = 1 .. 200,000", bad, 0)
forms = 0
for K in range(10 ** 6):
    X = 36 * K + 35
    k = isqrt((X + 1) // 36)
    if k >= 1 and 36 * k * k - 1 == X:
        forms += 1
R.eq("integers 36K + 35 with 0 <= K < 10^6 that are products (6k-1)(6k+1)", forms, 1000)
R.eq("cousin products (6k+1)(6k+5): their r is 5 at every k (so r = 35 fails at all 200,000)", sum(1 for k in range(1, 200001) if (6 * k + 1) * (6 * k + 5) % 36 == 5), 200000)
m1 = sum(1 for k in range(1, 200001) if (6 * k + 1) * (6 * k + 5) % 36 != 35)
m2 = sum(1 for k in range(1, 200001) if isqrt(k * k + k + 1) ** 2 != k * k + k + 1)
R.eq("mutant m1: cousin products where r = 35 is false", m1, 200000)
R.eq("mutant m2: cousin products where K + 1 is not a perfect square", m2, 200000)
R.obs("(6k-1)(6k+1) has r = 35, K = k^2 - 1, s = -k^2 - 1 (mod 37) at all 200,000 k, composite factors included; 1,000 of the 1,000,000 integers 36K + 35 are such products; the cousin mutants are refused at all 200,000")

# ============================================================ CY6.2
node("CY6.2")
R.eq("squares modulo 37, zero included", len(SQ0), 19)
phases = sorted({(q - 1) % 37 for q in SQ0})
R.eq("phases k^2 - 1 over all k modulo 37", len(phases), 19)
allowed = [q for q in phases if q != 35]
R.eq("the allowed set (phase 35 removed) equals the paper's list of 18", allowed, PAPER)
R.eq("classes of k modulo 37 with k^2 - 1 = 35", [k for k in range(37) if (k * k - 1) % 37 == 35], [6, 31])
chk = badd = 0
for k in range(1, 37001):
    if k % 37 == 6:
        chk += 1
        badd += (6 * k + 1) % 37 != 0
    if k % 37 == 31:
        chk += 1
        badd += (6 * k - 1) % 37 != 0
R.eq("divisibility checks (6k+1 for k = 6, 6k-1 for k = 31 mod 37) and failures over k = 1 .. 37,000", (chk, badd), (2000, 0))
mult37 = [(6 * k - 1) // 37 for k in range(1, 37001) if (6 * k - 1) % 37 == 0]
R.eq("the cofactors of the multiples of 37 of the form 6k - 1: all at least 5, the first being 5 (185 = 5*37)", (min(mult37) >= 5, mult37[0], (6 * 31 - 1)), (True, 5, 185))
R.eq("37 = 6*6 + 1, 38 is not a multiple of 6, 39 = 6*6 + 3", (37 == 6 * 6 + 1, 38 % 6 != 0, 39 == 6 * 6 + 3), (True, True, True))
R.eq("35 and 39 are not prime, so neither (35,37) nor (37,39) is a prime pair", (35 % 5 == 0, 39 % 3 == 0), (True, True))
roots = Counter((k * k - 1) % 37 for k in range(37) if (k * k - 1) % 37 != 35)
R.eq("phases with two roots, and the phase with one root", (sorted(q for q, c in roots.items() if c == 2) == [q for q in PAPER if q != 36], [q for q, c in roots.items() if c == 1]), (True, [36]))
R.eq("admissible classes of k: 17*2 + 1", sum(roots.values()), 35)
R.mutant("the set with the phase 35 kept (19 members) differs from the paper's list", len(phases) == 19 and phases != PAPER, "19 members: %s" % phases)
R.obs("the allowed set is the paper's 18 phases; k = 6 and 31 (mod 37) are the forbidden classes, one factor of 37 dividing there; (37,39) is not of the form (6k-1, 6k+1) and its branch holds only composites")

# ============================================================ CY6.3
node("CY6.3")
N7 = 10 ** 7
sv7 = sieve(N7)
R.eq("pi(10^7) by the sieve (oracle)", sum(sv7), 664579)
kmax7 = (N7 - 1) // 6
tw7, kc7, ph7, least = [], Counter(), Counter(), {}
for k in range(1, kmax7 + 1):
    if sv7[6 * k - 1] and sv7[6 * k + 1]:
        tw7.append(k)
        kc7[k % 37] += 1
        q = (k * k - 1) % 37
        ph7[q] += 1
        least.setdefault(q, k)
R.eq("the largest member 6k + 1 at the last k considered", 6 * kmax7 + 1, 9999997)
R.eq("twin pairs (6k-1, 6k+1) up to 10^7, (3,5) excluded", len(tw7), 58979)
R.eq("the published count 58,980 less the pair (3,5)", 58980 - 1, len(tw7))
R.eq("observed phases equal the allowed set", sorted(ph7), PAPER)
R.eq("pairs in the forbidden classes k = 6 and 31 (mod 37)", (kc7[6], kc7[31]), (0, 0))
R.eq("phase 36 holds the pairs with k = 0 (mod 37)", (ph7[36], kc7[0]), (1679, 1679))
two = [v for q, v in ph7.items() if q != 36]
R.eq("the other 17 phases: smallest and largest count", (min(two), max(two)), (3292, 3464))
R.eq("the least k realising each phase, in the order of the allowed set", [least[q] for q in PAPER], [1, 52, 2, 213, 3, 100, 23, 7, 33, 87, 5, 10, 45, 18, 17, 12, 58, 333])
R.mutant("'all 19 phases occur' (phase 35 included)", ph7[35] == 0, "the phase 35 holds %d pairs" % ph7[35])
R.obs("58,979 twin pairs up to 10^7: all 18 allowed phases, none outside, 0 in the forbidden classes, phase 36 holds 1,679 and the other phases 3,292 to 3,464")

# ============================================================ CY6.4
node("CY6.4")
classes = [c for c in range(37) if c not in (6, 31)]
tot7 = len(tw7)
exp7 = Fraction(tot7, 35)
chi7 = sum((Fraction(kc7[c]) - exp7) ** 2 / exp7 for c in classes)
R.eq("chi-square over the 35 admissible classes of k, exactly", chi7, Fraction(1162754, 58979))
R.gate("the chi-square does not exceed 261/4 (34 degrees of freedom, 0.1% point rounded up)", chi7 <= CRIT, "%s <= 261/4" % frac(chi7))
R.eq("smallest and largest class count", (min(kc7[c] for c in classes), max(kc7[c] for c in classes)), (1601, 1765))
exp18 = Fraction(tot7, 18)
chi18 = sum((Fraction(ph7[q]) - exp18) ** 2 / exp18 for q in PAPER)
R.mutant("equal expectation over the 18 phases (the wrong null)", chi18 > CRIT, "the statistic %s exceeds 261/4" % frac(chi18))
R.obs("chi-square over the 35 classes is %s (below its expectation of 34); the wrong null over the 18 phases is rejected" % frac(chi7))

# ============================================================ CY6.5
node("CY6.5")
# the shell and ordinary-prime nodes below reuse the 10^7 sieve; keep what they need before the larger sieve replaces it
anchor_pairs = {A: (bool(sv7[A - 2] and sv7[A]), bool(sv7[A] and sv7[A + 2])) for A in (7, 13, 19, 37)}
N8 = 10 ** 8
sv8 = sieve(N8)
R.eq("pi(10^8) by the sieve (oracle)", sum(sv8), 5761455)
kmax8 = (N8 - 1) // 6
a8, b8 = sv8[5::6], sv8[7::6]
R.eq("lengths of the two views and kmax", (len(a8), len(b8), kmax8), (16666666, 16666666, 16666666))
kc8, tot8 = Counter(), 0
for k, (x, y) in enumerate(zip(a8, b8), 1):
    if x and y:
        kc8[k % 37] += 1
        tot8 += 1
del sv8, a8, b8
ph8 = Counter()
for c in range(37):
    if kc8[c]:
        ph8[(c * c - 1) % 37] += kc8[c]
R.eq("twin pairs (6k-1, 6k+1) up to 10^8, (3,5) excluded", tot8, 440311)
R.eq("the published count 440,312 less the pair (3,5)", 440312 - 1, tot8)
R.eq("observed phases equal the allowed set", sorted(ph8), PAPER)
R.eq("pairs in the forbidden classes", (kc8[6], kc8[31]), (0, 0))
exp8 = Fraction(tot8, 35)
chi8 = sum((Fraction(kc8[c]) - exp8) ** 2 / exp8 for c in classes)
R.eq("chi-square over the 35 classes, exactly", chi8, Fraction(7991464, 440311))
R.gate("the chi-square does not exceed 261/4", chi8 <= CRIT, "%s <= 261/4" % frac(chi8))
two8 = [v for q, v in ph8.items() if q != 36]
R.eq("phase 36 and the pairs with k = 0 (mod 37)", (ph8[36], kc8[0]), (12656, 12656))
R.eq("the other 17 phases: smallest and largest count", (min(two8), max(two8)), (24960, 25377))
R.gate("the 10^8 count is not the 10^7 count", tot8 != len(tw7), "%s vs %s" % (f(tot8), f(len(tw7))))
R.obs("%s twin pairs up to 10^8: the same 18 phases, 0 in the forbidden classes, chi-square %s" % (f(tot8), frac(chi8)))

# ============================================================ CY6.6
node("CY6.6")
shell_ok, first_ok, sizes, anchors = [], [], [], []
for H in (6, 12, 18, 36):
    A = H + 1
    rs = Counter((36 * k * k - 1) % H for k in tw7)
    sq = {x * x % A for x in range(A)}
    base = {((36 // H) * q - 1) % A for q in sq}
    in_pair = any(anchor_pairs[A])
    obs_set = {((36 * k * k - 1) // H) % A for k in tw7}
    pred = (base - {H - 1}) | ({H - 1} if in_pair else set())
    first = base - {H - 1}
    R.eq("H = %d, A = %d: twin products with r different from H - 1" % (H, A), sum(v for r, v in rs.items() if r != H - 1), 0)
    R.eq("H = %d: the anchor %d belongs to a twin pair (%d-2, %d) or (%d, %d+2)" % (H, A, A, A, A, A), in_pair, H != 36)
    R.eq("H = %d: observed phase set equals the rule with its exception clause" % H, obs_set == pred, True)
    shell_ok.append(obs_set == pred)
    first_ok.append(obs_set == first)
    sizes.append(len(obs_set))
    anchors.append(in_pair)
R.eq("numbers of observed phases at H = 6, 12, 18, 36", sizes, [4, 7, 10, 18])
R.eq("the pairs that hold the anchors 7, 13, 19, 37", [(5, 7), (11, 13), (17, 19), None], [(5, 7) if sv7[5] and sv7[7] else None, (11, 13) if sv7[11] and sv7[13] else None, (17, 19) if sv7[17] and sv7[19] else None, (35, 37) if sv7[35] and sv7[37] else ((37, 39) if sv7[37] and sv7[39] else None)])
R.eq("the first formulation (always remove the phase H - 1): holds at which of H = 6, 12, 18, 36", first_ok, [False, False, False, True])
R.mutant("first formulation refused at exactly three of the four shells", first_ok.count(False) == 3 and first_ok[3], "refused at H = 6, 12, 18; accepted at H = 36")
R.obs("the twin rule on the shells H dividing 36: phase sets of 4, 7, 10 and 18 members; the phase H - 1 stays exactly when the anchor belongs to a twin pair, and 37 does not")

# ============================================================ CY6.7
node("CY6.7")
adm7 = sum(1 for k in range(1, kmax7 + 1) if k % 37 not in (6, 31))
adm8 = sum(1 for k in range(1, kmax8 + 1) if k % 37 not in (6, 31))
R.eq("admissible k at 10^7 and at 10^8", (adm7, adm8), (1576576, 15765765))
tot_cls = Counter(k % 37 for k in range(1, kmax7 + 1))
both = 0
for q in PAPER:
    cls = [c for c in range(37) if (c * c - 1) % 37 == q]
    tw = sum(kc7[c] for c in cls)
    allk = sum(tot_cls[c] for c in cls)
    if tw > 0 and allk - tw > 0:
        both += 1
R.eq("phases holding both twin-pair k and other k at 10^7", both, 18)
R.eq("the shares of twin pairs among admissible k (numerators and denominators)", ((len(tw7), adm7), (tot8, adm8)), ((58979, 1576576), (440311, 15765765)))
R.mutant("'every admissible k gives a twin pair'", adm7 - len(tw7) == 1517597 and adm7 - len(tw7) > 0, "%s admissible k are not twin pairs" % f(adm7 - len(tw7)))
R.obs("twin pairs are %d / %d of the admissible k at 10^7 and %d / %d at 10^8; every phase holds both kinds" % (len(tw7), adm7, tot8, adm8))

R.finish()
