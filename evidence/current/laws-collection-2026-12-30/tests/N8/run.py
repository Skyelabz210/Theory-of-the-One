# venv
"""N8: signed / boundary / wrap-around positions, the order-34 boundary triple, rung-wrap edges, B8 single- and double-fault counts.
CRAM run: the contract module (repo AGENTS.md) is loaded unchanged through cram_preflight; six configurations are preflighted first.
Parts marked [offline] are exact-integer batch tools inside the CRAM run. numpy integer dtypes only; no floats; the only pseudo-random
sample is an integer LCG; no Garner / mixed radix; inverses only pow(a, -1, m)."""
import itertools, os, sys
from collections import Counter
from math import gcd, prod
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cram_preflight as PF
from gatekit import Run

R = Run("N8", "CRAM run with offline exact-integer parts")
FIVE = (260, 365, 584, 819, 242)
print("##### PART 0: preflight of six configurations (setup print + T05, T08b, O8, T03f) before any data #####", flush=True)
C, cB8 = PF.preflight("C_B8: five sisters + extension lanes (17, 19)", FIVE, (17, 19), reads=("K_star adj/low", "K_signed", "boundary_X"))
_, c60061 = PF.preflight("C_60061: five sisters + 60,061", FIVE + (60061,), reads=("K_overlap 60061", "transduce 34, 10, 7066, 4"))
_, cext17 = PF.preflight("C_ext17: five sisters + extension lane 17", FIVE, (17,), reads=("K_overlap 17", "transduce 34, 10"))
_, csis34 = PF.preflight("C_sis34: five sisters + sister 34", FIVE + (34,), reads=("K_overlap 34", "transduce 34, 10"))
_, cnone = PF.preflight("C_none: five sisters only (negative control for target 34)", FIVE, reads=("transduce 34 refusal",))
_, cblk = PF.preflight("C_blocks: sisters (38, 51, 65, 77) + extension lanes (17, 19)", (38, 51, 65, 77), (17, 19), reads=("readable 17, 19",))
M = C.M
CV = C.ContractViolation


def sgn(c, n):
    return c - n if 2 * c > n else c


