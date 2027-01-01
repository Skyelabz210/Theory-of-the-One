"""CY1: K reads at the star pair (H, H+1) for every shell H, the star-anchor law, the joint step, observation fibres and readability at 36 | 37.
Offline exact-integer batch (not a CRAM run): the oracle is floor division on signed integers, used only as the reference the residue-side formulas are compared with.
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md; this script first checks that the regenerated text is
byte for byte the registered file. Exact integers only: no floats, no random, no stored K."""
import hashlib, os, sys
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY1"
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
regen = cy_gen.prereg_text(TID).encode("utf-8")
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(regen).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}
R = Run(TID, "offline exact-integer batch (K reads at the star pair (H, H+1); the oracle is floor division on signed X)")


def node(nid):
    R.node(nid, N[nid][1], N[nid][2])


def f(n):
    return "{:,}".format(n)


# ---- CY1.1 Proposition 1 at every shell H = 2..200, with two mutants
node("CY1.1")
pairs = bad = m1 = m2 = 0
first_bad = None
for H in range(2, 201):
    A = H + 1
    lim = 2 * H * A
    for X in range(-lim, lim):
        K = X // H
        r = X % H
        s = X % A
        pairs += 1
        if (K - r + s) % A:
            bad += 1
            if first_bad is None:
                first_bad = (H, X)
        if (K - s + r) % A:
            m1 += 1
        if (K - r + X % (A + 1)) % A:
            m2 += 1
R.eq("pairs (H, X)", pairs, 10827192)
R.eq("exceptions to K = r - s (mod H+1)", bad, 0)
R.mutant("m1 opposite orientation K = s - r", m1 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m1), f(pairs)))
R.mutant("m2 s read mod H + 2", m2 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m2), f(pairs)))
R.obs("%s pairs over H = 2..200, %d exceptions (first: %s); mutant disagreements m1 %s, m2 %s" % (f(pairs), bad, first_bad, f(m1), f(m2)))

# ---- CY1.2 predecessor anchor B = H - 1
node("CY1.2")
pairs = bad = m1 = 0
first_bad = None
for H in range(3, 201):
    B = H - 1
    lim = 2 * H * B
    for X in range(-lim, lim):
        K = X // H
        r = X % H
        s = X % B
        pairs += 1
        if (K - s + r) % B:
            bad += 1
            if first_bad is None:
                first_bad = (H, X)
        if (K - r + s) % B:
            m1 += 1
R.eq("pairs (H, X)", pairs, 10666392)
R.eq("exceptions to K = s_B - r (mod H-1)", bad, 0)
R.mutant("m1 K = r - s at the predecessor", m1 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m1), f(pairs)))
R.obs("%s pairs over H = 3..200, %d exceptions (first: %s); mutant disagreements %s" % (f(pairs), bad, first_bad, f(m1)))

# ---- CY1.3 star anchors A = c*H + e, K = e*c*(r - s), inverse of H by inspection
node("CY1.3")
pairs = bad = m1 = m2 = combos = insp_bad = gcd_bad = 0
first_bad = None
for H in range(2, 41):
    for c in range(1, 7):
        for e in (1, -1):
            A = c * H + e
            if A < 2:
                continue
            combos += 1
            if (H * (-e * c)) % A != 1:
                insp_bad += 1
            if gcd(H, A) != 1:
                gcd_bad += 1
            lim = 2 * H * A
            for X in range(-lim, lim):
                K = X // H
                r = X % H
                s = X % A
                pairs += 1
                if (K - e * c * (r - s)) % A:
                    bad += 1
                    if first_bad is None:
                        first_bad = (H, c, e, X)
                if (K - c * (r - s)) % A:
                    m1 += 1
                if (K - e * (r - s)) % A:
                    m2 += 1
R.eq("triples (H, c, e)", combos, 467)
R.eq("pairs (triple, X)", pairs, 3719344)
R.eq("exceptions to K = e*c*(r - s) (mod A)", bad, 0)
R.eq("inspection H * (-e*c) = 1 (mod A) fails", insp_bad, 0)
R.eq("gcd(H, A) != 1", gcd_bad, 0)
R.eq("the cylinder: 36 * 36 and divmod by 37", (36 * 36, divmod(36 * 36, 37)), (1296, (35, 1)))
R.mutant("m1 sign e dropped", m1 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m1), f(pairs)))
R.mutant("m2 factor c dropped", m2 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m2), f(pairs)))
R.obs("%d triples, %s pairs, %d exceptions (first: %s), %d inspection failures; mutant disagreements m1 %s, m2 %s" % (combos, f(pairs), bad, first_bad, insp_bad, f(m1), f(m2)))

