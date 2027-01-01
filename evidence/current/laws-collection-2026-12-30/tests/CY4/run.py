"""CY4: sign geometry of the cylinder. Offline exact-integer batch (no Safe Basis lane and no sister is loaded, so this is not a CRAM run).
Each check compares a residue-side computation with the integer oracle (direct substitution / floor division). K is read as (r - s) mod A; nothing is stored or counted as K.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte. Exact integers only."""
import hashlib, os, sys
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY4"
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


def order(a, m):
    """Multiplicative order by repeated multiplication (None if a is not a unit)."""
    if gcd(a, m) != 1:
        return None
    x, n = a % m, 1
    while x != 1:
        x = x * a % m
        n += 1
    return n


P = 1332

# ============================================================ CY4.1
node("CY4.1")
SIGNS = {1: (1, 1), 73: (1, -1), 1259: (-1, 1), 1331: (-1, -1)}          # multiplier -> (sign on r mod 36, sign on s mod 37)
R.eq("-73 mod 1332 and 11^3 mod 1332", ((-73) % P, 11 ** 3 % P), (1259, 1331))
bad = 0
fixed = {u: 0 for u in SIGNS}
for X in range(P):
    r, s = X % 36, X % 37
    for u, (bs, an) in SIGNS.items():
        Y = u * X % P
        if Y % 36 != (bs * r) % 36 or Y % 37 != (an * s) % 37:
            bad += 1
        if Y == X:
            fixed[u] += 1
R.eq("failures of (r, s) -> (+-r, +-s) as multiplication by u over 1,332 states x 4 multipliers", bad, 0)
R.eq("u*u mod 1332 for u in (1, 73, 1259, 1331)", [u * u % P for u in SIGNS], [1, 1, 1, 1])
R.eq("distinct residues", len(set(SIGNS)), 4)
R.eq("products 73*1259, 73*1331, 1259*1331 mod 1332", (73 * 1259 % P, 73 * 1331 % P, 1259 * 1331 % P), (1331, 1259, 73))
R.eq("the set is closed under multiplication", {a * b % P for a in SIGNS for b in SIGNS} == set(SIGNS), True)
R.eq("fixed states (identity, anchor inversion, base inversion, full inversion)", [fixed[u] for u in (1, 73, 1259, 1331)], [1332, 36, 74, 2])
R.eq("states moved by the three non-identity maps", [P - fixed[u] for u in (73, 1259, 1331)], [1296, 1258, 1330])
R.eq("mutant multiplier 37: image size (a non-unit, not a bijection) and 37*37 mod 1332", (len({37 * X % P for X in range(P)}), 37 * 37 % P), (36, 37))
R.gate("mutant multiplier 5: a unit that is not an involution", 5 * 5 % P != 1 and gcd(5, P) == 1, "5*5 mod 1332 = %d" % (5 * 5 % P))
R.obs("the four multipliers (1, 73, 1259, 1331) reproduce the sign maps on all 1,332 states; fixed states 1,332 / 36 / 74 / 2; the non-unit 37 has an image of 36 states")

# ============================================================ CY4.2
node("CY4.2")
states = exc = open_n = closed_n = 0
m1 = m2 = 0
m1_36 = m2_36 = 0
open36 = closed36 = 0
for H in range(2, 61):
    A = H + 1
    for r in range(H):
        eps = 1 if r > 0 else 0
        for s in range(A):
            states += 1
            K = (r - s) % A
            rf, sf = (-r) % H, (-s) % A
            if (rf - sf) % A != (-K - eps) % A:
                exc += 1
            if (r - sf) % A != (2 * r - K) % A:
                exc += 1
            if (rf - s) % A != (K - 2 * r - eps) % A:
                exc += 1
            if r == 0 and ((rf - sf) % A != (-K) % A or (r - sf) % A != (-K) % A):
                exc += 1
            if (rf - sf) % A != (-K) % A:
                m1 += 1
                m1_36 += H == 36
            if (r - sf) % A != (-K) % A:
                m2 += 1
                m2_36 += H == 36
            if H == 36:
                if r == 0:
                    closed36 += 1
                else:
                    open36 += 1
