# venv
"""N1 run: Phase 1 sequential atom removal (drop one lane at a time) as negative controls. CRAM run.
Exact integers only. numpy appears only as int64 arrays in section N1.2b. Prereg: prereg.md (registered, unchanged).
`python3 -I run.py quick` is a debugging mode with smaller windows (never used for the recorded run)."""
import sys, re, time, subprocess, zipfile, io
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
import numpy as np
from math import gcd, lcm
from collections import Counter, defaultdict

QUICK = len(sys.argv) > 1 and sys.argv[1] == "quick"
T0 = time.monotonic_ns()
S6 = (2, 3, 5, 7, 11, 13)
M = 30030
REPO = "/home/user/Theory-of-the-One"
RES = {}          # node id -> (status, summary)


def ms():
    return (time.monotonic_ns() - T0) // 10 ** 6


def node(nid, ok, summary):
    RES[nid] = ("PASS" if ok else "FAIL", summary)
    print("NODE %s: %s | %s | t=%d ms" % (nid, RES[nid][0], summary, ms()), flush=True)


def head(s):
    print("\n" + "=" * 100 + "\n" + s + "\n" + "=" * 100, flush=True)


def lcg_values(seed, n, lo, hi):
    s, out, span = seed, [], hi - lo + 1
    for _ in range(n):
        s = (6364136223846793005 * s + 1442695040888963407) % (1 << 64)
        out.append(lo + ((s >> 20) % span))
    return out


# ---------------------------------------------------------------- windows (prereg section 2)
W1_FIXED = [0, 1, -1, 2, -2, 29, 30029, 30030, 30031, -29, -30029, -30030, -30031, 60060, -60060, 15014, 15015, -15014, -15015, 12345, 54321,
            1000000, -1000000, 100000000, -100000000, 400000000, -400000000, 450000000]
W5_FIXED = [0, 1, -1, 2, 29, 12345, -12345, 30029, 30030, 30031, -30030, 54321, 60060, -60060, 100000, -100000, 1000000, -1000000, 100000000, -100000000]
W1 = W1_FIXED + lcg_values(20261230, 1172, -400000000, 400000000)
W5 = W5_FIXED + lcg_values(20261231, 280, -100000000, 100000000)
WL = [10 ** 9, -10 ** 9, 10 ** 12, -10 ** 12, 10 ** 30, -10 ** 30]
W0 = list(range(M))
X4 = list(range(-30030, 60060))
if QUICK:
    W0 = list(range(0, M, 97)); W1 = W1[:60]; W5 = W5[:24]; X4 = list(range(-30030, 60060, 211))
print("N1 run. mode:", "QUICK (debug only)" if QUICK else "RECORDED RUN")
print("windows: |W0| = %d, |W1| = %d (fixed %d + LCG 1172, seed 20261230), |W5| = %d (fixed %d + LCG 280, seed 20261231), |WL| = %d, |X4| = %d"
      % (len(W0), len(W1), len(W1_FIXED), len(W5), len(W5_FIXED), len(WL), len(X4)))
print("W1 first 6 LCG values:", W1[28:34], "| W5 first 6 LCG values:", W5[20:26])

SIS6 = (260, 365, 584, 819, 242, 1332)
SIS5 = (260, 365, 584, 819, 242)
DOC_SETS = {2: {260, 584, 242, 1332}, 3: {819, 1332}, 5: {260, 365}, 7: {819}, 11: {242}, 13: {260, 819}}
A5_SETS = {2: {260, 584, 242}, 3: {819}, 5: {260, 365}, 7: {819}, 11: {242}, 13: {260, 819}}
DOC_ROOT_LOSS = {1: set(), 2: {6, 10, 14, 22, 26}, 3: {6}, 5: {10}, 7: {14}, 11: {22}, 13: {26}}
DOC_T21 = {2: 15015, 3: 10010, 5: 6006, 7: 4290, 11: 2730, 13: 2310}
FIRST_NAMED = {2: 260, 3: 819, 5: 260, 7: 819, 11: 242, 13: 260}     # prereg N1.2c: the first failing sister in the configured order
ROOTS = (6, 10, 14, 22, 26)
E = {p: (M // p) * pow(M // p, -1, p) for p in S6}      # CRT idempotents (extended Euclid inverse)

# ---------------------------------------------------------------- contract preflight (before any data)
head("CRAM PREFLIGHT: setup and the four controls, one block per configuration used (before any data)")
CA, cfgA = cp.preflight("N1 config A: six-sister schedule {260,365,584,819,242,1332}", sisters=SIS6,
                        reads=("State.sheet11 (N1.4)", "none else; lock/defect arithmetic through State.admit"))
CA5, cfgA5 = cp.preflight("N1 config A5: five-sister schedule {260,365,584,819,242} (localization control: 1332 omitted)", sisters=SIS5,
                          reads=("none; lock arithmetic through State.admit",))
CB, cfgB = cp.preflight("N1 config B: A plus coprime sisters 23, 37, 73 and extension lanes 17, 19 (Lane-1 binding tests)",
                        sisters=SIS6 + (23, 37, 73), extension=(17, 19), reads=("none; admission only",))


class Harness:
    def __init__(self, C, cfg):
        self.C, self.cfg, self.CV = C, cfg, C.ContractViolation
        self.d = {a: gcd(M, a) for a in cfg.sisters}

    def ingest(self, x, source="N1-base", event=0):
        return self.C.State.ingest(self.cfg, x, source, event)

    def module(self, st):
        """The contract's own State.admit outcome as a string."""
        try:
            st.admit()
            return "ADMITTED"
        except self.CV as v:
            return str(v)

    def plus(self, r, n=1):
        return self.C.Reading(r.mod, r.val + n, r.source, r.event)

    def variant(self, st, bind_source=True, bind_event=True, prim_skip=(), lock_drop=None, lock_on=True,
                pairwise_on=True, lifted_on=True, defect_on=True):
        """admit_variant: a line-for-line copy of State.admit with switches (prereg section 3)."""
        tag = (st.source, st.event)
        for r in list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star):
            if (bind_source and r.source != tag[0]) or (bind_event and r.event != tag[1]):
                return "gate 4 (O8): SameSource / event binding failed"
        for p in S6:
            if p in prim_skip:
                continue
            if st.g.val % p != st.lanes[p].val:
                return "gate 4 (T05): lane %d disagrees with the shell reading" % p
        views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low, *st.star[2:]]
        if lock_on:
            ML = M if lock_drop is None else M // lock_drop
            for s in views:
                d = gcd(ML, s.mod)
                if (s.val - st.g.val) % d:
                    return "gate 4 (T05): sister %d out of lock mod %d" % (s.mod, d)
        if pairwise_on:
            for i in range(len(views)):
                for j in range(i + 1, len(views)):
                    d = gcd(views[i].mod, views[j].mod)
                    if (views[i].val - views[j].val) % d:
                        return "gate 4 (T05): sisters %d and %d out of lock mod %d" % (views[i].mod, views[j].mod, d)
        if lifted_on:
            for r in (st.g, st.adj) if st.star else ():
                if st.star[0].val % r.mod != r.val:
                    return "gate 4 (T05): lifted shell out of lock mod %d" % r.mod
        if defect_on:
            G, A = st.pair()
            kappa = self.C._signed((G.val - A.val) % G.mod, G.mod)
            for r in views:
                if (r.val - A.val - A.mod * kappa) % r.mod:
                    return "gate 4 (T03f): defect D_%d != 0" % r.mod
        return "ADMITTED"

    def f1(self, st, p, f):
        """Lane-p-only fault of the shell, primary tray kept self-consistent (prereg F1)."""
        g2 = (st.g.val + f * E[p]) % M
        lanes = dict(st.lanes)
        lanes[p] = self.C.Reading(p, g2, st.source, st.event)
        return st.but(g=self.C.Reading(M, g2, st.source, st.event), lanes=lanes)

    def f2(self, st, p, f):
        """Register-only fault: lane p register shifted, shell untouched (prereg F2)."""
        lanes = dict(st.lanes)
        lanes[p] = self.C.Reading(p, st.lanes[p].val + f, st.source, st.event)
        return st.but(lanes=lanes)

    def diag(self, st):
        """Sisters whose primary lock fails, in configured order, by the module's own expression."""
        return tuple(a for a, s in st.sis.items() if (s.val - st.g.val) % self.d[a])


