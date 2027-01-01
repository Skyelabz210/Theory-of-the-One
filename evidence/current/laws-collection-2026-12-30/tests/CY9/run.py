"""CY9: cubic closure H(H+1) = c^3 + 1 and the Mordell curve y^2 = x^3 + 80. Offline exact-integer batch (exact integers, Fractions and math.isqrt only; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte."""
import hashlib, os, sys
from fractions import Fraction
from math import isqrt
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY9"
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


def iroot(n, e):
    """Exact integer e-th root: the largest r with r^e <= n."""
    lo, hi = 1, 1
    while hi ** e <= n:
        hi *= 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** e <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def perfect_powers(n):
    """All (base, exponent) with base >= 2, 2 <= exponent <= 69 and base ** exponent == n."""
    out = []
    for e in range(2, 70):
        r = iroot(n, e)
        if r >= 2 and r ** e == n:
            out.append((r, e))
    return out


# ============================================================ CY9.1
node("CY9.1")
bad = 0
pairs = 0
for H in range(-200, 201):
    h1 = H * (H + 1)
    y = 4 * (2 * H + 1)
    for c in range(-200, 201):
        x = 4 * c
        pairs += 1
        if y * y - x ** 3 - 80 != 64 * (h1 - c ** 3 - 1) or (2 * H + 1) ** 2 - (4 * c ** 3 + 5) != 4 * (h1 - c ** 3 - 1):
            bad += 1
R.eq("the identity y^2 - x^3 - 80 = 64 (H(H+1) - c^3 - 1) and (2H+1)^2 - (4c^3 + 5) = 4 (H(H+1) - c^3 - 1): pairs checked and failures", (pairs, bad), (160801, 0))
conv = 0
conv_ok = 0
for x in range(4, 801, 4):
    for y in range(12, 1605, 8):
        conv += 1
        c, H = x // 4, (y - 4) // 8
        if (y - 4) % 8 == 0 and c >= 1 and H >= 1 and (4 * c, 4 * (2 * H + 1)) == (x, y):
            conv_ok += 1
