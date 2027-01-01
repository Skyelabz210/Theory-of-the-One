"""N5b run.py -- offline exact-integer batch (not a CRAM run). Rebuilds of N5.1c (T05 / T32 counts) and N5.5b (E-X4 replay check); see prereg.md.
Exact integers only; one process; integer LCG; inverses by pow(m, -1, a) (extended Euclid)."""
from math import gcd
import sys, time
T0 = time.monotonic_ns()
V = []
def node(n, ok, msg):
    V.append((n, ok)); print("RESULT %s %s | %s" % (n, "PASS" if ok else "FAIL", msg)); sys.stdout.flush()
def lcm(a, b): return a // gcd(a, b) * b
def least_prime(n):
    p = 2
    while n % p: p += 1
    return p
print("N5b: offline exact-integer batch (not a CRAM run); no contract preflight. Rebuilds, first run before this prereg (disclosed in prereg.md).")
P14 = [(30030, 242), (30030, 260), (30030, 365), (30030, 584), (30030, 819), (30030, 11960), (30030, 34), (30030, 391), (77, 143), (36, 37), (36, 73),
       (60, 45), (12, 18), (8, 12)]
# N5b.1
tot = sum(lcm(M, A) for M, A in P14); refused = kbad = kmut = 0
for M, A in P14:
    d = gcd(M, A); m = M // d; a = A // d; mi = pow(m, -1, a) if a > 1 else 0
    for X in range(lcm(M, A)):
        r = X % M; s = X % A
        if (s - r) % d: refused += 1
        if a > 1:
            q = (s - r) // d
            kt = (X // M) % a
            if (q * mi) % a != kt: kbad += 1
            if (q * (-mi)) % a != kt: kmut += 1
print("N5b.1 pairs %d ; lcms %s ; checks %d (stated 26,461,631) ; authentic refused %d ; K wrong %d ; MUTANT sign-flipped inverse wrong on %d" % (
    len(P14), [lcm(M, A) for M, A in P14], tot, refused, kbad, kmut))
node("N5b.1", tot == 26461631 and refused == 0 and kbad == 0 and kmut > 0, "checks %d, refused %d, K wrong %d, mutant wrong %d" % (tot, refused, kbad, kmut))
# N5b.2
inauth = rej = 0; mut_adm = 0; ctl_pairs = 0; ctl_bad = 0
for M, A in P14:
    d = gcd(M, A)
    grid = [(r, s) for r in range(0, M, max(1, M // 97)) for s in range(0, A, max(1, A // 89))]
    dm = d // least_prime(d) if d > 1 else 1
    for r, s in grid:
        if r % d != s % d:
            inauth += 1
            if (r - s) % d != 0: rej += 1
            if d > 1 and (r - s) % dm == 0: mut_adm += 1
    if lcm(M, A) <= 2000000:
        ctl_pairs += 1
        real = {(X % M, X % A) for X in range(lcm(M, A))}
        for r, s in grid:
            if ((r, s) in real) != ((r - s) % d == 0): ctl_bad += 1
print("N5b.2 inauthentic grid pairs %d (stated 67,995) ; refused by the lock %d ; realised-vs-lock control on %d pairs: %d disagreements ; MUTANT lock d/q admits %d inauthentic" % (
    inauth, rej, ctl_pairs, ctl_bad, mut_adm))
node("N5b.2", inauth == 67995 and rej == inauth and ctl_bad == 0 and mut_adm > 0, "inauthentic %d, refused %d, control disagreements %d on %d pairs, mutant admits %d" % (inauth, rej, ctl_bad, ctl_pairs, mut_adm))
# N5b.3
M = 30030; S6 = (2, 3, 5, 7, 11, 13); SIS = (260, 365, 584, 11960, 73, 77, 143, 242, 819, 385)
res = []
lane_bad = 0; mut_miss = 0
for name, Xs in (("stride 7", range(0, M, 7)), ("first 4290", range(4290))):
    n = lc = lm = um = uc = 0
    for A in SIS:
        g = gcd(M, A); g2 = gcd(g, 2)
        for X in Xs:
            s = X % A; r0 = X % M
            for p in S6:
                for t in range(1, p):
                    r = (X + t * (M // p)) % M; n += 1
                    if name == "stride 7" and A == SIS[0]:
                        diff = [q for q in S6 if r % q != r0 % q]
                        if diff != [p]: lane_bad += 1
                    seen = (s - r) % g != 0
                    if g % p == 0:
                        lc += seen; lm += not seen
                        if name == "stride 7" and (s - r) % g2 == 0: mut_miss += 1
                    else:
                        um += not seen; uc += seen
    res.append((n, lc, lm, um, uc))
    print("N5b.3 %s (%d start values): checks %d ; locked caught %d ; locked missed %d ; unlocked missed %d ; unlocked caught %d" % (name, len(Xs), n, lc, lm, um, uc))
print("N5b.3 single-lane check: fault words that differ on a lane other than p (or not on p): %d of %d ; MUTANT lock gcd(d,2) misses %d locked faults" % (lane_bad, 4290 * 35, mut_miss))
node("N5b.3", all(x == (1501500, 549120, 0, 952380, 0) for x in res) and lane_bad == 0 and mut_miss > 0,
     "checks 1,501,500, locked caught %d, locked missed %d, unlocked missed %d, unlocked caught %d (both start sets equal: %s); mutant misses %d" % (res[0][1], res[0][2], res[0][3], res[0][4], res[0] == res[1], mut_miss))
# N5b.4 / N5b.5
SD = (11 ** 6, 13, 17, 19); SIG = 7438784639
assert SD[0] * 13 * 17 * 19 == SIG
def read(x, M): return (x % M, x % (M + 1), tuple(x % m for m in SD), x % (M * (M + 1) + 1))
def hop(st, M, b, rung=False, skip=False):
    r, a, sd, s1 = st
    K = (r - a) % (M + 1)
    xh = r + M * K
    if not skip:
        if tuple(xh % m for m in SD) != sd: return None
        if rung and xh % (M * (M + 1) + 1) != s1: return None
    return (r % b + (M % b) * K) % b
def lcg(s):
    while True:
        s = (s * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        yield s >> 11
ok4 = ok5 = True
for M in (36, 30030):
    W = M * (M + 1); g = lcg(20261230); per = SIG // gcd(W, SIG)
    pts = list(range(W)) if M == 36 else [next(g) % W for _ in range(20000)]
    J = [1, 2, 3, 7, 143, 210, 1000, 10 ** 6, per - 1, per + 1]
    right = refa = rp = rf = mut = 0
    for x in pts:
        st = read(x, M)
        h = hop(st, M, 584)
        right += h == x % 584; refa += h is None
        for j in J:
            s2 = read(x + j * W, M); assert s2[:2] == st[:2]
            rp += 1; rf += hop(s2, M, 584) is None; mut += hop(s2, M, 584, skip=True) is None
    same_sd = sum(read(x + per * W, M)[2] == read(x, M)[2] for x in pts)
    sd_ref = sum(hop(read(x + per * W, M), M, 584) is None for x in pts)
    rung_ref = sum(hop(read(x + per * W, M), M, 584, rung=True) is None for x in pts)
    rung_auth = sum(hop(read(x, M), M, 584, rung=True) is None for x in pts)
    print("N5b.4 M=%d period M(M+1)=%d authentic %d: hop right %d, refused %d ; replays %d refused (E-X4) %d ; MUTANT check removed refuses %d" % (M, W, len(pts), right, refa, rp, rf, mut))
    print("N5b.5 M=%d per = Sigma/gcd(M(M+1), Sigma) = %d (gcd %d): SD-11 readings repeat at j = per on %d of %d ; SD-11 refuses %d ; next rung mod %d refuses %d of %d ; authentic refused by the next rung %d" % (
        M, per, gcd(W, SIG), same_sd, len(pts), sd_ref, W + 1, rung_ref, len(pts), rung_auth))
    ok4 &= right == len(pts) and refa == 0 and rf == rp and mut == 0 and rp == 10 * len(pts)
    ok5 &= per == {36: 7438784639, 30030: 52019473}[M] and same_sd == len(pts) and sd_ref == 0 and rung_ref == len(pts) and rung_auth == 0
node("N5b.4", ok4, "M = 36: 13,320 of 13,320 replays refused; M = 30,030: 200,000 of 200,000; no authentic state refused; check removed refuses 0")
node("N5b.5", ok5, "per 7,438,784,639 (M = 36) and 52,019,473 (M = 30,030): SD-11 refuses 0 at j = per, the next rung refuses all, 0 authentic refused")
nf = sum(1 for n, ok in V if not ok)
print("TOTAL nodes %d: PASS %d, FAIL %d ; run time %d s" % (len(V), len(V) - nf, nf, (time.monotonic_ns() - T0) // 10 ** 9))
sys.exit(1 if nf else 0)