HA, HA5, HB = Harness(CA, cfgA), Harness(CA5, cfgA5), Harness(CB, cfgB)


def cat(msg):
    if msg == "ADMITTED":
        return "ADMITTED"
    m = re.match(r"gate 4 \((\w+)\): (.*)", msg)
    g, rest = m.group(1), m.group(2)
    if g == "T05":
        for key, name in (("sisters ", "T05-pairwise"), ("sister ", "T05-sister-lock"), ("lane ", "T05-lane"), ("lifted", "T05-lifted")):
            if rest.startswith(key):
                return name
    return g


EQ = {"checked": 0, "mismatch": 0, "first": None}
FB = {}          # first failing instance per sweep label


def eq_check(H, st, out_module):
    """N1.0: the default-switch variant must return the module's own outcome string."""
    EQ["checked"] += 1
    v = H.variant(st)
    if v != out_module:
        EQ["mismatch"] += 1
        if EQ["first"] is None:
            EQ["first"] = (out_module, v)


# ================================================================ N1.0 part 1: idempotents
head("N1.0 (part 1) exact check of the CRT idempotents E_p (exhaustive over the six lanes)")
e_ok = all(E[p] % p == 1 and all(E[p] % q == 0 for q in S6 if q != p) and 0 < E[p] < M for p in S6)
print("E_p =", {p: E[p] for p in S6}, "| all satisfy E_p = 1 mod p and 0 mod every other lane:", e_ok)

# ================================================================ N1.1
head("N1.1 T21 universal address collision (offline exact-integer section; exhaustive over W0 = [0, 30030) per dropped lane)")


def fibres_without(drop):
    keep = [q for q in S6 if q not in drop]
    fib = {}
    for x in range(M):
        fib.setdefault(tuple(x % q for q in keep), []).append(x)
    return fib


