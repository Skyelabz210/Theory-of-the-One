"""CY10: depth and precision at the 36 | 37 star. Offline exact-integer batch (exact integers and Fractions only; the contract's overlapping-sister formula is used as a pure arithmetic copy; no Safe Basis lane, sister or K store is loaded, so this is not a CRAM run).
The claims, windows and gates printed below are read from the specification that generated the registered prereg.md, which is first checked byte for byte."""
import hashlib, os, sys
from collections import Counter
from fractions import Fraction
from itertools import compress
from math import gcd, isqrt
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
import cy_gen

TID = "CY10"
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


def val(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def small_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1 if d == 2 else 2
    return True


def levels(t):
    q = 37 ** t
    return q, 36 * q, 37 * q


def residues(t):
    H = 36 * 37 ** t
    return (0, 1, H - 1, H // 2, (982451653 * (t + 1)) % H)


def K0(X):
    return X // 36


# ============================================================ CY10.1
node("CY10.1")


def O(X):
    return (X % 36, X % 37)


periods = [d for d in range(1, 1333) if all(O(X + d) == O(X) for X in range(-1500, 1500))]
R.eq("the periods d <= 1,332 of the observation O over -1,500 <= X < 1,500", periods, [1332])
R.eq("K_0 mod 37 = (r - s) mod 37 at every X in [-2,664, 2,664) (5,328 values)", (sum(1 for X in range(-2664, 2664) if K0(X) % 37 == (X % 36 - X % 37) % 37), 5328), (5328, 5328))
const = [m for m in range(2, 2001) if all((K0(X + 1332 * n) - K0(X)) % m == 0 for X in range(-1332, 1332) for n in (1, 2, -1))]
R.eq("the moduli m in 2 .. 2,000 for which K_0 mod m is constant on every fiber of O", const, [37])
R.eq("K_1 = floor(K_0 / 37) at X = 0 and X = 1,332, which have the same observation", (K0(0) // 37, K0(1332) // 37, O(0) == O(1332)), (0, 1, True))
R.mutant("m1: the claim that K_0 mod 38 is observable is refused (the shift 37 is not 0 mod 38)", (K0(1332) - K0(0)) % 38 == 37 and (K0(1332) - K0(0)) % 38 != 0, "the shift is %d mod 38" % ((K0(1332) - K0(0)) % 38))
R.mutant("m2: the function X mod 1,332 is accepted by the same fiber test (it is constant on fibers by construction), so the test can say yes", all((X + 1332 * n) % 1332 == X % 1332 for X in range(-1332, 1332) for n in (1, 2, -1)), "accepted")
R.obs("the pair has period 1,332 and reads exactly K_0 mod 37 (the only observable modulus up to 2,000); K_1 differs across a fiber (0 and 1)")

# ============================================================ CY10.2
node("CY10.2")
checks = bad = 0
own = own_bad = 0
for t in range(13):
    q, H, An = levels(t)
    for k in range(-74, 111):
        for ri, r in enumerate(residues(t)):
            X = H * k + r
            rt, st = X % H, X % An
            ok = (rt - st) % q == 0 and ((rt - st) // q) % 37 == k % 37
            checks += 1
            if not ok:
                bad += 1
            if t <= 6 and 0 <= k <= 36 and ri < 4:
                own += 1
                if not ok:
                    own_bad += 1
R.eq("tower checks over t = 0 .. 12, k = -74 .. 110, five residues, and failures", (checks, bad), (12025, 0))
R.eq("the paper's own cases (t = 0 .. 6, k = 0 .. 36, four residues) inside them, and failures", (own, own_bad), (1036, 0))
Hq = 36 * 37 ** 12
Xs = [Hq * k + r for k in range(-74, 111) for r in residues(12)]
comp = comp_bad = 0
mixed_refused = 0
for X in Xs:
    for t in range(12):
        q0, H0, A0 = levels(t)
        q1, H1, A1 = levels(t + 1)
        comp += 1
        if not ((X % H1) % H0 == X % H0 and (X % A1) % A0 == X % A0):
            comp_bad += 1
    Y = X + 1
    r2 = X % levels(2)[1]
    r3_mixed = Y % levels(3)[1]
    if r3_mixed % levels(2)[1] != r2:
        mixed_refused += 1
R.eq("the family compatibility checks (12 steps at 925 values of X) and failures", (len(Xs), comp, comp_bad), (925, 11100, 0))
R.eq("the mixed family (levels t >= 3 from X + 1) refused at the step 2 -> 3", (mixed_refused, len(Xs)), (925, 925))
R.eq("bit lengths of H_t for t = 0 .. 12, and the set of per-level growths", ([(36 * 37 ** t).bit_length() for t in range(13)], sorted({(36 * 37 ** t).bit_length() - (36 * 37 ** (t - 1)).bit_length() for t in range(1, 13)})), ([6, 11, 16, 21, 27, 32, 37, 42, 47, 53, 58, 63, 68], [5, 6]))
und = det = 0
law_ok = True
for t in (1, 2):
    q, H, An = levels(t)
    for X in (0, 12345, -98765, 5 * 36 * q + 17):
        rt, s0 = X % H, X % An
        for d in range(-3 * q, 3 * q + 1):
            delta = rt - (s0 + d)
            if delta % q == 0:
                und += 1
                if (delta // q) % 37 != ((X // H) - d // q) % 37 or d % q != 0:
                    law_ok = False
            else:
                det += 1
                if d % q == 0:
                    law_ok = False
R.eq("perturbation law (undetected exactly when q divides d, digit shifted by -d/q), and the numbers undetected and detected", (law_ok, und, det), (True, 56, 33696))
m1u = 0
for k in range(37):
    for r in (0, 1, 35, 18):
        X = 36 * k + r
        rt, st = X % 36, X % 37 + 1
        if (rt - st) % 1 == 0 and ((rt - st) // 1) % 37 == (k - 1) % 37:
            m1u += 1
m1d = tot = 0
for t in range(1, 8):
    q, H, An = levels(t)
    for k in range(-20, 21):
        for r in (0, 1, H - 1, H // 2):
            X = H * k + r
            tot += 1
            if (X % H - (X % An + 1)) % q != 0:
                m1d += 1
R.mutant("m1: s_t + 1 is undetected at t = 0 and shifts the digit by -1 in all 148 cases, and is detected at t = 1 .. 7 in all 1,148 cases", (m1u, m1d, tot) == (148, 1148, 1148), "t = 0: %d of 148 undetected and shifted; t >= 1: %d of %d detected" % (m1u, m1d, tot))
m2 = 0
for t in range(1, 5):
    q, H, An = levels(t)
    for k in range(37):
        X = H * k
        if (((X % H) - (X % An)) // (37 ** (t - 1))) % 37 != k % 37:
            m2 += 1
R.mutant("m2: dividing by 37^(t-1) in place of 37^t gives the wrong digit in 144 of 148 cases", m2 == 144, "%d of 148" % m2)
R.obs("12,025 tower checks and the paper's 1,036 pass; families compatible, the mixed family refused at all 925; the per-level cost grows by 5 or 6 bits; the lock refuses exactly the perturbations that are not multiples of 37^t (56 undetected, 33,696 detected), and the undetected ones shift the digit by -d/q")

# ============================================================ CY10.3
node("CY10.3")
okf = all(X // (36 * 37 ** t) == (X // (36 * 37 ** (t - 1))) // 37 for X in range(-100000, 100000, 997) for t in range(1, 8))
R.eq("K_t = floor(K_(t-1) / 37) for X in range(-100,000, 100,000, 997) and t = 1 .. 7", okf, True)


def digits_from_levels(X, T):
    ds = []
    for t in range(T + 1):
        q, H, An = levels(t)
        ds.append(((X % H - X % An) // q) % 37)
    return ds


X5 = 36 * (5 + 7 * 37 + 11 * 37 ** 2 + 0 * 37 ** 3 + 13 * 37 ** 4) + 17
R.eq("the digits read at the levels t = 0 .. 5 from the X of the example", digits_from_levels(X5, 5), [5, 7, 11, 0, 13, 0])
rows = [digits_from_levels(36 * 37 ** j * 5 + 11, 6) for j in range(5)]
R.eq("trailing-zero depth: the digits at t = 0 .. 6 for X = 36 * 37^j * 5 + 11, j = 0 .. 4", rows, [[5, 0, 0, 0, 0, 0, 0], [0, 5, 0, 0, 0, 0, 0], [0, 0, 5, 0, 0, 0, 0], [0, 0, 0, 5, 0, 0, 0], [0, 0, 0, 0, 5, 0, 0]])
R.eq("the pair alone (t = 0) reads 0 for j = 1 .. 4 and so cannot tell them apart", [r[0] for r in rows], [5, 0, 0, 0, 0])
fib = []
for t in range(4):
    P = 36 * 37 ** (t + 1)
    fib.append([m for m in range(2, 2001) if all((K0(X + P * n) - K0(X)) % m == 0 for X in range(0, 5000, 37) for n in (1, 2, -1))])
R.eq("the moduli m <= 2,000 with K_0 mod m constant on the fibers of the level-t observation, t = 0, 1, 2, 3", fib, [[37], [37, 1369], [37, 1369], [37, 1369]])
okk = True
for t in range(5):
    mod = 37 ** (t + 1)
    inv = pow(36, -1, mod)
    for X in range(-3000, 3000, 7):
        if ((X % mod - X % 36) * inv) % mod != K0(X) % mod:
            okk = False
R.eq("K_0 mod 37^(t+1) = (s_t - r_0) * 36^(-1) mod 37^(t+1) for t = 0 .. 4, and the inverse of 36 modulo 1,369", (okk, pow(36, -1, 37 ** 2), (-(1 + 37)) % 37 ** 2, 11 ** 3), (True, 1331, 1331, 1331))
R.eq("the general identity P (P (P + 1) - 1) = 1 (mod (P + 1)^2) for P = 1 .. 200", all((P * (P * (P + 1) - 1)) % (P + 1) ** 2 == 1 for P in range(1, 201)), True)
R.mutant("vacuity: K_0 mod 2 is not readable at level 3 (the fiber shift 37^4 is odd), and the level-0 set is a proper subset of the level-1 set", (37 ** 4) % 2 == 1 and 2 not in fib[3] and set(fib[0]) < set(fib[1]), "the shift is %d mod 2; sets %s, %s" % (37 ** 4 % 2, fib[0], fib[1]))
R.obs("the levels are the base-37 digits of K_0 (5, 7, 11, 0, 13, 0 recovered, each from its own pair); a level t determines exactly K_0 mod 37^(t+1) and no modulus coprime to 37; 36^(-1) = 1,331 = 11^3 mod 37^2 is the general identity at P = 36")

# ============================================================ CY10.4
node("CY10.4")


def k_overlap(H, An, r, s):
    """The contract's overlapping-sister read: K mod a = ((s - r)/d) * pow(m, -1, a) mod a, d = gcd(H, A), m = H/d, a = A/d."""
    d = gcd(H, An)
    m, a = H // d, An // d
    if (s - r) % d:
        return None
    return (((s - r) // d) * pow(m, -1, a)) % a if a > 1 else 0


gcds_ok = all(gcd(36 * 37 ** t, 37 ** (t + 1)) == 37 ** t for t in range(13))
dis = cc = 0
for t in range(13):
    q, H, An = levels(t)
    for k in range(-74, 111):
        for r in (0, 1, H - 1, H // 2):
            X = H * k + r
            cc += 1
            if k_overlap(H, An, X % H, X % An) != k % 37:
                dis += 1
R.eq("gcd(36 * 37^t, 37^(t+1)) = 37^t for t = 0 .. 12", gcds_ok, True)
R.eq("the contract's overlapping-sister read equals the paper's digit: cases and disagreements", (cc, dis), (9620, 0))


def admitted(t, dmod):
    q, H, An = levels(t)
    Nn = 36 * 37 ** (t + 1)
    cx = Counter((X % H) % dmod for X in range(Nn))
    cy = Counter((Y % An) % dmod for Y in range(Nn))
    return sum(cx[c] * cy[c] for c in cx), Nn * Nn


a0, t0 = admitted(0, 1)
a1, t1 = admitted(1, 37)
a2, t2 = admitted(2, 37 ** 2)
R.eq("t = 0 (d = 1, no lock): pairs that pass the lock, and the total", (a0, t0), (1774224, 1774224))
R.eq("t = 1 (d = 37): pairs that pass, the total, and the ratio", (a1, t1, Fraction(a1, t1)), (65646288, 2428912656, Fraction(1, 37)))
R.eq("t = 2 (d = 1,369): pairs that pass, the total, and the ratio", (a2, t2, Fraction(a2, t2)), (2428912656, 3325181426064, Fraction(1, 1369)))
w2, wt2 = admitted(2, 37)
R.mutant("vacuity: the lock modulus 37 in place of 37^2 at t = 2 passes 1/37 of the pairs, not 1/1,369", Fraction(w2, wt2) == Fraction(1, 37) and Fraction(w2, wt2) != Fraction(1, 1369), "ratio %s" % Fraction(w2, wt2))
R.obs("the paper's divisibility by 37^t is the contract's pairwise lock for the sisters 36 * 37^t and 37^(t+1); the base pair (36, 37) is coprime, so its lock admits all %s foreign splices (like (30,030, 30,031)); at t = 1 and t = 2 the lock refuses 36/37 and 1,368/1,369 of them" % f(a0))

# ============================================================ CY10.5
node("CY10.5")
LIM = 100000
sv = bytearray(b"\x01") * (LIM + 1)
sv[0] = sv[1] = 0
for i in range(2, isqrt(LIM) + 1):
    if sv[i]:
        sv[i * i::i] = bytes(len(range(i * i, LIM + 1, i)))
primes = list(compress(range(LIM + 1), sv))


def ladder(P0, step, n):
    out = [P0]
    for _ in range(n):
        out.append(step(out[-1]))
    return out


L36 = ladder(36, lambda P: P * (P + 1), 12)
L30 = ladder(30030, lambda P: P * (P + 1), 12)
R.eq("v_37(P_t) for P_0 = 36, t = 0 .. 12", [val(P, 37) for P in L36], [0] + [1] * 12)
R.eq("v_37(P_t) for P_0 = 30,030, t = 0 .. 12", [val(P, 37) for P in L30], [0] * 13)
census = {}
for name, L in (("36", L36), ("30030", L30)):
    notfrozen = []
    entries = {}
    for p in primes:
        seq = [val(P, p) for P in L[:9]]
        nz = [i for i, v in enumerate(seq) if v]
        if nz:
            s0 = nz[0]
            if not (all(v == 0 for v in seq[:s0]) and all(v == seq[s0] for v in seq[s0:])):
                notfrozen.append((p, seq))
            entries.setdefault(s0, []).append((p, seq[s0]))
    census[name] = (notfrozen, entries)
R.eq("primes p <= 100,000 (9,592 of them) whose valuation sequence over t = 0 .. 8 is not of the form (0, ..., 0, v, v, ...), for P_0 = 36 and for P_0 = 30,030", (len(primes), len(census["36"][0]), len(census["30030"][0])), (9592, 0, 0))
e36, e30 = census["36"][1], census["30030"][1]
R.eq("entries of the ladder from 36 at rungs 0, 1, 2 (prime, valuation)", (e36[0], e36[1], e36[2]), ([(2, 2), (3, 2)], [(37, 1)], [(31, 1), (43, 1)]))
R.eq("entries of the ladder from 30,030 at rungs 0 and 1 (prime, valuation), and 30,031 = 59 * 509", (e30[0], e30[1], 59 * 509), ([(2, 1), (3, 1), (5, 1), (7, 1), (11, 1), (13, 1)], [(59, 1), (509, 1)], 30031))
sq = ladder(36, lambda P: P * P, 8)
pp = ladder(36, lambda P: P * (P + 2), 8)
sqv = [val(P, 2) for P in sq]
ppv = [val(P, 2) for P in pp]
R.mutant("m1: the squaring ladder from 36 has v_2(P_t) = 2, 4, 8, ..., 512 and is not frozen", sqv == [2, 4, 8, 16, 32, 64, 128, 256, 512] and len(set(sqv)) > 1, "v_2 = %s" % sqv)
R.mutant("m2: the ladder P(P + 2) from 36 has v_2 = 2, 3, ..., 10 (not frozen), v_3 stays 2 and v_37 stays 0", ppv == [2, 3, 4, 5, 6, 7, 8, 9, 10] and [val(P, 3) for P in pp] == [2] * 9 and [val(P, 37) for P in pp] == [0] * 9, "v_2 = %s" % ppv)
rep = []
for name in ("36", "30030"):
    en = census[name][1]
    for s0 in sorted(en):
        if s0 >= 3:
            rep.append("P_0 = %s rung %d: %d primes, first %s" % (name, s0, len(en[s0]), en[s0][:5]))
R.obs("v_37 = 0, 1, 1, 1, ... for P_0 = 36 (t = 0 .. 12); every prime up to 100,000 is frozen after its entry rung in both ladders (rungs 0 .. 8); entries at rungs 0, 1, 2 as registered; reported and not gated: " + "; ".join(rep))

# ============================================================ CY10.6
node("CY10.6")
S = [6 ** (2 ** t) for t in range(5)]
Fm = [s + 1 for s in S]
R.eq("S_t = 6^(2^t) for t = 0 .. 3 and F_t = S_t + 1 for t = 0 .. 4", (S[:4], Fm), ([6, 36, 1296, 1679616], [7, 37, 1297, 1679617, 2821109907457]))
R.eq("7, 37, 1,297 prime; 1,679,617 = 17 * 98,801 with 98,801 prime and 17 prime", ([small_prime(x) for x in Fm[:3]], 17 * 98801 == Fm[3], small_prime(98801), small_prime(17), small_prime(Fm[3])), ([True, True, True], True, True, True, False))


def factor(n):
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(n)
    return out


R.eq("F_4 = 6^16 + 1 factored by trial division to its square root 1,679,616, and the factors prime", (factor(Fm[4]), isqrt(Fm[4]), all(small_prime(x) for x in (353, 1697, 4709377))), ([353, 1697, 4709377], 1679616, True))
Fs = [6 ** (2 ** t) + 1 for t in range(11)]
R.eq("F_0 .. F_10 pairwise coprime, and F_t = 2 (mod F_s) for all 0 <= s < t <= 10", (all(gcd(Fs[i], Fs[j]) == 1 for i in range(11) for j in range(i)), all(Fs[t] % Fs[s] == 2 for t in range(11) for s in range(t)), all(pow(6, 2 ** t, Fs[s]) == 1 for t in range(11) for s in range(t))), (True, True, True))
R.eq("the product ladder from 36 (36, 1,332, ...) differs from the Fermat ladder (36, 1,296, ...) after the first rung", (L36[:3], S[1:3]), ([36, 1332, 1775556], [36, 1296]))
shells = {k: 36 * k * k for k in (1, 6, 216)}
R.eq("the shells S_1, S_2, S_3 are 36 k^2 with k = 1, 6, 216, and the alignments: k = 1 and 6 have all four values prime, k = 216 does not (its anchor is composite)", (shells, [all(small_prime(v) for v in (h + 1, 2 * h + 1, h + 5, h + 7)) for h in shells.values()]), ({1: 36, 6: 1296, 216: 1679616}, [True, True, False]))
R.mutant("m1: the claim that F_3 is prime is refused by the factor 17", Fm[3] % 17 == 0 and not small_prime(Fm[3]), "1,679,617 = 17 * %d" % (Fm[3] // 17))
b3 = [3 ** (2 ** t) + 1 for t in range(4)]
R.mutant("m2: the same gcd test on the base 3 (4, 10, 82, 6,562) finds gcd(10, 82) = 2, not 1", b3 == [4, 10, 82, 6562] and gcd(b3[1], b3[2]) == 2, "gcd(10, 82) = %d" % gcd(b3[1], b3[2]))
R.obs("F_0 .. F_3 = 7, 37, 1,297, 1,679,617 = 17 * 98,801; F_4 = 353 * 1,697 * 4,709,377; F_0 .. F_10 pairwise coprime and F_t = 2 mod F_s; the first two rungs of the ladder are four-prime shells, the third is not")

# ============================================================ CY10.7
node("CY10.7")
sizes = []
ok_bij = []
ok_comm = True
for t in (1, 2, 3):
    P = 37 ** t
    Nn = 36 * P
    seen = bytearray(Nn)
    clash = False
    for X in range(Nn):
        idx = (X % 36) * P + (X % P)
        if seen[idx]:
            clash = True
        seen[idx] = 1
    sizes.append(Nn)
    ok_bij.append((not clash) and sum(seen) == Nn)
P1, P2, P3 = 37, 37 ** 2, 37 ** 3
N2, N3 = 36 * P2, 36 * P3
for X in range(N3):
    Y = X % N2
    if (Y % 36, Y % P2) != (X % 36, (X % P3) % P2):
        ok_comm = False
        break
R.eq("the sizes of Z/(36 * 37^t) for t = 1, 2, 3, and that X -> (X mod 36, X mod 37^t) hits every pair exactly once", (sizes, ok_bij), ([1332, 49284, 1823508], [True, True, True]))
R.eq("compatibility with the reduction t = 3 -> 2 at all 1,823,508 residues", ok_comm, True)
pairs = {(X % 36, X % 38) for X in range(1368)}
R.mutant("vacuity: the same map for the moduli 36 and 38 (gcd 2) on Z/1,368 hits only 684 distinct pairs", len(pairs) == 684 and len(pairs) < 1368, "%d distinct pairs of 1,368" % len(pairs))
R.obs("at the levels t = 1, 2, 3 the system Z/(36 * 37^t) is the product Z/36 x Z/37^t and the reductions commute; the limit Z/36 x Z_37 is a statement about the whole compatible family and is not tested at a finite level")

R.finish()