# ---------------- N8.1a-c [offline]
PAIRS = [(m, m + e, e) for m in (6, 36, 210) for e in (1, -1)]
R.node("N8.1a", "Star-pair identity K_read = e(g - s) mod A = floor(X/M) mod A on [-2MA, 2MA) for M in 6, 36, 210, both orientations (T01x)", "six windows, 363,456 integers [offline]")
sizes = [4 * m * a for m, a, e in PAIRS]
R.eq("a1 window sizes, total", (sizes, sum(sizes)), ([168, 120, 5328, 5040, 177240, 175560], 363456))
bad = bad3 = 0
for m, a, e in PAIRS:
    inv = pow(m, -1, a)
    for X in range(-2 * m * a, 2 * m * a):
        g, s = X % m, X % a
        k = e * (g - s) % a
        bad += k != (X // m) % a
        bad3 += k != (s - g) * inv % a
R.eq("a2 mismatches", bad, 0)
R.eq("a3 extended-Euclid route mismatches, inverse = -e", (bad3, [pow(m, -1, a) == (-e) % a for m, a, e in PAIRS]), (0, [True] * 6))
R.obs("363456 integers, 0 mismatches by both routes; pow(M,-1,A) = -e mod A on 6 of 6 pairs")

R.node("N8.1b", "Signed boundary read X_hat = g + M*K_s equals X exactly on the central period (|K| <= (A-1)/2), M*A integers per window", "six windows [offline]")
exact, jc_ok, unsigned_ok, tot = [], True, True, 0
for m, a, e in PAIRS:
    n = 0; jc = Counter(); us = []
    for X in range(-2 * m * a, 2 * m * a):
        g, s = X % m, X % a
        k = e * (g - s) % a
        xh = g + m * sgn(k, a)
        if xh == X:
            n += 1
        else:
            j, r = divmod(X - xh, m * a)
            jc_ok &= r == 0
            jc[j] += 1
        if g + m * k == X:
            us.append(X)
    exact.append(n); tot += n
    jc_ok &= dict(jc) == {-2: m * (a + 1) // 2, -1: m * a, 1: m * a, 2: m * (a - 1) // 2}
    unsigned_ok &= us == list(range(0, m * a))
R.eq("b1 exact counts", exact, [42, 30, 1332, 1260, 44310, 43890])
R.gate("b2 other X: X_hat = X mod MA, j counts", jc_ok)
R.rec("b3 whole-window fraction %d/363456 = 1/4: %s (the literal 'whole window' reading is not observed; N8.D1)" % (tot, tot * 4 == 363456))
R.mutant("b4 unsigned read recovers exactly [0, MA)", unsigned_ok, "set equals [0, MA) in 6 of 6 windows")
R.obs("exact on %d of 363456 (= 1/4); j counts M(A+1)/2, MA, MA, M(A-1)/2" % tot)

R.node("N8.1c", "Wrong orientation K' = (-e)(g - s) mod A agrees only where K = 0 mod A", "six windows [offline]")
ag = dis = 0; every = True
for m, a, e in PAIRS:
    d0 = 0
    for X in range(-2 * m * a, 2 * m * a):
        g, s = X % m, X % a
        ok = (-e) * (g - s) % a == (X // m) % a
        ag += ok; d0 += not ok
    dis += d0; every &= d0 > 0
R.eq("c2 agree, disagree", (ag, dis), (2016, 361440))
R.mutant("c3 fails in every window", every)
R.gate("c4 successor formula on predecessor pair is the same mutant", all(((g - s) % a == (-e) * (g - s) % a) for m, a, e in PAIRS if e == -1 for g, s in ((1, 0), (3, 5))))
R.obs("mutant agrees on 2016, disagrees on 361440 of 363456")

# ---------------- N8.1d CRAM
R.node("N8.1d", "S6 star pair both orientations: K = floor(X/M) mod A, boundary read X exact through the lift, wrong orientation refused (T01)", "C_B8; 200,000 LCG integers of [-10^12, 10^12] + boundary list")
st_ = 20261230; SAMP = []
for _ in range(200000):
    st_ = (6364136223846793005 * st_ + 1442695040888963407) % 2 ** 64
    SAMP.append(((st_ >> 16) % (2 * 10 ** 12 + 1)) - 10 ** 12)
B = set()
for k in range(-2, 3):
    for d in (-1, 0, 1):
        B.add(k * M + d)
for A in (M + 1, M - 1):
    for k in (-2, -1, 1, 2):
        for d in (-1, 0, 1):
            B.add(k * M * A + d)
    h = (A - 1) // 2
    B.update({-h * M - 1, -h * M, h * M + M - 1, h * M + M})
B.update({10 ** 12, -10 ** 12, 10 ** 12 - 1, -(10 ** 12 - 1)})
B = sorted(B); XS = SAMP + B
f = Counter(); rung = Counter(); mut5 = Counter(); cls5 = Counter(); mut6 = Counter(); cls6 = Counter()
for X in XS:
    s = C.State.ingest(cB8, X, "n8", 0)
    K = X // M
    for nm, rd, e in (("adj", s.adj, 1), ("low", s.low, -1)):
        A = rd.mod
        k = s.K_star(rd, 1, e)
        f["d1 " + nm] += k != K % A
        mut5[nm] += (-k) % A != K % A; cls5[nm] += K % A != 0
        mut6[nm] += s.g.val + M * sgn(k, A) != X; cls6[nm] += not (-(A - 1) // 2 <= K <= (A - 1) // 2)
        try:
            s.K_star(rd, 1, -e); f["d4 " + nm] += 1
        except CV:
            pass
    f["d2"] += s.boundary_X() != X
    P = s.pair()[0].mod; rung[P] += 1
    f["d3"] += s.K_signed() != X // P
R.eq("d1-d4 failures", {k: v for k, v in f.items() if v}, {})
R.gate("d5 sign-swapped mutant = independent class count", all(mut5[n] == cls5[n] > 0 for n in mut5), "%s vs %s" % (dict(mut5), dict(cls5)))
R.gate("d6 no-lift mutant = independent class count", all(mut6[n] == cls6[n] > 0 for n in mut6), "%s vs %s" % (dict(mut6), dict(cls6)))
R.rec("n_b = %d boundary values; checks %d (source's T01: 400,052, printed beside, not reproduced); active-rung histogram %s" % (len(B), 2 * len(XS), dict(rung)))
R.obs("%d sources x 2 orientations: 0 failures; sign-swap wrong on %s, no-lift wrong on %s" % (len(XS), dict(mut5), dict(mut6)))

# ---------------- N8.2
q17 = lambda X: (X // M) % 17


def q17c(s, cfg):
    for a in (60061, 34, 17):
        if a in cfg.sisters or a in cfg.extension:
            k, aa = s.K_overlap(a)
            return k % 17
    raise CV("no 17 reading")


CF3 = (("C_60061", c60061), ("C_ext17", cext17), ("C_sis34", csis34))
R.node("N8.2a", "Order-34 boundary triple: X = -1, 0, 30,030 give (q17, phase34) = (16,33), (0,0), (1,8), phase10 = 9, 0, 0 (T37)", "definition and three contract configurations")
TR = (-1, 0, 30030)
R.eq("a1 definition", ([(q17(X), X % 34) for X in TR], [X % 10 for X in TR]), ([(16, 33), (0, 0), (1, 8)], [9, 0, 0]))
for nm, cfg in CF3:
    ss = [C.State.ingest(cfg, X, "n8", 0) for X in TR]
    R.eq("a2 " + nm, [(q17c(s, cfg), s.transduce(34), s.transduce(10)) for s in ss], [(16, 33, 9), (0, 0, 0), (1, 8, 0)])
R.eq("a3 M mod 34, h_34, 60061 mod 17, mod 34", (M % 34, 34 // gcd(M, 34), 60061 % 17, 60061 % 34), (8, 17, 0, 17))
r14 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "replay", "R14.out")
txt = open(r14).read() if os.path.exists(r14) else ""
R.rec("a4 R14.out (replay of check_quantum_transport34): x = -1/34 present %s, cx_plus_d 5/17 present %s (MENTIONED: 34 = 2*17 and h_34 = 17)" % ('"-1/34"' in txt, '"5/17"' in txt))
R.obs("(16,33), (0,0), (1,8); phase10 9, 0, 0; same in C_60061, C_ext17, C_sis34")

R.node("N8.2b", "X mod 34 = (r + 8 q17) mod 34 for every signed X with the 17 reading declared", "X in [-255,255, 255,255) (one full period), C_60061, C_ext17, C_sis34")
WIN = range(-255255, 255255)
for nm, cfg in CF3:
    ok = cfg.readable(34); bad = 0
    for X in WIN:
        s = C.State.ingest(cfg, X, "n8", 0)
        bad += s.transduce(34) != X % 34 or q17c(s, cfg) != q17(X) or s.transduce(10) != X % 10
    R.gate("b1/b3 " + nm, ok and bad == 0, "readable(34) %s, disagreements %d of 510510 (all ingested states admitted)" % (ok, bad))
R.eq("b2 distinct (X mod M, q17)", len({(X % M, q17(X)) for X in WIN}), 510510)
b4 = sum(((15 * (X % 17 - X % M)) % 17 != q17(X)) or ((X % M + 8 * (15 * (X % 17 - X % M) % 17)) % 34 != X % 34) for X in WIN)
R.eq("b4 repository reader k = 15(u - r) mod 17; 8*15 mod 17; M mod 34", (b4, 8 * 15 % 17, M % 34), (0, 1, 8))
m1 = sum((X % M + 8 * (-q17(X))) % 34 != X % 34 for X in WIN)
m2 = sum((X % M + 9 * q17(X)) % 34 != X % 34 for X in WIN)
R.mutant("b5 -k and multiplier 9", m1 == m2 == 480480, "%d and %d of 510510" % (m1, m2))
R.obs("0 disagreements on 510510 X in each of 3 configurations; mutants wrong on %d and %d" % (m1, m2))

R.node("N8.2c", "What a missing guard lets through, and the collision witnesses", "C_none stride, the window, witnesses")
msgs = Counter(); ref = 0
for i in range(1003):
    s = C.State.ingest(cnone, -255255 + 509 * i, "n8", 0)
    try:
        s.transduce(34)
    except CV as v:
        ref += 1; msgs[str(v)] += 1
R.gate("c1 C_none refuses 34", (not cnone.readable(34)) and ref == 1003 and all("declare a sister at 17" in k for k in msgs), "%d of 1003 refused; message %s" % (ref, list(msgs)[:1]))
c2 = sum((X % M) % 34 != X % 34 for X in WIN)
R.eq("c2 unguarded g mod 34 wrong", c2, 480480)
R.mutant("c3 wrong multiplier / sign-swapped", m1 == m2 == 480480 > 0, "%d, %d" % (m2, m1))
X2 = M * 60061
R.eq("c4 0 vs M*60061: readings, phase34, K mod 34", ((0 % M, 0 % 60061), (X2 % M, X2 % 60061), 0 % 34, X2 % 34, (0 // M) % 34, (X2 // M) % 34), ((0, 0), (0, 0), 0, 0, 0, 17))
X3 = M * (M + 1)
R.eq("c5 0 vs M(M+1)", ((X3 % M, X3 % (M + 1)), X3 % 34), ((0, 0), 4))
s1, s2 = C.State.ingest(cext17, 1, "n8", 0), C.State.ingest(cext17, 30031, "n8", 0)
R.eq("c6 1 vs 30031 (oracle and C_ext17)", (1 % M, 30031 % M, 1 % 34, 30031 % 34, q17(1), q17(30031), s1.transduce(34), s2.transduce(34)), (1, 1, 1, 9, 0, 1, 1, 9))
b0 = C.State.ingest(c60061, 0, "n8", 0); oth = C.State.ingest(c60061, 30030, "foreign", 0)
sp = b0.but(sis={**b0.sis, 60061: oth.sis[60061]})
try:
    sp.admit(); gate = "admitted"
except CV as v:
    gate = str(v)
R.gate("c7 splice refused at O8; unadmitted arithmetic gives 8, not 0", "(O8)" in gate and sp.transduce(34) == 8, "%s; phase34 %d" % (gate, sp.transduce(34)))
R.obs("C_none refuses 1003 of 1003; unguarded wrong on %d of 510510; splice refused at O8 and would read 8" % c2)

R.node("N8.2d", "Far sources, the repository script's ten sources, the ordered tray", "20,001 signed sources up to 10^150 in C_60061 and C_ext17; ten sources in C_60061")
far = [i * 10 ** 146 for i in range(10001)]; far = far + [-x for x in far[1:]]
rungs = Counter(); bad = 0
for nm, cfg in CF3[:2]:
    for X in far:
        s = C.State.ingest(cfg, X, "n8", 0)
        bad += s.transduce(34) != X % 34 or q17c(s, cfg) != q17(X) or s.boundary_X() != X
        if nm == "C_60061":
            P, t = M, 0
            while P != s.pair()[0].mod:
                P *= P + 1; t += 1
            rungs[t] += 1
R.eq("d1 disagreements (40,002 ingests)", bad, 0)
TEN = (-1, 0, 30030, M * (M + 1), M * 60061, -M * 60061, 1, M + 1, -10 ** 100 - 1, 10 ** 100 + 1)
TRAY = (34, 7066, 4, 34, 10)
rows = {X: [C.State.ingest(c60061, X, "n8", 0).transduce(b) for b in TRAY] for X in TEN}
R.eq("d2 ordered tray = [X mod b]", [X for X in TEN if rows[X] != [X % b for b in TRAY]], [])
R.eq("d3 0 vs M*60061 differ only in target 3; M(M+1) first target", ([i for i in range(5) if rows[0][i] != rows[M * 60061][i]], rows[0][2], rows[M * 60061][2], rows[M * (M + 1)][0]), ([2], 0, 2, 4))
R.rec("rung histogram of the far sources (C_60061): %s" % dict(sorted(rungs.items())))
R.obs("40002 far ingests 0 disagreements, highest rung %d; ten sources' trays equal X mod b" % max(rungs))

# ---------------- N8.3
R.node("N8.3a", "Rung t, read from (M, A_t), wraps at X = j*M*A_t while rung t+1 resolves K = j*A_t (document formulation, T03b)", "t = 0, 1, 2 gated, t = 3, 4 recorded, j = 1, 2, 3, both signs [offline]")
P, As, cs = M, [], []
for t in range(6):
    cs.append(P // M); As.append(P + 1); P = P * (P + 1)
R.eq("a1 digits A_0..A_5", [len(str(a)) for a in As], [5, 9, 18, 36, 72, 144])
read = lambda X, t: cs[t] * (X % M - X % As[t]) % As[t]
cnt = Counter()
for t in range(5):
    for j in (1, 2, 3):
        X = j * M * As[t]; K = X // M
        g = t < 3
        ok2 = (X % M, X % As[t]) == (0, 0) and read(X, t) == 0 and K == j * As[t] and X % M + M * read(X, t) == 0 != X
        ok3 = read(X, t + 1) == K and X % M + M * read(X, t + 1) == X
        Xn = -X
        ok5 = read(Xn, t) == 0 and sgn(read(Xn, t + 1), As[t + 1]) == -K and Xn % M + M * sgn(read(Xn, t + 1), As[t + 1]) == Xn
        a7 = (X % M - X % As[t + 1]) % As[t + 1] != K
        a8 = cs[t + 1] * (X % As[t + 1] - X % M) % As[t + 1] != K
        if g:
            cnt["a2"] += ok2; cnt["a3"] += ok3; cnt["a5"] += ok5; cnt["a6"] += ok2; cnt["a7"] += a7; cnt["a8"] += a8
        else:
            R.rec("t = %d j = %d: wrap %s, rung t+1 resolves %s, mirror %s" % (t, j, ok2, ok3, ok5))
for t in range(3):
    X = M * As[t]
    cnt["a4"] += read(X - 1, t) == As[t] - 1 == (X - 1) // M and read(X, t) == 0
R.eq("a2 a3 a4 a5 (9, 9, 3, 9)", [cnt[k] for k in ("a2", "a3", "a4", "a5")], [9, 9, 3, 9])
R.mutant("a6 a7 a8 (9 of 9 each)", [cnt[k] for k in ("a6", "a7", "a8")] == [9, 9, 9], str([cnt[k] for k in ("a6", "a7", "a8")]))
R.obs("rung t wraps 9 of 9, rung t+1 resolves 9 of 9, mirror 9 of 9; digits 5, 9, 18, 36, 72, 144")

R.node("N8.3b", "The contract's lifted pair (formulation C): binding, its own alias boundary, the no-lift control", "the 9 X of N8.3a and negatives; X = j*P_(t+1)")
Ps = [M]
for t in range(5):
    Ps.append(Ps[-1] * (Ps[-1] + 1))
ok = 0; tab = []
for t in range(3):
    for j in (1, 2, 3):
        for X in (j * M * As[t], -j * M * As[t]):
            s = C.State.ingest(cB8, X, "n8", 0)
            P = s.pair()[0].mod; idx = Ps.index(P)
            ok += s.K_signed() == X // P and s.boundary_X() == X and all(abs(X // Ps[u]) * 2 >= Ps[u] for u in range(idx))
            tab.append((t, j, X > 0, idx))
R.eq("b1 18 states bound and exact", ok, 18)
R.rec("bound rung index (t, j, positive, rung): %s" % tab)
ok2 = 0
for t in range(3):
    for j in (1, 2, 3):
        X = j * Ps[t + 1]
        k = (X % Ps[t] - X % (Ps[t] + 1)) % (Ps[t] + 1)
        s = C.State.ingest(cB8, X, "n8", 0)
        ok2 += k == 0 and X % Ps[t] + Ps[t] * k != X and s.K_signed() == j and s.pair()[0].mod == Ps[t + 1] and s.boundary_X() == X
R.eq("b2 alias at j*P_(t+1): hand pair wraps, contract binds above and reads K = j", ok2, 9)
for t in range(3):
    X = M * As[t]; k = (X % Ps[t] - X % (Ps[t] + 1)) % (Ps[t] + 1)
    R.rec("b3 t = %d: document capacity M*A_t = %d digits, contract capacity P_t*A_t = %d digits; lifted pair of rung t at X = M*A_t reads K = %s (true %d): %s" % (t, len(str(M * As[t])), len(str(Ps[t] * As[t])), sgn(k, Ps[t] + 1), X // Ps[t], "wrap" if sgn(k, Ps[t] + 1) != X // Ps[t] else "exact"))
nl = 0; adm = []
for j in (1, 2, 3):
    X = j * M * As[0]; s = C.State.ingest(cB8, X, "n8", 0)
    k = s.K_star(s.adj, 1, 1); nl += k == 0 and s.g.val + M * k == 0 != X
    try:
        s.but(star=()).admit(); adm.append("admitted")
    except CV as v:
        adm.append(str(v))
R.mutant("b4 no-lift rung-0 read silent 0", nl == 3, "%d of 3" % nl)
R.rec("no-lift state admit(): %s" % adm)
R.obs("18 of 18 bound exactly; alias boundary 9 of 9 lifted; no-lift reads 0 on 3 of 3; admit of star-dropped state: %s" % adm[0])

# ---------------- N8.4 B8 [offline unless stated]
S6 = (2, 3, 5, 7, 11, 13); L8 = S6 + (17, 19); C8 = prod(L8)
x = np.arange(M, dtype=np.int64)
ADDR6 = np.empty((2, 3, 5, 7, 11, 13), dtype=np.int32); ADDR6[x % 2, x % 3, x % 5, x % 7, x % 11, x % 13] = x
W = np.stack([x % p for p in L8], axis=1).astype(np.int32)
HYP = [(None, 0)] + [(p, d) for p in L8 for d in range(1, p)]


def nf(c, check=(17, 19)):
    a = ADDR6[c[:, 0], c[:, 1], c[:, 2], c[:, 3], c[:, 4], c[:, 5]].astype(np.int64)
    ok = np.ones(a.shape, dtype=bool)
    for q in check:
        ok &= a % q == c[:, L8.index(q)]
    return ok, a


def fault(Wr, i, d, lanes=L8):
    w = Wr.copy(); w[:, i] = (w[:, i] + d) % lanes[i]; return w


def h1(Wr, hyps=HYP, lanes=L8, nfun=nf):
    n = Wr.shape[0]; cnt = np.zeros(n, np.int16); out = np.full(n, -1, np.int64); which = np.full(n, -1, np.int32)
    for hi, (p, d) in enumerate(hyps):
        c = Wr if p is None else fault(Wr, lanes.index(p), -d, lanes)
        ok, a = nfun(c)
        cnt += ok; out = np.where(ok, a, out); which = np.where(ok, hi, which)
    return cnt, out, which


def pack(Wr):
    n = Wr.shape[1]; Bm = np.zeros((Wr.shape[0], 16), np.uint8); Bm[:, :n] = Wr
    v = np.ascontiguousarray(Bm).view(np.uint64).reshape(-1, 2)
    return v[:, 0] * np.uint64(0) + v[:, 0], v[:, 1]


def key(Wr):
    a, b = pack(Wr); return np.ascontiguousarray(np.stack([a, b], 1)).view([("a", "<u8"), ("b", "<u8")]).ravel()


R.node("N8.4a", "B8 setup: C8 = 9,699,690, 69 single classes, ball 70, counts, d_min = 3", "codewords of [0, 30,030) [offline]")
blocks = ((2, 19), (3, 17), (5, 13), (7, 11))
n1 = sum(p - 1 for p in L8); n2 = sum((p - 1) * (q - 1) for p, q in itertools.combinations(L8, 2))
R.eq("a1 C8 and blocks", (C8, 38 * 51 * 65 * 77, [a * b for a, b in blocks]), (9699690, 9699690, [38, 51, 65, 77]))
R.eq("a2 counts", (n1, n1 + 1, n1 * M, n2, n2 * M, (n1 + n2) * M), (69, 70, 2072070, 1940, 58258200, 60330270))
SING = [(p, d) for p in L8 for d in range(1, p)]
sk = np.concatenate([key(fault(W, L8.index(p), d)) for p, d in SING]); ck = key(W)
allk = np.concatenate([ck, sk]); par = np.concatenate([x] + [x] * len(SING))
R.eq("a3 codewords distinct, singles distinct, none a codeword", (np.unique(ck).size, np.unique(sk).size, np.intersect1d(sk, ck).size), (30030, 2072070, 0))
agree = Counter(sum(D % p == 0 for p in L8) for D in range(1, M))
YY = np.arange(M, dtype=np.int64); bad = 0
for i in range(31):
    X0 = 997 * i
    ham = sum((YY % p) != (X0 % p) for p in L8)
    pred = 8 - sum(((YY - X0) % p) == 0 for p in L8)
    bad += int((ham != pred).sum())
R.eq("a4 max agree, d_min, formula mismatches", (max(agree), 8 - max(agree), bad), (5, 3, 0))
N3 = sum(M - D for D in range(1, M) if sum(D % p == 0 for p in L8) == 5)
R.rec("agree-set histogram %s; unordered codeword pairs at distance 3: N3 = %d" % (dict(sorted(agree.items())), N3))
R.obs("C8 9699690; 69, 70, 2072070, 1940, 58258200, 60330270; d_min 3")

order = np.argsort(allk); sk_s = allk[order]; par_s = par[order]


def oracle(Wr):
    k = key(Wr); pos = np.searchsorted(sk_s, k); pos = np.minimum(pos, sk_s.size - 1)
    return np.where(sk_s[pos] == k, par_s[pos], -1)


R.node("N8.4b", "H1 (70 lanewise hypotheses) heals all 2,072,070 single-fault words, 0 wrong, 0 ambiguous", "exhaustive [offline]")
T = Counter(); percls = 0; exact_h = 0; orc = 0; H1OUT = {}
for p, d in SING:
    w = fault(W, L8.index(p), d); cnt, out, which = h1(w)
    T["correct"] += int(((cnt == 1) & (out == x)).sum()); T["wrong"] += int(((cnt == 1) & (out != x)).sum())
    T["amb"] += int((cnt > 1).sum()); T["empty"] += int((cnt == 0).sum())
    percls += int(((cnt == 1) & (out == x)).sum()) == M
    exact_h += int((which == HYP.index((p, d))).sum())
    orc += int((oracle(w) == out).sum()); H1OUT[p, d] = out
R.eq("b1", dict(T), {"correct": 2072070, "wrong": 0, "amb": 0, "empty": 0})
R.eq("b2 classes healed 30030 of 30030", percls, 69)
R.eq("b3 passing hypothesis is the injected one; b4 oracle agrees", (exact_h, orc), (2072070, 2072070))
half = [(None, 0)] + [(p, d) for p in L8 for d in range(1, (p - 1) // 2 + 1)]
emp = sum(int((h1(fault(W, L8.index(p), d), half)[0] == 0).sum()) for p, d in SING)
R.mutant("b5 halved delta set leaves EMPTY", emp > 0, "%d empty words" % emp)
R.obs("2072070 correct, 0 wrong, 0 ambiguous, 0 empty; halved mutant leaves %d empty" % emp)

R.node("N8.4c", "H2 (4-block leave-one-out) heals all single faults; H1 = H2", "exhaustive [offline]")
bm = [a * b for a, b in blocks]
RB = []
for a, b in blocks:
    t_ = np.full((a, b), -1, np.int32)
    for y in range(a * b):
        t_[y % a, y % b] = y
    RB.append(t_)
LOO = []
for k in range(4):
    oth = [j for j in range(4) if j != k]; mods = [bm[j] for j in oth]; p3 = prod(mods)
    t_ = np.full(tuple(mods), -1, np.int32); y = np.arange(p3, dtype=np.int64); t_[y % mods[0], y % mods[1], y % mods[2]] = y
    LOO.append((oth, t_, p3))
R.eq("c1 leave-one-out products, min > M", ([l[2] for l in LOO], min(l[2] for l in LOO) > M), ([255255, 190190, 149226, 125970], True))
LI = {p: i for i, p in enumerate(L8)}


def h2(Wr, filt=True):
    n = Wr.shape[0]
    res = [RB[j][Wr[:, LI[blocks[j][0]]], Wr[:, LI[blocks[j][1]]]] for j in range(4)]
    mn = np.full(n, 10 ** 9, np.int64); mx = np.full(n, -1, np.int64); loc = np.full(n, -1, np.int64); locbad = np.zeros(n, bool)
    for k in range(4):
        oth, t_, _ = LOO[k]
        xb = t_[res[oth[0]], res[oth[1]], res[oth[2]]].astype(np.int64)
        ok = xb < M; xs = np.where(ok, xb, 0)
        diff = np.zeros(n, np.int16); dl = np.full(n, -1, np.int64)
        for lane in blocks[k]:
            dd = (xs % lane) != Wr[:, LI[lane]]; diff += dd; dl = np.where(dd, lane, dl)
        if filt:
            ok &= diff <= 1
        mn = np.where(ok, np.minimum(mn, xs), mn); mx = np.where(ok, np.maximum(mx, xs), mx)
        one = ok & (diff == 1)
        locbad |= one & (loc >= 0) & (loc != dl); loc = np.where(one, dl, loc)
    dist = np.where(mx < 0, 0, np.where(mn == mx, 1, 2))
    return dist, mn, loc, locbad


T2 = Counter(); same = 0; locok = 0; nofilt = 0
for p, d in SING:
    w = fault(W, L8.index(p), d); dist, mn, loc, lb = h2(w)
    T2["correct"] += int(((dist == 1) & (mn == x)).sum()); T2["wrong"] += int(((dist == 1) & (mn != x)).sum())
    T2["amb"] += int((dist == 2).sum()); T2["empty"] += int((dist == 0).sum())
    same += int((mn == H1OUT[p, d]).sum()); locok += int(((loc == p) & ~lb).sum())
    nofilt += int((h2(w, False)[0] == 2).sum())
dist, mn, _, _ = h2(W); c1h, o1h, _ = h1(W)
same += int((mn == o1h).sum())
R.eq("c2", dict(T2), {"correct": 2072070, "wrong": 0, "amb": 0, "empty": 0})
R.eq("c3 H2 = H1 on singles and clean; c4 localised lane = injected", (same, locok), (2102100, 2072070))
R.mutant("c5 no one-lane filter gives AMBIGUOUS", nofilt > 0, "%d ambiguous words" % nofilt)
R.gate("c6 C_blocks: coverage, d, a, readable 17, 19", cblk.guarded == list(S6) and [(gcd(M, b), b // gcd(M, b)) for b in (38, 51, 65, 77)] == [(2, 19), (3, 17), (65, 1), (77, 1)] and cblk.readable(19) and cblk.readable(17), "guarded %s" % cblk.guarded)
R.obs("H2 2072070 correct; H1 = H2 on 2102100 words; no-filter mutant leaves %d ambiguous" % nofilt)

R.node("N8.4d", "No false corrections on the 30,030 clean words (T10u)", "clean words [offline] + contract Model S")
c0, o0, w0 = h1(W); c00 = h1(W, HYP[1:])[0]
nadm = 0
for X in range(M):
    C.State.ingest(cB8, X, "n8", 0); nadm += 1
R.gate("d1 H1 CLEAN alone, H2 one candidate = own address", int(((c0 == 1) & (w0 == 0) & (o0 == x)).sum()) == M and int(((dist == 1) & (mn == x)).sum()) == M)
R.mutant("d2 without the no-fault hypothesis: EMPTY on all", int((c00 == 0).sum()) == M, "%d of 30030 empty" % int((c00 == 0).sum()))
R.eq("d3 contract admits the clean words", nadm, M)
R.obs("30030 of 30030 clean, 0 false corrections; without the no-fault hypothesis %d empty" % int((c00 == 0).sum()))


def table(lanes):
    pr = prod(lanes); y = np.arange(pr, dtype=np.int64); t_ = np.empty(tuple(lanes), np.int32); t_[tuple(y % l for l in lanes)] = y; return t_


def nf_gen(lanes, t_):
    return lambda c: ((t_[tuple(c[:, i] for i in range(len(lanes)))] < M), t_[tuple(c[:, i] for i in range(len(lanes)))].astype(np.int64))


def dropped(lanes, pop_lanes=None, first=False):
    t_ = table(lanes); f_ = nf_gen(lanes, t_); Wd = np.stack([x % p for p in lanes], 1).astype(np.int32)
    hyps = [(None, 0)] + [(p, d) for p in lanes for d in range(1, p)]
    st = Counter(); per = Counter(); wr = Counter()
    for p in lanes:
        for d in range(1, p):
            w = fault(Wd, lanes.index(p), d, lanes)
            if first:
                done = np.zeros(M, bool); out = np.full(M, -1, np.int64)
                for hp, hd in hyps:
                    c = w if hp is None else fault(w, lanes.index(hp), -hd, lanes)
                    ok, a = f_(c); take = ok & ~done; out = np.where(take, a, out); done |= ok
                wr[p] += int((out != x).sum()); continue
            cnt, out, _ = h1(w, hyps, lanes, f_)
            st["amb"] += int((cnt > 1).sum()); st["empty"] += int((cnt == 0).sum())
            st["wrong"] += int(((cnt == 1) & (out != x)).sum()); st["ok"] += int(((cnt == 1) & (out == x)).sum())
            per[p] += int((cnt != 1).sum())
    return (wr if first else (st, per))


R.node("N8.4e", "Lane 19 dropped: 1,513,050 words ambiguous or empty (T10m; NEGATIVE CONTROL)", "H1 on lanes {2..17} [offline]")
L7 = S6 + (17,)
st7, per7 = dropped(L7)
R.eq("e1 P7 ambiguous-or-empty, healed", (st7["amb"] + st7["empty"], st7["ok"]), (1513050, 18480))
c07, _, w07 = h1(np.stack([x % p for p in L7], 1).astype(np.int32), [(None, 0)] + [(p, d) for p in L7 for d in range(1, p)], L7, nf_gen(L7, table(L7)))
R.eq("e2 P8: lane-19 faults leave the 7-lane word clean (CLEAN alone on 30030 of 30030, so 540540 pass through); ambiguous-or-empty", (int(((c07 == 1) & (w07 == 0)).sum()), 18 * M, st7["amb"] + st7["empty"]), (30030, 540540, 1513050))
t7 = table(L7); W7 = np.stack([x % p for p in L7], 1).astype(np.int32)
k7 = np.concatenate([key(W7)] + [key(fault(W7, i, d, L7)) for i, p in enumerate(L7) for d in range(1, p)])
uq, inv, ct = np.unique(k7, return_inverse=True, return_counts=True)
f7 = nf_gen(L7, t7); hyp7 = [(None, 0)] + [(p, d) for p in L7 for d in range(1, p)]
agreeE = 0; off = M
for i, p in enumerate(L7):
    for d in range(1, p):
        cnt, out, _ = h1(fault(W7, i, d, L7), hyp7, L7, f7)
        uniq = ct[inv[off:off + M]] == 1; off += M
        agreeE += int((uniq == ((cnt == 1) & (out == x))).sum())
R.eq("e3 oracle unique iff H1' heals", agreeE, 1531530)
R.rec("e4 non-unique by lane %s; wrong %d, empty %d, ambiguous %d" % (dict(per7), st7["wrong"], st7["empty"], st7["amb"]))
lo = [prod((2, 51, 65, 77)) // b for b in (2, 51, 65, 77)]
R.eq("e5 blocks without lane 19", (lo, min(lo) < M), ([255255, 10010, 7854, 6630], True))
wr = dropped(L7, first=True)
R.mutant("e6 first-passing decoder gives WRONG", sum(wr.values()) > 0, "%d wrong, by lane %s" % (sum(wr.values()), dict(wr)))
for p in (17,) + S6:
    ln = tuple(q for q in L8 if q != p); s_, _ = dropped(ln)
    R.rec("lane %d dropped: ambiguous or empty %d / %d" % (p, s_["amb"] + s_["empty"], sum(s_.values())))
R.obs("lane 19 dropped: %d ambiguous or empty of 1531530, %d healed" % (st7["amb"] + st7["empty"], st7["ok"]))

R.node("N8.4f", "Detect-only: 60,330,270 single and double fault words all fail the no-fault check (T10d)", "exhaustive [offline]; contract Model R on singles, clean and a stride of doubles")
DOUB = [((a, p, dp), (b, q, dq)) for (a, p), (b, q) in itertools.combinations(list(enumerate(L8)), 2) for dp in range(1, p) for dq in range(1, q)]
fl1 = sum(int((~nf(fault(W, L8.index(p), d))[0]).sum()) for p, d in SING)
cls_all = all(int((~nf(fault(W, L8.index(p), d))[0]).sum()) == M for p, d in SING)
fl2 = 0; o17 = o19 = 0; m17 = m19 = 0
for (a, p, dp), (b, q, dq) in DOUB:
    w = fault(fault(W, a, dp), b, dq); okb = nf(w)[0]
    fl2 += int((~okb).sum()); cls_all &= int((~okb).sum()) == M
    m17 += int(nf(w, (17,))[0].sum()); m19 += int(nf(w, (19,))[0].sum())
s17 = sum(int(nf(fault(W, L8.index(p), d), (17,))[0].sum()) for p, d in SING)
s19 = sum(int(nf(fault(W, L8.index(p), d), (19,))[0].sum()) for p, d in SING)
R.eq("f1 flagged singles, doubles, every class", (fl1, fl2, cls_all), (2072070, 58258200, True))
R.eq("f2 clean admitted", int(nf(W)[0].sum()), M)
FIVE_SIS = cB8.sisters


def model_r(w):
    a = int(ADDR6[tuple(int(v) for v in w[:6])])
    lanes = {p: C.Reading(p, int(w[i]), "n8", 0) for i, p in enumerate(L8)}
    st = C.State(cB8, lanes, C.Reading(M, a, "n8", 0), {s: C.Reading(s, a, "n8", 0) for s in FIVE_SIS}, C.Reading(M + 1, a, "n8", 0), C.Reading(M - 1, a, "n8", 0), "n8", 0)
    try:
        st.admit(); return "admit"
    except CV as v:
        return "T03f" if "(T03f)" in str(v) else str(v)


gates = Counter(); agreeR = 0; nR = 0
for p, d in SING:
    w = fault(W, L8.index(p), d); ok = nf(w)[0]
    for X in range(M):
        g_ = model_r(w[X]); gates[g_] += 1; agreeR += (g_ == "admit") == bool(ok[X]); nR += 1
for X in range(M):
    g_ = model_r(W[X]); gates["clean " + g_] += 1; agreeR += g_ == "admit"; nR += 1
sx = np.array([97 * i for i in range(310)])
for (a, p, dp), (b, q, dq) in DOUB:
    w = fault(fault(W[sx], a, dp), b, dq); ok = nf(w)[0]
    for r_ in range(310):
        g_ = model_r(w[r_]); gates["double " + g_] += 1; agreeR += (g_ == "admit") == bool(ok[r_]); nR += 1
R.eq("f3 contract Model R refusals by gate", dict(gates), {"T03f": 2072070, "clean admit": 30030, "double T03f": 601400})
R.eq("f4 numpy NF = contract on every routed word", (agreeR, nR), (2703500, 2703500))
mut = {}
for nm, ln in (("{2..17}", S6 + (17,)), ("{2..13,19}", S6 + (19,))):
    t_ = table(ln); f_ = nf_gen(ln, t_); Wl = np.stack([x % p for p in ln], 1).astype(np.int32)
    s1 = sum(int((~f_(fault(Wl, i, d, ln))[0]).sum()) for i, p in enumerate(ln) for d in range(1, p))
    ms = sum(int(f_(fault(fault(Wl, a, dp, ln), b, dq, ln))[0].sum()) for (a, p), (b, q) in itertools.combinations(list(enumerate(ln)), 2) for dp in range(1, p) for dq in range(1, q))
    mut[nm] = (s1, sum(p - 1 for p in ln) * M, ms)
W6 = W[:, :6]
six1 = sum(int(nf(np.concatenate([fault(W6, i, d, S6), W[:, 6:]], 1)[:, :8], ())[0].sum()) for i, p in enumerate(S6) for d in range(1, p))
R.mutant("f5 (i)(ii) seven-lane codes flag all singles, miss some doubles", all(v[0] == v[1] and v[2] > 0 for v in mut.values()), str(mut))
R.mutant("f5 (iii) S6 alone flags no single (every word a codeword)", six1 == 1051050, "%d of 1051050 pass as codewords" % six1)
R.mutant("f5 (iv) one check lane misses", (2072070 - (2072070 - s17)) > 0 and s19 > 0, "17 only: singles missed %d, doubles missed %d; 19 only: %d, %d" % (s17, m17, s19, m19))
ms_ = Counter()
for i in range(310):
    s = C.State.ingest(cB8, 97 * i, "n8", 0)
    for p, d in SING:
        b_ = s.but(lanes={**s.lanes, p: C.Reading(p, s.lanes[p].val + d, "n8", 0)})
        try:
            b_.admit(); ms_["admitted"] += 1
        except CV as v:
            ms_[("T05" if "(T05)" in str(v) else "T03f" if "(T03f)" in str(v) else "other") + (" S6" if p in S6 else " ext")] += 1
R.rec("Model S gate classification on the stride: %s" % dict(ms_))
R.obs("60330270 of 60330270 flagged; contract refuses 2072070 singles and 601400 stride doubles at T03f, admits 30030 clean")

R.node("N8.4g", "Alias barrier C8/19 = 510,510: Y in [30,030, 510,510) rejected; 510,510 is the first alias", "Y exhaustive [offline]")
R.eq("g1", (C8 // 19, min(C8 // p for p in L8), 2 * 3 * 5 * 7 * 11 * 13 * 17), (510510, 510510, 510510))


def words(Y, lanes=L8):
    return np.stack([Y % p for p in lanes], 1).astype(np.int32)


Y = np.arange(30030, 540540, dtype=np.int64)
cy, oy, wy = h1(words(Y))
R.eq("g2 rejected in [30030, 510510)", int((cy[:480480] == 0).sum()), 480480)
fi = int(np.argmax(cy > 0))
R.eq("g3 first passing Y, candidate, hypothesis lane, all of [510510, 540540) pass", (int(Y[fi]), int(oy[fi]), HYP[int(wy[fi])][0], int((cy[480480:] > 0).sum())), (510510, 0, 19, 30030))
g4 = []
for p in L8:
    ln = tuple(q for q in L8 if q != p); t_ = table(ln); bar = C8 // p
    Yp = np.arange(30030, bar + 1, dtype=np.int64)
    addr = t_[tuple(Yp % q for q in ln)]
    hit = addr < M
    g4.append((p, bar, int(hit[:-1].sum()), bool(hit[-1])))
R.eq("g4 per-lane barriers", g4, [(2, 4849845, 0, True), (3, 3233230, 0, True), (5, 1939938, 0, True), (7, 1385670, 0, True), (11, 881790, 0, True), (13, 746130, 0, True), (17, 570570, 0, True), (19, 510510, 0, True)])
Y5 = np.arange(30030, 1100000, dtype=np.int64)
near = np.zeros(Y5.size, bool)
for p in L8:
    ln = tuple(q for q in L8 if q != p); near |= table(ln)[tuple(Y5 % q for q in ln)] < M
R.rec("g5 Y in [30030, 1,100,000) within distance 1 of a legitimate word: %d" % int(near.sum()))
c7y = h1(words(Y[:480480], L7), hyp7, L7, f7)[0]
R.mutant("g6 check lane 19 dropped accepts or heals below 510510", int((c7y > 0).sum()) > 0, "%d words" % int((c7y > 0).sum()))
R.obs("480480 of 480480 rejected; first alias 510510 -> X = 0 via lane 19; per-lane barriers as registered")

R.node("N8.4h", "H1 through the contract on X = 211*i (690,690 admissions)", "143 X x 69 classes x 70 hypotheses, Model R")
XH = np.array([211 * i for i in range(143)])
agreeH = 0; healed = 0; mh = 0
for p, d in SING:
    w = fault(W[XH], L8.index(p), d)
    for r_ in range(143):
        passed = []; mpass = []
        for hp, hd in HYP:
            c = w[r_:r_ + 1] if hp is None else fault(w[r_:r_ + 1], L8.index(hp), -hd)
            ok = model_r(c[0]) == "admit"; agreeH += ok == bool(nf(c)[0][0])
            if ok:
                passed.append((hp, hd))
            if hp is not None:
                j = (L8.index(hp) + 1) % 8
                cm = fault(w[r_:r_ + 1], j, -hd)
                if model_r(cm[0]) == "admit":
                    mpass.append((hp, hd))
        healed += passed == [(p, d)]
        mh += len(mpass) == 1 and mpass == [(p, d)]
clean_ok = sum([model_r(fault(W[X:X + 1], L8.index(hp), -hd)[0] if hp else W[X]) == "admit" for hp, hd in HYP] == [True] + [False] * 69 for X in XH)
R.eq("h1 contract = numpy NF", agreeH, 690690)
R.eq("h2 passing set = {injected}", healed, 9867)
R.eq("h3 clean: no-fault alone", clean_ok, 143)
R.mutant("h4 next-lane healer heals fewer", mh < 9867, "%d of 9867" % mh)
R.obs("690690 admissions agree with numpy; 9867 of 9867 healed through the contract; next-lane mutant heals %d" % mh)

R.node("N8.4i", "Double faults within distance 1 of another codeword = 6 * N3", "all 1,940 double classes [offline]")
mis = 0
for (a, p, dp), (b, q, dq) in DOUB:
    o = oracle(fault(fault(W, a, dp), b, dq)); mis += int(((o >= 0) & (o != x)).sum())
R.eq("i1 miscorrected = 6*N3", (mis, 6 * N3), (6 * N3, mis))
R.rec("i2 miscorrected %d (%s of 58258200), detected-uncorrectable %d" % (mis, "%d/%d" % (mis // gcd(mis, 58258200), 58258200 // gcd(mis, 58258200)), 58258200 - mis))
R.obs("miscorrected %d = 6 * %d; detected-uncorrectable %d" % (mis, N3, 58258200 - mis))

# ---------------- N8.5 [offline]
R.node("N8.5a", "9,970 and 40,000 are at Hamming distance 2 in B8, 3 with lane 23", "the pair")
wa = [40000 % p for p in L8]; wb = [9970 % p for p in L8]
R.eq("a1 difference, differing lanes", (40000 - 9970, [p for p, u, v in zip(L8, wa, wb) if u != v]), (30030, [17, 19]))
R.eq("a2 deltas (9, 9)", ((wb[6] - wa[6]) % 17, (wb[7] - wa[7]) % 19, (wa[6], wa[7]), (wb[6], wb[7])), (9, 9, (16, 5), (8, 14)))
R.eq("a3 lane 23", (40000 % 23, 9970 % 23), (3, 11))
R.obs("differ only on 17 and 19 (deltas 9, 9); lane 23 gives 3 vs 11, distance 3")

N16 = 65536
L9 = L8 + (23,)
R.node("N8.5b", "B8 has distance 2 on [0, 65,536); B8 + {23} has distance 3", "all D in [1, 65,535]; brute force on X = 1009*i")
ag8 = [sum(D % p == 0 for p in L8) for D in range(1, N16)]; ag9 = [sum(D % p == 0 for p in L9) for D in range(1, N16)]
six = [D for D in range(1, N16) if ag8[D - 1] == 6]
pairs2 = sum(N16 - D for D in six)
y16 = np.arange(N16, dtype=np.int64); bf = 0
for i in range(65):
    X0 = 1009 * i
    for ln in (L8, L9):
        bf += int((sum((y16 % p) != (X0 % p) for p in ln) != len(ln) - sum((np.abs(y16 - X0) % p) == 0 for p in ln)).sum())
R.eq("b1 min distance B8, B8+23; brute-force mismatches", (8 - max(ag8), 9 - max(ag9), bf), (2, 3, 0))
R.rec("b2 differences with six-lane agreement %s; unordered pairs at distance 2: %d; 30030 among them: %s" % (six, pairs2, 30030 in six))
R.eq("b3 nine-lane agree max", max(ag9), 6)
mp = lambda ln, k: min(prod(c) for c in itertools.combinations(ln, k))
R.eq("b4 min (n-2)-subset products", (mp(L8, 6), mp(L8, 6) > 65535, mp(L9, 7), mp(L9, 7) > 65535), (30030, False, 510510, True))
R.eq("b5 worst-case 7-lane product B8 vs B8+23 (equal: 'raise' not observed, N8.D3)", (mp(L8, 7), mp(L9, 7)), (510510, 510510))
R.rec("smallest prime separating D = 30030 outside L8: %d" % next(q for q in range(20, 100) if all(q % r for r in range(2, q)) and 30030 % q))
R.obs("B8 distance 2 (six D values, %d pairs), B8+23 distance 3" % pairs2)

R.node("N8.5c", "Exact 16-bit undetected / ambiguous counts for B8 and B8 + {23}", "65,536 words x all single and double classes [offline]")
T7 = table(S6 + (17,))


def member(Wr, ln):
    a = T7[tuple(Wr[:, i] for i in range(7))].astype(np.int64); ok = a < N16
    for i in range(7, len(ln)):
        ok &= a % ln[i] == Wr[:, i]
    return ok


res = {}
for ln in (L8, L9):
    W16 = words(y16, ln); n = len(ln)
    u1 = sum(int(member(fault(W16, i, d, ln), ln).sum()) for i, p in enumerate(ln) for d in range(1, p))
    u2 = 0; ncl = 0; hit9970 = False; mutd = 0
    for (a, p), (b, q) in itertools.combinations(list(enumerate(ln)), 2):
        for dp in range(1, p):
            for dq in range(1, q):
                w = fault(fault(W16, a, dp, ln), b, dq, ln); m_ = member(w, ln); u2 += int(m_.sum()); ncl += 1
                if (p, q, dp, dq) == (17, 19, 9, 9) and ln == L8:
                    hit9970 = bool(m_[40000])
                if ln == L8:
                    mutd += int((T7[tuple(w[:, i] for i in range(7))] < N16).sum())
    ks = np.concatenate([key(W16)] + [key(fault(W16, i, d, ln)) for i, p in enumerate(ln) for d in range(1, p)])
    uq_, ct_ = np.unique(ks, return_counts=True)
    res[n] = (u1, u2, ncl, hit9970, ks.size, uq_.size, int((ct_ > 1).sum()), mutd)
R.eq("c1 B8: singles undetected 0; doubles undetected = 2 * pairs2 > 0; (9970, 40000) among them", (res[8][0], res[8][1], res[8][1] > 0, res[8][3]), (0, 2 * pairs2, True, True))
R.eq("c2 B8+23: 0 and 0 over 3458 classes", (res[9][0], res[9][1], res[9][2]), (0, 0, 3458))
R.eq("c3 ball keys: B8+23 all distinct; B8 words in two balls = 2 * pairs2", (res[9][4], res[9][5], res[8][4], res[8][6]), (6029312, 6029312, 4587520, 2 * pairs2))
R.mutant("c4 membership without lane 19 agreement admits out-of-range doubles", res[8][7] > res[8][1], "%d admitted vs %d" % (res[8][7], res[8][1]))
R.rec("B8 16-bit single-fault words in two balls: %d; key collisions %d of %d" % (res[8][6], res[8][4] - res[8][5], res[8][4]))
R.obs("B8: 0 undetected singles, %d undetected doubles; B8+23: 0 and 0" % res[8][1])
R.finish()