base_fib = fibres_without(())
base_ok = (len(base_fib) == M)
print("baseline, unbroken S6: distinct six-tuples = %d of %d addresses (injective: %s)" % (len(base_fib), M, base_ok))
n11_ok = base_ok
tot_checks = 0
rows11 = []
FIB = {}
for p in S6:
    fib = fibres_without((p,))
    FIB[p] = fib
    nd = len(fib)
    sizes = sorted(set(len(v) for v in fib.values()))
    t0 = tuple(0 % q for q in S6 if q != p)
    least = min(x for x in fib[t0] if x > 0)
    t_m = tuple((M // p) % q for q in S6 if q != p)
    indep = len({x % (M // p) for x in range(M)})
    ok = (nd == DOC_T21[p] == M // p) and sizes == [p] and t0 == t_m and least == M // p and indep == nd
    n11_ok = n11_ok and ok
    tot_checks += M
    rows11.append((p, nd, DOC_T21[p], sizes, least, indep, ok))
    print("  drop %2d: distinct tuples %5d (source states %5d, 30030/p = %5d) | fibre sizes %s | tuple(0) == tuple(%d): %s | least positive x with tuple(x)=tuple(0): %d | independent count %d | %s"
          % (p, nd, DOC_T21[p], M // p, sizes, M // p, t0 == t_m, least, indep, "ok" if ok else "MISMATCH"))
fib1 = fibres_without(())     # the Lane-1 row: dropping the modulus-1 lane changes no tuple
print("  drop  1 (Lane 1, x mod 1 = 0 carries no phase): distinct tuples %d, fibre sizes %s (recorded)" % (len(fib1), sorted(set(len(v) for v in fib1.values()))))
print("  checks: 6 x %d = %d over S6, plus the Lane-1 row %d = %d; the source states 210,210 checks in T21 (printed side by side: %d vs 210210)"
      % (M, tot_checks, M, tot_checks + M, tot_checks + M))
m1 = all(DOC_T21[p] != M for p in S6)
print("  mutant m1 (claim '30030 distinct tuples after dropping p') is false for all six p:", m1)
m2_rows = []
for i, p in enumerate(S6):
    for q in S6[i + 1:]:
        f2_ = fibres_without((p, q))
        sz = sorted(set(len(v) for v in f2_.values()))
        m2_rows.append((p, q, len(f2_), sz, len(f2_) != M // p and len(f2_) != M // q and len(f2_) == M // (p * q) and sz == [p * q]))
m2 = all(r[4] for r in m2_rows)
print("  mutant m2: two-lane drops (15 pairs): distinct tuples = 30030/(pq), fibre size pq; single-drop gate fails for all 15 pairs:", m2)
print("    ", [(p, q, n, s[0]) for p, q, n, s, _ in m2_rows])
n11_ok = n11_ok and m1 and m2
node("N1.1", n11_ok, "distinct tuples on S6 minus p: " + ", ".join("%d:%d" % (r[0], r[1]) for r in rows11) +
     "; fibre size p; X=0 meets X=30030/p; baseline %d; checks %d (+%d Lane-1 = %d)" % (len(base_fib), tot_checks, M, tot_checks + M))

# ================================================================ N1.2a
head("N1.2a sister-lock collapse matrix by gcd (schedule {260,365,584,819,242,1332})")
gcd_sets = {p: {a for a in SIS6 if gcd(M, a) % p == 0} for p in S6}
print("d = gcd(M, a):", {a: gcd(M, a) for a in SIS6})
for p in S6:
    red = {a: (gcd(M, a), gcd(M, a) // p, "VACUOUS" if gcd(M, a) == p else "") for a in sorted(gcd_sets[p])}
    print("  drop %2d: sisters whose lock loses lane %d = %s | source says %s | equal: %s | lock d -> d/p: %s"
          % (p, p, sorted(gcd_sets[p]), sorted(DOC_SETS[p]), gcd_sets[p] == DOC_SETS[p], red))
pw = {(SIS6[i], SIS6[j]): gcd(SIS6[i], SIS6[j]) for i in range(6) for j in range(i + 1, 6)}
print("pairwise sister gcds (sister-to-sister locks, which do not involve the primary tray):", pw)
print("  mod 9 occurs only for the pair:", [k for k, v in pw.items() if v == 9], "; the primary locks are mod gcd(M,a) = squarefree (mod 3 for 819 via 273, for 1332 via 6)")
wrong = [{**DOC_SETS, 7: {242}}, {**DOC_SETS, 2: DOC_SETS[2] | {365}}, {**DOC_SETS, 3: {819}}]
mut_ok = all(w != gcd_sets for w in wrong)
a_ok = gcd_sets == DOC_SETS and mut_ok
print("  mutants (three wrong tables) compare unequal to the gcd result:", mut_ok)
node("N1.2a", a_ok, "gcd sets equal the source's six sets: " + "; ".join("%d:%s" % (p, sorted(gcd_sets[p])) for p in S6) + ("; wrong tables unequal 3 of 3" if mut_ok else "; MUTANT TABLES NOT ALL UNEQUAL"))

# ================================================================ N1.2b
head("N1.2b full-period exhaustive lock arithmetic (offline exact-integer section; numpy int64 arrays, checked against pure Python)")


def lock_sweep(sisters):
    res, CH = {}, 1 << 20
    for a in sisters:
        L, d = lcm(M, a), gcd(M, a)
        det = {(p, f): 0 for p in S6 for f in range(1, p)}
        detm = dict(det)
        for start in range(0, L, CH):
            X = np.arange(start, min(L, start + CH), dtype=np.int64)
            r = X % M
            s = X % a
            for p in S6:
                dm = d // gcd(d, p)
                for f in range(1, p):
                    rf = (r + f * E[p]) % M
                    diff = s - rf
                    det[(p, f)] += int(np.count_nonzero(diff % d))
                    detm[(p, f)] += int(np.count_nonzero(diff % dm))
        res[a] = (L, d, det, detm)
        print("  sister %4d: period lcm(M,a) = %7d, d = %3d, swept (%d X) x 35 faults x 2 lock variants | t=%d ms" % (a, L, d, L, ms()), flush=True)
    return res


def lock_py(a):
    L, d = lcm(M, a), gcd(M, a)
    det = {(p, f): 0 for p in S6 for f in range(1, p)}
    for x in range(L):
        r, s = x % M, x % a
        for p in S6:
            ep = E[p]
            for f in range(1, p):
                if (s - (r + f * ep) % M) % d:
                    det[(p, f)] += 1
    return det


sweep_sisters = (260, 819) if QUICK else SIS6
sw = lock_sweep(sweep_sisters)
tot_X = sum(v[0] for v in sw.values())
n_eval = tot_X * 35
partial, support_ok, mutant_zero = [], True, True
support = {p: set() for p in S6}
for a in sweep_sisters:
    L, d, det, detm = sw[a]
    for (p, f), c in det.items():
        if c not in (0, L):
            partial.append((a, p, f, c, L))
        if (c == L) != (d % p == 0) or (c != 0 and c != L):
            support_ok = False
        if c == L:
            support[p].add(a)
    if any(v != 0 for v in detm.values()):
        mutant_zero = False
print("  X swept in total: %d (every authentic primary/sister pair once per sister); fault values per X: 35; lock evaluations per variant: %d" % (tot_X, n_eval))
print("  (source: T30 counts 1,051,050 = 35 x 30,030 single-lane faults over [0, 30,030); here each sister is swept over its whole period lcm(M,a))")
print("  partial cells (neither all nor none):", partial)
for a in sweep_sisters:
    L, d, det, detm = sw[a]
    print("  sister %4d d=%3d | lanes detected at ALL X: %s | detections with lane p ignored: %d" %
          (a, d, [p for p in S6 if all(det[(p, f)] == L for f in range(1, p))], sum(detm.values())))
orc_ok = True
for a in (260, 819):
    dp = lock_py(a)
    same = dp == sw[a][2]
    orc_ok = orc_ok and same
    print("  oracle: pure-Python recomputation for sister %d (%d X x 35 faults) equals the numpy counts: %s" % (a, lcm(M, a), same))
sets_ok = all(support[p] == DOC_SETS[p] for p in S6) if not QUICK else True
b_ok = (not partial) and support_ok and mutant_zero and orc_ok and sets_ok
print("  support equals the doc sets for every lane:", sets_ok, "| lane-ignored lock detects 0 in every cell:", mutant_zero)
node("N1.2b", b_ok, "full-period sweep: %d X, %d lock evaluations per variant, 0 partial cells (%d), detected iff p | gcd(M,a), lane-ignored lock detections 0, oracle equal" % (tot_X, n_eval, len(partial)))


# ================================================================ N1.2c / N1.2d / N1.6 (c): contract-level sweeps
def sweep(H, expected, with_v1, label):
    """Exhaustive over W0 (every address), all 35 F1 faults. Returns per-lane stats."""
    st_ = {p: Counter() for p in S6}
    sig = {p: Counter() for p in S6}
    msg = {p: Counter() for p in S6}
    genuine_ok = 0
    FB.setdefault(label, None)
    for x in W0:
        st = H.ingest(x)
        o = H.module(st)
        genuine_ok += (o == "ADMITTED")
        if o != "ADMITTED" and FB[label] is None:
            FB[label] = ("genuine state refused", x, o)
        do_eq = (x % 11 == 0)
        eq_check(H, st, o)                      # N1.0: genuine states at every address of W0
        for p in S6:
            exp = expected[p]
            for f in range(1, p):
                s2 = H.f1(st, p, f)
                o0 = H.module(s2)
                dg = H.diag(s2)
                c = st_[p]
                c["n"] += 1
                if o0 != "ADMITTED":
                    c["refused"] += 1
                if o0.startswith("gate 4 (T05): sister "):
                    c["lock_gate"] += 1
                    if dg and int(o0.split()[4]) == dg[0]:
                        c["named_first"] += 1
                    if int(o0.split()[4]) == FIRST_NAMED[p]:
                        c["named_expected"] += 1
                if set(dg) == exp:
                    c["sig_ok"] += 1
                if (o0 == "ADMITTED" or set(dg) != exp or not o0.startswith("gate 4 (T05): sister ")
                        or int(o0.split()[4]) != FIRST_NAMED[p]) and FB[label] is None:
                    FB[label] = ("F1 fault outside the prediction", (x, p, f), o0, dg)
                sig[p][dg] += 1
                msg[p][o0] += 1
                if with_v1:
                    o1 = H.variant(s2, lock_drop=p, defect_on=False)
                    if o1 == "ADMITTED":
                        c["v1_admitted"] += 1
                if do_eq:
                    eq_check(H, s2, o0)
    return st_, sig, msg, genuine_ok


head("N1.2c / N1.2d window W0 (every address, 35 F1 faults each), configuration A: module admit (lane present) and V1 (lane-p lock ignored, defect gate off)")
stA, sigA, msgA, genA = sweep(HA, DOC_SETS, True, "A")
NA = sum(stA[p]["n"] for p in S6)
print("genuine states admitted: %d of %d" % (genA, len(W0)))
print("%-5s %9s %9s %10s %11s %9s %8s %12s" % ("lane", "N", "refused", "T05-lock", "named-first", "named=pre", "sig==doc", "V1-admitted"))
for p in S6:
    c = stA[p]
    print("%-5d %9d %9d %10d %11d %9d %8d %12d" % (p, c["n"], c["refused"], c["lock_gate"], c["named_first"], c["named_expected"], c["sig_ok"], c["v1_admitted"]))
print("%-5s %9d %9d %10d %11d %9d %8d %12d" % ("all", NA, sum(stA[p]["refused"] for p in S6), sum(stA[p]["lock_gate"] for p in S6),
                                             sum(stA[p]["named_first"] for p in S6), sum(stA[p]["named_expected"] for p in S6),
                                             sum(stA[p]["sig_ok"] for p in S6), sum(stA[p]["v1_admitted"] for p in S6)))
print("first failing instance in this sweep (None = no instance outside the prediction):", FB["A"])
print("fault universe over W0: 35 x %d = %d (source T30: 1,051,050 over [0, 30,030))" % (len(W0), 35 * len(W0)))
print("module refusal strings per lane (first-failing-sister message only):")
for p in S6:
    print("   lane %2d:" % p, dict(msgA[p]))
c0_W0 = (genA == len(W0) and all(stA[p]["refused"] == stA[p]["n"] == stA[p]["lock_gate"] == stA[p]["named_first"] == stA[p]["named_expected"] == stA[p]["sig_ok"] for p in S6))
v1_W0 = all(stA[p]["v1_admitted"] == stA[p]["n"] for p in S6)

head("N1.2c / N1.2d window W1 (1,200 signed values, 35 F1 and 35 F2 faults each), configuration A: V0, V1, V2 on F1; V0, V3 on F2")
stW1 = {p: Counter() for p in S6}
gen1 = 0
v2cats = Counter()
for x in W1:
    st = HA.ingest(x)
    assert not st.star, "W1 value %d is lifted" % x
    o = HA.module(st)
    gen1 += (o == "ADMITTED")
    eq_check(HA, st, o)
    for s2 in [st.but(g=HA.plus(st.g))] + [st.but(adj=HA.plus(st.adj)), st.but(low=HA.plus(st.low))] + \
            [st.but(sis={**st.sis, a: HA.plus(r)}) for a, r in st.sis.items()] + [st.but(lanes={**st.lanes, p: HA.plus(r)}) for p, r in st.lanes.items()]:
        eq_check(HA, s2, HA.module(s2))
    for p in S6:
        for f in range(1, p):
            s2 = HA.f1(st, p, f)
            o0 = HA.module(s2)
            eq_check(HA, s2, o0)
            c = stW1[p]
            c["F1n"] += 1
            c["F1refused"] += (o0 != "ADMITTED")
            if o0.startswith("gate 4 (T05): sister "):
                c["F1lock"] += 1
                dg = HA.diag(s2)
                if dg and int(o0.split()[4]) == dg[0]:
                    c["F1named"] += 1
            c["F1sig"] += (set(HA.diag(s2)) == DOC_SETS[p])
            c["V1adm"] += (HA.variant(s2, lock_drop=p, defect_on=False) == "ADMITTED")
            o2 = HA.variant(s2, lock_drop=p, defect_on=True)
            c["V2adm"] += (o2 == "ADMITTED")
            v2cats[cat(o2)] += 1
            s3 = HA.f2(st, p, f)
            o3 = HA.module(s3)
            eq_check(HA, s3, o3)
            c["F2n"] += 1
            c["F2refused"] += (o3 != "ADMITTED")
            c["F2lane"] += o3.startswith("gate 4 (T05): lane ")
            c["V3adm"] += (HA.variant(s3, prim_skip=(p,)) == "ADMITTED")
print("genuine states admitted: %d of %d" % (gen1, len(W1)))
print("%-5s %7s %9s %9s %9s %8s %8s %8s | %7s %9s %10s %8s" % ("lane", "F1 N", "refused", "T05-lock", "named", "sig==doc", "V1 adm", "V2 adm", "F2 N", "refused", "T05-lane", "V3 adm"))
for p in S6:
    c = stW1[p]
    print("%-5d %7d %9d %9d %9d %8d %8d %8d | %7d %9d %10d %8d" % (p, c["F1n"], c["F1refused"], c["F1lock"], c["F1named"], c["F1sig"], c["V1adm"], c["V2adm"],
                                                                   c["F2n"], c["F2refused"], c["F2lane"], c["V3adm"]))
N1w = sum(stW1[p]["F1n"] for p in S6)
tt = lambda key: sum(stW1[p][key] for p in S6)
print("%-5s %7d %9d %9d %9d %8d %8d %8d | %7d %9d %10d %8d" % ("all", N1w, tt("F1refused"), tt("F1lock"), tt("F1named"), tt("F1sig"), tt("V1adm"), tt("V2adm"),
                                                             tt("F2n"), tt("F2refused"), tt("F2lane"), tt("V3adm")))
print("V2 (lane-p lock ignored, defect gate kept): outcome categories over %d faults: %s" % (N1w, dict(v2cats)))
c0_W1 = (gen1 == len(W1) and all(stW1[p]["F1refused"] == stW1[p]["F1n"] == stW1[p]["F1lock"] == stW1[p]["F1named"] == stW1[p]["F1sig"] for p in S6))
v1_W1 = all(stW1[p]["V1adm"] == stW1[p]["F1n"] for p in S6)
v3_W1 = all(stW1[p]["V3adm"] == stW1[p]["F2n"] and stW1[p]["F2refused"] == stW1[p]["F2n"] == stW1[p]["F2lane"] for p in S6)
v2_W1 = (tt("V2adm") == 0 and set(v2cats) == {"T03f"})

head("N1.2d recorded only: lifted window WL (first star lift passed), configuration A, V0 / V1 / V2 on F1 faults")
lift = {"V0": Counter(), "V1": Counter(), "V2": Counter()}
for x in WL:
    st = HA.ingest(x)
    assert st.star, "WL value not lifted"
    assert HA.module(st) == "ADMITTED"
    for p in S6:
        for f in range(1, p):
            s2 = HA.f1(st, p, f)
            lift["V0"][cat(HA.module(s2))] += 1
            lift["V1"][cat(HA.variant(s2, lock_drop=p, defect_on=False))] += 1
            lift["V2"][cat(HA.variant(s2, lock_drop=p, defect_on=True))] += 1
print("  states: %d lifted values x 35 faults = %d; outcome categories: %s" % (len(WL), len(WL) * 35, {k: dict(v) for k, v in lift.items()}))

node("N1.2c", c0_W0 and c0_W1, "lane present: module refuses every F1 fault at the sister-lock gate: W0 %d of %d, W1 %d of %d; named sister = first failing; failing set = doc set in all; genuine admitted %d of %d and %d of %d"
     % (sum(stA[p]["refused"] for p in S6), NA, tt("F1refused"), N1w, genA, len(W0), gen1, len(W1)))
node("N1.2d", v1_W0 and v1_W1 and v3_W1 and c0_W0 and c0_W1 and mut_ok,
     "lane removed from the admission: V1 (lock ignores lane p, defect off) admits W0 %d of %d and W1 %d of %d F1 faults while V0 refuses them all; V3 (lane register gate ignores p) admits %d of %d F2 faults while V0 refuses %d of %d; "
     "recorded V2 (defect gate kept) admits %d of %d, all refused at gate T03f: %s"
     % (sum(stA[p]["v1_admitted"] for p in S6), NA, tt("V1adm"), N1w, tt("V3adm"), tt("F2n"), tt("F2refused"), tt("F2n"), tt("V2adm"), N1w, v2_W1))

# ================================================================ N1.3
head("N1.3 root orders dropped (offline exact-integer section; exhaustive over W0, per dropped lane q)")
DIVS = [n for n in range(1, M + 1) if M % n == 0]
print("divisors of 30030: %d (expected 64)" % len(DIVS))
KID = {}
for q in (1,) + S6:
    fib = fibres_without(()) if q == 1 else FIB[q]
    ids = {}
    for i, key in enumerate(fib):
        for x in fib[key]:
            ids[x] = i
    KID[q] = ([ids[x] for x in range(M)], len(fib))


def readable(q, n):
    kid, nf = KID[q]
    first = [-1] * nf
    for x in range(M):
        v, k = x % n, kid[x]
        if first[k] < 0:
            first[k] = v
        elif first[k] != v:
            return False
    return True


lost = {q: {n for n in ROOTS if not readable(q, n)} for q in (1,) + S6}
dec_err, wit_ok, stuck_ok = 0, True, True
stuck_rows = []
for q in (1,) + S6:
    for n in ROOTS:
        p = n // 2
        if q not in lost or n not in lost[q]:
            for x in range(M):                      # decoder from the remaining lanes
                a2 = x % 2
                ap = x % p
                if ap + p * ((a2 - ap) % 2) != x % n:
                    dec_err += 1
        else:
            t_a = tuple(0 % r for r in S6 if r != q)
            t_b = tuple((M // q) % r for r in S6 if r != q)
            wit_ok = wit_ok and (t_a == t_b) and (0 % n != (M // q) % n)
            wrong = 0
            for x in range(M):                      # decoder with the missing lane stuck at 0
                a2 = 0 if q == 2 else x % 2
                ap = 0 if q == p else x % p
                if ap + p * ((a2 - ap) % 2) != x % n:
                    wrong += 1
            stuck_rows.append((q, n, wrong, M * (q - 1) // q))
            stuck_ok = stuck_ok and wrong == M * (q - 1) // q
print("  lost root orders per dropped lane (computed): %s" % {q: sorted(lost[q]) for q in (1,) + S6})
print("  source says                                  : %s" % {q: sorted(DOC_ROOT_LOSS[q]) for q in (1,) + S6})
loss_ok = all(lost[q] == DOC_ROOT_LOSS[q] for q in (1,) + S6)
print("  equal:", loss_ok, "| decoder errors on readable cells (all x): %d | collision witnesses (x=0 vs x=30030/q) differ in x mod n on all lost cells: %s" % (dec_err, wit_ok))
print("  stuck-at-0 decoder wrong reads on lost cells (q, n, wrong, 30030*(q-1)/q):", stuck_rows)
div_mis, div_cells = 0, 0
for q in S6:
    for n in DIVS:
        div_cells += 1
        if readable(q, n) != (n % q != 0):
            div_mis += 1
lane1_all = all(readable(1, n) for n in DIVS)
print("  all 64 divisors n, six lanes of S6: %d cells, mismatches of 'readable iff q does not divide n': %d | Lane-1 row readable for all 64: %s" % (div_cells, div_mis, lane1_all))
wrong_loss = [{**DOC_ROOT_LOSS, 3: {6, 10}}, {**DOC_ROOT_LOSS, 13: {6}}, {**DOC_ROOT_LOSS, 2: {6, 10, 14, 22}}]
mut3 = all(w != lost for w in wrong_loss)
print("  mutants (three wrong loss tables) unequal to the computed table:", mut3)
node("N1.3", loss_ok and dec_err == 0 and wit_ok and stuck_ok and div_mis == 0 and lane1_all and mut3,
     "lost root orders: drop2 %s, drop3 %s, drop5 %s, drop7 %s, drop11 %s, drop13 %s; decoder errors %d; stuck-at-0 wrong reads 30030*(q-1)/q on every lost cell; 64-divisor rule %d mismatches of %d cells"
     % tuple([sorted(lost[q]) for q in S6] + [dec_err, div_mis, div_cells]))

# ================================================================ N1.4
head("N1.4 Lane 11 and the 2,730 x 11 foliation (CRAM section, configuration A)")
pairs = {(x % 2730, x % 11) for x in range(M)}
bij = len(pairs) == 2730 * 11 == M
print("  (a) (x mod 2730, x mod 11) over [0, 30030): %d distinct pairs of %d cells of Z/2730 x Z/11: bijection %s" % (len(pairs), 2730 * 11, bij))
inv_ok = (2730 * 6) % 11 == 1 and pow(2730, -1, 11) == 6
mis_mod_f1 = mis_mod_f2 = mis_f1_f2 = 0
sheet = {}
for x in X4:
    k_mod = HA.ingest(x).sheet11()
    k_f1 = (6 * ((x % 11) - (x % 2730))) % 11
    k_f2 = (x % M) // 2730
    mis_mod_f1 += (k_mod != k_f1)
    mis_mod_f2 += (k_mod != k_f2)
    mis_f1_f2 += (k_f1 != k_f2)
    sheet[x] = k_mod
print("  (b) sheet index on X4 (%d signed x): module State.sheet11 vs literal 6*((x mod 11)-(x mod 2730)) mod 11: %d mismatches; module vs (x mod 30030)//2730: %d; the two formulas: %d" %
      (len(X4), mis_mod_f1, mis_mod_f2, mis_f1_f2))
print("      2730*6 mod 11 = %d (6 is the inverse of 2730 mod 11: %s); module pow(2730,-1,11) = %d" % ((2730 * 6) % 11, inv_ok, pow(2730, -1, 11)))
fib11 = FIB[11]
full_sheets = sum(1 for fibr in fib11.values() if len(fibr) == 11 and {x // 2730 for x in fibr} == set(range(11)))
print("  (c) lane 11 removed: distinct tuples %d, fibre sizes %s, fibres holding all eleven sheet indices 0..10: %d of %d" %
      (len(fib11), sorted(set(len(v) for v in fib11.values())), full_sheets, len(fib11)))
try:
    CA.Config(tuple(a for a in SIS6 if a != 242))
    cov_msg, cov_ok = "NOT REFUSED", False
except CA.ContractViolation as v:
    cov_msg, cov_ok = str(v), "missing [11]" in str(v)
print("  (d) coverage gate on schedule A without sister 242: %s | names 11: %s" % (cov_msg, cov_ok))
exc = Counter()
for p in S6:
    try:
        s0 = HA.ingest(12345)
        s0.but(lanes={q: r for q, r in s0.lanes.items() if q != p}).admit()
        exc[(p, "no exception")] += 1
    except Exception as e:
        exc[(p, type(e).__name__)] += 1
print("  recorded: State.admit with the lane-p register absent, per p: %s" % dict(exc))
k_sample = [HA.ingest(x).sheet11() for x in range(M)]
cm = {}
for const in (2, 5):
    cm[const] = sum(1 for x in range(M) if (const * ((x % 11) - (x % 2730))) % 11 != k_sample[x])
print("  mutants: sheet formula with constant 2 disagrees with the module at %d of %d addresses; constant 5 at %d" % (cm[2], M, cm[5]))
n14 = bij and mis_mod_f1 == 0 and mis_mod_f2 == 0 and mis_f1_f2 == 0 and inv_ok and len(fib11) == 2730 and full_sheets == 2730 and cov_ok and cm[2] > 0 and cm[5] > 0
node("N1.4", n14, "x->(x mod 2730, x mod 11) bijection onto 30030 cells; sheet index module vs formulas 0 mismatches on %d x; lane 11 dropped leaves %d tuples, %d of %d fibres hold all 11 sheets; coverage gate without 242 names 11"
     % (len(X4), len(fib11), full_sheets, len(fib11)))

# ================================================================ N1.5
head("N1.5 Lane 1: SameSource / event binding (CRAM section, configuration B, window W5)")
READ = [("adj", 30031), ("low", 30029), ("sis", 23), ("sis", 37), ("sis", 73), ("lane", 17), ("lane", 19)]
K5 = (1, 2, 3, -1, -2)
VARS = {"V0": None, "B1": dict(bind_event=False), "B2": dict(bind_source=False), "B3": dict(bind_source=False, bind_event=False)}


def get_r(st, kind, c):
    return st.adj if kind == "adj" else st.low if kind == "low" else st.sis[c] if kind == "sis" else st.lanes[c]


def put_r(st, kind, c, r):
    if kind == "adj":
        return st.but(adj=r)
    if kind == "low":
        return st.but(low=r)
    if kind == "sis":
        return st.but(sis={**st.sis, c: r})
    return st.but(lanes={**st.lanes, c: r})


TAB = {k: {v: Counter() for v in VARS} for k in ("S-A", "S-B", "S-C", "S-D", "S-E")}
SBSPLIT = defaultdict(Counter)
NINST = Counter()
val_ident_viol = 0


def run_splice(kind, st, label=None):
    o0 = HB.module(st)
    eq_check(HB, st, o0)
    NINST[kind] += 1
    TAB[kind]["V0"][cat(o0)] += 1
    for v, kw in VARS.items():
        if kw is None:
            continue
        o = HB.variant(st, **kw)
        TAB[kind][v][cat(o)] += 1
        if kind == "S-B" and v == "B3":
            SBSPLIT[label][cat(o)] += 1


for x in W5:
    base = HB.ingest(x)
    assert HB.module(base) == "ADMITTED" and not base.star
    moved = {}
    for kind, c in READ:
        moved[(kind, c)] = base.step_add(c, 1)
    for kind, c in READ:
        g_r = get_r(base, kind, c)
        label = "%s%d" % (kind, c)
        # S-D: stale event-0 reading into the stepped event-1 state (value unchanged mod c)
        mv = moved[(kind, c)]
        assert get_r(mv, kind, c).val == g_r.val
        run_splice("S-D", put_r(mv, kind, c, g_r))
        for k in K5:
            fs = HB.ingest(x + c * k, "N1-foreign", 0)
            fr = get_r(fs, kind, c)
            if fr.val != g_r.val:
                val_ident_viol += 1
            run_splice("S-A", put_r(base, kind, c, fr))                         # foreign source, same event, same value
            run_splice("S-E", put_r(mv, kind, c, fr))                           # foreign source and other event, same value
        for t in K5:
            fs = HB.ingest(x + M * t, "N1-foreign", 0)
            fr = get_r(fs, kind, c)
            if fr.val == g_r.val:
                val_ident_viol += 1000000
            run_splice("S-B", put_r(base, kind, c, fr), label)                  # foreign value differs
    for t in K5:
        fs = HB.ingest(x + M * t, "N1-foreign", 0)
        st = base.but(g=fs.g, lanes={**base.lanes, **{p: fs.lanes[p] for p in S6}})
        if not (st.g.val == base.g.val and all(st.lanes[p].val == base.lanes[p].val for p in S6)):
            val_ident_viol += 1
        run_splice("S-C", st)

print("  instances: " + ", ".join("%s %d" % (k, NINST[k]) for k in sorted(NINST)) + " | total %d" % sum(NINST.values()))
print("  value checks (value-identical splices equal the genuine reading, S-B differs): violations = %d" % val_ident_viol)
print("  outcome table (counts by gate category; ADMITTED = the splice got through):")
for k in ("S-A", "S-C", "S-D", "S-E", "S-B"):
    for v in VARS:
        print("    %s %-3s: %s" % (k, v, dict(TAB[k][v])))
print("  S-B with binding removed (B3): split by spliced reading:")
for lab in sorted(SBSPLIT):
    print("    %-7s %s" % (lab, dict(SBSPLIT[lab])))
N = NINST
a_ok = all(TAB[k]["V0"] == Counter({"O8": N[k]}) and TAB[k]["B3"] == Counter({"ADMITTED": N[k]}) for k in ("S-A", "S-C", "S-D", "S-E")) and val_ident_viol == 0
b_pat = (TAB["S-A"]["B1"] == Counter({"O8": N["S-A"]}) and TAB["S-C"]["B1"] == Counter({"O8": N["S-C"]}) and TAB["S-E"]["B1"] == Counter({"O8": N["S-E"]}) and
         TAB["S-D"]["B1"] == Counter({"ADMITTED": N["S-D"]}) and TAB["S-D"]["B2"] == Counter({"O8": N["S-D"]}) and TAB["S-E"]["B2"] == Counter({"O8": N["S-E"]}) and
         TAB["S-A"]["B2"] == Counter({"ADMITTED": N["S-A"]}) and TAB["S-C"]["B2"] == Counter({"ADMITTED": N["S-C"]}))
c_ok = TAB["S-B"]["V0"] == Counter({"O8": N["S-B"]}) and TAB["S-B"]["B3"].get("ADMITTED", 0) == 0 and sum(TAB["S-B"]["B3"].values()) == N["S-B"]
b3 = TAB["S-B"]["B3"]
print("  defect check / pairwise lock alone catches the foreign-value splice (binding removed): %d of %d refused (T03f %d, T05-pairwise %d, other %d)" %
      (N["S-B"] - b3.get("ADMITTED", 0), N["S-B"], b3.get("T03f", 0), b3.get("T05-pairwise", 0), N["S-B"] - b3.get("T03f", 0) - b3.get("T05-pairwise", 0) - b3.get("ADMITTED", 0)))
node("N1.5a", a_ok, "value-identical splices: contract refuses at O8 S-A %d of %d, S-C %d of %d, S-D %d of %d, S-E %d of %d; binding removed (B3) admits all of them" %
     (TAB["S-A"]["V0"]["O8"], N["S-A"], TAB["S-C"]["V0"]["O8"], N["S-C"], TAB["S-D"]["V0"]["O8"], N["S-D"], TAB["S-E"]["V0"]["O8"], N["S-E"]))
node("N1.5b", b_pat, "half bindings: source-only (B1) refuses S-A, S-C, S-E and admits S-D (%d of %d); event-only (B2) refuses S-D, S-E and admits S-A, S-C (%d of %d)" %
     (TAB["S-D"]["B1"]["ADMITTED"], N["S-D"], TAB["S-A"]["B2"]["ADMITTED"], N["S-A"]))
node("N1.5c", c_ok, "foreign-value splice (30,030 into a 0 event and kin): contract refuses %d of %d at O8; binding removed still refuses %d of %d (T03f %d, T05 pairwise %d), admitted %d" %
     (TAB["S-B"]["V0"]["O8"], N["S-B"], N["S-B"] - b3.get("ADMITTED", 0), N["S-B"], b3.get("T03f", 0), b3.get("T05-pairwise", 0), b3.get("ADMITTED", 0)))

# ================================================================ N1.6
head("N1.6 localization control: omit 1332, keep S6 (CRAM section, configurations A and A5, window W0)")
stA5, sigA5, msgA5, genA5 = sweep(HA5, A5_SETS, False, "A5")
print("A5 (without 1332): genuine states admitted %d of %d; F1 faults N = %d, refused by module %d, at the sister-lock gate %d, failing set equals the gcd signature %d" %
      (genA5, len(W0), sum(stA5[p]["n"] for p in S6), sum(stA5[p]["refused"] for p in S6), sum(stA5[p]["lock_gate"] for p in S6), sum(stA5[p]["sig_ok"] for p in S6)))
gcd5 = {p: {a for a in SIS5 if gcd(M, a) % p == 0} for p in S6}
print("lane | signature with 1332 (observed over W0; gcd; source) | signature without 1332 (observed; gcd; typed)")
obsA = {p: {frozenset(k) for k in sigA[p]} for p in S6}
obsA5 = {p: {frozenset(k) for k in sigA5[p]} for p in S6}
for p in S6:
    print("  %2d | %s ; %s ; %s | %s ; %s ; %s" % (p, [sorted(s) for s in obsA[p]], sorted(gcd_sets[p]), sorted(DOC_SETS[p]),
                                                  [sorted(s) for s in obsA5[p]], sorted(gcd5[p]), sorted(A5_SETS[p])))


def coincide(sets):
    return [(p, q) for i, p in enumerate(S6) for q in S6[i + 1:] if sets[p] == sets[q]]


coA, coA5 = coincide(gcd_sets), coincide(gcd5)
print("  pairs of lanes with equal signature: with 1332: %s (of 15); without 1332: %s (of 15)" % (coA, coA5))
detect = all(gcd_sets[p] for p in S6) and all(gcd5[p] for p in S6)
single_A = all(obsA[p] == {frozenset(DOC_SETS[p])} for p in S6)
single_A5 = all(obsA5[p] == {frozenset(A5_SETS[p])} for p in S6)
n37 = sum(stA5[3]["n"] + stA5[7]["n"] for _ in (0,))
only819 = (sigA5[3] == Counter({(819,): stA5[3]["n"]}) and sigA5[7] == Counter({(819,): stA5[7]["n"]}))
print("  every lane detectable (non-empty signature) in both schedules:", detect, "| lanes 3 and 7 on A5: %d instances, all observe exactly {819}: %s" % (n37, only819))
print("  refusal strings (module stops at the first failing sister): A5 lane 3: %s ; lane 7: %s ; lanes 2/5/13 on A5: %s / %s / %s" %
      (dict(msgA5[3]), dict(msgA5[7]), dict(msgA5[2]), dict(msgA5[5]), dict(msgA5[13])))
print("                                                              A  lane 3: %s ; lane 7: %s" % (dict(msgA[3]), dict(msgA[7])))
mut_a = not (gcd5[3] != gcd5[7])           # claim 'separable without 1332' must be false
mut_b = not (gcd_sets[3] == gcd_sets[7])   # claim 'not separable with 1332' must be false
print("  mutant claims: 'lanes 3 and 7 separable without 1332' is false: %s ; 'lanes 3 and 7 not separable with 1332' is false: %s" % (mut_a, mut_b))
print("  omit-one-sister table for schedule A (coverage gate of the contract, then coinciding lane pairs):")
for a in SIS6:
    sched = tuple(s for s in SIS6 if s != a)
    try:
        CA.Config(sched)
        sg = {p: {s for s in sched if gcd(M, s) % p == 0} for p in S6}
        print("    omit %4d: config valid; coinciding lane pairs: %s" % (a, coincide(sg)))
    except CA.ContractViolation as v:
        print("    omit %4d: contract refuses the configuration: %s" % (a, v))
cfg_ok = True
try:
    CA.Config(SIS6)
    CA5.Config(SIS5)
except Exception:
    cfg_ok = False
n16 = (not coA) and coA5 == [(3, 7)] and detect and single_A and single_A5 and only819 and genA5 == len(W0) and genA == len(W0) and cfg_ok and mut_a and mut_b and \
    sum(stA5[p]["refused"] for p in S6) == sum(stA5[p]["n"] for p in S6) == sum(stA5[p]["lock_gate"] for p in S6) and gcd5 == A5_SETS and \
    sum(stA5[p]["sig_ok"] for p in S6) == sum(stA5[p]["n"] for p in S6)
node("N1.6", n16, "with 1332 the six signatures are distinct (0 coinciding pairs of 15); without 1332 only lanes %s coincide, signature {819}, %d instances observe exactly {819}; all lanes detectable; omit-one table printed"
     % (coA5[0] if len(coA5) == 1 else coA5, n37))

# ================================================================ N1.7
head("N1.7 claims that cannot be tested here (BLOCKED, recorded): DKAM floor (lane 3), first Ramanujan lane (lane 5), central bridge (lane 7), weight-12 cusp seal (lane 13)")
g = subprocess.run(["git", "-C", REPO, "grep", "-il", "dkam"], capture_output=True, text=True, errors="replace")
print("  git grep -il dkam (read only) rc=%d: %s" % (g.returncode, g.stdout.split()))
ZP = REPO + "/evidence/current/cram-research-cycle/cram-fluid-loop/session-bundle/CRAM-Fluid-Complete.zip"
hits = []


def scan_zip(zf, prefix, depth):
    for nm in zf.namelist():
        data = zf.read(nm)
        if nm.endswith(".zip") and depth < 2:
            try:
                scan_zip(zipfile.ZipFile(io.BytesIO(data)), prefix + nm + "!", depth + 1)
            except Exception:
                pass
            continue
        txt = data.decode("utf-8", errors="replace")
        lines = [ln for ln in txt.splitlines() if re.search("dkam", ln, re.I)]
        if lines:
            hits.append((prefix + nm, len(lines), lines))


with zipfile.ZipFile(ZP) as zf:
    scan_zip(zf, "", 0)
print("  archive scan (zipfile, read only, no extraction): %d members mention DKAM:" % len(hits))
for nm, n, _ in hits:
    print("    %-95s %d lines" % (nm, n))
print("  verbatim lines that define the DKAM quantities in that archive:")
for nm, n, lines in hits:
    if nm.endswith("NSTorus/DKAM.lean"):
        for ln in lines[:6]:
            print("    [%s] %s" % (nm.split("/")[-1], ln.strip()[:170]))
    if nm.endswith("DKAM/Stretching.lean"):
        for ln in lines[:4]:
            print("    [%s] %s" % (nm.split("/")[-1], ln.strip()[:170]))
ZT = zipfile.ZipFile(ZP)
for nm, key in (("CRAM-Fluid/source/ns/lean/NSRegularity/DKAM/Stretching.lean", ("resonance order", "discPrimes", "resonanceOrder")),
                ("CRAM-Fluid/prior/torus-lean/NSTorus/DKAM.lean", ("rhoBiotSavart", "Spectral radius"))):
    for ln in ZT.read(nm).decode("utf-8", errors="replace").splitlines():
        if any(k in ln for k in key):
            print("    [%s] %s" % (nm.split("/")[-1], ln.strip()[:170]))
B5 = (3, 5, 7, 11, 13)
print("  HYPOTHESIS R1 (definitional arithmetic only, not a test of the claim): rho(S) = min S on the odd subtray B5 = %s gives rho = %d; after dropping lane p: %s"
      % (list(B5), min(B5), {p: min(q for q in B5 if q != p) for p in B5}))
print("  BLOCKED reasons: DKAM floor: no definition of rho on the lane set B5 in the repository (the archive's rho is a Biot-Savart exponent 3, or min{7,11,13} = 7); first Ramanujan lane: test P2; "
      "central bridge: an owner's role label, no arithmetic form here (P7); weight-12 cusp seal: test P3.")
RES["N1.7"] = ("BLOCKED", "four lane-role claims not testable here; repository search for DKAM printed above")
print("NODE N1.7: BLOCKED | %s | t=%d ms" % (RES["N1.7"][1], ms()))

# ================================================================ N1.0 and summary
head("N1.0 harness faithfulness (my admit_variant with default switches against the module's State.admit as oracle)")
print("  states compared: %d, mismatches: %d, first mismatch: %s" % (EQ["checked"], EQ["mismatch"], EQ["first"]))
node("N1.0", e_ok and EQ["mismatch"] == 0 and EQ["checked"] > 0, "variant equals module outcome on %d of %d compared states; E_p idempotents exact" % (EQ["checked"] - EQ["mismatch"], EQ["checked"]))

head("SUMMARY")
for nid in sorted(RES, key=lambda s: [int(t) if t.isdigit() else ord(t[0]) for t in re.split(r"[.]|(?<=\d)(?=[a-z])", s.replace("N", ""))]):
    print("%-6s %-8s %s" % (nid, RES[nid][0], RES[nid][1][:230]))
nfail = sum(1 for v in RES.values() if v[0] == "FAIL")
print("nodes: %d, PASS %d, FAIL %d, BLOCKED %d | total time %d ms" % (len(RES), sum(1 for v in RES.values() if v[0] == "PASS"), nfail, sum(1 for v in RES.values() if v[0] == "BLOCKED"), ms()))
sys.exit(1 if nfail else 0)