R.eq("the admissible pairs (x, y) recover integers c >= 1, H >= 1 that map back: pairs and successes", (conv, conv_ok), (40000, 40000))
fwd = 0
fwd_ok = 0
for H in range(1, 201):
    for c in range(1, 201):
        fwd += 1
        x, y = 4 * c, 4 * (2 * H + 1)
        if x > 0 and x % 4 == 0 and y % 8 == 4 and y >= 12 and (x // 4, (y - 4) // 8) == (c, H):
            fwd_ok += 1
R.eq("every pair 1 <= H, c <= 200 maps into the admissible set and back: pairs and successes", (fwd, fwd_ok), (40000, 40000))
m1 = m2 = tot = 0
for H in range(-20, 21):
    for c in range(-20, 21):
        tot += 1
        y = 4 * (2 * H + 1)
        if y * y - (4 * c + 1) ** 3 - 80 != 64 * (H * (H + 1) - c ** 3 - 1):
            m1 += 1
        if (y + 4) ** 2 - (4 * c) ** 3 - 80 != 64 * (H * (H + 1) - c ** 3 - 1):
            m2 += 1
R.mutant("m1: x = 4c + 1 breaks the identity at every pair of the 41 * 41 grid (the change 48c^2 + 12c + 1 is odd)", (tot, m1) == (1681, 1681), "%d of %d pairs" % (m1, tot))
R.mutant("m2: y = 4(2H + 1) + 4 breaks the identity at every pair of the grid (the change 64H + 48 is never zero)", (tot, m2) == (1681, 1681), "%d of %d pairs" % (m2, tot))
R.obs("the reduction is an exact identity at 160,801 integer pairs (0 failures); the admissible set and the positive closure pairs correspond one to one on the 200 * 200 windows; the two mutants fail at 1,681 of 1,681 pairs each")

# ============================================================ CY9.2
node("CY9.2")
pts = sorted((x, y) for x in range(-4, 61) for y in range(-400, 401) if y * y == x ** 3 + 80)
R.eq("integral points with -4 <= x <= 60, |y| <= 400", pts, [(-4, -4), (-4, 4), (1, -9), (1, 9), (4, -12), (4, 12), (44, -292), (44, 292)])
R.eq("all eight satisfy y^2 = x^3 + 80 by substitution", all(y * y == x ** 3 + 80 for x, y in pts), True)
rec = {(x, y): (Fraction(x, 4), Fraction(y - 4, 8)) for x, y in pts}
F = Fraction
R.eq("recovered (c, H) of the eight points", [rec[p] for p in pts], [(F(-1), F(-1)), (F(-1), F(0)), (F(1, 4), F(-13, 8)), (F(1, 4), F(5, 8)), (F(1), F(-2)), (F(1), F(1)), (F(11), F(-37)), (F(11), F(36))])
R.eq("each recovered pair satisfies H(H + 1) = c^3 + 1 (the values at x = -4 and x = 1 are 0 and 65/64)", (all(H * (H + 1) == c ** 3 + 1 for c, H in rec.values()), rec[(-4, 4)][1] * (rec[(-4, 4)][1] + 1), rec[(1, 9)][1] * (rec[(1, 9)][1] + 1)), (True, F(0), F(65, 64)))
R.eq("the sign y -> -y is H -> -1 - H (the sum of the two H at each x is -1); at x = 44 the pairs (36, 37) and (-37, -36) share the period", (sorted(set(rec[(x, y)][1] + rec[(x, -y)][1] for x, y in pts)), 36 * 37, (-37) * (-36)), ([F(-1)], 1332, 1332))


def reason(x, y):
    if x <= 0:
        return "x <= 0"
    if x % 4:
        return "x mod 4"
    if y % 8 != 4:
        return "y mod 8"
    if y < 12:
        return "y < 12"
    return "admissible"


cnt = {}
for p in pts:
    cnt[reason(*p)] = cnt.get(reason(*p), 0) + 1
R.eq("admissibility: two admissible points and six excluded, two for each reason", dict(sorted(cnt.items())), {"admissible": 2, "x <= 0": 2, "x mod 4": 2, "y < 12": 2})
R.eq("the admissible points and what they recover", [(p, rec[p]) for p in pts if reason(*p) == "admissible"], [((4, 12), (F(1), F(1))), ((44, 292), (F(11), F(36)))])
R.eq("73^2 = 5,329 = 4 * 11^3 + 5, and 73 = 2 * 36 + 1", (73 ** 2, 4 * 11 ** 3 + 5, 2 * 36 + 1), (5329, 5329, 73))
R.eq("36 * 37 = 1,332 = 11^3 + 1, 36 * 37 = 1 (mod 11^3), the inverse of 36 modulo 1,331 is 37, and 1,332 = 1 (mod 11)", (36 * 37, 11 ** 3 + 1, 36 * 37 % 1331, pow(36, -1, 1331), 1332 % 11), (1332, 1332, 1, 37, 1))
R.eq("the last state 1,331 = 11^3 has the lane readings (35, 36) = (-1, -1) in the lanes 36 and 37", (11 ** 3, 1331 % 36, 1331 % 37, (-1) % 36, (-1) % 37), (1331, 35, 36, 35, 36))
bad_pts = [(4, 13), (44, 291), (1, 10)]
R.mutant("vacuity: the substitution test rejects the perturbed points (4, 13), (44, 291), (1, 10)", all(y * y != x ** 3 + 80 for x, y in bad_pts) and [y * y for x, y in bad_pts] == [169, 84681, 100] and [x ** 3 + 80 for x, y in bad_pts] == [144, 85264, 81], "squares %s against %s" % ([y * y for x, y in bad_pts], [x ** 3 + 80 for x, y in bad_pts]))
R.obs("eight integral points by substitution; recovered (c, H) = (-1, 0), (-1, -1), (1/4, 5/8), (1/4, -13/8), (1, 1), (1, -2), (11, 36), (11, -37); y -> -y is H -> -1 - H; two admissible points (1, 1) and (11, 36), six excluded (x <= 0: 2, x mod 4: 2, y < 12: 2); 73^2 = 4 * 11^3 + 5; 36 * 37 = 1 (mod 11^3); the last state 1,331 reads (-1, -1)")

# ============================================================ CY9.3
node("CY9.3")
sol = []
for c in range(1, 10 ** 6 + 1):
    d = 4 * (c ** 3 + 1) + 1
    r = isqrt(d)
    if r * r == d:
        sol.append((c, (r - 1) // 2, r))
R.eq("(a) c = 1 .. 1,000,000: the c, H and root of the exact squares d = 4(c^3 + 1) + 1", sol, [(1, 1, 3), (11, 36, 73)])
R.eq("(a) both roots are odd (d = 1 mod 4), and (1,000,001)^3 + 1 > 10^9 (10^9 + 1) so the window covers H <= 10^9", (all(r % 2 == 1 for _, _, r in sol), (4 * (10 ** 6 + 1) ** 3 + 5) % 4, (10 ** 6 + 1) ** 3 + 1 > 10 ** 9 * (10 ** 9 + 1), 10 ** 6 ** 1 == 10 ** 6), (True, 1, True, True))
sol7 = []
for c in range(1, 10 ** 7 + 1):
    d = 4 * c ** 3 + 5
    r = isqrt(d)
    if r * r == d:
        sol7.append(c)
R.eq("(b) c = 1 .. 10,000,000: the c with 4c^3 + 5 an exact square", sol7, [1, 11])
solx = []
for x in range(-4, 10 ** 7 + 1):
    d = x ** 3 + 80
    r = isqrt(d)
    if r * r == d:
        solx.append((x, r))
R.eq("(c) every integer x from -4 to 10,000,000: the x with x^3 + 80 an exact square, and the roots", solx, [(-4, 4), (1, 9), (4, 12), (44, 292)])
R.eq("(c) x <= -5 gives x^3 + 80 < 0 (at x = -5 it is -45 and x^3 is increasing), and the eight points are these four x with two signs", ((-5) ** 3 + 80, 2 * len(solx)), (-45, 8))
m1 = [c for c in range(1, 2001) if isqrt(4 * (c ** 3 + 1)) ** 2 == 4 * (c ** 3 + 1)]
R.mutant("m1: forgetting the +1 in d finds the single value c = 2 for c <= 2,000, which is not {1, 11}", m1 == [2] and m1 != [1, 11], "found %s" % m1)
m2 = [x for x in range(-4, 5001) if isqrt(x ** 3 + 81) ** 2 == x ** 3 + 81]
R.mutant("m2: the constant 81 in place of 80 finds only x = 0 for x <= 5,000, which is not {-4, 1, 4, 44}", m2 == [0] and m2 != [-4, 1, 4, 44], "found %s" % m2)
R.obs("the paper's scan (c <= 1,000,000) gives c = 1 and c = 11 with roots 3 and 73; the extension to c <= 10,000,000 gives the same two; the scan of the curve over every integer x from -4 to 10,000,000 gives x = -4, 1, 4, 44, that is the eight points; the two mutants find other sets; a bounded scan is not a proof of completeness")

# ============================================================ CY9.4
node("CY9.4")
NMAX = 10 ** 9 * (10 ** 9 + 1) - 1
cmax = {e: iroot(NMAX, e) for e in range(2, 61)}
R.eq("the largest c with c^e <= 10^9 (10^9 + 1) - 1 for e = 3 .. 12, and for e = 59 and e = 60", ([cmax[e] for e in range(3, 13)], cmax[59], cmax[60]), ([1000000, 31622, 3981, 1000, 372, 177, 100, 63, 43, 31], 2, 1))
sols = []
scanned = 0
odd_complete = True
for e in range(2, 60):
    cap = min(cmax[e], 10 ** 6) if e % 2 == 0 else cmax[e]
    if e % 2 == 1 and cap != cmax[e]:
        odd_complete = False
    for c in range(2, cap + 1):
        scanned += 1
        d = 4 * c ** e + 5
        r = isqrt(d)
        if r * r == d:
            sols.append((c, e, (r - 1) // 2))
R.eq("the solutions (c, e, H) with c >= 2, 2 <= e <= 59, H <= 10^9 (even e scanned to c <= 10^6 only)", sols, [(11, 3, 36)])
R.eq("the odd exponents 3 .. 59 are scanned completely in the window", odd_complete, True)
divs = [d for d in range(1, 6) if 5 % d == 0]
steps = []
for a in divs:
    b = 5 // a
    if a < b and (a + b) % 2 == 0 and (b - a) % 4 == 0:
        steps.append((a, b, (a + b) // 2, (b - a) // 4))
R.eq("even e = 2j: (2H + 1 - 2c^j)(2H + 1 + 2c^j) = 5 has the single positive split (1, 5), giving 2H + 1 = 3 and c^j = 1", steps, [(1, 5, 3, 1)])
R.eq("even e = 2j: so c = 1 for every j (c^j = 1 and c >= 1), and no even exponent has a solution with c >= 2 (the scan agrees)", (all(c ** j != 1 for c in range(2, 50) for j in range(1, 30)), [s for s in sols if s[1] % 2 == 0]), (True, []))
k3 = []
for c in range(1, 101):
    d = 4 * (c ** 3 + 3) + 1
    r = isqrt(d)
    if r * r == d:
        k3.append((c, 3, (r - 1) // 2))
R.mutant("vacuity: the same scan with the constant 1 replaced by 3 (H(H + 1) = c^3 + 3) finds (3, 3, 5) among its results (5 * 6 = 30 = 27 + 3)", (3, 3, 5) in k3, "found %s" % k3)
R.obs("(c, e, H) = (11, 3, 36) is the only solution with c >= 2, 2 <= e <= 59, H <= 10^9; %s pairs (c, e) scanned; the odd exponents are complete in the window; even exponents are excluded by the factorization (1, 5)" % f(scanned))

# ============================================================ CY9.5
node("CY9.5")
stars = [1, 2, 6, 36, 42, 1332, 30030, 901830930]
vals = {P: P * (P + 1) - 1 for P in stars}
R.eq("the values P(P + 1) - 1", [vals[P] for P in stars], [1, 5, 41, 1331, 1805, 1775555, 901830929, 813299027206495829])
pp = {P: perfect_powers(vals[P]) for P in stars}
R.eq("perfect powers (base >= 2, exponent 2 .. 69) among the values", {P: v for P, v in pp.items() if v}, {36: [(11, 3)]})
R.eq("the unit pair gives the trivial value 1 (base 1), and the five stars that close or not: closed exactly at P = 1 and P = 36", [P for P in stars if vals[P] == 1 or pp[P]], [1, 36])
R.eq("the perfect-power test finds 1,331 = 11^3 and rejects 1,330 and 1,332", (perfect_powers(1331), perfect_powers(1330), perfect_powers(1332)), ([(11, 3)], [], []))
R.obs("of the stars (1, 2), (36, 37), (1,332, 1,333), (30,030, 30,031), (901,830,930, 901,830,931) only the first two close; P = 2, 6, 42 also do not; five stars are a handful, not a census")

# ============================================================ CY9.6
node("CY9.6")
R.eq("among the shells H <= 10^9 the last state is a perfect power with base >= 2 only at H = 36 (CY9.4), and 11 is the only closure root c >= 2 up to 10,000,000 (CY9.3b)", ([s[2] for s in sols], [c for c in sol7 if c >= 2]), ([36], [11]))
S6 = (2, 3, 5, 7, 11, 13)
R.eq("the root 11 is a Safe Basis prime (the shadow lane), and the cube root of the last state 1,331 is exactly 11", (11 in S6, iroot(1331, 3), iroot(1331, 3) ** 3), (True, 11, 1331))
R.eq("the unit pair: last state 1 = -1 (mod 2); the cylinder pair: 1,331 reads (-1, -1) in the lanes (36, 37), and -1 is the state of the ring Z/(H(H + 1))", (1 % 2 == (-1) % 2, (1331 % 36, 1331 % 37) == ((-1) % 36, (-1) % 37), 1331 % 1332 == (-1) % 1332), (True, True, True))
others = {c: 4 * c ** 3 + 5 for c in (2, 3, 5, 7, 13)}
R.eq("the primes 2, 3, 5, 7, 13 do not close: 4c^3 + 5 is 37, 113, 505, 1,377, 8,793, none an exact square; for c = 11 it is 5,329 = 73^2", (list(others.values()), [isqrt(v) ** 2 == v for v in others.values()], 4 * 11 ** 3 + 5, isqrt(4 * 11 ** 3 + 5)), ([37, 113, 505, 1377, 8793], [False] * 5, 5329, 73))
R.obs("one closed shell above the trivial one below 10^9 (H = 36) and one closure root (c = 11) below 10^7; the root is the Safe Basis shadow-lane prime; no causal link is claimed")

# ============================================================ CY9.7
node("CY9.7")
pc = []
for c in range(10 ** 7 + 1, 3 * 10 ** 7 + 1):
    d = 4 * (c ** 3 + 1) + 1
    r = isqrt(d)
    if r * r == d:
        pc.append(c)
px = []
for x in range(10 ** 7 + 1, 3 * 10 ** 7 + 1):
    d = x ** 3 + 80
    r = isqrt(d)
    if r * r == d:
        px.append(x)
R.eq("prospective: c = 10,000,001 .. 30,000,000, the c with 4(c^3 + 1) + 1 an exact square", pc, [])
R.eq("prospective: x = 10,000,001 .. 30,000,000, the x with x^3 + 80 an exact square", px, [])
R.eq("the windows hold 20,000,000 values each", (30000000 - 10000000, len(range(10 ** 7 + 1, 3 * 10 ** 7 + 1))), (20000000, 20000000))
R.obs("no solution in 10,000,001 .. 30,000,000 for either form (20,000,000 values of c and 20,000,000 values of x); the list of eight points and the pair (36, 11) stand in the scanned range c <= 30,000,000 and x <= 30,000,000 (c from 10,000,001 up; x from -4 to 10,000,000 in CY9.3)")

R.finish()
