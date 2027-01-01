"""P6b: forbidden carry ratio (mixed-radix carry vector over prime pairs) and the 13-lane clustering of the missing 30,030 signatures. Offline exact-integer batch (not a CRAM run)."""
import os, sys
from fractions import Fraction as Fr
from math import gcd, prod
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, decimal_str

R = Run("P6b", "offline exact-integer batch (not a CRAM run)")
X = 10 ** 6
PL = primes_upto(X + 300)
PS = set(PL)
BASES = {105: [3, 5, 7], 385: [5, 7, 11], 1001: [7, 11, 13], 210: [2, 3, 5, 7], 2310: [2, 3, 5, 7, 11], 30030: [2, 3, 5, 7, 11, 13]}
BORDER = [105, 385, 1001, 210, 2310, 30030]
FAM = {"twin": 2, "cousin": 4, "sexy": 6, "d=30": 30, "d=210": 210}
TAB = {"twin": [50, 50, 62, 75, 84, 92], "cousin": [62, 62, 50, 88, 94, 97], "sexy": [62, 62, 50, 94, 97, 98], "d=30": [75, 62, 25, 88, 91, 95], "d=210": [88, 75, 50, 94, 94, 95]}
GRID = [10 ** 3, 2 * 10 ** 3, 5 * 10 ** 3, 10 ** 4, 2 * 10 ** 4, 5 * 10 ** 4, 10 ** 5, 2 * 10 ** 5, 5 * 10 ** 5, 10 ** 6]


def digits(x, B):
    out = []
    for m in B:
        out.append(x % m)
        x //= m
    return out


def carry(x, y, B, use_in=True):
    c, out = 0, []
    for a, b, m in zip(digits(x, B), digits(y, B), B):
        s = a + b + (c if use_in else 0)
        c = 1 if s >= m else 0
        out.append(c)
    return tuple(out)


def pct(f):
    return round(100 * f)


def fr(f):
    return "%s = %s%%" % (f, decimal_str(100 * f, 2))


# ---------------- P6b.1a oracle
R.node("P6b.1a", "Carry-vector oracle: digit identity and top carry", "x, y in [0,210)^2 on 210; 2,000 pairs on 30,030")


def ident(x, y, B, use_in=True):
    M = prod(B)
    cv = carry(x, y, B, use_in)
    dz = digits((x + y) % M, B)
    dx, dy = digits(x, B), digits(y, B)
    prev = [0] + list(cv[:-1])
    ok = all(dz[i] == (dx[i] + dy[i] + prev[i]) % B[i] for i in range(len(B)))
    return ok and cv[-1] == (1 if x + y >= M else 0)


bad = sum(not ident(x, y, BASES[210]) for x in range(210) for y in range(210))
bad += sum(not ident(7919 * t % 30030, 104729 * t % 30030, BASES[30030]) for t in range(1, 2001))
R.eq("identity failures", bad, 0)
mut = sum(not ident(x, y, BASES[210], use_in=False) for x in range(210) for y in range(210))
R.mutant("no incoming carry breaks the identity", mut > 0, "%d of 44,100 pairs fail" % mut)
R.obs("0 failures on 46,100 pairs; mutant fails on %d pairs" % mut)

# ---------------- gap families over prime pairs, incremental over the grid
pairs = {d: [p for p in PL if p <= X and p + d in PS] for d in FAM.values()}
FN = {}  # (fam, base, N) -> Fraction
for f, d in FAM.items():
    for M, B in BASES.items():
        V, gi, ps = set(), 0, pairs[d]
        for p in ps:
            while p > GRID[gi]:
                FN[(f, M, GRID[gi])] = 1 - Fr(len(V), 2 ** len(B)); gi += 1
            V.add(carry(p % M, d % M, B))
        while gi < len(GRID):
            FN[(f, M, GRID[gi])] = 1 - Fr(len(V), 2 ** len(B)); gi += 1
FINF = {}
for f, d in FAM.items():
    for M, B in BASES.items():
        V = {carry(r, d % M, B) for r in range(M) if gcd(r, M) == 1 and gcd(r + d, M) == 1}
        FINF[(f, M)] = 1 - Fr(len(V), 2 ** len(B))