R.eq("states in the window H = 2..60", states, 75638)
R.eq("exceptions to the full, anchor and base inversion formulas and to the closed-shell flip", exc, 0)
R.eq("closed-shell and open states at H = 36", (closed36, open36), (37, 1295))
R.eq("mutant m1 (full inversion without eps) disagreements over the window and at H = 36", (m1, m1_36), (73750, 1295))
R.eq("mutant m2 (anchor inversion read as K' = -K) disagreements over the window and at H = 36", (m2, m2_36), (72822, 1295))
R.obs("%s states over H = 2..60: 0 exceptions to K' = -K - eps, K' = 2r - K and K' = K - 2r - eps; mutants disagree at %s (m1) and %s (m2) states" % (f(states), f(m1), f(m2)))

# ============================================================ CY4.3
node("CY4.3")
PAPER11 = [(1, 1, 1), (11, 11, 11), (13, 10, 121), (35, 36, 1331), (25, 26, 1321), (23, 27, 1211), (1, 1, 1)]


def row(b, j):
    return (pow(b, j, 36), pow(b, j, 37), pow(b, j, P))


R.eq("the 21 entries 11^j mod 36, 37, 1332 for j = 0..6", [row(11, j) for j in range(7)], PAPER11)
R.eq("order of 11 mod 36, 37, 1332", (order(11, 36), order(11, 37), order(11, P)), (6, 6, 6))
R.eq("11^3 mod 36, 37, 1332 (each equal to the modulus minus 1)", (pow(11, 3, 36), pow(11, 3, 37), pow(11, 3, P)), (35, 36, 1331))
R.eq("11^2 mod 1332 is not 1", pow(11, 2, P) != 1, True)
R.eq("mutant base 13: rows that differ from the paper's table", [j for j in range(7) if row(13, j) != PAPER11[j]], [1, 2, 3, 4, 5, 6])
R.eq("mutant base 13: order mod 1332", order(13, P), 36)
R.obs("the 21 entries of the 11-orbit table equal the paper's; 11 has order 6 on 36, 37 and 1332 with 11^3 = -1; the base 13 differs at rows 1..6 and has order 36")

# ============================================================ CY4.4
node("CY4.4")


