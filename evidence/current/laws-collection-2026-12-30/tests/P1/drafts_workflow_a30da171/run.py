#!/usr/bin/env python3
"""P1: offline exact-integer batch (NOT a CRAM run: no contract module, no lane state, no sister, no K, no reconstruction).
Dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30030, the lane footprints.
Exact integers and Fractions only. Every sweep is exhaustive over its stated window (no sampling). Two worker processes."""
import csv
import multiprocessing as mp
import sys
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt, lcm

sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt

WINDOW = 200000                      # preregistered window: every prime p < 200000
S6 = (2, 3, 5, 7, 11, 13)
M = 30030
D9CSV = "/home/user/Theory-of-the-One/evidence/current/open-nodes-2026-12-26/d9-codex-numbers/D9_star_check.csv"
NODES = ("P1.1", "P1.2", "P1.3", "P1.4", "P1.5", "P1.6", "P1.7")
RES = {}


def star(n):
    """S_n = 6n(n-1)+1, evaluated directly from the formula at each n (never accumulated)."""
    return 6 * n * (n - 1) + 1


def hexa(n):
    """Centered hexagonal number 3n(n-1)+1: the sister sequence used only as a negative control."""
    return 3 * n * (n - 1) + 1


def tri(k):
    return k * (k + 1) // 2


def gate(node, g, ok, text):
    RES.setdefault(node, []).append((g, bool(ok)))
    print("GATE %s.%s %s | %s" % (node, g, "PASS" if ok else "FAIL", text))


def note(node, text):
    print("NOTE %s | %s" % (node, text))


def xcheck(node, name, ok, text):
    print("XCHECK %s %s %s | %s" % (node, name, "MATCH" if ok else "DIFFERENT", text))


