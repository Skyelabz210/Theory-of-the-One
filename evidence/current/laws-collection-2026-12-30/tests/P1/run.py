"""P1 run.py: dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, the lane footprints.
Registered preregistration: tests/P1/prereg.md (unchanged). Run kind: offline exact-integer batch (NOT a CRAM run).
Python integers and Fractions only; no floats, no random module, no Fermat inverse (only pow(a, -1, m)), no reconstruction, no stored K,
no X += step accumulation (S_n is evaluated by its formula at each n). One process. Every sweep is exhaustive over its printed window.
"""
import csv, os, sys, time
from fractions import Fraction
from itertools import combinations
from math import gcd, lcm, prod

sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt

T0 = time.monotonic_ns()
REPO = "/home/user/Theory-of-the-One"
D9CSV = REPO + "/evidence/current/open-nodes-2026-12-26/d9-codex-numbers/D9_star_check.csv"
S6 = [2, 3, 5, 7, 11, 13]
M = 30030
OUT = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    sys.stdout.flush()


def fmt(n):
    return "{:,}".format(n)


def secs():
    return (time.monotonic_ns() - T0) // 10 ** 9


def S(n):
    return 6 * n * (n - 1) + 1


def H(n):
    return 3 * n * (n - 1) + 1


def C12(p):
    return p % 12 in (1, 11)