R.node("P6b.1b", "The 210 row exact: twin 3/4, cousin 7/8, sexy 15/16 at every N of the grid", "primes <= 10^6")
got = {f: sorted({FN[(f, 210, N)] for N in GRID}) for f in ("twin", "cousin", "sexy")}
R.eq("210 row", got, {"twin": [Fr(3, 4)], "cousin": [Fr(7, 8)], "sexy": [Fr(15, 16)]})
R.obs("twin %s, cousin %s, sexy %s at all ten N" % (fr(Fr(3, 4)), fr(Fr(7, 8)), fr(Fr(15, 16))))

R.node("P6b.1c", "The fingerprint table (30 cells) against round(100 F_N), per N", "ten N from 10^3 to 10^6")
score = {}
for N in GRID:
    diff = [(f, M, pct(FN[(f, M, N)]), TAB[f][i]) for f in FAM for i, M in enumerate(BORDER) if pct(FN[(f, M, N)]) != TAB[f][i]]
    score[N] = 30 - len(diff)
    R.rec("N = %d: %d of 30; differing cells (family, base, here, skill): %s" % (N, score[N], diff))
best = max(score.values()); bestN = [N for N in GRID if score[N] == best]
for N in bestN[:1]:
    for f in FAM:
        R.rec("  table at N = %d  %-6s %s" % (N, f, " ".join("%s(%d)" % (FN[(f, M, N)], pct(FN[(f, M, N)])) for M in BORDER)))
dinf = [(f, M, pct(FINF[(f, M)]), TAB[f][i]) for f in FAM for i, M in enumerate(BORDER) if pct(FINF[(f, M)]) != TAB[f][i]]
for f in FAM:
    R.rec("  limit F_inf        %-6s %s" % (f, " ".join("%s(%d)" % (FINF[(f, M)], pct(FINF[(f, M)])) for M in BORDER)))
R.rec("limit form matches %d of 30; differing: %s" % (30 - len(dinf), dinf))
R.gate("some N gives 30 of 30", best == 30, "best %d of 30 at N in %s" % (best, bestN))
R.obs("best %d of 30 at N = %s; per N %s; limit form %d of 30" % (best, bestN, [score[N] for N in GRID], 30 - len(dinf)))
NB = bestN[0]

# ---------------- SG and Goldbach on 210
B = BASES[210]
R.node("P6b.1d", "SG on 210: SG-a (p + (p+1)) and SG-b (p + p)", "SG primes p <= 10^6")
sg = [p for p in PL if p <= X and 2 * p + 1 in PS]
res = {}
for lab, yf in (("SG-a", lambda p: p + 1), ("SG-b", lambda p: p)):
    V, gi, row = set(), 0, {}
    for p in sg:
        while p > GRID[gi]:
            row[GRID[gi]] = 1 - Fr(len(V), 16); gi += 1
        V.add(carry(p % 210, yf(p) % 210, B))
    while gi < len(GRID):
        row[GRID[gi]] = 1 - Fr(len(V), 16); gi += 1
    res[lab] = row
    R.rec("%s: %s" % (lab, ", ".join("N=%d %s" % (N, row[N]) for N in GRID)))
R.gate("SG-a or SG-b gives 11/16 at N = 10^4", Fr(11, 16) in (res["SG-a"][10 ** 4], res["SG-b"][10 ** 4]),
       "SG-a %s, SG-b %s" % (res["SG-a"][10 ** 4], res["SG-b"][10 ** 4]))
R.obs("at 10^4: SG-a %s, SG-b %s (skill 11/16 = 68.75%%)" % (fr(res["SG-a"][10 ** 4]), fr(res["SG-b"][10 ** 4])))

R.node("P6b.1e", "Goldbach G-a on 210", "even n in [6, N], N in 10^3, 10^4, 3*10^4")
gres = {}
for N in (10 ** 3, 10 ** 4, 3 * 10 ** 4):
    V = set()
    ps = [p for p in PL if p <= N]
    for i, p in enumerate(ps):
        for q in ps[i:]:
            if p + q > N:
                break
            if (p + q) % 2 == 0 and p + q >= 6:
                V.add(carry(p % 210, q % 210, B))
    gres[N] = 1 - Fr(len(V), 16)
    R.rec("N = %d: %s, states %d" % (N, fr(gres[N]), len(V)))
R.gate("7/16 at N = 10^4", gres[10 ** 4] == Fr(7, 16), "got %s" % gres[10 ** 4])
R.obs("G-a: %s (skill 7/16 = 43.75%%)" % ", ".join("N=%d %s" % (N, fr(v)) for N, v in gres.items()))