def factorize(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def fz(n):
    return "*".join("%d^%d" % (p, e) if e > 1 else "%d" % p for p, e in sorted(factorize(n).items()))


# ---------------------------------------------------------------------------------------------------------------
# the full-period scan of one prime (worker side): every n in [0, p), no early exit
# ---------------------------------------------------------------------------------------------------------------
def scan_prime(p):
    vals = [(6 * n * (n - 1) + 1) % p for n in range(p)]
    roots = vals.count(0)
    image = len(set(vals))
    least = vals.index(0) if roots else 0           # S_0 = 1, so the first zero index is the least n >= 1
    shifted = 0
    if p < 30000:                                    # equivalent-window control: n in [1, p]
        shifted = [(6 * n * (n - 1) + 1) % p for n in range(1, p + 1)].count(0)
    return (p, roots, image, least, shifted)


def scan_chunk(ps):
    return [scan_prime(p) for p in ps]


def make_chunks(ps, budget):
    chunks, cur, cost = [], [], 0
    for p in ps:
        cur.append(p)
        cost += p
        if cost >= budget:
            chunks.append(cur)
            cur, cost = [], 0
    if cur:
        chunks.append(cur)
    return chunks


def matchings(items):
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        rest = items[1:i] + items[i + 1:]
        for m in matchings(rest):
            yield [(a, items[i])] + m


def is_free(t):
    """True iff gcd(S_n, t) = 1 for every n (full period t)."""
    return all(gcd(star(n), t) == 1 for n in range(t))


def main():
    print("P1 RUN KIND: offline exact-integer batch (NOT a CRAM run): no contract module is loaded, no lane state, sister or K exists here.")
    print("EXACTNESS: integers and Fractions only; no floats; no random; inverses only by pow(a, -1, m); S_n evaluated by formula at each n.")
    print("SCOPE: S6 is closed. 210 x 143 below is a CLASSIFICATION of the lanes (dark x bright); the only internal split of 30030 stays 2730 x 11.")
    print("WINDOW: all primes p < %d, each by the full period n in [0, p); workers: 2 (fork); preregistered sha256 in run_meta.json" % WINDOW)
    print("=" * 110)

    # ===================================================== STAGE 0: ORACLES (printed first) =====================
    primes = nt.primes_upto(WINDOW - 1)
    pset = set(primes)
    print("STAGE 0 ORACLES")
    refs = [(10 ** 3, 168), (10 ** 4, 1229), (10 ** 5, 9592), (2 * 10 ** 5, 17984)]
    ok_pi, txt = True, []
    for x, c in refs:
        if x <= WINDOW:
            got = sum(1 for p in primes if p <= x)
            ok_pi = ok_pi and got == c
            txt.append("pi(%d)=%d (reference %d)" % (x, got, c))
    trial = [n for n in range(3000) if n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))]
    ok_trial = trial == [p for p in primes if p < 3000]
    first = [star(n) for n in range(1, 9)]
    ok_first = first == [1, 13, 37, 73, 121, 181, 253, 337]
    ok_tri = all(tri(k) == sum(range(k + 1)) for k in range(400))
    ok_s1 = all(star(n) == 12 * tri(n - 1) + 1 for n in range(1, 3001))
    ok_s2 = all(2 * star(n) + 1 == 3 * (2 * n - 1) ** 2 and 6 * star(n) == (6 * n - 3) ** 2 - 3 for n in range(1, 3001))
    ok_sym = all(star(n) == star(1 - n) for n in range(-3000, 3001))
    small = [p for p in primes if 5 <= p < 2000]
    bad_formula = []
    nbr_small = 0
    for p in small:
        inv12 = pow(12, -1, p)
        rs = [r for r in range(p) if (r * r - 12) % p == 0]
        fr = sorted({((6 + r) * inv12) % p for r in rs} | {((6 - r) * inv12) % p for r in rs})
        sr = [n for n in range(p) if star(n) % p == 0]
        nbr_small += 1 if sr else 0
        if fr != sr:
            bad_formula.append(p)
    print("ORACLE sieve counts: %s" % "; ".join(txt))
    print("ORACLE sieve equals trial division on every integer below 3000: %s (%d primes)" % (ok_trial, len(trial)))
    print("ORACLE first terms S_1..S_8 = %s" % first)
    print("ORACLE T_k = sum(range(k+1)) for k < 400: %s; S_n = 12 T_(n-1) + 1 for n in 1..3000: %s; 2S_n+1 = 3(2n-1)^2 and 6S_n = (6n-3)^2-3: %s; S_n = S_(1-n) for |n| <= 3000: %s"
          % (ok_tri, ok_s1, ok_s2, ok_sym))
    print("ORACLE root formula n = (6 +- r) * 12^-1 (r^2 = 12 mod p, r found by search) equals the scan roots for the %d primes 5 <= p < 2000 (%d bright): %d disagreements"
          % (len(small), nbr_small, len(bad_formula)))
    gate("P1.1", "a", ok_pi and ok_trial and ok_first and ok_tri and ok_s1 and ok_s2 and ok_sym and not bad_formula,
         "oracles: sieve counts, trial division < 3000, register list, identities S1/S2 on n = 1..3000, root formula on 5 <= p < 2000")

    # ===================================================== STAGE 1: FULL-PERIOD SCAN =============================
    print("=" * 110)
    print("STAGE 1 FULL-PERIOD SCAN (P1.1)")
    chunks = make_chunks(primes, 4 * 10 ** 6)
    out = []
    ctx = mp.get_context("fork")
    with ctx.Pool(2) as pool:
        for part in pool.imap_unordered(scan_chunk, chunks):
            out.extend(part)
    out.sort()
    covered = len(out)
    evals = sum(p for p in primes)
    print("COVERAGE P1.1: primes scanned = %d of the %d primes below %d (share %s); chunks = %d; S_n evaluations (sum of p) = %d"
          % (covered, len(primes), WINDOW, nt.frac_str(Fraction(covered, len(primes))), len(chunks), evals))
    R = {p: r for p, r, i, l, s in out}
    I = {p: i for p, r, i, l, s in out}
    L = {p: l for p, r, i, l, s in out}
    SH = {p: s for p, r, i, l, s in out}
    bright = {p: R[p] > 0 for p in primes}
    c12 = {p: p % 12 in (1, 11) for p in primes}

    # b: classification
    exc_b = [p for p in primes if bright[p] != c12[p]]
    print("P1.1.b scan class vs C12 (p mod 12 in {1,11}) over %d primes: exceptions = %d %s" % (covered, len(exc_b), exc_b[:10]))
    print("P1.1.b explicit: S_n mod 2 over n=0,1 = %s; S_n mod 3 over n=0,1,2 = %s; R(2) = %d, R(3) = %d; 2 mod 12 = %d, 3 mod 12 = %d"
          % ([star(n) % 2 for n in range(2)], [star(n) % 3 for n in range(3)], R[2], R[3], 2 % 12, 3 % 12))
    gate("P1.1", "b", not exc_b and R[2] == 0 and R[3] == 0 and covered == 17984 == len(primes),
         "scan class equals the +-1 mod 12 criterion for every prime of the window (%d primes, %d exceptions); 2 and 3 handled explicitly (dark)" % (covered, len(exc_b)))

    # c: independent route
    chi = {p: nt.kronecker(12, p) for p in primes}
    exc_c1 = [p for p in primes if not (((chi[p] == 1) == bright[p]) and ((chi[p] == -1) == (p % 12 in (5, 7))) and ((chi[p] == 0) == (p in (2, 3))))]
    exc_c2 = [p for p in primes if p >= 5 and ((nt.jacobi(3, p) == 1) != bright[p])]
    print("P1.1.c Kronecker (12/p): +1 iff bright, -1 iff p = 5,7 mod 12, 0 iff p in {2,3}: exceptions = %d; Jacobi (3/p) = +1 iff bright for p >= 5: exceptions = %d"
          % (len(exc_c1), len(exc_c2)))
    print("P1.1.c Kronecker values on S6: %s" % [(p, chi[p]) for p in S6])
    gate("P1.1", "c", not exc_c1 and not exc_c2, "Kronecker (12/p) and Jacobi (3/p) agree with the scan on all %d primes (exceptions %d and %d)" % (covered, len(exc_c1), len(exc_c2)))

    # d: structure
    exc_d = [p for p in primes if not ((p < 5 and R[p] == 0 and I[p] == 1) or (p >= 5 and R[p] == (2 if bright[p] else 0) and 2 * I[p] == p + 1))]
    print("P1.1.d roots R(p) = 2 (bright) or 0 (dark) and image size I(p) = (p+1)/2 for p >= 5; R = 0 and I = 1 for p = 2, 3: exceptions = %d %s" % (len(exc_d), exc_d[:10]))
    gate("P1.1", "d", not exc_d, "R(p) and I(p) structure holds for all %d primes (exceptions %d)" % (covered, len(exc_d)))

    # e: counts
    ok_e = True
    for lim in (10 ** 5, 2 * 10 ** 5):
        ps = [p for p in primes if p < lim]
        cnt = {r: sum(1 for p in ps if p % 12 == r) for r in (1, 5, 7, 11)}
        nb = sum(1 for p in ps if bright[p])
        nd = len(ps) - nb
        ok = nb == cnt[1] + cnt[11] and nd == 2 + cnt[5] + cnt[7] and len(ps) == 2 + sum(cnt.values())
        ok_e = ok_e and ok
        print("P1.1.e p < %d: primes %d = {2,3} + [1 mod 12: %d] + [5 mod 12: %d] + [7 mod 12: %d] + [11 mod 12: %d]; bright (scan) %d = %d + %d; dark (scan) %d = 2 + %d + %d; consistent %s"
              % (lim, len(ps), cnt[1], cnt[5], cnt[7], cnt[11], nb, cnt[1], cnt[11], nd, cnt[5], cnt[7], ok))
    gate("P1.1", "e", ok_e, "class counts per p mod 12 add up to the window size and to the scan classes for p < 100000 and p < 200000")

    # f: mutants
    n11 = sum(1 for p in primes if p % 12 == 11)
    n57 = sum(1 for p in primes if p % 12 in (5, 7))
    muts = [("M1 bright iff p = 1 mod 12", lambda p: p % 12 == 1),
            ("M2 bright iff p >= 5", lambda p: p >= 5),
            ("M3 bright iff p = +-1 mod 8", lambda p: p % 8 in (1, 7)),
            ("M4 bright iff p = 1 mod 4", lambda p: p % 4 == 1),
            ("M5 bright iff p = +-1 mod 12 or p in {2,3}", lambda p: p % 12 in (1, 11) or p in (2, 3))]
    disc = {}
    for name, f in muts:
        disc[name[:2]] = sum(1 for p in primes if f(p) != bright[p])
        print("P1.1.f MUTANT %s: discrepancies with the scan = %d" % (name, disc[name[:2]]))
    trunc = {p: any(star(n) % p == 0 for n in range(60)) for p in primes}
    d6 = sum(1 for p in primes if trunc[p] != bright[p])
    fp6 = sum(1 for p in primes if trunc[p] and not bright[p])
    print("P1.1.f MUTANT M6 scan truncated to n in [0, 60): bright primes missed = %d; false bright = %d" % (d6, fp6))
    bh = {p: any(hexa(n) % p == 0 for n in range(p)) for p in primes if p < 3000}
    d7 = sum(1 for p in bh if bh[p] != bright[p])
    h6 = [p for p in bh if p >= 5 and bh[p] != (p % 6 == 1)]
    print("P1.1.f MUTANT M7 centered hexagonal H_n = 3n(n-1)+1 scanned for the %d primes < 3000: classification differs from the star scan at %d primes; (record) H-bright iff p = 1 mod 6 for p >= 5: exceptions %d"
          % (len(bh), d7, len(h6)))
    ok_f = disc["M1"] == n11 and disc["M2"] == n57 and disc["M5"] == 2 and disc["M3"] > 0 and disc["M4"] > 0 and d6 > 0 and d7 > 0
    print("P1.1.f predicted identities: M1 = n(11 mod 12) = %d; M2 = n(5 mod 12) + n(7 mod 12) = %d; M5 = 2" % (n11, n57))
    gate("P1.1", "f", ok_f, "all mutants refused (M1 %d = %d; M2 %d = %d; M3 %d; M4 %d; M5 %d; M6 %d; M7 %d)" % (disc["M1"], n11, disc["M2"], n57, disc["M3"], disc["M4"], disc["M5"], d6, d7))

    # g: equivalent control
    p30 = [p for p in primes if p < 30000]
    diff_g = [p for p in p30 if SH[p] != R[p]]
    print("P1.1.g equivalent window n in [1, p] instead of [0, p) for %d primes below 30000: differences = %d" % (len(p30), len(diff_g)))
    gate("P1.1", "g", not diff_g and len(p30) == 3245, "register range n in [1, p] gives the same root counts for all %d primes below 30000 (differences %d)" % (len(p30), len(diff_g)))

    # cross-checks and records
    ps5 = [p for p in primes if 5 <= p <= 2000]
    b5 = sum(1 for p in ps5 if bright[p])
    d5 = len(ps5) - b5
    print("XCHECK-DATA primes <= 2000: %d (S4 range, stated 303); primes 5..2000: %d; bright %d, dark %d" % (sum(1 for p in primes if p <= 2000), len(ps5), b5, d5))
    xcheck("P1.1", "S4/S8-counts", (sum(1 for p in primes if p <= 2000), len(ps5), b5, d5) == (303, 301, 146, 155),
           "recomputed (303, 301, bright %d, dark %d) vs register-implied (303, 301, bright 146, dark 155)" % (b5, d5))
    rows = list(csv.reader(open(D9CSV, newline="", encoding="utf-8")))
    hdr, data = rows[0], rows[1:]
    print("XCHECK-DATA D9_star_check.csv: %d data rows, header = %s" % (len(data), hdr))
    lo = [r for r in data if int(r[0]) <= 10000]
    hi = [r for r in data if int(r[0]) > 10000]
    lab_b = sum(1 for r in lo if r[2].startswith("bright"))
    lab_d = len(lo) - lab_b
    mm_class = [r[0] for r in lo if r[2].startswith("bright") != bright[int(r[0])]]
    mm_yn = [r[0] for r in lo if (r[6] == "yes") != bright[int(r[0])]]
    mm_least = [r[0] for r in lo if r[5] != (str(L[int(r[0])]) if bright[int(r[0])] else "")]

    def star_index(p):
        d = 12 + 24 * p
        r = isqrt(d)
        return str((6 + r) // 12) if r * r == d and (6 + r) % 12 == 0 else ""

    mm_star = [r[0] for r in lo if r[4] != star_index(int(r[0]))]
    print("XCHECK-DATA D9 rows with p <= 10000: %d rows; labelled bright %d, dark %d; mismatches vs recomputation: class %d, yes/no (column 7 by position) %d, least n (column 6 by position) %d, star index %d"
          % (len(lo), lab_b, lab_d, len(mm_class), len(mm_yn), len(mm_least), len(mm_star)))
    xcheck("P1.1", "D9-counts", (len(lo), lab_b, lab_d) == (299, 157, 142), "D9 table rows <= 10000: (%d, bright %d, dark %d) vs stated (299, 157, 142)" % (len(lo), lab_b, lab_d))
    xcheck("P1.1", "D9-rows", not (mm_class or mm_yn or mm_least or mm_star), "per-row class, yes/no, least n, star index: mismatches %d %d %d %d" % (len(mm_class), len(mm_yn), len(mm_least), len(mm_star)))
    in_scan = [r for r in hi if int(r[0]) < WINDOW]
    outside = [r for r in hi if int(r[0]) >= WINDOW]
    mm_hi_scan = [r[0] for r in in_scan if r[2].startswith("bright") != bright[int(r[0])]]
    mm_hi_out = [r[0] for r in outside if not (r[2].startswith("bright") == (int(r[0]) % 12 in (1, 11)) and (nt.kronecker(12, int(r[0])) == 1) == r[2].startswith("bright"))]
    print("XCHECK-DATA D9 rows with p > 10000: %d rows (%d inside the scan window: class mismatches %d; %d outside it, p up to %d: compared with C12 and Kronecker only, mismatches %d; NOT scanned)"
          % (len(hi), len(in_scan), len(mm_hi_scan), len(outside), max(int(r[0]) for r in data), len(mm_hi_out)))
    xcheck("P1.1", "D9-high", not (mm_hi_scan or mm_hi_out), "rows above 10000: class mismatches %d (scan window) and %d (criterion only)" % (len(mm_hi_scan), len(mm_hi_out)))
    for x in (100, 1000, 10 ** 4, 10 ** 5, 2 * 10 ** 5):
        ps = [p for p in primes if p < x]
        b = sum(1 for p in ps if bright[p])
        fr = Fraction(b, len(ps))
        print("P1.1 RECORD p < %d: primes %d, bright %d, dark %d, bright share %s = %s" % (x, len(ps), b, len(ps) - b, nt.frac_str(fr), nt.decimal_str(fr, 6)))
    fb = [p for p in primes if p > 13 and bright[p]][:20]
    print("P1.1 RECORD first 20 bright primes after 13 with least n: %s" % [(p, L[p]) for p in fb])
    print("P1.1 RECORD M3 discrepancies %d, M4 discrepancies %d, M6 bright primes missed %d, M7 differences %d" % (disc["M3"], disc["M4"], d6, d7))

    # ===================================================== P1.2 =====================================================
    print("=" * 110)
    print("P1.2 gcd(S_n, 210) = 1 and the residues of S_n mod 2, 3, 5, 7")
    bad_g = [n for n in range(210) if gcd(star(n), 210) != 1]
    bad_per = [n for n in range(-1000, 1001) if star(n) % 210 != star(n % 210) % 210]
    print("P1.2.a gcd(S_n, 210) over the full period n in [0, 210): violations = %d; periodicity S_n mod 210 = S_(n mod 210) mod 210 for n in [-1000, 1000]: mismatches = %d" % (len(bad_g), len(bad_per)))
    gate("P1.2", "a", not bad_g and not bad_per, "gcd(S_n, 210) = 1 for all 210 classes (violations %d); periodicity checked on 2001 integers (mismatches %d)" % (len(bad_g), len(bad_per)))
    sets = {p: sorted({star(n) % p for n in range(p)}) for p in (2, 3, 5, 7, 11, 13)}
    for p in (2, 3, 5, 7, 11, 13):
        print("P1.2.b residues of S_n mod %d: %s (size %d; zero attained: %s)" % (p, sets[p], len(sets[p]), 0 in sets[p]))
    img210 = {star(n) % 210 for n in range(210)}
    units = sum(1 for u in range(210) if gcd(u, 210) == 1)
    print("P1.2.b S_n mod 210 takes %d distinct values; the unit group mod 210 has %d elements; product of lane image sizes 2,3,5,7 = %d" % (len(img210), units, 1 * 1 * 3 * 4))
    ok_b = sets[2] == [1] and sets[3] == [1] and sets[5] == [1, 2, 3] and sets[7] == [1, 2, 3, 6] and len(img210) == 12 and units == 48 and all(0 not in sets[p] for p in (2, 3, 5, 7))
    gate("P1.2", "b", ok_b, "residue sets mod 2, 3, 5, 7 are {1}, {1}, {1,2,3}, {1,2,3,6}; 12 distinct classes mod 210 of 48 units")
    ok_s1 = all(star(n) % 12 == 1 for n in range(1, 37))
    ok_36 = all(star(n) % 36 in (1, 13) and ((star(n) % 36 == 13) == (n % 3 == 2)) for n in range(1, 37))
    ok_s2 = all(2 * star(n) + 1 == 3 * (2 * n - 1) ** 2 and 6 * star(n) == (6 * n - 3) ** 2 - 3 for n in range(-1000, 1001))
    print("P1.2.c S1: S_n = 1 mod 12 for n in 1..36: %s; S_n mod 36 is 13 iff n = 2 mod 3 (else 1): %s; S2 identities for n in [-1000, 1000]: %s" % (ok_s1, ok_36, ok_s2))
    gate("P1.2", "c", ok_s1 and ok_36 and ok_s2, "S1 (mod 12, mod 36) and S2 (2S+1 = 3(2n-1)^2, 6S = (6n-3)^2 - 3) hold on their windows")
    mut = [("T_n = 6n(n-1)", lambda n: 6 * n * (n - 1)), ("U_n = 6n(n-1)+5", lambda n: 6 * n * (n - 1) + 5),
           ("V_n = S_n + 6", lambda n: star(n) + 6), ("H_n = 3n(n-1)+1", hexa)]
    cnts = {}
    for name, f in mut:
        cnts[name[0]] = sum(1 for n in range(210) if gcd(f(n), 210) != 1)
        print("P1.2.d MUTANT %s: n in [0, 210) with gcd(value, 210) != 1: %d" % (name, cnts[name[0]]))
    gate("P1.2", "d", cnts["T"] == 210 and cnts["U"] > 0 and cnts["V"] > 0 and cnts["H"] > 0,
         "mutants violate gcd = 1 (T %d of 210; U %d; V %d; H %d)" % (cnts["T"], cnts["U"], cnts["V"], cnts["H"]))

    # ===================================================== P1.3 =====================================================
    print("=" * 110)
    print("P1.3 lanes 11 and 13: roots, multiplicity, the 2730 x 11 foliation")
    roots = {p: [n for n in range(p) if star(n) % p == 0] for p in (11, 13)}
    print("P1.3.a n with p | S_n: mod 11 %s; mod 13 %s; residues attained mod 11 %s; mod 13 %s" % (roots[11], roots[13], sets[11], sets[13]))
    print("P1.3.a 121 = S_5: %s (= 11^2: %s); 13 = S_2: %s; least n: p=11 -> %d; p=13 -> %d; bright among 2,3,5,7: %s" % (star(5) == 121, 11 ** 2 == 121, star(2) == 13, L[11], L[13], [p for p in (2, 3, 5, 7) if bright[p]]))
    ok_a = (roots[11] == [5, 7] and roots[13] == [2, 12] and sets[11] == [0, 1, 2, 4, 5, 7] and sets[13] == [0, 1, 4, 6, 8, 11, 12]
            and star(5) == 121 == 11 ** 2 and star(2) == 13 and L[11] == 5 and L[13] == 2 and not [p for p in (2, 3, 5, 7) if bright[p]])
    gate("P1.3", "a", ok_a, "11 | S_n iff n = 5, 7 mod 11; 13 | S_n iff n = 2, 12 mod 13; residue sets of sizes 6 and 7; first bright prime 11")
    mult = {}
    for p in (11, 13):
        cn = Counter(star(n) % p for n in range(p))
        mult[p] = cn
        c = (p - 1) // 2
        print("P1.3.b p=%d multiplicity (residue: preimages) %s; residue c=(p-1)/2=%d has preimage n = 1/2 mod p = %d" % (p, sorted(cn.items()), c, pow(2, -1, p)))
    ok_b = True
    for p in (11, 13):
        c = (p - 1) // 2
        one = [r for r, k in mult[p].items() if k == 1]
        pre = [n for n in range(p) if star(n) % p == c]
        ok_b = ok_b and one == [c] and pre == [pow(2, -1, p)] and all(k == 2 for r, k in mult[p].items() if r != c)
    nn = [sum(1 for n in range(M) if star(n) % m == 0) for m in (11, 13, 143)]
    print("P1.3.b over n in [0, 30030): #{11 | S_n} = %d (2 x 2730 = %d); #{13 | S_n} = %d (2 x 2310 = %d); #{143 | S_n} = %d (4 x 210 = %d)" % (nn[0], 2 * 2730, nn[1], 2 * 2310, nn[2], 4 * 210))
    ok_b = ok_b and nn == [5460, 4620, 840]
    gate("P1.3", "b", ok_b, "multiplicity pattern (one residue once at n = 1/2, all others twice) and period counts %d, %d, %d" % (nn[0], nn[1], nn[2]))
    inv = pow(2730, -1, 11)
    kmut = {"k0 (spec) 6(s-r)": lambda x: (6 * ((x % 11) - (x % 2730))) % 11,
            "k1 (slip F2) (r-s)": lambda x: ((x % 2730) - (x % 11)) % 11,
            "k2 6(r-s)": lambda x: (6 * ((x % 2730) - (x % 11))) % 11,
            "k3 2(s-r)": lambda x: (2 * ((x % 11) - (x % 2730))) % 11}
    miss = {nm: sum(1 for x in range(M) if f(x) != x // 2730) for nm, f in kmut.items()}
    print("P1.3.c 2730 mod 11 = %d; pow(2730, -1, 11) = %d; sheet index vs floor division over all 30030 x: %s" % (2730 % 11, inv, miss))
    gate("P1.3", "c", inv == 6 and 2730 % 11 == 2 and miss["k0 (spec) 6(s-r)"] == 0 and miss["k1 (slip F2) (r-s)"] == 27300 and miss["k2 6(r-s)"] > 0 and miss["k3 2(s-r)"] > 0,
         "k = 6(s-r) mod 11 equals floor(x/2730) at all 30030 x (0 mismatches); slip formula (r-s) mismatches at %d = 30030 - 2730 points; other mutants %d and %d"
         % (miss["k1 (slip F2) (r-s)"], miss["k2 6(r-s)"], miss["k3 2(s-r)"]))
    img = sorted({star(n) % M for n in range(M)})
    by_r = {}
    for v in img:
        by_r.setdefault(v % 2730, []).append(v // 2730)
    A = sorted({(6 * s) % 11 for s in sets[11]})
    ok_tr = all(sorted(ks) == sorted((a - 6 * (r % 11)) % 11 for a in A) for r, ks in by_r.items())
    ok_kform = all((6 * ((v % 11) - (v % 2730))) % 11 == v // 2730 for v in img)
    z = [v for v in img if v % 11 == 0]
    print("P1.3.d image of n -> S_n mod 30030 over n in [0, 30030): %d distinct values (product of lane image sizes 1*1*3*4*6*7 = %d); distinct shell residues r = x mod 2730: %d (1*1*3*4*7 = %d); cells per r: %s"
          % (len(img), 1 * 1 * 3 * 4 * 6 * 7, len(by_r), 1 * 1 * 3 * 4 * 7, sorted(Counter(len(ks) for ks in by_r.values()).items())))
    print("P1.3.d A = 6 x residues mod 11 = %s; sheets above each attained r equal A - 6r mod 11: %s; formula k(v) = floor(v/2730) on the image: %s; distinct values with S_n = 0 mod 11: %d (1*1*3*4*7 = %d)"
          % (A, ok_tr, ok_kform, len(z), 1 * 1 * 3 * 4 * 7))
    gate("P1.3", "d", len(img) == 504 and len(by_r) == 84 and set(len(ks) for ks in by_r.values()) == {6} and ok_tr and ok_kform and len(z) == 84,
         "image has %d values in %d cells; %d shell residues with 6 cells each; translate structure %s; %d values with s = 0" % (len(img), len(img), len(by_r), ok_tr, len(z)))
    ok_e = (roots[11] != [5, 6] and roots[13] != [2, 11] and sets[11] != [0, 1, 2, 4, 5, 8]
            and [n for n in range(11) if hexa(n) % 11 == 0] == [] and roots[11] == [5, 7])
    print("P1.3.e MUTANT root sets {5,6} mod 11 and {2,11} mod 13 and residue set {0,1,2,4,5,8} are refused: %s; H_n has roots mod 11: %s (empty set differs from [5, 7])"
          % (ok_e, [n for n in range(11) if hexa(n) % 11 == 0]))
    gate("P1.3", "e", ok_e, "wrong root classes, a changed residue set and the H_n sequence are refused")
    sheets504 = Counter(v // 2730 for v in img)
    sheets84 = Counter(v // 2730 for v in z)
    sd11 = sorted({m * m % 11 for m in range(11)})
    qr = [k for k in sheets84 if k in (1, 3, 4, 5, 9)]
    nr = [k for k in sheets84 if k in (2, 6, 7, 8, 10)]
    print("P1.3 RECORD sheets of the 504 values: %s" % sorted(sheets504.items()))
    print("P1.3 RECORD sheets of the 84 values with S_n = 0 mod 11: %s; all 11 sheets occupied: %s; SD-11 (squares mod 11) = %s; occupied sheets in SD-11 %d (residues %d, zero %d), outside SD-11 %d"
          % (sorted(sheets84.items()), len(sheets84) == 11, sd11, sum(1 for k in sheets84 if k in sd11), len(qr), 1 if 0 in sheets84 else 0, len([k for k in sheets84 if k not in sd11])))
    print("P1.3 RECORD sheet classes of the 84: quadratic residues %s, non-residues %s, zero %s" % (sorted(qr), sorted(nr), [0] if 0 in sheets84 else []))

    # ===================================================== P1.4 =====================================================
    print("=" * 110)
    print("P1.4 M = 210 x 143, the exhaustive CRT bijection, coprime splits and the tri-trays")
    dark_l = [p for p in S6 if not bright[p]]
    bright_l = [p for p in S6 if bright[p]]
    d_prod = 1
    for p in dark_l:
        d_prod *= p
    b_prod = 1
    for p in bright_l:
        b_prod *= p
    print("P1.4.a scan-dark lanes %s product %d; scan-bright lanes %s product %d; %d x %d = %d; gcd = %d" % (dark_l, d_prod, bright_l, b_prod, d_prod, b_prod, d_prod * b_prod, gcd(d_prod, b_prod)))
    gate("P1.4", "a", dark_l == [2, 3, 5, 7] and bright_l == [11, 13] and d_prod == 210 and b_prod == 143 and d_prod * b_prod == M and gcd(d_prod, b_prod) == 1,
         "dark %s product %d, bright %s product %d, product %d" % (dark_l, d_prod, bright_l, b_prod, d_prod * b_prod))
    pairs = {(x % 210, x % 143) for x in range(M)}
    lane_bad = sum(1 for x in range(M) if any(((x % 210) % p if p in dark_l else (x % 143) % p) != x % p for p in S6))
    print("P1.4.b x -> (x mod 210, x mod 143): %d distinct pairs for %d cells; lane residues read from their own tray: mismatches = %d (no reconstruction performed)" % (len(pairs), M, lane_bad))
    gate("P1.4", "b", len(pairs) == M and lane_bad == 0, "%d distinct pairs of %d cells; lane residues from own tray, mismatches %d" % (len(pairs), M, lane_bad))
    ordered = []
    for mask in range(16):
        a = 1
        for i, p in enumerate(dark_l):
            if mask >> i & 1:
                a *= p
        ordered.append((a, 210 // a))
    nontriv = [(a, b) for a, b in ordered if a != 1 and b != 1]
    unordered = sorted({tuple(sorted(t)) for t in nontriv})
    t13 = [u for u in unordered if 1 < len(factorize(u[0])) + len(factorize(u[1])) and (len(factorize(u[0])) == 1 or len(factorize(u[1])) == 1)]
    t22 = [u for u in unordered if len(factorize(u[0])) == 2 and len(factorize(u[1])) == 2]
    trip = {u: len({(x % u[0], x % u[1], x % 143) for x in range(M)}) for u in unordered}
    print("P1.4.c ordered factorizations 210 = a*b with gcd(a,b) = 1: %d (all coprime: %s); nontrivial ordered %d; unordered %d" % (len(ordered), all(gcd(a, b) == 1 for a, b in ordered), len(nontriv), len(unordered)))
    print("P1.4.c type 1+3: %s; type 2+2: %s" % (t13, t22))
    print("P1.4.c distinct triples (x mod a, x mod b, x mod 143) per split over 30030 x: %s" % sorted(trip.items()))
    gate("P1.4", "c", len(ordered) == 16 and len(nontriv) == 14 and len(unordered) == 7 and len(t13) == 4 and len(t22) == 3 and all(v == M for v in trip.values()),
         "16 ordered, 14 nontrivial, 7 unordered splits (4 of type 1+3, 3 of type 2+2); every tri-tray has %d distinct triples" % M)
    pm = list(matchings(list(S6)))
    free = {a * b: is_free(a * b) for a in S6 for b in S6 if a < b}
    pure, mixed, bad_mix = [], [], []
    for m in pm:
        trays = tuple(sorted(a * b for a, b in m))
        is_pure = all(bright[a] == bright[b] for a, b in m)
        nfree = sum(1 for t in trays if free[t])
        (pure if is_pure else mixed).append((trays, nfree))
        if (is_pure and nfree != 2) or (not is_pure and nfree != 1):
            bad_mix.append(trays)
    hit143 = sum(1 for n in range(143) if gcd(star(n), 143) > 1)
    print("P1.4.d perfect matchings of S6 into prime pairs: %d; dark/bright-pure: %d %s; mixed: %d" % (len(pm), len(pure), sorted(pure), len(mixed)))
    print("P1.4.d pure matchings have free trays %s of 3 (143 hit: %s); mixed matchings have free trays %s; matchings violating (2 free for pure, 1 free for mixed) = %d"
          % (sorted({n for t, n in pure}), not free[143], sorted({n for t, n in mixed}), len(bad_mix)))
    print("P1.4.d on the bright tray 143 the lattice meets a zero divisor for %d of 143 classes n mod 143 = %s (4/13 = %s); owner trays (6,35,143) and (10,21,143) among the pure: %s %s"
          % (hit143, nt.frac_str(Fraction(hit143, 143)), nt.frac_str(Fraction(4, 13)), (6, 35, 143) in [t for t, n in pure], (10, 21, 143) in [t for t, n in pure]))
    gate("P1.4", "d", len(pm) == 15 and sorted(t for t, n in pure) == [(6, 35, 143), (10, 21, 143), (14, 15, 143)] and len(mixed) == 12 and not bad_mix and hit143 == 44 and Fraction(hit143, 143) == Fraction(4, 13),
         "15 matchings: 3 pure %s and 12 mixed; pure ones have 2 free trays, mixed ones 1; 143 meets the lattice at %d of 143 classes" % (sorted(t for t, n in pure), hit143))

    def succ_row(t, delta):
        vals = [x + delta for x in t]
        return [(v, fz(v), all(q in S6 for q in factorize(v))) for v in vals]

    for t in ((6, 35, 143), (10, 21, 143), (14, 15, 143)):
        print("P1.4.e tray %s +1 -> %s" % (t, succ_row(t, 1)))
        print("P1.4.e tray %s -1 -> %s" % (t, succ_row(t, -1)))
    a1, a2 = succ_row((6, 35, 143), 1), succ_row((6, 35, 143), -1)
    ok_e = ([v for v, f, i in a1] == [7, 36, 144] and all(i for v, f, i in a1) and [v for v, f, i in a2] == [5, 34, 142] and [i for v, f, i in a2] == [True, False, False]
            and factorize(34) == {2: 1, 17: 1} and factorize(142) == {2: 1, 71: 1} and 71 in pset and 73 in pset and 73 - 71 == 2
            and 2 * M + 1 == 60061 and factorize(60061) == {17: 1, 3533: 1} and 3533 in pset)
    print("P1.4.e A = 2M+1 = %d = %s; 142 = %s; 34 = %s; 71 and 73 both prime: %s" % (2 * M + 1, fz(2 * M + 1), fz(142), fz(34), 71 in pset and 73 in pset))
    gate("P1.4", "e", ok_e, "tray (6,35,143): +1 gives 7, 36, 144 (internal); -1 gives 5 (internal), 34 = 2*17 and 142 = 2*71 (exits); 71, 73 twin; 60061 = 17*3533")
    mt = {"{4,6,10}": (4, 6, 10), "{6,10,143}": (6, 10, 143), "{10,14,143}": (10, 14, 143), "{6,15,143}": (6, 15, 143)}
    cnt_t = {k: len({tuple(x % m for m in v) for x in range(M)}) for k, v in mt.items()}
    bh6 = {p: any(hexa(n) % p == 0 for n in range(p)) for p in S6}
    pure_h = [t for t in ((6, 35, 143), (10, 21, 143)) if all(len({bh6[p] for p in S6 if t_i % p == 0}) == 1 for t_i in t)]
    print("P1.4.f MUTANT tuple counts over 30030 x: %s" % sorted(cnt_t.items()))
    print("P1.4.f MUTANT H_n classification of S6: bright %s, dark %s; owner trays (6,35,143), (10,21,143) pure under H_n: %d of 2" % ([p for p in S6 if bh6[p]], [p for p in S6 if not bh6[p]], len(pure_h)))
    gate("P1.4", "f", cnt_t == {"{4,6,10}": 60, "{6,10,143}": 4290, "{10,14,143}": 10010, "{6,15,143}": 4290} and all(v < M for v in cnt_t.values()) and len(pure_h) == 0,
         "non-coprime splits give %s tuples (< 30030); H_n classification makes %d of 2 owner trays pure" % (sorted(cnt_t.values()), len(pure_h)))
    pr = len({(star(n) % 210, star(n) % 143) for n in range(M)})
    print("P1.4 RECORD 2730 = %s; anchor lane 11 is bright, the shell carries all dark lanes and the bright lane 13; distinct pairs (S_n mod 210, S_n mod 143) over n in [0, 30030): %d (12 x 42 = %d)" % (fz(2730), pr, 12 * 42))

    # ===================================================== P1.5 =====================================================
    print("=" * 110)
    print("P1.5 the primes 17..97 and the named outer primes")
    tab = [p for p in primes if 17 <= p <= 97]
    ok_tab = True
    print("P1.5.a p, p mod 12, scan class, C12 class, Kronecker class, least n, S_least, factorization, star index of p:")
    for p in tab:
        sc = "bright" if bright[p] else "dark"
        cc = "bright" if c12[p] else "dark"
        kc = {1: "bright", -1: "dark"}[chi[p]]
        ok_tab = ok_tab and sc == cc == kc
        if bright[p]:
            print("   %3d  mod12=%2d  %s/%s/%s  least n=%d  S_n=%d = %s  star index %s" % (p, p % 12, sc, cc, kc, L[p], star(L[p]), fz(star(L[p])), star_index(p) or "-"))
        else:
            print("   %3d  mod12=%2d  %s/%s/%s  star index %s" % (p, p % 12, sc, cc, kc, star_index(p) or "-"))
    tb = [p for p in tab if bright[p]]
    td = [p for p in tab if not bright[p]]
    print("P1.5.a bright (%d): %s; dark (%d): %s" % (len(tb), tb, len(td), td))
    gate("P1.5", "a", ok_tab and len(tab) == 19 and tb == [23, 37, 47, 59, 61, 71, 73, 83, 97] and td == [17, 19, 29, 31, 41, 43, 53, 67, 79, 89],
         "19 primes: scan = C12 = Kronecker class; %d bright %s and %d dark %s" % (len(tb), tb, len(td), td))
    after13b = [p for p in primes if p > 13 and bright[p]]
    after13d = [p for p in primes if p > 13 and not bright[p]]
    ok_b = (after13b[:4] == [23, 37, 47, 59] and after13d[:6] == [17, 19, 29, 31, 41, 43] and not bright[17] and not bright[19] and bright[23]
            and 23 % 12 == 11 and L[23] == 7 and star(7) == 253 and factorize(253) == {11: 1, 23: 1} and star_index(37) == "3" and star_index(73) == "4" and L[37] == 3 and L[73] == 4)
    print("P1.5.b first bright primes after 13: %s; first dark primes after 13: %s; 17 mod 12 = %d, 19 mod 12 = %d (dark: %s %s); 23 mod 12 = %d bright: %s, least n %d, S_7 = %d = %s"
          % (after13b[:4], after13d[:6], 17 % 12, 19 % 12, not bright[17], not bright[19], 23 % 12, bright[23], L[23], star(7), fz(star(7))))
    print("P1.5.b 37 = S_%s; 73 = S_%s; named owner primes: %s" % (star_index(37), star_index(73), [(p, "bright" if bright[p] else "dark", p % 12) for p in (17, 19, 23, 37, 71, 73)]))
    gate("P1.5", "b", ok_b, "first 4 bright after 13 = %s; first 6 dark = %s; 17 and 19 dark; 23 bright with 23 | S_7 = 253 = 11*23; 37 = S_3; 73 = S_4" % (after13b[:4], after13d[:6]))
    m4 = [p for p in tab if (p % 4 == 1) != bright[p]]
    m6 = [p for p in tab if (p % 6 == 1) != bright[p]]
    print("P1.5.c MUTANT bright iff 1 mod 4 differs from the scan at %d of the 19 primes %s; bright iff 1 mod 6 differs at %d primes %s" % (len(m4), m4, len(m6), m6))
    gate("P1.5", "c", len(m4) > 0 and len(m6) > 0, "mod 4 mutant differs at %d primes; mod 6 mutant differs at %d primes" % (len(m4), len(m6)))
    print("P1.5 RECORD first 20 bright primes after 13: %s" % after13b[:20])
    print("P1.5 RECORD first 20 dark primes after 13: %s" % after13d[:20])

    # ===================================================== P1.6 =====================================================
    print("=" * 110)
    print("P1.6 law X3 (840) and the dark primes up to 13")
    l4 = lcm(24, 60, 120, 168)
    l3 = lcm(24, 120, 168)
    pf = sorted(factorize(840))
    dark13 = [p for p in primes if p <= 13 and not bright[p]]
    bright13 = [p for p in primes if p <= 13 and bright[p]]
    nd840 = [p for p in primes if p <= 13 and 840 % p != 0]
    print("P1.6.a lcm(24,60,120,168) = %d = %s; lcm(24,120,168) = %d; primes dividing 840 = %s; dark primes <= 13 by the scan = %s; bright <= 13 = %s; primes <= 13 not dividing 840 = %s"
          % (l4, fz(l4), l3, pf, dark13, bright13, nd840))
    gate("P1.6", "a", l4 == 840 and l3 == 840 and fz(840) == "2^3*3*5*7" and pf == dark13 == [2, 3, 5, 7] and nd840 == bright13 == [11, 13], "840 = 2^3*3*5*7; primes dividing 840 = dark primes <= 13 = %s; complement = bright %s" % (dark13, bright13))
    chis = [chi[p] for p in S6]
    print("P1.6.b Kronecker (12/p) for p in S6: %s; 2, 3 divide 12 (ramified); 5, 7 inert; 11, 13 split" % list(zip(S6, chis)))
    gate("P1.6", "b", chis == [0, 0, -1, -1, 1, 1] and 12 % 2 == 0 and 12 % 3 == 0, "chi on S6 = %s" % chis)
    pm1 = sorted(factorize(lcm(24, 60, 120)))
    pm2 = sorted(factorize(lcm(24, 168)))
    print("P1.6.c MUTANT lcm(24,60,120) = %d prime set %s; lcm(24,168) = %d prime set %s; both differ from the dark set %s" % (lcm(24, 60, 120), pm1, lcm(24, 168), pm2, dark13))
    gate("P1.6", "c", pm1 != dark13 and pm2 != dark13, "mutant prime sets %s and %s differ from %s" % (pm1, pm2, dark13))

    # ===================================================== P1.7 =====================================================
    print("=" * 110)
    print("P1.7 dark/bright against the owner's groupings and the pair families")
    cl = {p: ("B" if bright[p] else "D") for p in primes}
    groups = [("fabric", (2, 3), (2, 0)), ("measurement", (5, 7, 11), (2, 1)), ("boundary", (13,), (0, 1)), ("transport core", (3, 7, 11, 13), (2, 2)),
              ("parking", (2, 5), (2, 0)), ("Ramanujan set", (5, 7, 11), (2, 1)), ("register guts", (3, 5, 7), (3, 0)), ("B8 extension", (17, 19), (2, 0)),
              ("rim", (23,), (0, 1)), ("star-number primes", (37, 73), (0, 2))]
    ok_a = True
    for name, g, want in groups:
        got_scan = (sum(1 for p in g if not bright[p]), sum(1 for p in g if bright[p]))
        got_c12 = (sum(1 for p in g if p % 12 not in (1, 11)), sum(1 for p in g if p % 12 in (1, 11)))
        ok_a = ok_a and got_scan == got_c12 == want
        print("P1.7.a %-18s %-16s (dark, bright) scan %s, C12 %s, expected %s" % (name, g, got_scan, got_c12, want))
    gate("P1.7", "a", ok_a, "all %d groupings: (dark, bright) by scan equal C12 and the stated counts" % len(groups))

    def prs(gap):
        return [(p, p + gap) for p in primes if p + gap in pset]

    tw, co, sx = prs(2), prs(4), prs(6)
    sg = [(p, 2 * p + 1) for p in primes if 2 * p + 1 in pset]
    pat = lambda L_: sorted(Counter(cl[a] + cl[b] for a, b in L_).items())
    tw_mixed = [t for t in tw if cl[t[0]] != cl[t[1]]]
    co5 = [t for t in co if t[0] >= 5]
    co_same = [t for t in co5 if cl[t[0]] == cl[t[1]]]
    sx_same = [t for t in sx if cl[t[0]] == cl[t[1]]]
    sg5 = [t for t in sg if t[0] >= 5]
    print("P1.7.b twin pairs (larger member < %d): %d, patterns %s; mixed %d; (3,5) classes %s%s; beyond (3,5): p = 5 mod 6 for %d of %d and p+1 = 0 mod 6 for %d"
          % (WINDOW, len(tw), pat(tw), len(tw_mixed), cl[3], cl[5], sum(1 for p, q in tw if p >= 5 and p % 6 == 5), sum(1 for p, q in tw if p >= 5), sum(1 for p, q in tw if p >= 5 and (p + 1) % 6 == 0)))
    print("P1.7.b cousin pairs: %d, patterns %s; (3,7) classes %s%s; beyond (3,7): %d pairs, same-class %d, p = 1 mod 6 for %d, p = 3 mod 6 for %d"
          % (len(co), pat(co), cl[3], cl[7], len(co5), len(co_same), sum(1 for p, q in co5 if p % 6 == 1), sum(1 for p, q in co5 if p % 6 == 3)))
    print("P1.7.b sexy pairs: %d, patterns %s; same-class %d" % (len(sx), pat(sx), len(sx_same)))
    print("P1.7.b Sophie Germain pairs (p, 2p+1 < %d): %d; p >= 5: %d, safe prime = 11 mod 12 for %d, safe prime bright for %d; safe prime dark exceptions %s"
          % (WINDOW, len(sg), len(sg5), sum(1 for p, q in sg5 if q % 12 == 11), sum(1 for p, q in sg5 if cl[q] == "B"), [(p, q) for p, q in sg if cl[q] != "B"]))
    ok_b = (not tw_mixed and cl[3] == cl[5] == "D" and all(p % 6 == 5 and (p + 1) % 6 == 0 for p, q in tw if p >= 5) and not co_same and all(p % 6 == 1 for p, q in co5) and cl[3] == cl[7] == "D"
            and not sx_same and all(q % 12 == 11 and cl[q] == "B" for p, q in sg5) and [(p, q) for p, q in sg if cl[q] != "B"] == [(2, 5), (3, 7)])
    gate("P1.7", "b", ok_b, "twins never mixed (%d pairs); cousins beyond (3,7) all mixed (%d pairs) with p = 1 mod 6; sexy pairs all mixed (%d pairs); safe primes of Sophie Germain pairs p >= 5 all 11 mod 12 and bright (%d pairs)"
         % (len(tw), len(co5), len(sx), len(sg5)))
    c4 = {p: ("B" if p % 4 == 1 else "D") for p in primes}
    mt4 = [t for t in tw if c4[t[0]] != c4[t[1]]]
    cs4 = [t for t in co5 if c4[t[0]] == c4[t[1]]]
    print("P1.7.c MUTANT classification by p mod 4: mixed twin pairs %d; same-class cousin pairs beyond (3,7) %d" % (len(mt4), len(cs4)))
    gate("P1.7", "c", len(mt4) > 0 and len(cs4) > 0, "mod 4 mutant breaks twin and cousin patterns (mixed twins %d; same-class cousins %d)" % (len(mt4), len(cs4)))
    print("P1.7 RECORD pair counts: twin %d, cousin %d (beyond (3,7): %d), sexy %d, Sophie Germain %d" % (len(tw), len(co), len(co5), len(sx), len(sg)))

    # ===================================================== SUMMARY ==================================================
    print("=" * 110)
    print("SUMMARY")
    bad = 0
    for nd in NODES:
        gl = RES.get(nd, [])
        ok = bool(gl) and all(o for g, o in gl)
        bad += 0 if ok else 1
        print("NODE %s %s gates %s" % (nd, "PASS" if ok else "FAIL", " ".join("%s:%s" % (g, "ok" if o else "FAIL") for g, o in gl)))
    print("NODES FAIL = %d of %d" % (bad, len(NODES)))
    print("DONE")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
