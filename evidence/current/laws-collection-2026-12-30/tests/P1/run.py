"""P1: dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, the lane footprints.
Offline exact-integer batch (not a CRAM run). Python integers and Fractions only; at most 2 processes."""
import csv, os, sys
from collections import Counter
from fractions import Fraction as Fr
from itertools import combinations
from math import gcd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, jacobi, kronecker, frac_str, decimal_str

S = lambda n: 6 * n * (n - 1) + 1
H = lambda n: 3 * n * (n - 1) + 1
S6 = (2, 3, 5, 7, 11, 13)
C12 = lambda p: p % 12 in (1, 11)
LIM = 200000
D9 = os.environ.get("P1_D9_CSV", "/tmp/claude-0/s/331309591101/scratchpad/replay/repo/evidence/current/open-nodes-2026-12-26/d9-codex-numbers/D9_star_check.csv")


def scan(p):
    v = [(6 * n * (n - 1) + 1) % p for n in range(p)]
    z = [n for n in range(1, p) if v[n] == 0]
    return p, v.count(0), len(set(v)), (z[0] if z else None)


def lcm(*a):
    out = 1
    for x in a:
        out = out * x // gcd(out, x)
    return out


def pf(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d); n //= d
        d += 1
    return out + ([n] if n > 1 else [])


