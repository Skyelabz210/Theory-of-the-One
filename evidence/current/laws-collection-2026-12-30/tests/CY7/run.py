"""CY7: the ordinary-prime control and the product cells of prime pairs on the 36 | 37 cylinder. Offline exact-integer batch (an exact sieve of Eratosthenes; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
A prime, or the product X of a prime pair, is read as the cell (r, s) = (X mod 36, X mod 37); its winding K = floor(X/36) is read as (r - s) mod 37 and is not stored.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte. Exact integers and rationals only."""
import hashlib, os, sys
from collections import Counter
from fractions import Fraction
from itertools import compress, product
from math import gcd, isqrt
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY7"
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


def class_maps(q):
    """Admissible classes of the two lanes and the images of the quadratic map a -> a*q(a) on each."""
    A36 = [a for a in range(36) if gcd(a, 6) == 1 and gcd(q(a), 6) == 1]
    B37 = [b for b in range(37) if b and q(b) % 37]
    return A36, B37, sorted({a * q(a) % 36 for a in A36}), sorted({b * q(b) % 37 for b in B37})


def gap(c):
    return lambda p: p + c


def pairs_of(P5, sv, lim, q):
    return [p for p in P5 if q(p) <= lim and sv[q(p)]]


def cells_of(pairs, q):
    cnt = Counter()
    for p in pairs:
        X = p * q(p)
        cnt[(X % 36, X % 37)] += 1
    return cnt


def with37(pairs, q):
    return [(p, q(p)) for p in pairs if p == 37 or q(p) == 37]


N7 = 10 ** 7
sv7 = sieve(N7)
primes7 = list(compress(range(N7 + 1), sv7))
P5 = primes7[2:]
SQ37 = {x * x % 37 for x in range(1, 37)}
CRIT = Fraction(540)