# ---- CY1.4 Update Law at the cylinder (a) and where the oracle's K moves (b)
node("CY1.4")
trip = bad = m1 = 0
first_bad = None
for H in range(2, 101):
    A = H + 1
    for X in range(-3 * H, 3 * H):
        r = X % H
        s = X % A
        for v in range(-(2 * H + 1), 2 * H + 2):
            r2 = (r + v) % H                           # every reading is stepped by the same integer, each mod its own modulus
            s2 = (s + v) % A
            want = ((X + v) // H) % A                  # the oracle, reference only
            trip += 1
            if (r2 - s2) % A != want:
                bad += 1
                if first_bad is None:
                    first_bad = (H, X, v)
            if (r2 - s) % A != want:                   # mutant: the 37-reading is not stepped
                m1 += 1
pairs = bad_b = m2 = moves = 0
for H in range(2, 101):
    for X in range(-3 * H, 3 * H):
        moved = (X + 1) // H - X // H
        pairs += 1
        moves += moved
        if moved != (1 if X % H == H - 1 else 0):
            bad_b += 1
        if moved != (1 if X % H == H - 2 else 0):
            m2 += 1
R.eq("triples (H, X, v)", trip, 8211258)
R.eq("exceptions to the joint step (a)", bad, 0)
R.eq("pairs (H, X)", pairs, 30294)
R.eq("exceptions to 'K moves by one iff r = H - 1' (b)", bad_b, 0)
R.mutant("m1 single-tray step (the 37-reading not stepped)", m1 > 0, "disagrees with the oracle at %s of %s triples" % (f(m1), f(trip)))
R.mutant("m2 'K moves iff r = H - 2'", m2 > 0, "disagrees with the oracle at %s of %s pairs" % (f(m2), f(pairs)))
R.obs("(a) %s triples, %d exceptions (first: %s); (b) %s pairs, %d exceptions, K moved at %s of them; mutant disagreements m1 %s, m2 %s" % (f(trip), bad, first_bad, f(pairs), bad_b, f(moves), f(m1), f(m2)))

# ---- CY1.5 observation fibres at 36 | 37
node("CY1.5")
LO, HI = -3000, 3000
Xs = list(range(LO, HI))
Okey = [(X % 36, X % 37) for X in Xs]
funcs = []
for b in range(1, 3001):
    seen = {}
    ok = True
    for o, X in zip(Okey, Xs):
        v = X % b
        if seen.setdefault(o, v) != v:
            ok = False
            break
    if ok:
        funcs.append(b)
DIV = [1, 2, 3, 4, 6, 9, 12, 18, 36, 37, 74, 111, 148, 222, 333, 444, 666, 1332]
R.eq("b for which X mod b is a function of (X mod 36, X mod 37)", funcs, DIV)
R.eq("number of such b", len(funcs), 18)
kseen = {}
kfun = True
for o, X in zip(Okey, Xs):
    if kseen.setdefault(o, (X // 36) % 37) != (X // 36) % 37:
        kfun = False
R.eq("K mod 37 is a function of O", kfun, True)
kfull = {}
for o, X in zip(Okey, Xs):
    kfull.setdefault(o, set()).add(X // 36)
many = sum(1 for v in kfull.values() if len(v) > 1)
R.gate("K itself is not a function of O", many > 0, "%d of %d observation classes carry more than one K" % (many, len(kfull)))
shift_bad = sum(1 for X in range(LO, HI - 1332) if (X + 1332) // 36 - X // 36 != 37)
R.eq("K(X + 1332) - K(X) = 37 failures", shift_bad, 0)
R.eq("distinct observation classes in the window", len(kfull), 1332)
R.obs("%d divisors of 1332 found as functions; K mod 37 function: %s; classes with more than one K: %d of %d; window %d values" % (len(funcs), kfun, many, len(kfull), len(Xs)))

# ---- CY1.6 readability rule at 36 | 37
node("CY1.6")
readable = [b for b in range(1, 3001) if (b // gcd(36, b)) in (1, 37)]
R.eq("readable set equals the fibre set of CY1.5", readable, funcs)
R.eq("size of the readable set", len(readable), 18)
other = [b for b in range(1, 3001) if (b // gcd(36, b)) not in (1, 37) and b in funcs]
R.eq("fibre-readable targets with h_b not in {1, 37}", other, [])
R.obs("%d readable targets; h_b in {1, 37} and X mod b a function of O coincide on b = 1..3000" % len(readable))

# ---- CY1.7 saturating subtraction
node("CY1.7")
differ, rlts = set(), set()
for X in range(1332):
    r, s = X % 36, X % 37
    true = (r - s) % 37
    if true != X // 36:
        raise SystemExit("oracle mismatch at %d" % X)
    if max(0, r - s) != true:
        differ.add(X)
    if r < s:
        rlts.add(X)
R.eq("states where max(0, r - s) differs equal the states with r < s", differ == rlts, True)
R.eq("number of differing states", len(differ), 666)
R.eq("number of agreeing states", 1332 - len(differ), 666)
R.obs("%d of 1332 states differ (exactly those with r < s); %d agree" % (len(differ), 1332 - len(differ)))

R.finish()
