"""CY10b: follow-up to CY10. Offline exact-integer batch (exact integers and Fractions only; the contract's overlapping-sister formula is used as a pure arithmetic copy; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte."""
import hashlib, os, sys
from fractions import Fraction
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY10b"
R = Run(TID, "offline exact-integer batch (no Safe Basis lane or sister loaded)")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}


def node(nid):
    R.node(nid, N[nid][1], N[nid][2])


def geo(base, n):
    """1 + base + ... + base^(n-1), by repeated multiplication."""
    total, term = 0, 1
    for _ in range(n):
        total += term
        term *= base
    return total


def small_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1 if d == 2 else 2
    return True


def k_overlap(Ht, At, r, s):
    """The contract's overlapping-sister read: K mod a = ((s - r)/d) * pow(m, -1, a) mod a, d = gcd, m = H/d, a = A/d."""
    d = gcd(Ht, At)
    m, a = Ht // d, At // d
    if (s - r) % d:
        return None
    return (((s - r) // d) * pow(m, -1, a)) % a if a > 1 else 0


PAIRS = [(1, 2), (2, 3), (5, 6), (6, 7), (14, 15), (35, 36), (36, 37), (72, 73), (1331, 1332), (1332, 1333), (30030, 30031), (30029, 30030)]
STARS = [(M, c, e, c * M + e) for M in (36, 30030) for (c, e) in ((1, 1), (1, -1), (2, 1), (2, -1), (3, 1), (7, -1), (30, 1))]

# ============================================================ CY10b.1
node("CY10b.1")
bad_a = n_a = 0
for H, A in PAIRS:
    for n in range(1, 13):
        mod = A ** n
        got = (-geo(A, n)) % mod
        n_a += 1
        if (H * got) % mod != 1 or got != pow(H, -1, mod):
            bad_a += 1
R.eq("checks of (a) (twelve pairs, n = 1 .. 12) and failures against the product test and the oracle", (n_a, bad_a), (144, 0))
bad_b = n_b = 0
at_one = True
for M, c, e, A in STARS:
    for n in range(1, 7):
        mod = A ** n
        got = (-e * c * geo(e * A, n)) % mod
        n_b += 1
        if (M * got) % mod != 1 or got != pow(M, -1, mod):
            bad_b += 1
        if n == 1 and got != (-e * c) % A:
            at_one = False
R.eq("checks of (b) (fourteen star anchors, n = 1 .. 6) and failures against the product test and the oracle", (n_b, bad_b), (84, 0))
R.eq("at n = 1 the form of (b) is the contract's -e c for all fourteen star anchors", at_one, True)
m1_equal = [(H, A, n) for H, A in PAIRS for n in range(1, 13) if (H * (geo(A, n) % A ** n)) % A ** n == 1]
R.mutant("m1: the series with the opposite sign is wrong at 143 of 144 checks, the exception being (1, 2, 1)", 144 - len(m1_equal) == 143 and m1_equal == [(1, 2, 1)], "equal to the truth at %s" % m1_equal)
m2_wrong = sum(1 for H, A in PAIRS for n in range(2, 13) if (H * ((-geo(A, n - 1)) % A ** n)) % A ** n != 1)
R.mutant("m2: the series with its top term dropped is wrong at all 132 checks with n = 2 .. 12", m2_wrong == 132, "%d of 132" % m2_wrong)
m3_bad = {(M, c, e, n) for M, c, e, A in STARS for n in range(1, 7) if (M * ((-e * geo(e * A, n)) % A ** n)) % A ** n != 1}
m3_want = {(M, c, e, n) for M, c, e, A in STARS for n in range(1, 7) if c >= 2}
R.mutant("m3: the form of (b) without the factor c is wrong at 60 of 84, exactly the cases c >= 2", len(m3_bad) == 60 and m3_bad == m3_want, "%d of 84" % len(m3_bad))
m4_bad = {(M, c, e, n) for M, c, e, A in STARS for n in range(1, 7) if (M * ((-c * geo(A, n)) % A ** n)) % A ** n != 1}
m4_want = {(M, c, e, n) for M, c, e, A in STARS for n in range(1, 7) if e == -1}
R.mutant("m4: the e = +1 form used for e = -1 is wrong at 36 of 84, exactly the cases e = -1", len(m4_bad) == 36 and m4_bad == m4_want, "%d of 84" % len(m4_bad))
R.obs("the inverse of H modulo A^n is -(1 + A + ... + A^(n-1)) at 144 of 144 and the star-anchor form -e c (1 + eA + ... + (eA)^(n-1)) at 84 of 84, equal to pow(m, -1, a) used as the oracle; n = 1 is the contract's -e c")

# ============================================================ CY10b.2
node("CY10b.2")
cases = fails = 0
for H, A in PAIRS:
    for t in range(7):
        q = A ** t
        Ht, At = H * q, A * q
        rs = (0, 1 % Ht, Ht - 1, Ht // 2, (982451653 * (t + 1)) % Ht)
        for k in range(-80, 60):
            for r in rs:
                X = Ht * k + r
                d = (X % Ht) - (X % At)
                cases += 1
                if d % q != 0 or (d // q) % A != k % A:
                    fails += 1
R.eq("tower checks over twelve pairs, t = 0 .. 6, k = -80 .. 59, five residues, and failures", (cases, fails), (58800, 0))
R.eq("the anchors that are prime and the anchors that are composite (trial division to the square root)", ([A for H, A in PAIRS if small_prime(A)], [A for H, A in PAIRS if not small_prime(A)]), ([2, 3, 7, 37, 73], [6, 15, 36, 1332, 1333, 30031, 30030]))
NONADJ = [(3, 5), (6, 8), (36, 38), (30030, 30032), (1331, 1333), (35, 37)]
reads = total = 0
passes = []
for H, A in NONADJ:
    e = A - H
    ok = 0
    for t in range(1, 5):
        q = A ** t
        Ht, At = H * q, A * q
        for k in range(-20, 40):
            for r in (0, 1, Ht - 1, Ht // 2):
                X = Ht * k + r
                d = (X % Ht) - (X % At)
                total += 1
                if d % q == 0 and (d // q) % A == (e * k) % A:
                    reads += 1
                if d % q == 0 and (d // q) % A == k % A:
                    ok += 1
    passes.append(ok)
want_pass = [4 * 4 * sum(1 for k in range(-20, 40) if k % A == 0) for H, A in NONADJ]
R.mutant("m1: the six non-adjacent pairs read 2k at 5,760 of 5,760 cases and pass 'digit = k' only where k = 0 mod A (192, 112, 32, 16, 16, 32 of 960)", (reads, total, passes) == (5760, 5760, [192, 112, 32, 16, 16, 32]) and passes == want_pass, "reads %d of %d; passes %s; predicted by k = 0 mod A: %s" % (reads, total, passes, want_pass))
R.obs("the tower identity holds for all twelve adjacent pairs (five prime and seven composite anchors) at 58,800 of 58,800; the non-adjacent pairs read e k with e = A - H, so adjacency is what makes the digit the winding")

# ============================================================ CY10b.3
node("CY10b.3")
H0, A0 = 30030, 30031
R.eq("gcd(H_t, A_t) = 30,031^t for t = 0 .. 4", all(gcd(H0 * A0 ** t, A0 ** (t + 1)) == A0 ** t for t in range(5)), True)
dis = cc = 0
for t in range(5):
    q = A0 ** t
    Ht, At = H0 * q, A0 * q
    for k in range(-80, 60):
        for r in (0, 1 % Ht, Ht - 1, Ht // 2, (982451653 * (t + 1)) % Ht):
            X = Ht * k + r
            cc += 1
            if k_overlap(Ht, At, X % Ht, X % At) != k % A0:
                dis += 1
R.eq("the contract's overlapping-sister read against K mod 30,031: cases and disagreements", (cc, dis), (3500, 0))
split = nsplit = 0
for t in (1, 2):
    q = A0 ** t
    Ht, At = H0 * q, A0 * q
    for k in range(-80, 60):
        for r in (0, 1, Ht // 2):
            X = Ht * k + r
            dg = ((X % Ht) - (X % At)) // q
            nsplit += 1
            if dg % 59 == k % 59 and dg % 509 == k % 509:
                split += 1
R.eq("the digit mod 59 and mod 509 equals K mod 59 and K mod 509: cases that agree and cases", (split, nsplit), (840, 840))
R.eq("30,031 = 59 * 509, with 59 and 509 prime and 30,031 composite", (59 * 509, small_prime(59), small_prime(509), small_prime(30031)), (30031, True, True, False))


def brute(H, A, t):
    q = A ** t
    Ht, At = H * q, A * q
    Nn = H * A ** (t + 1)
    d = gcd(Ht, At)
    rs = [X % Ht for X in range(Nn)]
    ss = [Y % At for Y in range(Nn)]
    hit = sum(1 for r in rs for s in ss if (r - s) % d == 0)
    return hit, Nn * Nn, d


want = {(5, 6, 1): (5400, 32400), (6, 7, 1): (12348, 86436), (5, 6, 2): (32400, 1166400), (6, 7, 2): (86436, 4235364), (14, 15, 1): (661500, 9922500)}
got = {}
ratios = {}
for key in want:
    hit, tot, d = brute(*key)
    got[key] = (hit, tot)
    ratios[key] = (Fraction(hit, tot), Fraction(1, key[1] ** key[2]), d == key[1] ** key[2])
R.eq("brute-force counts of admitted pairs at the five small stars", got, want)
R.eq("every admitted fraction equals 1/A^t, and d = A^t", all(a == b and c for a, b, c in ratios.values()), True)
R.mutant("guard: the fraction 1/A in place of 1/A^t is wrong at both t = 2 cases (1/6 against 1/36 and 1/7 against 1/49)", ratios[(5, 6, 2)][0] != Fraction(1, 6) and ratios[(6, 7, 2)][0] != Fraction(1, 7), "found %s and %s" % (ratios[(5, 6, 2)][0], ratios[(6, 7, 2)][0]))
R.obs("the Safe Basis star (30,030, 30,031) carries the tower: the contract's read equals K mod 30,031 at 3,500 of 3,500, the composite anchor splits as 59 x 509, and the lock fraction is exactly 1/A^t at five small stars")

# ============================================================ CY10b.4
node("CY10b.4")
Xs = [(982451653 * j) % 2000000001 - 1000000000 for j in range(2000)]
R.eq("the sample: negative and non-negative values of X", (sum(1 for x in Xs if x < 0), sum(1 for x in Xs if x >= 0)), (983, 1017))
cnt = agree = rev_wrong = plus_wrong = 0
divisible = True
rev_equal_t0 = rev_equal_pal = 0
rev_equal_other = 0
plus_equal = []
for X in Xs:
    target_full = X // 36
    digs = []
    for i in range(9):
        q = 37 ** i
        Hi, Ai = 36 * q, 37 * q
        d = (X % Hi) - (X % Ai)
        if d % q != 0:
            divisible = False
        digs.append((d // q) % 37)
    r0 = X % 36
    for t in range(9):
        mod = 37 ** (t + 1)
        target = target_full % mod
        route_a = sum(digs[i] * 37 ** i for i in range(t + 1))
        route_b = ((X % mod - r0) * ((-geo(37, t + 1)) % mod)) % mod
        cnt += 1
        if route_a == target and route_b == target:
            agree += 1
        rev = sum(digs[i] * 37 ** (t - i) for i in range(t + 1))
        if rev != target:
            rev_wrong += 1
        elif t == 0:
            rev_equal_t0 += 1
        elif digs[:t + 1] == digs[:t + 1][::-1]:
            rev_equal_pal += 1
        else:
            rev_equal_other += 1
        plus = ((X % mod - r0) * (geo(37, t + 1) % mod)) % mod
        if plus != target:
            plus_wrong += 1
        else:
            plus_equal.append(target)
R.eq("the divisibility by 37^i holds at every level for every X", divisible, True)
R.eq("cases (2,000 values of X by 9 levels) and cases where both routes equal floor(X / 36) mod 37^(t+1)", (cnt, agree), (18000, 18000))
R.mutant("m1: reassembling the digits in the opposite order is wrong at 15,889 of 18,000; right at the 2,000 cases with t = 0 and at 111 palindromic cases and nowhere else", (rev_wrong, rev_equal_t0, rev_equal_pal, rev_equal_other) == (15889, 2000, 111, 0), "wrong %d; right at t = 0: %d, palindromic: %d, other: %d" % (rev_wrong, rev_equal_t0, rev_equal_pal, rev_equal_other))
R.mutant("m2: the opposite sign of the inspection inverse is wrong at 17,948 of 18,000; the other 52 are exactly the cases with floor(X / 36) = 0 mod 37^(t+1)", plus_wrong == 17948 and len(plus_equal) == 52 and all(v == 0 for v in plus_equal), "wrong %d; equal at %d cases, all with target 0: %s" % (plus_wrong, len(plus_equal), all(v == 0 for v in plus_equal)))
R.obs("the digits read level by level (each from its own pair) reassemble to the same value as the single coprime sister 37^(t+1) read with the inverse by inspection, and both equal floor(X / 36) mod 37^(t+1) at 18,000 of 18,000")

R.finish()