def factor(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


class Node:
    def __init__(self, nid, title):
        self.nid, self.title, self.gates, self.summary = nid, title, [], ""
        P("")
        P("=" * 8, nid, title, "=" * 8)

    def gate(self, name, ok, text):
        self.gates.append((name, bool(ok)))
        P("  %s %s: %s" % ("ok  " if ok else "FAIL", name, text))

    def done(self, summary):
        bad = [g for g, ok in self.gates if not ok]
        st = "PASS" if not bad else "FAIL"
        self.summary = summary
        OUT.append((self.nid, st, summary, bad))
        P("RESULT %s %s | %s%s" % (self.nid, st, summary, ("" if not bad else " | failing gates: %s" % bad)))
        P("  (node %s done; run time so far %d s)" % (self.nid, secs()))


P("P1 run: dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, the lane footprints.")
P("Run kind: offline exact-integer batch (NOT a CRAM run: the script loads no S6 lane state, no sister and no K through the contract module; it is arithmetic over residues, primes and characters).")
P("Exactness: Python integers and Fractions only; no floats, no random module, no Fermat inverse; one process; every sweep exhaustive over its printed window.")

# ------------------------------------------------------------------------------------------------ FRICTION exhibits (listed before the run in the prereg)
P("")
P("##### Source slips declared before the run (FRICTION), each exhibited by computation #####")
P("  F1 star numbers 6n(n-1)+1, n = 1..8: %s ; centered hexagonal 3n(n-1)+1, n = 1..8: %s (the brief's name 'centered hexagonal' belongs to the second list; the register's formula is used)" % ([S(n) for n in range(1, 9)], [H(n) for n in range(1, 9)]))
P("  F2 2730 = 11*%d + %d, so 2730 = %d (mod 11), not -1; pow(2730, -1, 11) = %d; the slip form k = (r - s) mod 11 is run as mutant k1 in P1.3c" % (2730 // 11, 2730 % 11, 2730 % 11, pow(2730, -1, 11)))
P("  F3 2 mod 12 = %d and 3 mod 12 = %d (neither is +-5 = 5 or 7 mod 12); both are dark by S1 (S_n = 1 mod 12)" % (2 % 12, 3 % 12))
P("  F4 D9_star_check.csv header columns 6 and 7 are read by position (column 6 holds the least n, column 7 holds yes/no); checked in P1.1 (ii)")
P("  F5 two role vocabularies (register lattice table: 2 parking, 3, 5, 7 guts, 11 shadow, 13 boundary; directive tiers fabric {2,3}, measurement {5,7,11}, boundary {13}, parking {2,5}); no gate depends on a label; P1.7 crosses each grouping")
P("  F6 Prop 5.2 'p = 3 (mod 6)' for cousin pairs beyond (3,7): checked in P1.7 b")

# ------------------------------------------------------------------------------------------------ P1.1
nd = Node("P1.1", "Dark/bright classification of every prime p < 200,000 by the full period n in [0, p)")
LIM = 200000
PR = nt.primes_upto(LIM - 1)
pset = set(PR)
pi = {x: sum(1 for p in PR if p < x) for x in (1000, 10000, 100000, 200000)}
ref = {1000: 168, 10000: 1229, 100000: 9592, 200000: 17984}
nd.gate("a1 sieve pi(x)", pi == ref, "pi(10^3, 10^4, 10^5, 2x10^5) = %s (reference %s)" % ([pi[k] for k in sorted(pi)], [ref[k] for k in sorted(ref)]))


def isprime_td(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


td_bad = [n for n in range(3000) if isprime_td(n) != (n in pset)]
nd.gate("a2 sieve vs trial division below 3,000", not td_bad, "disagreements %d" % len(td_bad))
first = [S(n) for n in range(1, 9)]
nd.gate("a3 first terms", first == [1, 13, 37, 73, 121, 181, 253, 337], "S_1..S_8 = %s (register 1, 13, 37, 73, 121, 181, 253, 337)" % first)
idbad = sum(1 for n in range(1, 3001) if S(n) != 12 * ((n - 1) * n // 2) + 1 or 2 * S(n) + 1 != 3 * (2 * n - 1) ** 2)
nd.gate("a4 identities S_n = 12 T_(n-1) + 1 and 2S_n + 1 = 3(2n-1)^2, n = 1..3,000", idbad == 0, "violations %d of 3,000" % idbad)
# the scan
P("  scan: %s primes, each over the full period n in [0, p) (about %s evaluations); started at %d s" % (fmt(len(PR)), fmt(sum(PR)), secs()))
R, I, LEAST = {}, {}, {}
for idx, p in enumerate(PR):
    L = [(6 * n * (n - 1) + 1) % p for n in range(p)]
    R[p] = L.count(0)
    I[p] = len(set(L))
    LEAST[p] = L.index(0) if R[p] else None
    if idx % 4000 == 0:
        P("    progress: %d primes done, p = %d, %d s" % (idx, p, secs()))
P("  scan finished: %s of %s primes covered (100%%), %d s" % (fmt(len(R)), fmt(len(PR)), secs()))
BR = {p: R[p] > 0 for p in PR}
# root formula for bright primes below 2,000
rf_bad, rf_n = 0, 0
for p in PR:
    if p < 5 or p >= 2000 or not C12(p):
        continue
    rf_n += 1
    r = next(t for t in range(p) if (t * t - 12) % p == 0)
    i12 = pow(12, -1, p)
    roots_f = {((6 + r) * i12) % p, ((6 - r) * i12) % p}
    roots_s = {n for n in range(p) if S(n) % p == 0}
    rf_bad += roots_f != roots_s
nd.gate("a5 root formula n = (6 +- r) 12^-1, r^2 = 12 (mod p), vs scan", rf_bad == 0, "bright primes 5..2,000: %d, differing root sets %d" % (rf_n, rf_bad))
exc = [p for p in PR if BR[p] != C12(p)]
nd.gate("b classification scan = C12", not exc, "exceptions %d of %s (first %s)" % (len(exc), fmt(len(PR)), exc[:5]))
small = "S_n mod 2 for n = 0, 1: %s ; S_n mod 3 for n = 0, 1, 2: %s ; R(2) = %d, R(3) = %d" % ([S(n) % 2 for n in range(2)], [S(n) % 3 for n in range(3)], R[2], R[3])
nd.gate("b2 primes 2 and 3 dark", R[2] == 0 and R[3] == 0 and not C12(2) and not C12(3), small)
chi_bad = 0
for p in PR:
    c = nt.kronecker(12, p)
    want = 0 if p in (2, 3) else (1 if BR[p] else -1)
    chi_bad += c != want
    if p in (2, 3) and c != 0:
        chi_bad += 1
jac_bad = sum(1 for p in PR if p >= 5 and (nt.jacobi(3, p) == 1) != BR[p])
nd.gate("c chi(p) = (12/p) and Jacobi (3/p)", chi_bad == 0 and jac_bad == 0, "chi exceptions %d, Jacobi (3/p) exceptions %d (p >= 5: %s primes)" % (chi_bad, jac_bad, fmt(len(PR) - 2)))
st_bad = 0
for p in PR:
    if p >= 5:
        st_bad += not ((R[p] == 2 if BR[p] else R[p] == 0) and I[p] == (p + 1) // 2)
    else:
        st_bad += not (R[p] == 0 and I[p] == 1)
nd.gate("d structure R(p) in {0, 2}, I(p) = (p+1)/2 (p >= 5); R = 0, I = 1 (p = 2, 3)", st_bad == 0, "exceptions %d" % st_bad)


def classcounts(x):
    c = {"p=2": 0, "p=3": 0, 1: 0, 5: 0, 7: 0, 11: 0}
    for p in PR:
        if p >= x:
            break
        if p == 2:
            c["p=2"] += 1
        elif p == 3:
            c["p=3"] += 1
        else:
            c[p % 12] += 1
    return c


ok_e = True
for x in (100000, 200000):
    c = classcounts(x)
    nb = sum(1 for p in PR if p < x and BR[p])
    ndk = sum(1 for p in PR if p < x and not BR[p])
    okx = nb == c[1] + c[11] and ndk == 2 + c[5] + c[7] and nb + ndk == pi[x]
    ok_e &= okx
    P("  e counts p < %s: p=2: %d, p=3: %d, 1 mod 12: %s, 5 mod 12: %s, 7 mod 12: %s, 11 mod 12: %s ; bright %s = n(1)+n(11), dark %s = 2+n(5)+n(7), total %s" % (
        fmt(x), c["p=2"], c["p=3"], fmt(c[1]), fmt(c[5]), fmt(c[7]), fmt(c[11]), fmt(nb), fmt(ndk), fmt(nb + ndk)))
nd.gate("e class counts add up", ok_e, "bright = n(1) + n(11), dark = 2 + n(5) + n(7), sum = window, at 10^5 and 2x10^5")
cc = classcounts(LIM)
m1 = sum(1 for p in PR if (p % 12 == 1) != BR[p])
m2 = sum(1 for p in PR if (p >= 5) != BR[p])
m3 = sum(1 for p in PR if (p % 8 in (1, 7)) != BR[p])
m4 = sum(1 for p in PR if (p % 4 == 1) != BR[p])
m5 = sum(1 for p in PR if (C12(p) or p in (2, 3)) != BR[p])
m6 = sum(1 for p in PR if any(S(n) % p == 0 for n in range(60)) != BR[p])
m6_pred = sum(1 for p in PR if BR[p] and LEAST[p] >= 60)
P3k = [p for p in PR if p < 3000]
m7 = sum(1 for p in P3k if any(H(n) % p == 0 for n in range(p)) != BR[p])
nd.gate("f mutants refused", m1 == cc[11] and m2 == cc[5] + cc[7] and m3 > 0 and m4 > 0 and m5 == 2 and m6 > 0 and m6 == m6_pred and m7 > 0,
        "M1 (1 mod 12) %s (= n(11) %s); M2 (p >= 5) %s (= n(5)+n(7) %s); M3 (+-1 mod 8) %s; M4 (1 mod 4) %s; M5 (+-1 mod 12 or 2, 3) %d; M6 (n < 60) %s (bright primes with least n >= 60: %s); M7 (centered hexagonal, p < 3,000) %d of %d" % (
            fmt(m1), fmt(cc[11]), fmt(m2), fmt(cc[5] + cc[7]), fmt(m3), fmt(m4), m5, fmt(m6), fmt(m6_pred), m7, len(P3k)))
gdiff = 0
for p in PR:
    if p >= 30000:
        break
    gdiff += sum(1 for n in range(1, p + 1) if S(n) % p == 0) != R[p]
nd.gate("g equivalent control n in [1, p] (p < 30,000)", gdiff == 0, "differences %d over %s primes" % (gdiff, fmt(sum(1 for p in PR if p < 30000))))
# stated-number cross-checks
p2k = [p for p in PR if p <= 2000]
p52k = [p for p in p2k if p >= 5]
nb2k = sum(1 for p in p52k if BR[p])
nd2k = sum(1 for p in p52k if not BR[p])
fr = []
P("  (i) register S4 range: primes <= 2,000: %d (stated 303); primes 5..2,000: %d (stated 301): bright %d (stated 146 = 46 + 100), dark %d (stated 155, = +-5 mod 12); exceptions in the range %d" % (
    len(p2k), len(p52k), nb2k, nd2k, sum(1 for p in p2k if BR[p] != C12(p))))
if (len(p2k), len(p52k), nb2k, nd2k) != (303, 301, 146, 155):
    fr.append("register S4/S8 counts differ")
rows = list(csv.reader(open(D9CSV)))
hdr, rows = rows[0], rows[1:]
starix = {S(n): n for n in range(1, 2000)}
d9_le = [r for r in rows if int(r[0]) <= 10000 and int(r[0]) < LIM]
d9_bad = 0
for r in d9_le:
    p = int(r[0])
    cls = "bright(+-1)" if BR[p] else "dark(+-5)"
    least = str(LEAST[p]) if LEAST[p] is not None else ""
    yes = "yes" if BR[p] else "no"
    si = str(starix[p]) if p in starix else ""
    d9_bad += (r[2] != cls) or (r[5] != least) or (r[6] != yes) or (r[4] != si) or (int(r[1]) != p % 12)
d9_gt = [r for r in rows if int(r[0]) > 10000]
gt_bad, gt_in, gt_out = 0, 0, 0
for r in d9_gt:
    p = int(r[0])
    want = ("bright(+-1)" if (BR[p] if p < LIM else (C12(p) and nt.kronecker(12, p) == 1)) else "dark(+-5)")
    gt_bad += r[2] != want
    if p < LIM:
        gt_in += 1
    else:
        gt_out += 1
nb9 = sum(1 for r in d9_le if r[2].startswith("bright"))
P("  (ii) D9_star_check.csv: %d rows with p <= 10,000 (stated 299): bright %d (stated 157), dark %d (stated 142); rows whose class, mod 12, least n (column 6), yes/no (column 7) or star index differ from the recomputation: %d" % (
    len(d9_le), nb9, len(d9_le) - nb9, d9_bad))
P("       rows with p > 10,000: %d (class only): %d inside the scan window, %d outside (compared with C12 and chi); class differences %d" % (len(d9_gt), gt_in, gt_out, gt_bad))
if (len(d9_le), nb9, d9_bad, gt_bad) != (299, 157, 0, 0):
    fr.append("D9 csv rows differ")
# recorded
P("  recorded: cumulative counts and bright share (exact)")
for x in (100, 1000, 10000, 100000, 200000):
    nb = sum(1 for p in PR if p < x and BR[p])
    tot = pi[x] if x in pi else sum(1 for p in PR if p < x)
    P("    x = %s: primes %s, bright %s, dark %s, bright share %s" % (fmt(x), fmt(tot), fmt(nb), fmt(tot - nb), nt.frac_str(Fraction(nb, tot))))
b20 = [(p, LEAST[p]) for p in PR if BR[p]][:20]
P("  recorded: least(p) for the first 20 bright primes: %s" % b20)
nd.done("%s primes p < 200,000 scanned over the full period: 0 exceptions to C12 (%d), chi (%d), Jacobi (%d), structure (%d); bright %s, dark %s; M1 %s = n(11), M2 %s = n(5)+n(7), M5 %d, M6 %s, M7 %d; n in [1, p] control 0 differences; S4 range 303 / 301 / %d bright / %d dark; D9 rows <= 10,000: %d, bright %d, %d differences" % (
    fmt(len(PR)), len(exc), chi_bad, jac_bad, st_bad, fmt(sum(BR.values())), fmt(len(PR) - sum(BR.values())), fmt(m1), fmt(m2), m5, fmt(m6), m7, nb2k, nd2k, len(d9_le), nb9, d9_bad))

# ------------------------------------------------------------------------------------------------ P1.2
nd = Node("P1.2", "gcd(S_n, 210) = 1 for every n, residues of S_n mod 2, 3, 5, 7")
viol = sum(1 for n in range(210) if gcd(S(n), 210) != 1)
per = sum(1 for n in range(-1000, 1001) if S(n) % 210 != S(n % 210) % 210)
nd.gate("a gcd over the full period n in [0, 210), periodicity on [-1000, 1000]", viol == 0 and per == 0, "violations %d of 210 ; periodicity mismatches %d of 2,001" % (viol, per))
rs = {p: sorted({S(n) % p for n in range(p)}) for p in S6}
img210 = {S(n) % 210 for n in range(210)}
want = {2: [1], 3: [1], 5: [1, 2, 3], 7: [1, 2, 3, 6]}
ok_b = all(rs[p] == want[p] for p in want) and all(0 not in rs[p] for p in (2, 3, 5, 7)) and len(img210) == 12 and all(gcd(v, 210) == 1 for v in img210)
nd.gate("b residue sets", ok_b, "mod 2 %s, mod 3 %s, mod 5 %s, mod 7 %s (sizes %s); mod 11 %s, mod 13 %s; S_n mod 210 takes %d distinct values, all among the 48 units" % (
    rs[2], rs[3], rs[5], rs[7], [len(rs[p]) for p in (2, 3, 5, 7)], rs[11], rs[13], len(img210)))
c1 = sum(1 for n in range(1, 37) if S(n) % 12 != 1)
c2 = sum(1 for n in range(1, 37) if S(n) % 36 not in (1, 13) or ((S(n) % 36 == 13) != (n % 3 == 2)))
c3 = sum(1 for n in range(-1000, 1001) if 2 * S(n) + 1 != 3 * (2 * n - 1) ** 2 or 6 * S(n) != (6 * n - 3) ** 2 - 3)
nd.gate("c S1 and S2", c1 == 0 and c2 == 0 and c3 == 0, "S_n mod 12 != 1: %d of 36; S_n mod 36 rule violations: %d of 36; S2 identity violations: %d of 2,001" % (c1, c2, c3))
mut = {"T_n = 6n(n-1)": lambda n: 6 * n * (n - 1), "U_n = 6n(n-1)+5": lambda n: 6 * n * (n - 1) + 5, "V_n = S_n+6": lambda n: S(n) + 6, "H_n = 3n(n-1)+1": H}
mv = {k: sum(1 for n in range(210) if gcd(f(n), 210) != 1) for k, f in mut.items()}
nd.gate("d mutants refused", all(v > 0 for v in mv.values()) and mv["T_n = 6n(n-1)"] == 210, "violations of 210: %s" % mv)
nd.done("gcd(S_n, 210) = 1 on all 210 classes (0 violations, 0 periodicity mismatches); residues mod 2 {1}, 3 {1}, 5 {1,2,3}, 7 {1,2,3,6}; 12 values mod 210; mutants T %d, U %d, V %d, H %d of 210" % (
    mv["T_n = 6n(n-1)"], mv["U_n = 6n(n-1)+5"], mv["V_n = S_n+6"], mv["H_n = 3n(n-1)+1"]))

# ------------------------------------------------------------------------------------------------ P1.3
nd = Node("P1.3", "Lanes 11 and 13: root classes, multiplicity, the 2,730 x 11 foliation")
r11 = sorted(n for n in range(11) if S(n) % 11 == 0)
r13 = sorted(n for n in range(13) if S(n) % 13 == 0)
ok_a = (r11 == [5, 7] and r13 == [2, 12] and rs[11] == [0, 1, 2, 4, 5, 7] and rs[13] == [0, 1, 4, 6, 8, 11, 12] and S(5) == 121 == 11 ** 2 and S(2) == 13
        and not any(BR[p] for p in (2, 3, 5, 7)) and LEAST[11] == 5 and LEAST[13] == 2)
nd.gate("a roots and residues", ok_a, "roots mod 11 %s, mod 13 %s; residues mod 11 %s (%d of 11), mod 13 %s (%d of 13); S_5 = %d = 11^2; S_2 = %d; bright primes below 11: %s; least(11) = %d, least(13) = %d" % (
    r11, r13, rs[11], len(rs[11]), rs[13], len(rs[13]), S(5), S(2), [p for p in (2, 3, 5, 7) if BR[p]], LEAST[11], LEAST[13]))
ok_b = True
for p in (11, 13):
    mult = {}
    for n in range(p):
        mult.setdefault(S(n) % p, []).append(n)
    c = (p - 1) // 2
    h = pow(2, -1, p)
    okp = mult[c] == [h] and all(len(v) == 2 for k, v in mult.items() if k != c) and sorted(mult[0]) == sorted({mult[0][0], (1 - mult[0][0]) % p})
    ok_b &= okp
    P("  p = %d: preimages per attained residue %s ; c = (p-1)/2 = %d has the single preimage %s (1/2 mod p = %d); residue 0 has %s = {n, 1-n}" % (
        p, {k: len(v) for k, v in sorted(mult.items())}, c, mult[c], h, mult[0]))
c11 = sum(1 for n in range(M) if S(n) % 11 == 0)
c13 = sum(1 for n in range(M) if S(n) % 13 == 0)
c143 = sum(1 for n in range(M) if S(n) % 143 == 0)
ok_b &= (c11, c13, c143) == (5460, 4620, 840)
nd.gate("b multiplicity", ok_b, "over n in [0, 30,030): #{11 | S_n} = %s, #{13 | S_n} = %s, #{143 | S_n} = %s (stated 5,460, 4,620, 840)" % (fmt(c11), fmt(c13), fmt(c143)))
inv = pow(2730, -1, 11)
kb = sum(1 for x in range(M) if 6 * ((x % 11) - (x % 2730)) % 11 != x // 2730)
k1 = sum(1 for x in range(M) if ((x % 2730) - (x % 11)) % 11 != x // 2730)
k2 = sum(1 for x in range(M) if 6 * ((x % 2730) - (x % 11)) % 11 != x // 2730)
k3 = sum(1 for x in range(M) if 2 * ((x % 11) - (x % 2730)) % 11 != x // 2730)
nd.gate("c foliation k = 6(s - r) mod 11 = floor(x/2730)", inv == 6 and kb == 0 and k1 == 27300 and k2 > 0 and k3 > 0,
        "pow(2730, -1, 11) = %d; mismatches %d of 30,030; MUTANT k1 (r - s) mod 11 (slip F2) %s, k2 6(r - s) %s, k3 2(s - r) %s" % (inv, kb, fmt(k1), fmt(k2), fmt(k3)))
V = sorted({S(n) % M for n in range(M)})
cells = {(v % 2730, 6 * ((v % 11) - (v % 2730)) % 11) for v in V}
byr = {}
for v in V:
    byr.setdefault(v % 2730, set()).add(6 * ((v % 11) - (v % 2730)) % 11)
A = {6 * t % 11 for t in rs[11]}
trans_ok = all(ks == {(a - 6 * r) % 11 for a in A} for r, ks in byr.items())
z11 = [v for v in V if v % 11 == 0]
ok_d = len(V) == 504 and len(cells) == 504 and len(byr) == 84 and all(len(k) == 6 for k in byr.values()) and A == {0, 1, 2, 6, 8, 9} and trans_ok and len(z11) == 84
nd.gate("d image of the lattice in the foliation", ok_d, "distinct values %d (predicted 504 = 1*1*3*4*6*7); distinct cells (r, k) %d; distinct shell residues r %d (predicted 84), cells per r %s; A = 6 x residues mod 11 = %s; translate rule holds for every r: %s; values with S_n = 0 (mod 11): %d" % (
    len(V), len(cells), len(byr), sorted({len(k) for k in byr.values()}), sorted(A), trans_ok, len(z11)))
mut_e = ({5, 6} != set(r11)) and ({2, 11} != set(r13)) and ([0, 1, 2, 4, 5, 8] != rs[11]) and ([n for n in range(11) if H(n) % 11 == 0] != r11)
nd.gate("e mutants refused", mut_e, "claimed {5,6} vs %s, {2,11} vs %s, altered set [0,1,2,4,5,8] vs %s, H_n roots mod 11 %s vs %s" % (
    r11, r13, rs[11], [n for n in range(11) if H(n) % 11 == 0], r11))
sheet_counts = [sum(1 for v in V if (v // 2730) == k) for k in range(11)]
z_sheets = [sum(1 for v in z11 if v // 2730 == k) for k in range(11)]
occ = sorted(k for k in range(11) if z_sheets[k])
SD11 = {0, 1, 3, 4, 5, 9}
P("  recorded: the 504 values per sheet k = 0..10: %s" % sheet_counts)
P("  recorded: the 84 values with S_n = 0 (mod 11) per sheet: %s ; occupied sheets %s (all 11: %s)" % (z_sheets, occ, len(occ) == 11))
P("  recorded: occupied sheets in SD-11 = {0,1,3,4,5,9} (squares mod 11): %s ; split: residues {1,3,4,5,9} %s, non-residues {2,6,7,8,10} %s, 0: %s" % (
    sorted(set(occ) & SD11), sorted(set(occ) & {1, 3, 4, 5, 9}), sorted(set(occ) & {2, 6, 7, 8, 10}), 0 in occ))
nd.done("roots mod 11 {5,7}, mod 13 {2,12}; images 6 of 11 and 7 of 13; single preimage at (p-1)/2; counts 5,460 / 4,620 / 840 on [0, 30,030); k = 6(s - r) mod 11 = floor(x/2730) on 30,030 of 30,030, slip k1 wrong on %s; 504 values in 504 cells over 84 shell residues, 6 sheets each; zero-mod-11 values on sheets %s" % (fmt(k1), occ))

# ------------------------------------------------------------------------------------------------ P1.4
nd = Node("P1.4", "M = 210 x 143, the exhaustive CRT bijection, coprime splits of the dark tray")
dark6 = [p for p in S6 if not BR[p]]
bright6 = [p for p in S6 if BR[p]]
nd.gate("a dark and bright lanes", dark6 == [2, 3, 5, 7] and bright6 == [11, 13] and prod(dark6) * prod(bright6) == M and gcd(prod(dark6), prod(bright6)) == 1,
        "dark lanes %s product %d; bright lanes %s product %d; product %d; gcd %d" % (dark6, prod(dark6), bright6, prod(bright6), prod(dark6) * prod(bright6), gcd(prod(dark6), prod(bright6))))
pairs = {(x % 210, x % 143) for x in range(M)}
lane_bad = sum(1 for x in range(M) for p in S6 if ((x % 210) % p if p in (2, 3, 5, 7) else (x % 143) % p) != x % p)
nd.gate("b bijection and own-tray lane reads", len(pairs) == M and lane_bad == 0, "distinct (x mod 210, x mod 143): %s of 30,030 cells; lane reads differing %d of %s" % (fmt(len(pairs)), lane_bad, fmt(6 * M)))
ordf = [(a, 210 // a) for a in range(1, 211) if 210 % a == 0 and gcd(a, 210 // a) == 1]
nontriv = [f for f in ordf if 1 < f[0] < 210]
unord = sorted({tuple(sorted(f)) for f in nontriv})
t13 = [u for u in unord if len(factor(u[0])) == 1 or len(factor(u[1])) == 1]
t22 = [u for u in unord if u not in t13]
tri_ok = all(len({(x % a, x % b, x % 143) for x in range(M)}) == M for a, b in unord)
nd.gate("c splits of 210", len(ordf) == 16 and len(nontriv) == 14 and len(unord) == 7 and len(t13) == 4 and len(t22) == 3 and tri_ok,
        "ordered %d, nontrivial %d, unordered %d: type 1+3 %s, type 2+2 %s; every tri-tray (a, b, 143) has 30,030 distinct triples: %s" % (len(ordf), len(nontriv), len(unord), t13, t22, tri_ok))


def matchings(xs):
    if not xs:
        yield []
        return
    a = xs[0]
    for i in range(1, len(xs)):
        rest = xs[1:i] + xs[i + 1:]
        for m in matchings(rest):
            yield [(a, xs[i])] + m


mts = list(matchings(S6))
pure = [m for m in mts if all(BR[a] == BR[b] for a, b in m)]
puretr = sorted(tuple(sorted(a * b for a, b in m)) for m in pure)


def free(t):
    return all(gcd(S(n), t) == 1 for n in range(t))


hit143 = sum(1 for n in range(143) if gcd(S(n), 143) > 1)
pure_ok = all(sum(free(a * b) for a, b in m) == 2 for m in pure)
mixed = [m for m in mts if m not in pure]
mixed_ok = all(sum(free(a * b) for a, b in m) == 1 for m in mixed)
nd.gate("d perfect matchings", len(mts) == 15 and len(pure) == 3 and puretr == sorted([(6, 35, 143), (10, 21, 143), (14, 15, 143)]) and (6, 35, 143) in puretr and (10, 21, 143) in puretr and pure_ok and hit143 == 44 and mixed_ok,
        "matchings %d, pure %d: %s; pure ones have 2 free trays: %s; classes n mod 143 meeting a zero divisor %d of 143 (%s); mixed %d, each with exactly 1 free tray: %s" % (
            len(mts), len(pure), puretr, pure_ok, hit143, nt.frac_str(Fraction(hit143, 143)), len(mixed), mixed_ok))


def internal(n):
    return all(q in S6 for q in factor(n))


for tr in puretr:
    P("  e successors of %s: +1 -> %s ; -1 -> %s" % (tr, [(t + 1, factor(t + 1), "internal" if internal(t + 1) else "external") for t in tr],
                                                 [(t - 1, factor(t - 1), "internal" if internal(t - 1) else "external") for t in tr]))
e_ok = (all(internal(t + 1) and all(q in (2, 3, 7) for q in factor(t + 1)) for t in (6, 35, 143)) and internal(5) and factor(34) == [2, 17] and factor(142) == [2, 71]
        and 71 in pset and 73 in pset and 2 * M + 1 == 60061 == 17 * 3533)
nd.gate("e successors of {6,35,143}", e_ok, "+1: 7, 36 = 2^2*3^2, 144 = 2^4*3^2 internal over {2,3,7}; -1: 5 internal, 34 = 2*17, 142 = 2*71 external; 71, 73 twin primes; 60,061 = 2M+1 = 17*3,533: %s" % e_ok)
mt = {"{4,6,10}": (4, 6, 10), "{6,10,143}": (6, 10, 143), "{10,14,143}": (10, 14, 143), "{6,15,143}": (6, 15, 143)}
mc = {k: len({tuple(x % m for m in v) for x in range(M)}) for k, v in mt.items()}
Hb = {p: any(H(n) % p == 0 for n in range(p)) for p in S6}
hpure = sum(1 for tr in ((6, 35, 143), (10, 21, 143)) if all(len({Hb[q] for q in factor(t)}) == 1 for t in tr))
nd.gate("f mutants refused", mc == {"{4,6,10}": 60, "{6,10,143}": 4290, "{10,14,143}": 10010, "{6,15,143}": 4290} and hpure == 0,
        "distinct tuples %s (all < 30,030); H_n bright lanes %s; owner trays pure under H_n: %d of 2" % (mc, [p for p in S6 if Hb[p]], hpure))
pairs2 = len({(S(n) % 210, S(n) % 143) for n in range(M)})
P("  recorded: 2,730 = 210 x 13 = %d; distinct pairs (S_n mod 210, S_n mod 143) over n in [0, 30,030): %d (prediction 504 = 12 x 42)" % (210 * 13, pairs2))
nd.done("dark lanes {2,3,5,7} = 210, bright {11,13} = 143; 30,030 distinct (mod 210, mod 143) pairs; 16 / 14 / 7 splits (4 + 3); 3 pure matchings of 15 = {6,35,143}, {10,21,143}, {14,15,143}; 44 of 143 classes hit; mutant tuples 60, 4,290, 10,010, 4,290; %d lattice pairs" % pairs2)

# ------------------------------------------------------------------------------------------------ P1.5
nd = Node("P1.5", "The primes 17..97 and the named outer primes")
tbl = [p for p in PR if 17 <= p <= 97]
agree = all(BR[p] == C12(p) == (nt.kronecker(12, p) == 1) for p in tbl)
bl = [p for p in tbl if BR[p]]
dl = [p for p in tbl if not BR[p]]
nd.gate("a classes", len(tbl) == 19 and agree and bl == [23, 37, 47, 59, 61, 71, 73, 83, 97] and dl == [17, 19, 29, 31, 41, 43, 53, 67, 79, 89], "%d primes; scan = C12 = chi: %s; bright %s; dark %s" % (len(tbl), agree, bl, dl))
after = [p for p in PR if p > 13]
fb = [p for p in after if BR[p]][:4]
fd = [p for p in after if not BR[p]][:6]
wit_ok = all(S(LEAST[p]) % p == 0 and all(S(n) % p for n in range(1, LEAST[p])) for p in bl)
for p in tbl:
    P("  p = %2d, p mod 12 = %2d, %s, least n %s, witness %s" % (p, p % 12, "bright" if BR[p] else "dark  ", LEAST[p], ("S_%d = %d = %s" % (LEAST[p], S(LEAST[p]), "*".join(map(str, factor(S(LEAST[p])))))) if BR[p] else "-"))
nd.gate("b statements of the brief", fb == [23, 37, 47, 59] and fd == [17, 19, 29, 31, 41, 43] and not BR[17] and not BR[19] and BR[23] and 23 % 12 == 11 and S(7) == 253 == 11 * 23 and S(3) == 37 and S(4) == 73 and wit_ok,
        "first four bright after 13 %s; first six dark %s; 17 dark %s, 19 dark %s, 23 bright %s (23 mod 12 = %d); S_7 = %d = 11*23; S_3 = %d; S_4 = %d; least n minimal with witness for every bright prime: %s" % (
            fb, fd, not BR[17], not BR[19], BR[23], 23 % 12, S(7), S(3), S(4), wit_ok))
c4 = sum(1 for p in tbl if (p % 4 == 1) != BR[p])
c6 = sum(1 for p in tbl if (p % 6 == 1) != BR[p])
nd.gate("c mutants refused", c4 > 0 and c6 > 0, "mod 4 discrepancies %d of 19; mod 6 discrepancies %d of 19" % (c4, c6))
P("  recorded: first 20 bright after 13: %s" % [p for p in after if BR[p]][:20])
P("  recorded: first 20 dark after 13: %s" % [p for p in after if not BR[p]][:20])
nd.done("19 primes 17..97: 9 bright %s, 10 dark %s; 17 and 19 dark, 23 bright (least n %d, S_7 = 253 = 11*23); mutants mod 4 %d, mod 6 %d" % (bl, dl, LEAST[23], c4, c6))

# ------------------------------------------------------------------------------------------------ P1.6
nd = Node("P1.6", "Law X3 (840) and the dark primes up to 13")
L4 = lcm(24, 60, 120, 168)
L3 = lcm(24, 120, 168)
p840 = sorted(set(factor(L4)))
dk13 = [p for p in S6 if not BR[p]]
nd.gate("a lcm and the dark set", L4 == 840 == 2 ** 3 * 3 * 5 * 7 and L3 == 840 and p840 == [2, 3, 5, 7] == dk13 and [p for p in S6 if 840 % p] == [11, 13] == [p for p in S6 if BR[p]],
        "lcm(24,60,120,168) = %d, lcm(24,120,168) = %d; primes dividing 840 %s; scan-dark primes <= 13 %s; primes <= 13 not dividing 840 %s" % (L4, L3, p840, dk13, [p for p in S6 if 840 % p]))
chis = [nt.kronecker(12, p) for p in S6]
nd.gate("b chi on S6", chis == [0, 0, -1, -1, 1, 1], "chi(2, 3, 5, 7, 11, 13) = %s" % chis)
m_a = sorted(set(factor(lcm(24, 60, 120))))
m_b = sorted(set(factor(lcm(24, 168))))
nd.gate("c mutants refused", lcm(24, 60, 120) == 120 and m_a != dk13 and m_b != dk13, "lcm(24,60,120) = %d primes %s; lcm(24,168) = %d primes %s; both differ from %s" % (lcm(24, 60, 120), m_a, lcm(24, 168), m_b, dk13))
nd.done("840 = 2^3*3*5*7, primes {2,3,5,7} = the scan-dark lanes; chi on S6 = %s; mutants 120 {2,3,5} and 168 {2,3,7} differ" % chis)

# ------------------------------------------------------------------------------------------------ P1.7
nd = Node("P1.7", "Dark/bright against the owner's groupings of S6 and the pair families")
groups = [("fabric", [2, 3]), ("measurement", [5, 7, 11]), ("boundary", [13]), ("transport core", [3, 7, 11, 13]), ("parking", [2, 5]),
          ("Ramanujan", [5, 7, 11]), ("guts", [3, 5, 7]), ("B8 extension", [17, 19]), ("rim", [23]), ("star-number primes", [37, 73])]
exp = [(2, 0), (2, 1), (0, 1), (2, 2), (2, 0), (2, 1), (3, 0), (2, 0), (0, 1), (0, 2)]
got = [(sum(1 for p in g if not BR[p]), sum(1 for p in g if BR[p])) for _, g in groups]
gotc = [(sum(1 for p in g if not C12(p)), sum(1 for p in g if C12(p))) for _, g in groups]
nd.gate("a grouping counts (dark, bright)", got == exp == gotc, "scan %s ; C12 %s ; stated %s" % (got, gotc, exp))


def pat(a, b):
    return ("B" if BR[a] else "D") + ("B" if BR[b] else "D")


fam = {}
twins = [(p, p + 2) for p in PR if p + 2 < LIM and (p + 2) in pset]
cous = [(p, p + 4) for p in PR if p + 4 < LIM and (p + 4) in pset]
sexy = [(p, p + 6) for p in PR if p + 6 < LIM and (p + 6) in pset]
sg = [(p, 2 * p + 1) for p in PR if 2 * p + 1 < LIM and (2 * p + 1) in pset]
tw_mixed = sum(1 for a, b in twins if BR[a] != BR[b])
tw_form = all(a % 6 == 5 for a, b in twins if a > 3)
co_b = [(a, b) for a, b in cous if a > 3]
co_mixed = all(BR[a] != BR[b] for a, b in co_b)
co_1 = all(a % 6 == 1 for a, b in co_b)
co_3 = sum(1 for a, b in co_b if a % 6 == 3)
se_mixed = all(BR[a] != BR[b] for a, b in sexy if a >= 5)
sg_bright = all(b % 12 == 11 and BR[b] for a, b in sg if a >= 5)
sg_exc = [(a, b) for a, b in sg if not BR[b]]
nd.gate("b pair families", tw_mixed == 0 and tw_form and co_mixed and co_1 and co_3 == 0 and se_mixed and sg_bright and sg_exc == [(2, 5), (3, 7)],
        "twin pairs %s, mixed %d, p = 5 mod 6 beyond (3,5): %s; cousin pairs beyond (3,7) %s, all mixed %s, p = 1 mod 6 for all %s, p = 3 mod 6 for %d (F6); sexy pairs p >= 5 all mixed %s; Sophie Germain p >= 5: safe prime 11 mod 12 and bright %s; dark safe primes %s" % (
            fmt(len(twins)), tw_mixed, tw_form, fmt(len(co_b)), co_mixed, co_1, co_3, se_mixed, sg_bright, sg_exc))
B4 = {p: p % 4 == 1 for p in PR}
m4tw = sum(1 for a, b in twins if B4[a] != B4[b])
m4co = sum(1 for a, b in co_b if B4[a] == B4[b])
nd.gate("c mutant mod 4 refused", m4tw > 0 and m4co > 0, "mixed twin pairs under mod 4: %s; same-class cousin pairs under mod 4: %s" % (fmt(m4tw), fmt(m4co)))
for name, prs in (("twin", twins), ("cousin", cous), ("sexy", sexy), ("Sophie Germain", sg)):
    c = {}
    for a, b in prs:
        c[pat(a, b)] = c.get(pat(a, b), 0) + 1
    P("  recorded: %s pairs %s, patterns (lower first; D dark, B bright) %s" % (name, fmt(len(prs)), dict(sorted(c.items()))))
nd.done("grouping counts %s equal C12; twins %s none mixed; cousins beyond (3,7) %s all mixed, p = 1 mod 6 for all, 3 mod 6 for %d; sexy all mixed; SG exceptions %s" % (got, fmt(len(twins)), fmt(len(co_b)), co_3, sg_exc))

# ------------------------------------------------------------------------------------------------ summary
P("")
P("##### SUMMARY (one line per node) #####")
for nid, st, summ, bad in OUT:
    P("NODE %s %s | %s" % (nid, st, summ))
npass = sum(1 for o in OUT if o[1] == "PASS")
P("TOTAL nodes %d: PASS %d, FAIL %d ; run time %d s" % (len(OUT), npass, len(OUT) - npass, secs()))
sys.exit(0 if npass == len(OUT) else 1)