def is_prime_small(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


nst = fail_id = fail_act = 0
b_prime = b_comp = 0
first_comp = None
mut_invol = []
for H in range(2, 201):
    n = H * (H + 1)
    b = 2 * H + 1
    if not (b % H == 1 and b % (H + 1) == H and b * b == 4 * H * (H + 1) + 1 and b * b % n == 1):
        fail_id += 1
    for X in range(n):
        nst += 1
        Y = b * X % n
        if Y % H != X % H or Y % (H + 1) != (-X) % (H + 1):
            fail_act += 1
    if is_prime_small(b):
        b_prime += 1
    else:
        b_comp += 1
        if first_comp is None:
            first_comp = (H, b)
    if (2 * H - 1) ** 2 % n == 1:
        mut_invol.append(H)
R.eq("states in the window H = 2..200", nst, 2706798)
R.eq("failures of b = 1 mod H, b = -1 mod H+1, b*b = 4H(H+1) + 1, b*b = 1 mod H(H+1)", fail_id, 0)
R.eq("failures of the anchor-inversion action (r, s) -> (r, -s) over all states", fail_act, 0)
R.eq("shells with prime b and with composite b", (b_prime, b_comp), (77, 122))
R.eq("first shell with composite b", first_comp, (4, 9))
R.eq("mutant multiplier 2H - 1 is an involution at exactly the shells", mut_invol, [3, 7])
R.obs("%s states over H = 2..200: b = 2H+1 inverts the anchor lane at every shell, prime b at %d shells (e.g. H = 36, b = 73) and composite b at %d (first H = 4, b = 9); the mutant 2H - 1 is an involution only at %s" % (f(nst), b_prime, b_comp, mut_invol))

# ============================================================ CY4.5
node("CY4.5")
imgs = set()
fail_prod = fail_i = 0
iso = 0
mut_agree = 0
for a in range(37):
    for b in range(37):
        u, v = (a + 6 * b) % 37, (a - 6 * b) % 37
        imgs.add((u, v))
        if u * v % 37 != (a * a + b * b) % 37:
            fail_prod += 1
        ui, vi = (-b + 6 * a) % 37, (-b - 6 * a) % 37
        if (ui, vi) != (6 * u % 37, (-6 * v) % 37):
            fail_i += 1
        if (a, b) != (0, 0) and (a * a + b * b) % 37 == 0:
            iso += 1
        if (a + 5 * b) * (a - 5 * b) % 37 == (a * a + b * b) % 37:
            mut_agree += 1
R.eq("distinct images of the 1,369 pairs", len(imgs), 1369)
R.eq("determinant of [[1, 6], [1, -6]] mod 37", (1 * (-6) - 6 * 1) % 37, 25)
R.eq("failures of (a + 6b)(a - 6b) = a^2 + b^2 mod 37", fail_prod, 0)
R.eq("failures of multiplication by i acting as (u, v) -> (6u, -6v)", fail_i, 0)
R.eq("6*6 mod 37 and 6^2 + 1", (6 * 6 % 37, 6 * 6 + 1), (36, 37))
R.eq("non-zero pairs with a^2 + b^2 = 0 mod 37", iso, 72)
R.eq("mutant with 5 in place of 6: pairs where the product identity still holds, and disagreements", (mut_agree, 1369 - mut_agree), (37, 1332))
R.obs("1,369 pairs: bijective, product identity and i-action exact; 72 non-zero isotropic pairs; the 5-mutant disagrees at %d pairs" % (1369 - mut_agree))

# ============================================================ CY4.6
node("CY4.6")
inv = [x for x in range(P) if x * x % P == 1]
R.eq("solutions of x*x = 1 mod 1332", inv, [1, 73, 593, 665, 667, 739, 1259, 1331])
R.eq("the four sign multipliers are among them; the other four", (sorted(SIGNS) == [u for u in inv if u in SIGNS], [u for u in inv if u not in SIGNS]), (True, [593, 665, 667, 739]))
R.eq("7^9 mod 1332 and its residues mod 4, 9, 37", (pow(7, 9, P), 667 % 4, 667 % 9, 667 % 37), (667, 3, 1, 1))
R.eq("667 is not a sign multiplier", 667 in SIGNS, False)


def solutions_brute(n):
    return sum(1 for x in range(n) if x * x % n == 1)


def factor_pp(n):
    out, p = [], 2
    while n > 1:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out.append((p, e))
        p += 1
    return out


def closed_form(n, squarefree_rule=False):
    c = 1
    for p, e in factor_pp(n):
        if p % 2:
            c *= 2
        elif squarefree_rule:
            c *= 2
        else:
            c *= 1 if e == 1 else 2 if e == 2 else 4
    return c


bad_closed = 0
mut_wrong = []
for H in range(2, 61):
    n = H * (H + 1)
    t = solutions_brute(n)
    if closed_form(n) != t:
        bad_closed += 1
    if closed_form(n, True) != t:
        mut_wrong.append(H)
R.eq("shells H = 2..60 where the closed form differs from the brute-force count", bad_closed, 0)
R.eq("shells where the squarefree-rule mutant is wrong (of 59)", len(mut_wrong), 43)
units = [x for x in range(P) if gcd(x, P) == 1]
R.eq("units of Z/1332", len(units), 432)
bad_n = [n for n in range(1, 73) if sum(1 for u in units if pow(u, n, P) == 1) != gcd(n, 2) * gcd(n, 6) * gcd(n, 36)]
R.eq("n in 1..72 where #{u : u^n = 1} differs from gcd(n,2)*gcd(n,6)*gcd(n,36)", bad_n, [])
R.obs("8 involutions (4 sign maps + 593, 665, 667, 739; 667 = 7^9); closed form equals brute force at all 59 shells; the unit group counts follow C2 x C6 x C36; the squarefree rule is wrong at %d of 59 shells" % len(mut_wrong))

R.finish()