if __name__ == "__main__":
    R = Run("P1", "offline exact-integer batch (not a CRAM run)")
    print("offline exact-integer batch (NOT a CRAM run: the script loads no S6 lane state, no sister and no K through the contract module; it is arithmetic over residues, primes and characters)")
    PR = primes_upto(LIM)
    with Pool(2) as pool:
        res = {p: (r, i, l) for p, r, i, l in pool.imap_unordered(scan, sorted(PR, reverse=True), chunksize=16)}
    bright = {p for p in PR if res[p][0] > 0}
    cls = lambda p: "bright" if p in bright else "dark"
    print("scanned %d primes of the claimed 17,984 (%s), full period each" % (len(res), frac_str(Fr(len(res), 17984))), flush=True)

    # ---- P1.1
    R.node("P1.1", "A prime p < 200,000 divides some S_n exactly when p = +-1 mod 12; 2, 3 and p = 5, 7 mod 12 are dark", "all primes p < 200,000, n in [0,p) each")
    pi = lambda x: sum(1 for p in PR if p < x)
    R.eq("a pi(10^3, 10^4, 10^5, 2*10^5)", [pi(10 ** 3), pi(10 ** 4), pi(10 ** 5), len(PR)], [168, 1229, 9592, 17984])
    td = [n for n in range(2, 3000) if all(n % d for d in range(2, n) if d * d <= n)]
    R.eq("a sieve = trial division below 3000", [p for p in PR if p < 3000], td)
    R.eq("a S_1..S_8", [S(n) for n in range(1, 9)], [1, 13, 37, 73, 121, 181, 253, 337])
    R.eq("a identities n = 1..3000 failing", [n for n in range(1, 3001) if not (S(n) == 12 * ((n - 1) * n // 2) + 1 and 2 * S(n) + 1 == 3 * (2 * n - 1) ** 2)], [])
    bad = []
    for p in PR:
        if p >= 2000 or p not in bright:
            continue
        r = next(x for x in range(p) if (x * x - 12) % p == 0)
        i12 = pow(12, -1, p)
        if {(6 + r) * i12 % p, (6 - r) * i12 % p} != {n for n in range(p) if S(n) % p == 0}:
            bad.append(p)
    R.eq("a root formula vs scan, bright p < 2000", bad, [])
    ex = [p for p in PR if (p in bright) != C12(p)]
    R.eq("b scan vs C12 exceptions", ex, [])
    R.eq("b p = 2, 3 residues and R", ([S(n) % 2 for n in range(2)], [S(n) % 3 for n in range(3)], res[2][0], res[3][0]), ([1, 1], [1, 1, 1], 0, 0))
    want_chi = lambda p: 0 if p in (2, 3) else (1 if C12(p) else -1)
    R.eq("c chi = (12/p) exceptions", [p for p in PR if kronecker(12, p) != want_chi(p) or (kronecker(12, p) == 1) != (p in bright)], [])
    R.eq("c Jacobi (3/p) exceptions", [p for p in PR if p >= 5 and (jacobi(3, p) == 1) != (p in bright)], [])
    R.eq("d R, I exceptions", [p for p in PR if (res[p][:2] != ((2 if p in bright else 0), (p + 1) // 2) if p >= 5 else res[p][:2] != (0, 1))], [])
    for x in (10 ** 5, LIM):
        c = Counter(p if p < 5 else p % 12 for p in PR if p < x)
        nb, nd = sum(1 for p in bright if p < x), pi(x) - sum(1 for p in bright if p < x)
        R.gate("e counts below %d" % x, nb == c[1] + c[11] and nd == 2 + c[5] + c[7] and nb + nd == pi(x), "p=2: %d, p=3: %d, 1: %d, 5: %d, 7: %d, 11 mod 12: %d; bright %d, dark %d" % (c[2], c[3], c[1], c[5], c[7], c[11], nb, nd))
    c = Counter(p % 12 for p in PR if p >= 5)
    for lab, rule, want in (("M1 1 mod 12", lambda p: p % 12 == 1, c[11]), ("M2 p >= 5", lambda p: p >= 5, c[5] + c[7]), ("M3 +-1 mod 8", lambda p: p % 8 in (1, 7), None), ("M4 1 mod 4", lambda p: p % 4 == 1, None), ("M5 +-1 mod 12 or 2, 3", lambda p: C12(p) or p < 5, 2)):
        d = sum(1 for p in PR if rule(p) != (p in bright))
        R.mutant(lab, d > 0 and (want is None or d == want), "%d discrepancies%s" % (d, "" if want is None else ", identity wants %d" % want))
    m6 = sum(1 for p in bright if res[p][2] >= 60)
    R.mutant("M6 scan truncated to n < 60", m6 > 0, "%d bright primes have least root >= 60" % m6)
    m7 = sum(1 for p in PR if p < 3000 and any(H(n) % p == 0 for n in range(p)) != (p in bright))
    R.mutant("M7 centered hexagonal H_n, p < 3000", m7 > 0, "%d primes classified differently" % m7)
    R.eq("g range [1,p] vs [0,p), p < 30,000", [p for p in PR if p < 30000 and sum(1 for n in range(1, p + 1) if S(n) % p == 0) != res[p][0]], [])
    for x in (100, 1000, 10 ** 4, 10 ** 5, LIM):
        nb = sum(1 for p in bright if p < x)
        R.rec("x = %d: bright %d, dark %d, bright share %s = %s" % (x, nb, pi(x) - nb, frac_str(Fr(nb, pi(x))), decimal_str(Fr(nb, pi(x)))))
    R.rec("least n for the first 20 bright primes: %s" % [(p, res[p][2]) for p in sorted(bright)[:20]])
    p2k = [p for p in PR if p <= 2000]
    b2k = sum(1 for p in p2k if p in bright)
    R.rec("cross-check (i): primes <= 2000: %d; primes 5..2000: %d, bright %d, dark %d (register implies 303; 301, 146, 155)" % (len(p2k), len(p2k) - 2, b2k, len(p2k) - 2 - b2k))
    rows = list(csv.reader(open(D9)))[1:]
    d9 = [r for r in rows if int(r[0]) <= 10000]
    mism = []
    for r in rows:
        p = int(r[0])
        k = ("bright" if (p in bright if p < LIM else C12(p)) else "dark")
        if not r[2].startswith(k):
            mism.append((p, "class"))
        if p <= 10000:
            least = res[p][2]
            if (r[5] or None) != (str(least) if least else None) or r[6] != ("yes" if least else "no") or int(r[1]) != p % 12:
                mism.append((p, "least/yesno/mod12", r[5], r[6], least))
            star_idx = next((n for n in range(1, 60) if S(n) == p), None)
            if (r[4] or None) != (str(star_idx) if star_idx else None):
                mism.append((p, "star index", r[4], star_idx))
    R.rec("cross-check (ii) D9_star_check.csv read by position (FRICTION F4): %d rows <= 10,000 (register: 299), bright %d, dark %d (register: 157, 142); %d rows above 10,000 compared on class only (%d of them above the scan window); mismatches %s" % (len(d9), sum(r[2].startswith("bright") for r in d9), sum(r[2].startswith("dark") for r in d9), len(rows) - len(d9), sum(int(r[0]) >= LIM for r in rows), mism[:10] or 0))
    R.obs("%d of %d primes scanned, 0 exceptions to C12, chi and Jacobi; bright %d, dark %d" % (len(res), 17984, len(bright), len(PR) - len(bright)))

    # ---- P1.2
    R.node("P1.2", "gcd(S_n, 210) = 1 for every n; residue sets of S_n mod 2, 3, 5, 7", "n in [0,210) (full period); periodicity on [-1000,1000]")
    R.eq("a violations", [n for n in range(210) if gcd(S(n), 210) != 1], [])
    R.eq("a periodicity mismatches", [n for n in range(-1000, 1001) if S(n) % 210 != S(n % 210) % 210], [])
    sets = {p: sorted({S(n) % p for n in range(p)}) for p in S6}
    R.eq("b residue sets 2, 3, 5, 7", [sets[p] for p in (2, 3, 5, 7)], [[1], [1], [1, 2, 3], [1, 2, 3, 6]])
    R.eq("b distinct S_n mod 210 among 48 units", (len({S(n) % 210 for n in range(210)}), sum(gcd(u, 210) == 1 for u in range(210))), (12, 48))
    R.eq("c S1 and mod 36", [n for n in range(-1000, 1001) if S(n) % 12 != 1 or S(n) % 36 != (13 if n % 3 == 2 else 1)], [])
    R.eq("c S2", [n for n in range(-1000, 1001) if 2 * S(n) + 1 != 3 * (2 * n - 1) ** 2 or 6 * S(n) != (6 * n - 3) ** 2 - 3], [])
    for lab, f in (("T_n = 6n(n-1)", lambda n: 6 * n * (n - 1)), ("U_n = +5", lambda n: 6 * n * (n - 1) + 5), ("V_n = S_n + 6", lambda n: S(n) + 6), ("H_n", H)):
        v = sum(gcd(f(n), 210) != 1 for n in range(210))
        R.mutant(lab, v > 0, "%d of 210 classes violate" % v)
    R.rec("residue sets mod 11, 13: %s, %s" % (sets[11], sets[13]))
    R.obs("0 of 210 classes violate; residue sets %s; T_n violates at 210 of 210" % [sets[p] for p in (2, 3, 5, 7)])

    # ---- P1.3
    R.node("P1.3", "Lanes 11 and 13: root classes, multiplicity, and the 2,730 x 11 foliation", "n in [0,p); n and x in [0,30030)")
    roots = {p: [n for n in range(p) if S(n) % p == 0] for p in (11, 13)}
    R.eq("a roots", roots, {11: [5, 7], 13: [2, 12]})
    R.eq("a residues attained", (sets[11], sets[13]), ([0, 1, 2, 4, 5, 7], [0, 1, 4, 6, 8, 11, 12]))
    R.eq("a 121 = S_5, 13 = S_2, first bright prime, least", (S(5), S(2), min(bright), res[11][2], res[13][2]), (121, 13, 11, 5, 2))
    for p in (11, 13):
        mult = Counter(S(n) % p for n in range(p)); c = (p - 1) // 2; half = pow(2, -1, p)
        R.gate("b multiplicity mod %d" % p, mult[c] == 1 and [n for n in range(p) if S(n) % p == c] == [half] and all(v == 2 for k, v in mult.items() if k != c), "c = %d preimage %s; others %s" % (c, [n for n in range(p) if S(n) % p == c], dict(mult)))
    R.eq("b counts over 30030 (11, 13, 143)", [sum(S(n) % q == 0 for n in range(30030)) for q in (11, 13, 143)], [5460, 4620, 840])
    k = lambda x: 6 * ((x % 11) - (x % 2730)) % 11
    R.eq("c pow(2730,-1,11), k(x) mismatches", (pow(2730, -1, 11), sum(k(x) != x // 2730 for x in range(30030))), (6, 0))
    for lab, f, want in (("k1 = (r-s) mod 11 (F2)", lambda x: ((x % 2730) - (x % 11)) % 11, 27300), ("k2 = 6(r-s)", lambda x: 6 * ((x % 2730) - (x % 11)) % 11, None), ("k3 = 2(s-r)", lambda x: 2 * ((x % 11) - (x % 2730)) % 11, None)):
        m = sum(f(x) != x // 2730 for x in range(30030))
        R.mutant(lab, m > 0 and (want is None or m == want), "%d mismatches%s" % (m, "" if want is None else " (wants %d)" % want))
    img = sorted({S(n) % 30030 for n in range(30030)})
    cells = {(x % 2730, x // 2730) for x in img}
    shells = Counter(x % 2730 for x in img)
    A = {6 * s % 11 for s in sets[11]}
    trans = all({kk for r_, kk in cells if r_ == r} == {(a - 6 * r) % 11 for a in A} for r in shells)
    z11 = [x for x in img if x % 11 == 0]
    R.gate("d image", len(img) == 504 and len(cells) == 504 and len(shells) == 84 and set(shells.values()) == {6} and trans and sorted(A) == [0, 1, 2, 6, 8, 9] and len(z11) == 84, "values %d, cells %d, shells %d each with %s cells, translate rule %s, A = %s, zero mod 11: %d" % (len(img), len(cells), len(shells), sorted(set(shells.values())), trans, sorted(A), len(z11)))
    R.mutant("e root set {5,6} for 11", roots[11] != [5, 6], str(roots[11]))
    R.mutant("e root set {2,11} for 13", roots[13] != [2, 11], str(roots[13]))
    R.mutant("e residue set one changed", sets[11] != [0, 1, 2, 4, 5, 8], str(sets[11]))
    R.mutant("e H_n roots at 11", [n for n in range(11) if H(n) % 11 == 0] != [5, 7], str([n for n in range(11) if H(n) % 11 == 0]))
    sheet = Counter(x // 2730 for x in img)
    zs = Counter(x // 2730 for x in z11)
    SD = {0, 1, 3, 4, 5, 9}
    R.rec("504 values per sheet: %s" % [sheet[i] for i in range(11)])
    R.rec("84 values with S = 0 mod 11 per sheet: %s; occupied sheets %s; all 11 sheets: %s" % ([zs[i] for i in range(11)], sorted(zs), len(zs) == 11))
    R.rec("occupied sheets in SD-11 {0,1,3,4,5,9}: %s; residues {1,3,4,5,9}: %s; non-residues {2,6,7,8,10}: %s; 0: %s" % (sorted(set(zs) & SD), sorted(set(zs) & {1, 3, 4, 5, 9}), sorted(set(zs) & {2, 6, 7, 8, 10}), 0 in zs))
    R.obs("roots 11: [5, 7], 13: [2, 12]; 504 values, 84 shells; zero mod 11 on sheets %s" % sorted(zs))

    # ---- P1.4
    R.node("P1.4", "M = 210 x 143, the exhaustive CRT bijection and the coprime splits of the dark tray", "x in [0,30030); all splits and matchings")
    dk = [p for p in S6 if p not in bright]; bk = [p for p in S6 if p in bright]
    R.eq("a dark, bright, products", (dk, bk, 2 * 3 * 5 * 7 * 1, 11 * 13, 210 * 143, gcd(210, 143)), ([2, 3, 5, 7], [11, 13], 210, 143, 30030, 1))
    pairs = {(x % 210, x % 143) for x in range(30030)}
    R.eq("b distinct pairs, lane read mismatches", (len(pairs), sum(any((x % 210) % p != x % p for p in dk) or any((x % 143) % p != x % p for p in bk) for x in range(30030))), (30030, 0))
    fac = [(a, 210 // a) for a in range(1, 211) if 210 % a == 0 and gcd(a, 210 // a) == 1]
    un = sorted({tuple(sorted(f)) for f in fac if 1 not in f})
    tri = {u: len({(x % u[0], x % u[1], x % 143) for x in range(30030)}) for u in un}
    R.eq("c 16, 14, 7, types", (len(fac), sum(1 not in f for f in fac), len(un), sorted(u for u in un if len(pf(u[0])) == 1 or len(pf(u[1])) == 1), sorted(u for u in un if len(pf(u[0])) == 2 and len(pf(u[1])) == 2)), (16, 14, 7, [(2, 105), (3, 70), (5, 42), (7, 30)], [(6, 35), (10, 21), (14, 15)]))
    R.eq("c tri-tray tuples", set(tri.values()), {30030})

    def matchings(s):
        if not s:
            yield []
            return
        a = s[0]
        for b in s[1:]:
            rest = [x for x in s if x not in (a, b)]
            for m in matchings(rest):
                yield [(a, b)] + m
    MS = list(matchings(list(S6)))
    free = lambda t: all(gcd(S(n), t) == 1 for n in range(t))
    pure = [m for m in MS if all((a in bright) == (b in bright) for a, b in m)]
    trays = lambda m: sorted(a * b for a, b in m)
    hit143 = sum(1 for n in range(143) if gcd(S(n), 143) > 1)
    mixed_ok = all(sum(free(a * b) for a, b in m) == 1 for m in MS if m not in pure)
    R.eq("d matchings, pure, 143 hits, mixed", (len(MS), sorted(trays(m) for m in pure), [sum(free(t) for t in trays(m)) for m in pure], hit143, mixed_ok), (15, [[6, 35, 143], [10, 21, 143], [14, 15, 143]], [2, 2, 2], 44, True))
    internal = lambda n: all(q in S6 for q in pf(n))
    for t in ([6, 35, 143], [10, 21, 143], [14, 15, 143]):
        R.rec("successors %s: +1 %s; -1 %s" % (t, [(x + 1, pf(x + 1), internal(x + 1)) for x in t], [(x - 1, pf(x - 1), internal(x - 1)) for x in t]))
    R.eq("e {6,35,143} +1 internal, -1 internal flags", ([internal(x + 1) for x in (6, 35, 143)], [internal(x - 1) for x in (6, 35, 143)], pf(60061), 2 * 30030 + 1), ([True, True, True], [True, False, False], [17, 3533], 60061))
    for t, want in (((4, 6, 10), 60), ((6, 10, 143), 4290), ((10, 14, 143), 10010), ((6, 15, 143), 4290)):
        n = len({tuple(x % q for q in t) for x in range(30030)})
        R.mutant("tray %s" % (t,), n == want < 30030, "%d tuples (predicted %d)" % (n, want))
    hb = {p for p in S6 if any(H(n) % p == 0 for n in range(p))}
    pureH = sum(all(all(((q in hb) == (pf(t)[0] in hb)) for q in pf(t)) for t in tr) for tr in ([6, 35, 143], [10, 21, 143]))
    R.mutant("H_n classification (bright %s)" % sorted(hb), pureH == 0 and hb == {7, 13}, "%d of 2 owner trays pure" % pureH)
    R.rec("2730 = 210 x 13: %s; distinct (S_n mod 210, S_n mod 143) over n < 30030: %d (predicted 504)" % (2730 == 210 * 13, len({(S(n) % 210, S(n) % 143) for n in range(30030)})))
    R.obs("16, 14, 7 splits; 3 pure of 15 matchings; 44 of 143")

    # ---- P1.5
    R.node("P1.5", "Primes 17..97: 9 bright, 10 dark; 17 and 19 dark; 23 bright", "the 19 primes in [17,97]")
    P = [p for p in PR if 17 <= p <= 97]
    R.eq("a three routes agree", [p for p in P if not ((p in bright) == C12(p) == (kronecker(12, p) == 1))], [])
    R.eq("a bright, dark", ([p for p in P if p in bright], [p for p in P if p not in bright]), ([23, 37, 47, 59, 61, 71, 73, 83, 97], [17, 19, 29, 31, 41, 43, 53, 67, 79, 89]))
    after = [p for p in PR if p > 13]
    R.eq("b first bright 4, first dark 6", ([p for p in after if p in bright][:4], [p for p in after if p not in bright][:6], cls(17), cls(19), cls(23)), ([23, 37, 47, 59], [17, 19, 29, 31, 41, 43], "dark", "dark", "bright"))
    R.eq("b witnesses 23, 37, 73", [(res[p][2], S(res[p][2]), pf(S(res[p][2]))) for p in (23, 37, 73)], [(7, 253, [11, 23]), (3, 37, [37]), (4, 73, [73])])
    for lab, f in (("p mod 4", lambda p: p % 4 == 1), ("p mod 6", lambda p: p % 6 == 1)):
        d = sum(f(p) != (p in bright) for p in P)
        R.mutant(lab, d > 0, "%d of 19 differ" % d)
    for p in P:
        R.rec("p %d, mod 12 %d, %s, least %s, witness %s" % (p, p % 12, cls(p), res[p][2], (S(res[p][2]), pf(S(res[p][2]))) if res[p][2] else "-"))
    R.rec("first 20 bright after 13: %s" % [p for p in after if p in bright][:20])
    R.rec("first 20 dark after 13: %s" % [p for p in after if p not in bright][:20])
    R.obs("9 bright, 10 dark; 17 dark, 19 dark, 23 bright (23 | S_7 = 253)")

    # ---- P1.6
    R.node("P1.6", "Law X3: the primes dividing 840 are the dark primes up to 13", "S6 and the scales 24, 60, 120, 168")
    R.eq("a lcm, primes", (lcm(24, 60, 120, 168), lcm(24, 120, 168), sorted(set(pf(840))), [p for p in S6 if p not in bright], [p for p in S6 if 840 % p]), (840, 840, [2, 3, 5, 7], [2, 3, 5, 7], [11, 13]))
    R.eq("b chi on S6", [kronecker(12, p) for p in S6], [0, 0, -1, -1, 1, 1])
    R.mutant("lcm(24,60,120)", sorted(set(pf(lcm(24, 60, 120)))) != [2, 3, 5, 7], str(sorted(set(pf(lcm(24, 60, 120))))))
    R.mutant("lcm(24,168)", sorted(set(pf(lcm(24, 168)))) != [2, 3, 5, 7], str(sorted(set(pf(lcm(24, 168))))))
    R.obs("840 = 2^3*3*5*7; dark S6 lanes [2, 3, 5, 7]; chi [0, 0, -1, -1, 1, 1]")

    # ---- P1.7
    R.node("P1.7", "Dark/bright against the owner's groupings and the pair families", "groupings as listed; pairs with the larger member < 200,000")
    G = [(2, 3), (5, 7, 11), (13,), (3, 7, 11, 13), (2, 5), (5, 7, 11), (3, 5, 7), (17, 19), (23,), (37, 73)]
    R.eq("a counts", [(sum(p not in bright for p in g), sum(p in bright for p in g)) for g in G], [(2, 0), (2, 1), (0, 1), (2, 2), (2, 0), (2, 1), (3, 0), (2, 0), (0, 1), (0, 2)])
    R.eq("a scan = C12 on groupings", [g for g in G if any((p in bright) != C12(p) for p in g)], [])
    PS = set(PR)
    fam = {}
    for lab, off in (("twin", 2), ("cousin", 4), ("sexy", 6)):
        fam[lab] = [(p, p + off) for p in PR if p + off in PS]
    fam["SG"] = [(p, 2 * p + 1) for p in PR if 2 * p + 1 in PS]
    pat = lambda prs: Counter(cls(a)[0] + cls(b)[0] for a, b in prs)
    mixed = lambda a, b: (a in bright) != (b in bright)
    tw = fam["twin"]; co = [x for x in fam["cousin"] if x != (3, 7)]; sx = [x for x in fam["sexy"] if x[0] >= 5]; sg = fam["SG"]
    R.eq("b twin mixed, beyond (3,5) not 5 mod 6", (sum(mixed(*x) for x in tw), [x for x in tw if x != (3, 5) and x[0] % 6 != 5]), (0, []))
    R.eq("b cousin not mixed, 1 mod 6, 3 mod 6 (F6)", (sum(not mixed(*x) for x in co), sum(x[0] % 6 != 1 for x in co), sum(x[0] % 6 == 3 for x in co)), (0, 0, 0))
    R.eq("b sexy not mixed", sum(not mixed(*x) for x in sx), 0)
    R.eq("b SG with dark safe prime; p >= 5 safe prime not 11 mod 12", ([x for x in sg if x[1] not in bright], [x for x in sg if x[0] >= 5 and x[1] % 12 != 11]), ([(2, 5), (3, 7)], []))
    m4 = lambda p: p % 4 == 1
    mt = sum(m4(a) != m4(b) for a, b in tw); mc = sum(m4(a) == m4(b) for a, b in co)
    R.mutant("p mod 4 classification", mt > 0 and mc > 0, "%d mixed twin pairs, %d same-class cousin pairs" % (mt, mc))
    for lab, prs in fam.items():
        R.rec("%s pairs: %d; patterns (lower first, d = dark, b = bright) %s" % (lab, len(prs), dict(sorted(pat(prs).items()))))
    R.obs("twin 0 mixed; cousin beyond (3,7) all mixed; sexy all mixed; SG dark safe primes only (2,5), (3,7)")
    R.finish()