# ============================================================ CY7.1
node("CY7.1")
R.eq("pi(10^7) by the sieve (oracle)", len(primes7), 664579)
R.eq("the first primes kept for pairs start at 5", P5[:3], [5, 7, 11])
ordp = [p for p in primes7 if p > 37]
n = len(ordp)
R.eq("primes up to 37, and the primes 37 < p <= 10^7", (len(primes7) - n, n), (12, 664567))
bad = sum(1 for p in ordp if gcd(p % 36, 6) != 1 or p % 37 == 0 or ((p % 36) - (p % 37) - (p // 36)) % 37)
R.eq("exceptions to r a unit, s non-zero and (r - s) = floor(p/36) mod 37", bad, 0)
cell = Counter((p % 36, p % 37) for p in ordp)
R.eq("spokes r and values of s that occur, and cells occupied", (len({r for r, s in cell}), len({s for r, s in cell}), len(cell)), (12, 36, 432))
R.eq("smallest and largest cell count", (min(cell.values()), max(cell.values())), (1490, 1595))
res = sum(1 for p in ordp if p % 37 in SQ37)
non = n - res
R.eq("the quadratic character of s: residues and non-residues", (res, non), (332041, 332526))
R.gate("(non-residues - residues)^2 <= 9 n (inside three standard deviations of a fair split)", (non - res) ** 2 <= 9 * n, "%s <= %s" % (f((non - res) ** 2), f(9 * n)))
exp = Fraction(n, 432)
chi_o = sum((Fraction(v) - exp) ** 2 / exp for v in cell.values())
R.eq("chi-square over the 432 cells against equal expectation, exactly", chi_o, Fraction(56599007, 664567))
R.gate("the chi-square does not exceed the rational bound 540", chi_o <= CRIT, "%s <= 540" % frac(chi_o))
R.gate("the chi-square is below its expectation of 431", chi_o < 431, "%s < 431" % frac(chi_o))
twk = [k for k in range(1, (N7 - 1) // 6 + 1) if sv7[6 * k - 1] and sv7[6 * k + 1]]
kc = Counter(k % 37 for k in twk)
expt = Fraction(len(twk), 35)
chi_t = sum((Fraction(kc[c]) - expt) ** 2 / expt for c in range(37) if c not in (6, 31))
R.eq("the twin statistic recomputed (as in CY6.4), exactly", chi_t, Fraction(1162754, 58979))
R.gate("both dispersion ratios (chi-square over degrees of freedom) are below 1", chi_o < 431 and chi_t < 34, "ordinary %s / 431, twin %s / 34" % (frac(chi_o), frac(chi_t)))
tw_cells = {(35, ((6 * k - 1) * (6 * k + 1)) % 37) for k in twk}
cand_t = 36
R.eq("detector: candidate cells empty for the ordinary primes (of 432)", 432 - len(cell), 0)
R.eq("detector: candidate cells at the spoke r = 35 with s non-zero, and the empty ones, for the twin products", (cand_t, cand_t - len(tw_cells)), (36, 18))
R.gate("the detector can fail: it finds empty cells for the twin products", cand_t - len(tw_cells) > 0, "%d of %d empty" % (cand_t - len(tw_cells), cand_t))
R.obs("%s primes 37 < p <= 10^7 occupy all 432 cells (1,490 to 1,595 each); sign split %s : %s; chi-square %s below 540; the twin statistic %s; the detector finds 0 of 432 empty for primes and 18 of 36 for twin products" % (f(n), f(res), f(non), frac(chi_o), frac(chi_t)))

# ============================================================ CY7.2
node("CY7.2")
FAM = [("twin", gap(2)), ("cousin", gap(4)), ("sexy", gap(6)), ("SG", lambda p: 2 * p + 1)]
PAIRS7, Q7, OBS7, CNT7, MAPS7 = {}, {}, {}, {}, {}
for name, q in FAM:
    PAIRS7[name] = pairs_of(P5, sv7, N7, q)
    Q7[name] = q
    CNT7[name] = cells_of(PAIRS7[name], q)
    OBS7[name] = set(CNT7[name])
    MAPS7[name] = class_maps(q)
R.eq("pairs (p, q(p)) with 5 <= p, q(p) <= 10^7 for twin, cousin, sexy, Sophie Germain", [len(PAIRS7[nm]) for nm, _ in FAM], [58979, 58621, 117207, 30655])
R.eq("|R| for the four families", [len(MAPS7[nm][2]) for nm, _ in FAM], [1, 1, 3, 2])
R.eq("R for the four families", [MAPS7[nm][2] for nm, _ in FAM], [[35], [5], [7, 19, 31], [1, 19]])
R.eq("|S| for the four families", [len(MAPS7[nm][3]) for nm, _ in FAM], [18, 18, 18, 18])
E7 = {}
for name, q in FAM:
    E7[name] = {(q(p) * p % 36, 0) for p in PAIRS7[name] if p == 37 or q(p) == 37}
R.eq("the pairs that contain 37: cousin (37, 41); sexy (31, 37) and (37, 43); none for twin and Sophie Germain", [with37(PAIRS7[nm], Q7[nm]) for nm, _ in FAM], [[], [(37, 41)], [(31, 37), (37, 43)], []])
R.eq("the exception cells (r, 0)", [sorted(E7[nm]) for nm, _ in FAM], [[], [(5, 0)], [(7, 0), (31, 0)], []])
PRED7 = {}
for name, q in FAM:
    A36, B37, Rr, Ss = MAPS7[name]
    PRED7[name] = {(r, s) for r in Rr for s in Ss} | E7[name]
    R.eq("%s: observed cell set equals R x S united with the exception cells; cells" % name, (OBS7[name] == PRED7[name], len(OBS7[name])), (True, {"twin": 18, "cousin": 19, "sexy": 56, "SG": 36}[name]))
    R.gate("%s: every cell of R x S is occupied" % name, all(c in OBS7[name] for c in product(MAPS7[name][2], MAPS7[name][3])), "%d cells" % (len(MAPS7[name][2]) * len(MAPS7[name][3])))
R.eq("smallest cell count in each family", [min(CNT7[nm].values()) for nm, _ in FAM], [1679, 1, 1, 411])
m1 = len([c for c in OBS7["cousin"] if c not in PRED7["twin"]])
R.mutant("m1: the twin cell set applied to the cousin pairs leaves all 19 observed cousin cells outside it", m1 == 19 == len(OBS7["cousin"]), "%d of %d outside" % (m1, len(OBS7["cousin"])))
exc_c = OBS7["cousin"] - {(r, s) for r in MAPS7["cousin"][2] for s in MAPS7["cousin"][3]}
exc_s = OBS7["sexy"] - {(r, s) for r in MAPS7["sexy"][2] for s in MAPS7["sexy"][3]}
R.mutant("m2: dropping the exception clause leaves the cells (5, 0), (7, 0), (31, 0) unexplained (1 cousin cell and 2 sexy cells)", (sorted(exc_c), sorted(exc_s)) == ([(5, 0)], [(7, 0), (31, 0)]), "cousin %s, sexy %s" % (sorted(exc_c), sorted(exc_s)))
m3 = len([c for c in OBS7["sexy"] if c[0] != 7])
R.mutant("m3: the sexy rule restricted to the spoke r = 7 leaves 37 of the 56 observed sexy cells outside it", (m3, len(OBS7["sexy"])) == (37, 56), "%d of %d outside" % (m3, len(OBS7["sexy"])))
R.obs("image rule at 10^7: |R| = 1, 1, 3, 2 and |S| = 18 for twin, cousin, sexy and Sophie Germain; the observed cells (18, 19, 56, 36) equal R x S plus the pairs with 37; every cell of R x S occupied; the three mutants refused")

# ============================================================ CY7.3
node("CY7.3")
tot = fail = 0
for g, name in ((1, "twin"), (2, "cousin"), (3, "sexy")):
    for p in PAIRS7[name]:
        X = p * (p + 2 * g)
        m = p + g
        tot += 1
        fail += (X // 36 - ((X % 36) + g * g - m * m)) % 37 != 0
R.eq("pairs checked and failures of K = (r + g^2) - m^2 (mod 37)", (tot, fail), (234807, 0))
bad = 0
for p in PAIRS7["twin"]:
    k = (p + 1) // 6
    X = p * (p + 2)
    bad += p % 6 != 5 or X != 36 * k * k - 1 or X % 36 != 35 or X // 36 != k * k - 1
R.eq("twin pairs where p = 6k - 1, X = 36k^2 - 1, r = 35, K = k^2 - 1 fails", bad, 0)
bad = 0
for p in PAIRS7["cousin"]:
    k = (p - 1) // 6
    X = p * (p + 4)
    bad += p % 6 != 1 or X != 36 * k * (k + 1) + 5 or X % 36 != 5 or X // 36 != k * (k + 1)
R.eq("cousin pairs where p = 6k + 1, X = 36k(k+1) + 5, r = 5, K = k(k+1) fails", bad, 0)
bad = 0
byk = Counter()
for p in PAIRS7["sexy"]:
    X = p * (p + 6)
    if p % 6 == 1:
        k = (p - 1) // 6
        ok = X == 36 * k * k + 48 * k + 7 and X % 36 == (12 * k + 7) % 36
    elif p % 6 == 5:
        k = (p - 5) // 6
        ok = X == 36 * k * k + 96 * k + 55 and X % 36 == (24 * k + 19) % 36
    else:
        ok = False
    bad += not ok
    byk[(p % 6, k % 3, X % 36)] += 1
R.eq("sexy pairs where the two closed forms and the spoke fail", bad, 0)
R.eq("sexy spokes by (p mod 6, k mod 3)", sorted({(a, b, r) for (a, b, r) in byk}), [(1, 0, 7), (1, 1, 19), (1, 2, 31), (5, 0, 19), (5, 1, 7), (5, 2, 31)])
PH = {("twin", 35): [0, 2, 3, 6, 8, 9, 10, 11, 15, 20, 24, 25, 26, 27, 29, 32, 33, 36],
      ("cousin", 5): [0, 2, 5, 6, 8, 9, 10, 12, 13, 16, 18, 19, 20, 21, 25, 30, 34, 35, 36],
      ("sexy", 7): [0, 4, 5, 6, 7, 9, 12, 13, 15, 16, 17, 19, 20, 23, 25, 26, 27, 28, 32],
      ("sexy", 19): [0, 1, 2, 3, 7, 12, 16, 17, 18, 21, 24, 25, 27, 28, 29, 31, 32, 35],
      ("sexy", 31): [0, 2, 3, 4, 6, 7, 10, 12, 13, 14, 15, 19, 24, 28, 29, 30, 31, 33, 36]}
for (name, spoke), want in PH.items():
    got = sorted({(r - s) % 37 for (r, s) in OBS7[name] if r == spoke})
    R.eq("occupied K-phases of %s at the spoke r = %d" % (name, spoke), got, want)
ov = sorted(set(PH[("twin", 35)]) & set(PH[("cousin", 5)]))
R.eq("phases shared by the twin and cousin spokes", ov, [0, 2, 6, 8, 9, 10, 20, 25, 36])
R.gate("the twin rule cannot stand for the cousin rule (9 of 18 and 9 of 19 phases shared)", len(ov) == 9 < 18, "%d shared" % len(ov))
R.obs("K = (r + g^2) - m^2 (mod 37) at all 234,807 pairs; the spokes are 35, 5 and {7, 19, 31} by algebra; the five K-phase lists agree; the twin and cousin spokes share 9 phases")

# ============================================================ CY7.4
node("CY7.4")
N8 = 10 ** 8
sv8 = sieve(N8)
P8 = list(compress(range(N8 + 1), sv8))
R.eq("pi(10^8) by the sieve (oracle)", len(P8), 5761455)
P85 = P8[2:]
CNT8, PAIRS8 = {}, {}
for name, q in FAM:
    prs = pairs_of(P85, sv8, N8, q)
    PAIRS8[name] = len(prs)
    CNT8[name] = cells_of(prs, q)
    del prs
R.eq("pairs at 10^8 for twin, cousin, sexy, Sophie Germain", [PAIRS8[nm] for nm, _ in FAM], [440311, 440257, 879908, 229566])
for name, q in FAM:
    obs8 = set(CNT8[name])
    R.eq("%s: observed cell set at 10^8 equals R x S united with the exception cells; cells" % name, (obs8 == PRED7[name], len(obs8)), (True, {"twin": 18, "cousin": 19, "sexy": 56, "SG": 36}[name]))
    R.gate("%s: every cell of R x S is occupied at 10^8" % name, all(c in obs8 for c in product(MAPS7[name][2], MAPS7[name][3])), "%d cells" % (len(MAPS7[name][2]) * len(MAPS7[name][3])))
R.eq("smallest cell count in each family at 10^8", [min(CNT8[nm].values()) for nm, _ in FAM], [12656, 1, 1, 3220])
R.gate("the 10^8 pair counts differ from the 10^7 counts in every family", all(PAIRS8[nm] != len(PAIRS7[nm]) for nm, _ in FAM), "%s vs %s" % ([PAIRS8[nm] for nm, _ in FAM], [len(PAIRS7[nm]) for nm, _ in FAM]))
del sv8, P8, P85
R.obs("image rule at 10^8: pairs 440,311 / 440,257 / 879,908 / 229,566, observed cells equal R x S plus the pairs with 37 in all four families (18, 19, 56, 36)")

# ============================================================ CY7.5
node("CY7.5")
rows = []
for A in (7, 13, 19, 37):
    for c in (2, 4, 6):
        full = {b * (b + c) % A for b in range(A)}
        zeros = [b for b in range(A) if b * (b + c) % A == 0]
        nz = {b * (b + c) % A for b in range(A) if b % A and (b + c) % A}
        rows.append((A, c, len(full), zeros == sorted([0, (A - c) % A]), len(nz), nz == full - {0}))
    full = {b * (2 * b + 1) % A for b in range(A)}
    zeros = [b for b in range(A) if b * (2 * b + 1) % A == 0]
    nz = {b * (2 * b + 1) % A for b in range(A) if b % A and (2 * b + 1) % A}
    rows.append((A, "2b+1", len(full), zeros == [0, (A - 1) // 2], len(nz), nz == full - {0}))
R.eq("full image sizes (A + 1)/2 for b(b + c), c = 2, 4, 6 and b(2b + 1) at A = 7, 13, 19, 37", [r[2] for r in rows], [(r[0] + 1) // 2 for r in rows])
R.eq("the value 0 is attained exactly at the two removed classes (b = 0 and b = -c, or b = (A-1)/2 for b(2b+1))", all(r[3] for r in rows), True)
R.eq("non-zero image sizes (A - 1)/2 and the non-zero image equals the full image without 0", ([r[4] for r in rows], all(r[5] for r in rows)), ([(r[0] - 1) // 2 for r in rows], True))
R.eq("non-zero image size for c = 2 at A = 7, 13, 19, 37", [r[4] for r in rows if r[1] == 2], [3, 6, 9, 18])
lin = {3 * b % 37 for b in range(1, 37)}
R.eq("the linear map b -> 3b over b non-zero modulo 37 has 36 values", len(lin), 36)
R.mutant("a non-quadratic family does not give 18", len(lin) != 18, "36 values")
tw_by_A = {}
for H in (6, 12, 18):
    A = H + 1
    tw_by_A[H] = len({(p * (p + 2) // H) % A for p in PAIRS7["twin"]})
R.eq("observed twin phase sets at the shells H = 6, 12, 18 (A = 7, 13, 19), as in CY6.6", [tw_by_A[H] for H in (6, 12, 18)], [4, 7, 10])
R.gate("each equals the non-zero image size plus the exception phase (the anchor belongs to a twin pair)", all(tw_by_A[H] == (H + 1 - 1) // 2 + 1 for H in (6, 12, 18)), "%s = (A-1)/2 + 1" % [tw_by_A[H] for H in (6, 12, 18)])
R.obs("the non-zero image of b(b + c) modulo 37 has 18 values for c = 2, 4, 6 (19 with zero), and 3, 6, 9 at 7, 13, 19; the linear map has 36; the 18 of Proposition 4 is shared by every quadratic product family")

# ============================================================ CY7.6
node("CY7.6")
GAPS6 = [8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 74, 76]
R_PRED = {8: [29], 10: [11], 12: [1, 13, 25], 14: [23], 16: [17], 18: [7, 19, 31], 20: [17], 22: [23], 24: [1, 13, 25], 26: [11], 28: [29], 30: [7, 19, 31], 32: [5], 34: [35], 36: [1, 13, 25], 38: [35], 40: [5], 74: [35], 76: [5]}
P37_PRED = {8: [(29, 37)], 10: [(37, 47)], 14: [(23, 37)], 16: [(37, 53)], 18: [(19, 37)], 20: [(17, 37)], 22: [(37, 59)], 24: [(13, 37), (37, 61)], 26: [(11, 37)], 30: [(7, 37), (37, 67)], 32: [(5, 37)], 34: [(37, 71)], 36: [(37, 73)], 76: [(37, 113)]}
CELLS_PRED = dict(zip(GAPS6, [19, 19, 54, 19, 19, 55, 19, 19, 56, 19, 18, 56, 19, 19, 55, 18, 18, 18, 19]))
OBSG, MAPG, CNTG, PRG = {}, {}, {}, {}
m2_gaps, partial_R, partial_S = [], [], []
R2, S2 = MAPS7["twin"][2], MAPS7["twin"][3]
for c in GAPS6:
    q = gap(c)
    prs = pairs_of(P5, sv7, N7, q)
    A36, B37, Rc, Sc = class_maps(q)
    cnt = cells_of(prs, q)
    obs = set(cnt)
    p37 = with37(prs, q)
    E = {(q(p) * p % 36, 0) for p in prs if p == 37 or q(p) == 37}
    pred = {(r, s) for r in Rc for s in Sc} | E
    OBSG[c], MAPG[c], CNTG[c] = obs, (Rc, Sc), cnt
    PRG[c] = len(prs)
    R.eq("gap %d: R_c, |S_c|" % c, (Rc, len(Sc)), (R_PRED[c], 18))
    R.eq("gap %d: pairs that contain 37" % c, p37, P37_PRED.get(c, []))
    R.eq("gap %d: observed cell set equals R_c x S_c united with E_c; cells" % c, (obs == pred, len(obs)), (True, CELLS_PRED[c]))
    R.gate("gap %d: every cell of R_c x S_c is occupied (pairs %s, smallest cell count %d)" % (c, f(len(prs)), min(cnt.values())), all(x in obs for x in product(Rc, Sc)), "%d cells" % (len(Rc) * len(Sc)))
    if obs - {(r, s) for r in Rc for s in Sc}:
        m2_gaps.append(c)
    if Rc == R2:
        partial_R.append(c)
    if Sc == S2:
        partial_S.append(c)
R.eq("total predicted cells over the 19 gaps", sum(CELLS_PRED.values()), 538)
R.eq("the observed cells over the 19 gaps", sum(len(OBSG[c]) for c in GAPS6), 538)
R.mutant("m1: the twin structure (R = {35}, S for c = 2) equals the gap-c structure at 0 of the 19 gaps; R coincides at 34, 38, 74 and S at 76", [c for c in GAPS6 if MAPG[c] == (R2, S2)] == [] and partial_R == [34, 38, 74] and partial_S == [76], "R at %s, S at %s" % (partial_R, partial_S))
R.mutant("m2: dropping E_c leaves observed cells outside the prediction at exactly the 14 gaps that have pairs with 37", m2_gaps == sorted(P37_PRED), "gaps %s" % m2_gaps)
R.mutant("m3: the rule |R_c| = 1 fails at exactly the five gaps divisible by 6", [c for c in GAPS6 if len(MAPG[c][0]) != 1] == [12, 18, 24, 30, 36], "gaps %s" % [c for c in GAPS6 if len(MAPG[c][0]) != 1])
R.obs("prospective prediction held at all 19 gaps: observed cells = R_c x S_c united with the s = 0 cells of the pairs that contain 37, 538 cells in all, every cell of R_c x S_c occupied; the three mutants refused")

# ============================================================ CY7.7
node("CY7.7")
def maps(c):
    A36, B37, Rc, Sc = class_maps(gap(c))
    return tuple(Rc), tuple(Sc)
badp = sum(1 for c in range(2, 2 * 1332 + 1, 2) if maps(c) != maps(c + 1332))
R.eq("even gaps c in 2 .. 2,664 checked, and those with (R_c, S_c) != (R_(c+1332), S_(c+1332))", (len(range(2, 2 * 1332 + 1, 2)), badp), (1332, 0))
Rsets = sorted({maps(c)[0] for c in range(2, 38, 2)})
R.eq("distinct sets R_c over the 18 even residues c modulo 36", (len(Rsets), [list(x) for x in Rsets]), (8, [[1, 13, 25], [5], [7, 19, 31], [11], [17], [23], [29], [35]]))
Ssets = {maps(c)[1] for c in range(0, 37)}
R.eq("distinct sets S_c over the residues c modulo 37, and S_c = S_(-c) for c = 1 .. 36", (len(Ssets), all(maps(c)[1] == maps(37 - c)[1] for c in range(1, 37))), (19, True))
struct = {maps(c) for c in range(2, 1334, 2)}
R.eq("distinct structures over the 666 even residues c modulo 1,332", (len([c for c in range(2, 1334, 2)]), len(struct)), (666, 152))
R.eq("8 * 19 = 152", len(Rsets) * len(Ssets), 152)
OBSP = {}
for c in (668, 1334, 1336, 2666, 2668):
    q = gap(c)
    prs = pairs_of(P5, sv7, N7, q)
    A36, B37, Rc, Sc = class_maps(q)
    cnt = cells_of(prs, q)
    OBSP[c] = (set(cnt), (Rc, Sc), with37(prs, q), len(prs), min(cnt.values()))
R4, S4 = MAPS7["cousin"][2], MAPS7["cousin"][3]
o, (Rc, Sc), p37, npairs, mn = OBSP[668]
R.eq("gap 668 (c = 20 mod 36, 2 mod 37): R = {17}, S = S_2, 18 cells, no pair with 37", (Rc, Sc == S2, len(o), p37), ([17], True, 18, []))
R.gate("gap 668: every cell of R x S occupied (pairs %s, smallest cell count %d)" % (f(npairs), mn), o == {(r, s) for r in Rc for s in Sc}, "18 cells")
for c in (1334, 2666):
    o, (Rc, Sc), p37, npairs, mn = OBSP[c]
    R.eq("gap %d (c = 2 mod 1,332): structure equals the twin structure, no pair with 37" % c, ((Rc, Sc) == (R2, S2), p37), (True, []))
    R.eq("gap %d: the observed cell set equals the observed twin cell set of CY7.2 (pairs %s)" % (c, f(npairs)), (o == OBS7["twin"], len(o), mn > 1), (True, 18, True))
o, (Rc, Sc), p37, npairs, mn = OBSP[1336]
R.eq("gap 1,336 (c = 4 mod 1,332): the cousin structure, the pair (37, 1,373)", ((Rc, Sc) == (R4, S4), p37), (True, [(37, 1373)]))
R.eq("gap 1,336: the observed cell set equals the observed cousin cell set of CY7.2, 19 cells (pairs %s)" % f(npairs), (o == OBS7["cousin"], len(o)), (True, 19))
o, (Rc, Sc), p37, npairs, mn = OBSP[2668]
R.eq("gap 2,668 (c = 4 mod 1,332): the cousin structure, no pair with 37", ((Rc, Sc) == (R4, S4), p37), (True, []))
R.eq("gap 2,668: the observed cell set equals the cousin cells without the exception cell (5, 0), 18 cells (pairs %s)" % f(npairs), (o == OBS7["cousin"] - {(5, 0)}, len(o)), (True, 18))
R.mutant("m1: indexing by c modulo 36 alone is wrong: the gaps 2 and 74 have the same R = {35} but different observed cell sets", MAPG[74][0] == R2 and OBSG[74] != OBS7["twin"], "R %s and %s; cells %d vs %d" % (MAPG[74][0], R2, len(OBSG[74]), len(OBS7["twin"])))
R.mutant("m2: the gap 668 cell set differs from the twin set and from the cousin set", OBSP[668][0] != OBS7["twin"] and OBSP[668][0] != OBS7["cousin"], "R = {17}")
R.mutant("m3: the number of distinct structures counted by R alone (8) and by S alone (19) are both below 152", len(Rsets) < 152 and len(Ssets) < 152, "8 and 19 against 152")
R.obs("the gap structure depends on c modulo 1,332 alone (0 failures over 1,332 gaps; 8 sets R, 19 sets S, 152 structures); prospective: gaps 1,334 and 2,666 give exactly the twin cells, 1,336 the cousin cells, 2,668 the cousin cells without (5, 0), 668 its own 18 cells")

R.finish()