R.node("P6b.1f", "Monotone in base size on 210 -> 2310 -> 30030 at the best N", "N = %d" % NB)
mono = {f: [FN[(f, M, NB)] for M in (210, 2310, 30030)] for f in FAM}
R.eq("non-decreasing families", [f for f in FAM if not (mono[f][0] <= mono[f][1] <= mono[f][2])], [])
for a, b in ((105, 210), (385, 2310), (1001, 30030)):
    R.rec("%d -> %d: %s" % (a, b, {f: "%s -> %s" % (FN[(f, a, NB)], FN[(f, b, NB)]) for f in FAM}))
R.obs("chain 210->2310->30030: %s" % {f: [str(x) for x in v] for f, v in mono.items()})

R.node("P6b.1g", "Family-specific on 210 at the best N (five gaps and SG-a)", "N = %d" % NB)
vals = [FN[(f, 210, NB)] for f in FAM] + [res["SG-a"][NB]]
R.gate("at least 4 distinct values", len(set(vals)) >= 4, "%d distinct: %s" % (len(set(vals)), [str(v) for v in vals]))
R.obs("values twin, cousin, sexy, d=30, d=210, SG-a: %s" % [str(v) for v in vals])

R.node("P6b.1h", "Gap divisibility against F (recorded)", "N = %d" % NB)
for M, BB in BASES.items():
    R.rec("%d: %s" % (M, {f: (sorted(q for q in BB if d % q == 0), str(FN[(f, M, NB)])) for f, d in FAM.items()}))
R.gate("table printed", True)
R.obs("recorded per base: primes of the base dividing d, with F")

# ---------------- 13-lane
M = 30030
U = [r for r in range(M) if gcd(r, M) == 1]


def occupied(N, m):
    return {p % m for p in PL if p <= N and m % p != 0}


occ150 = occupied(150000, M)
miss = [r for r in U if r not in occ150]
R.node("P6b.2a", "Projection occupancy mod 30030/q at N = 150,000", "primes <= 150,000")
proj = {}
for q in (2, 3, 5, 7, 11, 13):
    m = M // q
    um = [r for r in range(m) if gcd(r, m) == 1]
    o = occupied(150000, m)
    proj[q] = sum(r not in o for r in um)
R.eq("missing classes mod 2310", proj[13], 0)
R.eq("missing mod 30030", len(miss), 177)
R.obs("missing classes of 30030/q for q = 2,3,5,7,11,13: %s" % [proj[q] for q in (2, 3, 5, 7, 11, 13)])


def zq(missing_set, q):
    m = M // q
    fib = {}
    for r in U:
        fib.setdefault(r % m, []).append(r)
    return sum(all(s in missing_set for s in fib[r % m]) for r in missing_set)


R.node("P6b.2b", "Z_q: missing classes whose whole lane-q fibre is missing", "N = 150,000; control N = 10^6")
ms = set(miss)
Z = {q: zq(ms, q) for q in (3, 5, 7, 11, 13)}
occ6 = occupied(10 ** 6, M)
ms6 = {r for r in U if r not in occ6}
Z6 = {q: zq(ms6, q) for q in (3, 5, 7, 11, 13)}
R.gate("Z_13 = 0 and some other Z_q > 0", Z[13] == 0 and any(Z[q] > 0 for q in (3, 5, 7, 11)), "Z = %s" % Z)
R.eq("control at 10^6: nothing missing", (len(ms6), Z6), (0, {3: 0, 5: 0, 7: 0, 11: 0, 13: 0}))
R.obs("Z_q at 150,000: %s" % Z)

R.node("P6b.2c", "Per-lane distribution of the 177 missing classes (recorded)", "N = 150,000")
for q in (3, 5, 7, 11, 13):
    h = [sum(r % q == c for r in miss) for c in range(1, q)]
    conc = Fr(max(h) * (q - 1), len(miss))
    up = Fr(sum(h[c - 1] for c in range(1, q) if 2 * c > q), len(miss))
    R.rec("q = %d: histogram over c = 1..%d: %s; max share x (q-1) = %s = %s; share with c > q/2 = %s = %s" % (q, q - 1, h, conc, decimal_str(conc, 4), up, decimal_str(up, 4)))
R.gate("histograms printed", True)
R.obs("see records")

R.node("P6b.3a", "Anchor re-read of the source uploads", "uploads")
R.blocked("waiting on the uploads Prime_family_forced and the Hydra session")
R.finish()
