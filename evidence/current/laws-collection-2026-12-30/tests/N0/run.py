# N0 run.py -- Baseline control, the unbroken Safe Basis graph.  CRAM run: the contract preflight (setup + the four controls) runs first for both
# schedules; parts that are pure arithmetic over residues are labelled "offline exact-integer".  Gates are those of prereg.md (registered, sha256 in
# PREREG_LOG.tsv).  Exact integers only; no pseudo-random numbers (every window is a range() with a fixed stride); inverses by pow(a, -1, m) only.
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")      # needed under python -I (nt, cram_preflight)
sys.dont_write_bytecode = True
import os, re, time, types, traceback
from collections import Counter
from itertools import combinations, product
from math import gcd, lcm, prod
import cram_preflight as cp

FAST = os.environ.get("N0_FAST") == "1"          # debug only: reduces the address windows; the official run never sets it
ONLY = [a for a in sys.argv[1:]]                 # debug only: run named nodes
S6 = (2, 3, 5, 7, 11, 13)
M = 30030
A_ADJ, A_LOW = M + 1, M - 1
SIX = (260, 365, 584, 819, 242, 1332)
FIVE = SIX[:5]
ADDR = range(0, M, 37) if FAST else range(0, M)
NADDR = len(ADDR)
E = {p: (M // p) * pow(M // p, -1, p) for p in S6}      # e_p = (M/p) * ((M/p)^-1 mod p): 1 mod p, 0 mod every other lane
OTHERS = {p: tuple(q for q in S6 if q != p) for p in S6}
STATED6 = {2: {260, 584, 242, 1332}, 3: {819, 1332}, 5: {260, 365}, 7: {819}, 11: {242}, 13: {260, 819}}
STATED5 = {p: s - {1332} for p, s in STATED6.items()}
SRC = open(cp.AGENTS).read()
GUARDS = {
    "binding": 'if any((r.source, r.event) != tag for r in every):',
    "lane_vs_shell": 'if self.g.val % p != self.lanes[p].val:',
    "primary_lock": 'if (s.val - self.g.val) % d:',
    "pairwise_lock": 'if (views[i].val - views[j].val) % d:',
    "lifted_lock": 'if self.star[0].val % r.mod != r.val:',
    "defect": 'if (r.val - A.val - A.mod * kappa) % r.mod:',
}
GATES = []
T_START = time.monotonic_ns()


def gate(node, gid, ok, text):
    GATES.append((node, gid, bool(ok)))
    print("GATE %s %s: %s" % (gid, "PASS" if ok else "FAIL", text))
    return bool(ok)


def record(text):
    print("RECORD " + text)


def ms():
    return (time.monotonic_ns() - T_START) // 10 ** 6


def mutant_module(off):
    """A private in-memory copy of the contract text with the named guards replaced by `if False:` (each snippet occurs exactly once)."""
    src = SRC
    for k in off:
        assert src.count(GUARDS[k]) == 1, "guard snippet %s occurs %d times" % (k, src.count(GUARDS[k]))
        src = src.replace(GUARDS[k], "if False:")
    m = types.ModuleType("n0_mutant_" + "_".join(off))
    exec(compile(src, "mutant:" + "+".join(off), "exec"), m.__dict__)
    return m


def skip_cfg(mod, sisters):
    """MUTANT (negative control only): a Config of `mod` that skips the coverage gate."""
    class CfgSkip(mod.Config):
        def __init__(self, sis, extension=()):
            self.sisters = tuple(sis)
            self.extension = tuple(extension)
            self.guarded = sorted(set().union(*[{p for p in S6 if gcd(M, a) % p == 0} for a in self.sisters]))
            self.R = lcm(*[a // gcd(M, a) for a in self.sisters + self.extension + (mod.A_ADJ, mod.A_LOW)])
    return CfgSkip(sisters)


def gate_of(st):
    """The gate tag of the refusal of State st: '(O8)', '(T05)', '(T03f)', 'ADMIT', or 'other:<message>'."""
    try:
        st.admit()
        return "ADMIT"
    except Exception as e:
        if type(e).__name__ != "ContractViolation":
            raise
        s = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in s:
                return g
        return "other:" + s


def plus(mod, r, n=1):
    return mod.Reading(r.mod, r.val + n, r.source, r.event)


def run_controls_msg(mod, sched):
    """'controls all pass' or the exact ContractViolation message of run_controls on module mod."""
    try:
        mod.run_controls(mod.Config(sched))
        return "controls all pass"
    except Exception as e:
        if type(e).__name__ != "ContractViolation":
            raise
        return str(e)


def sched_name(s):
    return "SIX" if s == SIX else "FIVE"


# =====================================================================================================================================
def node_n01():
    N = "N0.1"
    print("--- N0.1 T21 baseline (offline exact-integer arithmetic over residues; the contract's own tuple check was printed by the preflight) ---")
    tup = [tuple(x % p for p in S6) for x in range(M)]
    st = set(tup)
    full = set(product(*[range(p) for p in S6]))
    gate(N, "N0.1a", len(st) == M and st == full and len(full) == M,
         "%d distinct six-tuples of x in [0, %d); product set Z/2 x Z/3 x Z/5 x Z/7 x Z/11 x Z/13 has %d elements and equals it: %s" % (len(st), M, len(full), st == full))
    pairs = 0
    bad = 0
    for r in range(1, 7):
        for T in combinations(S6, r):
            pT = prod(T)
            c = Counter(tuple(x % p for p in T) for x in range(M))
            pairs += len(c)
            if len(c) != pT or any(v != M // pT for v in c.values()):
                bad += 1
    gate(N, "N0.1b", bad == 0 and pairs == prod(1 + p for p in S6) - 1 == 96767,
         "63 non-empty lane subsets, every residue pattern occurs exactly 30030/prod(T) times; (subset, pattern) pairs checked = %d (prod(1+p)-1 = %d); subsets violating: %d" % (pairs, prod(1 + p for p in S6) - 1, bad))
    t1 = len({(x % 1,) + tuple(x % p for p in S6) for x in range(M)})
    w = range(-M, M)
    ok1 = all(x % 1 == 0 and x // 1 == x for x in w)
    tw = Counter(tuple(x % p for p in S6) for x in w)
    gate(N, "N0.1c", t1 == M and ok1 and len(tw) == M and all(v == 2 for v in tw.values()),
         "Lane 1: with x mod 1 prepended %d distinct tuples; x mod 1 = 0 and x // 1 = x for all %d x in [-%d, %d): %s; each six-tuple occurs exactly twice on that window: %s (%d tuples)" % (
             t1, len(w), M, M, ok1, all(v == 2 for v in tw.values()), len(tw)))
    rows = []
    allok = True
    evals = 0
    for p in S6:
        sub = OTHERS[p]
        fib = Counter(tuple(x % q for q in sub) for x in range(M))
        evals += M
        same = tuple(0 % q for q in sub) == tuple((M // p) % q for q in sub)
        sizes = sorted(set(fib.values()))
        gate_fail = len(fib) != M                      # the distinctness gate "distinct == 30030" returns FAIL
        rows.append((p, len(fib), sizes, same, gate_fail))
        allok = allok and len(fib) == M // p and sizes == [p] and same and gate_fail
    for p, d, sizes, same, gf in rows:
        print("   drop lane %2d: distinct tuples %6d (expected %d), fibre sizes %s, x = 0 and x = %d in one fibre: %s, distinctness gate returns %s" % (p, d, M // p, sizes, M // p, same, "FAIL" if gf else "PASS"))
    gate(N, "N0.1d", allok and len(st) == M,
         "drop-one-lane mutants: distinct tuples %s for p = 2, 3, 5, 7, 11, 13; distinctness gate FAIL for %d of 6 mutants (unmutated gate PASS: %s)" % (
             [r[1] for r in rows], sum(1 for r in rows if r[4]), len(st) == M))
    # seventh pass: drop Lane 1 (the coordinate x mod 1), which collapses nothing
    l1 = len({tuple(x % q for q in S6) for x in range(M)})
    evals += M
    record("N0.1e: seven passes (six prime drops + the drop of Lane 1 -> %d distinct, no collapse) x %d addresses = %d evaluations; six prime passes alone = %d; the source states 210,210 (U03-fifth-operator:0011 notes 180,180 versus 210,210)" % (l1, M, evals, evals - M))


# =====================================================================================================================================
def node_n02(C, cfg6, cfg5):
    N = "N0.2"
    print("--- N0.2 the four mandatory controls, SIX and FIVE; the controls can fail (CRAM run) ---")
    for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
        rep = C.run_controls(cfg)
        names = [n for n in ("T05", "T08b", "O8", "T03f") if any(k.startswith(n) for k in rep)]
        t03 = [v for k, v in rep.items() if k.startswith("T03f")][0]
        a, b = [int(t) for t in str(t03).split("/")]
        gate(N, "N0.2a-" + name, names == ["T05", "T08b", "O8", "T03f"] and a == b and b > 0,
             "%s: run_controls report holds %s; T03f off-by-one caught %s (predicted 4294/4294: %s); other entries %s" % (
                 name, names, t03, "yes" if t03 == "4294/4294" else "NO", {k: v for k, v in rep.items() if not k.startswith("T03f")}))
    states = [*range(-100000, 100000, 97), *(s * 10 ** n for n in range(9, 60, 3) for s in (1, -1))]
    expected = {("low+1", False, "(T03f)"): 2062, ("low+1", True, "(T03f)"): 34, ("adj+1", False, "(T03f)"): 2062, ("adj+1", True, "(T05)"): 34,
                ("P reading +1", True, "(T05)"): 34, ("P+1 reading +1", True, "(T03f)"): 34, ("P-1 reading +1", True, "(T03f)"): 34}
    for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
        cnt = Counter()
        for x in states:
            st = C.State.ingest(cfg, x, "ctl", 0)
            lifted = bool(st.star)
            cnt[("low+1", lifted, gate_of(st.but(low=plus(C, st.low))))] += 1
            cnt[("adj+1", lifted, gate_of(st.but(adj=plus(C, st.adj))))] += 1
            for i, nm in enumerate(("P reading +1", "P+1 reading +1", "P-1 reading +1")):
                if st.star:
                    cnt[(nm, True, gate_of(st.but(star=st.star[:i] + (plus(C, st.star[i]),) + st.star[i + 1:])))] += 1
        for k in sorted(cnt, key=str):
            print("   %s class %-16s lifted=%-5s refused at %-8s : %d" % (name, k[0], k[1], k[2], cnt[k]))
        gate(N, "N0.2b-" + name, dict(cnt) == expected and not any(k[2] == "ADMIT" for k in cnt),
             "%s: %d states (2062 plain + 34 lifted); class counts equal the prediction; mutants admitted: %d" % (name, len(states), sum(v for k, v in cnt.items() if k[2] == "ADMIT")))
    # (c) guard sensitivity
    mods = {k: mutant_module([k]) for k in GUARDS}
    m_locks = mutant_module(["primary_lock", "pairwise_lock", "lifted_lock"])
    m_bind, m_def = mods["binding"], mods["defect"]
    for name, sched in (("SIX", SIX), ("FIVE", FIVE)):
        r1 = run_controls_msg(m_bind, sched)
        r2 = run_controls_msg(m_locks, sched)
        r3 = run_controls_msg(m_def, sched)
        gate(N, "N0.2c1-" + name, r1 == "control O8 failed", "%s: binding guard off -> run_controls: %s" % (name, r1))
        gate(N, "N0.2c2-" + name, r2 == "control T05 failed: mismatched sister admitted", "%s: primary + pairwise + lifted-shell locks off -> run_controls: %s" % (name, r2))
        gate(N, "N0.2c3-" + name, r3 == "control T03f failed: 4226 of 4294 mutants admitted", "%s: defect guard off -> run_controls: %s" % (name, r3))
        cfg = m_locks.Config(sched)
        cnt = Counter()
        for x in range(0, M, 97):
            base = m_locks.State.ingest(cfg, x, "ctl", 0)
            moved = base.step_add(1, 0)
            for A in cfg.sisters:
                cnt[gate_of(moved.but(sis={**moved.sis, A: base.sis[A]}))] += 1
        tot = sum(cnt.values())
        gate(N, "N0.2c4-" + name, cnt == Counter({"(T03f)": tot}) and tot == 310 * len(sched),
             "%s: locks off, T08b mutant (stale sister after a +1 step, event unchanged) over 310 states x %d sisters: refused at (T03f) %d of %d, at (T05) %d" % (
                 name, len(sched), cnt["(T03f)"], tot, cnt["(T05)"]))
        for k, m in mods.items():
            record("N0.2c table %s: guard %-14s off alone -> %s" % (name, k, run_controls_msg(m, sched)))
        record("N0.2c table %s: primary_lock + pairwise_lock + lifted_lock off -> %s" % (name, r2))


# =====================================================================================================================================
def fault_tally(mod, cfg, addr=None):
    """Tally (lane p, message or 'ADMIT') over every single-lane fault: the state carries the faulted shell reading g' = x + e_p u (mod M) and the lane-p reading
    x + u (both consistent with each other), every other reading genuine."""
    addr = ADDR if addr is None else addr
    tally = Counter()
    Reading, Viol = mod.Reading, mod.ContractViolation
    for x in addr:
        base = mod.State.ingest(cfg, x, "src", 0)
        g0, lanes0 = base.g.val, base.lanes
        for p in S6:
            ep = E[p]
            for u in range(1, p):
                l2 = dict(lanes0)
                l2[p] = Reading(p, x + u, "src", 0)
                st = base.but(g=Reading(M, g0 + ep * u, "src", 0), lanes=l2)
                try:
                    st.admit()
                    key = "ADMIT"
                except Viol as e:
                    key = str(e)
                tally[(p, key)] += 1
    return tally


def first_guard_msg(sched, p):
    A = next(A for A in sched if gcd(M, A) % p == 0)
    return "gate 4 (T05): sister %d out of lock mod %d" % (A, gcd(M, A))


def node_n03(C, cfg6, cfg5):
    N = "N0.3"
    print("--- N0.3 single-lane fault signatures: gcd route, injection route, contract route (CRAM run for the contract route) ---")
    LANECOUNT = {p: NADDR * (p - 1) for p in S6}
    TOTAL = sum(LANECOUNT.values())
    print("   faults per schedule: %d addresses x (1+2+4+6+10+12) = %d; per lane %s" % (NADDR, TOTAL, [LANECOUNT[p] for p in S6]))
    store = {}
    a11 = [0, 0]                                   # check sister A = 11 under the lock rule (SIX loop only): [detected, missed]
    for name, sched, cfg, stated in (("SIX", SIX, cfg6, STATED6), ("FIVE", FIVE, cfg5, STATED5)):
        # (a) gcd route, second route, distinctness
        g1 = {p: set(A for A in sched if gcd(M, A) % p == 0) for p in S6}
        g2 = {p: set(A for A in sched if A % p == 0) for p in S6}
        same = g1 == stated and g2 == stated
        dpairs = [(p, q) for p, q in combinations(S6, 2) if g1[p] != g1[q]]
        eqpairs = [(p, q) for p, q in combinations(S6, 2) if g1[p] == g1[q]]
        print("   %s signatures by gcd(M, A): %s" % (name, {p: sorted(g1[p]) for p in S6}))
        if name == "SIX":
            okA = same and len(dpairs) == 15
        else:
            okA = same and eqpairs == [(3, 7)] and len(dpairs) == 14
        gate(N, "N0.3a-" + name, okA, "%s: gcd route and A mod p route equal the stated sets: %s; pairwise-distinct pairs %d of 15; coinciding pairs %s" % (name, same, len(dpairs), eqpairs))
        # (b) injection route with the contract's lock rule
        dd = [gcd(M, A) for A in sched]
        idx_stated = {p: tuple(i for i, A in enumerate(sched) if A in stated[p]) for p in S6}
        per_lane = {p: Counter() for p in S6}
        conf_bad = 0
        for x in ADDR:
            sres = [x % A for A in sched]
            for p in S6:
                ep, oth, cl = E[p], OTHERS[p], per_lane[p]
                for u in range(1, p):
                    gp = (x + ep * u) % M
                    dx = gp - x
                    if dx % p != u or any(dx % q for q in oth):
                        conf_bad += 1
                    cl[tuple(i for i in range(len(sched)) if (sres[i] - gp) % dd[i])] += 1
                    if name == "SIX":
                        a11[0 if (x % 11 - gp) % 11 else 1] += 1
        store[name] = per_lane
        okB = conf_bad == 0
        for p in S6:
            c = per_lane[p]
            okB = okB and sum(c.values()) == LANECOUNT[p] and list(c) == [idx_stated[p]] and c[idx_stated[p]] == LANECOUNT[p]
        eqsets = all(sorted((E[p] * u) % M for u in range(1, p)) == sorted(((M // p) * w) % M for w in range(1, p)) for p in S6)
        okB = okB and eqsets
        print("   %s injection: distinct failing sets per lane %s" % (name, {p: len(per_lane[p]) for p in S6}))
        gate(N, "N0.3b-" + name, okB, "%s: %d faults, confinement violations %d; failing set equals the stated set for %d of %d; per-lane counts %s; one distinct set per lane: %s; {e_p u} = {(M/p) w} for all lanes: %s" % (
            name, TOTAL, conf_bad, sum(per_lane[p][idx_stated[p]] for p in S6), TOTAL, [sum(per_lane[p].values()) for p in S6], all(len(per_lane[p]) == 1 for p in S6), eqsets))
        # (c) contract route
        tally = fault_tally(C, cfg)
        refused = 0
        for p in S6:
            refused += tally[(p, first_guard_msg(sched, p))]
        keys = {k for k in tally}
        okC = refused == TOTAL and all(k[1] == first_guard_msg(sched, k[0]) for k in keys)
        print("   %s contract route first refusals: %s" % (name, {p: first_guard_msg(sched, p)[12:] for p in S6}))
        other = sum(v for k, v in tally.items() if k[1] != first_guard_msg(sched, k[0]))
        gate(N, "N0.3c-" + name, okC, "%s: State.admit() refuses %d of %d faults at (T05) naming the first guarded sister (lane 2 -> 260 mod 130, 3 -> 819 mod 273, 5 -> 260 mod 130, 7 -> 819 mod 273, 11 -> 242 mod 22, 13 -> 260 mod 130); other outcomes %d" % (
            name, refused, TOTAL, other))
        store[name + "_tally"] = tally
        # (d) no-fault control
        empty = sum(1 for x in ADDR if not any((x % A - x) % d for A, d in zip(sched, dd)))
        adm = 0
        for x in ADDR:
            if C.State.ingest(cfg, x, "src", 0).admit():
                adm += 1
        gate(N, "N0.3d-" + name, empty == NADDR and adm == NADDR, "%s: no-fault control u = 0: empty failing set at %d of %d addresses; State.admit() returns True for %d of %d" % (name, empty, NADDR, adm, NADDR))
        # (e) decoder
        lookup = {}
        for p in S6:
            lookup.setdefault(idx_stated[p], []).append(p)
        correct = amb = wrong = 0
        ambl = Counter()
        for p in S6:
            for key, n in per_lane[p].items():
                ls = lookup.get(key, [])
                if ls == [p]:
                    correct += n
                elif p in ls:
                    amb += n
                    ambl[p] += n
                else:
                    wrong += n
        if name == "SIX":
            okE = correct == TOTAL and amb == 0 and wrong == 0
        else:
            okE = correct + amb == TOTAL and wrong == 0 and dict(ambl) == {3: LANECOUNT[3], 7: LANECOUNT[7]} and amb == LANECOUNT[3] + LANECOUNT[7]
        gate(N, "N0.3e-" + name, okE, "%s: decoder unique and correct for %d of %d faults; ambiguous %d (by lane %s); wrong %d" % (name, correct, TOTAL, amb, dict(ambl), wrong))
        # (f) double-lane faults
        dbl_ok = dbl_n = 0
        for x in range(0, M, 101) if not FAST else range(0, M, 3001):
            sres = [x % A for A in sched]
            for p, q in combinations(S6, 2):
                want = tuple(i for i, A in enumerate(sched) if A in (stated[p] | stated[q]))
                for u in range(1, p):
                    for w2 in range(1, q):
                        gp = (x + E[p] * u + E[q] * w2) % M
                        dbl_n += 1
                        if tuple(i for i in range(len(sched)) if (sres[i] - gp) % dd[i]) == want:
                            dbl_ok += 1
        exp_n = 462 * len(range(0, M, 101) if not FAST else range(0, M, 3001))
        unions = {(p, q): frozenset(stated[p] | stated[q]) for p, q in combinations(S6, 2)}
        single = {frozenset(stated[p]): p for p in S6}
        alias = {pq: single[u] for pq, u in unions.items() if u in single}
        cls = Counter(unions.values())
        coincide = sorted([pq for pq, u in unions.items() if cls[u] > 1])
        record("N0.3f %s union table (lane pair -> sorted union of the two signatures): %s" % (name, {"%d,%d" % pq: sorted(u) for pq, u in unions.items()}))
        gate(N, "N0.3f-" + name, dbl_ok == dbl_n == exp_n, "%s: double-lane faults: failing set equals the union of the two single signatures for %d of %d (%d expected); lane pairs whose union equals a single-lane signature %s; pairs sharing a union with another pair %d of 15" % (
            name, dbl_ok, dbl_n, exp_n, alias, len(coincide)))
    # mutants and controls
    per_lane = store["SIX"]
    idx6 = {p: tuple(i for i, A in enumerate(SIX) if A in STATED6[p]) for p in S6}
    muts = {"swap lanes 3 and 7": {**STATED6, 3: STATED6[7], 7: STATED6[3]}, "1332 added to lane 13": {**STATED6, 13: STATED6[13] | {1332}}, "819 added to lane 11": {**STATED6, 11: STATED6[11] | {819}}}
    for nm, tbl in muts.items():
        matched = {}
        for p in S6:
            key = tuple(i for i, A in enumerate(SIX) if A in tbl[p])
            matched[p] = per_lane[p][key]
        altered = [p for p in S6 if tbl[p] != STATED6[p]]
        ok = all(matched[p] == 0 for p in altered) and all(matched[p] == LANECOUNT[p] for p in S6 if p not in altered)
        gate(N, "N0.3m-" + nm.replace(" ", "_"), ok, "mutated stated table (%s): faults matched on altered lanes %s = %s, on unaltered lanes all (%d of %d)" % (
            nm, altered, [matched[p] for p in altered], sum(matched[p] for p in S6 if p not in altered), sum(LANECOUNT[p] for p in S6 if p not in altered)))
    gate(N, "N0.3cal", a11[0] == LANECOUNT[11] and a11[1] == TOTAL - LANECOUNT[11], "calibration: a single check sister A = 11 under the lock rule detects %d faults (lane 11 only) and misses %d of %d; the source states 750,750 of 1,051,050 missed (T30)" % (a11[0], a11[1], TOTAL))
    return store


# =====================================================================================================================================
def prime_exp_lcm(nums):
    mx = {}
    for n in nums:
        k, q = n, 2
        while k > 1:
            e = 0
            while k % q == 0:
                k //= q
                e += 1
            if e:
                mx[q] = max(mx.get(q, 0), e)
            q += 1
    out = 1
    for q, e in mx.items():
        out *= q ** e
    return out


def cov_msg(C, sched):
    try:
        C.Config(sched)
        return None
    except C.ContractViolation as e:
        return str(e)


def missing_of(msg):
    return [int(t) for t in re.findall(r"\d+", msg.split("missing")[1])] if msg and "missing" in msg else None


def next_coprime(A):
    n = A + 1
    while gcd(n, M) != 1:
        n += 1
    return n


def node_n04(C, cfg6, cfg5):
    N = "N0.4"
    print("--- N0.4 coverage gate, capacity, mutants, what a missing guard lets through (CRAM run for the Config calls) ---")
    for name, sched, cfg in (("SIX", SIX, cfg6), ("FIVE", FIVE, cfg5)):
        union = set()
        for A in sched:
            union |= {p for p in S6 if gcd(M, A) % p == 0}
        guards = {p: [A for A in sched if A % p == 0] for p in S6}
        gate(N, "N0.4a-" + name, union == set(S6) and cfg.guarded == sorted(S6) and 2 in union and 11 in union,
             "%s: Config accepted; independent union of primes of gcd(M, A) = %s; lanes 2 and 11 in it; guards per lane %s (only one guard: %s)" % (
                 name, sorted(union), guards, {p: g[0] for p, g in guards.items() if len(g) == 1}))
        R1 = lcm(*[A // gcd(M, A) for A in sched])
        R2 = prime_exp_lcm([A // gcd(M, A) for A in sched])
        t = 1
        while any((M * t) % A for A in sched):
            t += 1
        Lall = lcm(M, *sched)
        if name == "FIVE":
            ok = R1 == R2 == t == 9636 and M * R1 == 289369080 == M * t == Lall
        else:
            ok = R1 == R2 == t == 356532 and M * R1 == 10706655960 == M * t == Lall
        gate(N, "N0.4b-" + name, ok, "%s: R = lcm(A/d_A) = %d by math.lcm, %d by prime exponents, least t with M*t returning every reading to 0 = %d; L = M*R = %d; lcm(M, A_i) = %d" % (name, R1, R2, t, M * R1, Lall))
        lit_R = {"FIVE": 8689753462764, "SIX": 321520878122268}[name]
        okc = cfg.R == R1 * A_ADJ * A_LOW == lit_R and gcd(A_ADJ, A_LOW) == 1 and gcd(R1, A_ADJ) == 1 and gcd(R1, A_LOW) == 1
        gate(N, "N0.4c-" + name, okc, "%s: two different R: source R = %d; Config.R = %d = %d * %d * %d (30031 = 59 x 509, 30029 prime)" % (name, R1, cfg.R, R1, A_ADJ, A_LOW))
    # (d) mutants at Config
    def want(sched):
        miss = sorted(set(S6) - {p for p in S6 if any(A % p == 0 for A in sched)})
        return miss
    checks = []
    for nm, sched, exp in (("FIVE without 242", tuple(A for A in FIVE if A != 242), [11]), ("FIVE without 819", tuple(A for A in FIVE if A != 819), [3, 7]),
                           ("SIX without 242", tuple(A for A in SIX if A != 242), [11]), ("SIX without 819", tuple(A for A in SIX if A != 819), [7])):
        msg = cov_msg(C, sched)
        checks.append((nm, missing_of(msg) == exp and want(sched) == exp))
        print("   %s: contract: %s" % (nm, msg))
    literal_swap = {("FIVE", 242): [11], ("FIVE", 819): [3, 7], ("SIX", 242): [11], ("SIX", 819): [7]}
    for base, bn in ((FIVE, "FIVE"), (SIX, "SIX")):
        for A in base:
            sw = tuple(next_coprime(A) if B == A else B for B in base)
            msg = cov_msg(C, sw)
            miss = want(sw)
            keeps = msg is None
            expect_keep = A in (260, 365, 584, 1332)
            lit_ok = (missing_of(msg) == literal_swap[(bn, A)]) if (bn, A) in literal_swap else keeps
            checks.append(("%s swap %d -> %d" % (bn, A, next_coprime(A)), (keeps == expect_keep) and (missing_of(msg) == miss if msg else miss == []) and lit_ok))
            print("   %s swap %d -> %d: %s (oracle missing %s)" % (bn, A, next_coprime(A), "coverage kept" if keeps else msg, miss))
    passes = agree = nothook = 0
    for mask in range(64):
        sub = tuple(A for i, A in enumerate(SIX) if mask >> i & 1)
        msg = cov_msg(C, sub)
        orc = want(sub)
        if (msg is None) == (orc == []) and (msg is None or missing_of(msg) == orc):
            agree += 1
        if msg is None:
            passes += 1
        if msg and "not hooked" in msg:
            nothook += 1
    ok12 = passes == 12 and agree == 64 and nothook == 0
    qual = sum(1 for mask in range(64) if all(A in [SIX[i] for i in range(6) if mask >> i & 1] for A in (242, 819)) and any(A in [SIX[i] for i in range(6) if mask >> i & 1] for A in (260, 365)))
    gate(N, "N0.4d", all(c[1] for c in checks) and ok12 and qual == 12,
         "coverage mutants as predicted for %d of %d named cases; 64 subsets of SIX: contract equals oracle for %d of 64; %d of 64 pass (subsets with 242, 819 and one of 260, 365: %d); 'lane not hooked' occurs %d times" % (
             sum(1 for c in checks if c[1]), len(checks), agree, passes, qual, nothook))
    # (e) what the missing guard lets through (coverage gate skipped)
    TOTAL = sum(NADDR * (p - 1) for p in S6)
    m_def = mutant_module(["defect"])
    cases = (("FIVE minus 242", tuple(A for A in FIVE if A != 242)), ("FIVE minus 819", tuple(A for A in FIVE if A != 819)), ("SIX minus 819", tuple(A for A in SIX if A != 819)))
    exp_e = {"FIVE minus 242": (300300, 750750), "FIVE minus 819": (240240, 810810), "SIX minus 819": (180180, 870870)}
    for nm, sched in cases:
        guarded = {p for p in S6 if any(A % p == 0 for A in sched)}
        ung = [p for p in S6 if p not in guarded]
        n_ung = sum(NADDR * (p - 1) for p in ung)
        tally = fault_tally(C, skip_cfg(C, sched))
        t05_ung = sum(v for k, v in tally.items() if k[0] in ung and "(T05)" in k[1])
        t03_ung = sum(v for k, v in tally.items() if k[0] in ung and "(T03f)" in k[1])
        t05_g = sum(v for k, v in tally.items() if k[0] not in ung and "(T05)" in k[1])
        gate(N, "N0.4e-" + nm.replace(" ", "_"), t05_ung == 0 and t03_ung == n_ung and t05_g == TOTAL - n_ung and (FAST or (n_ung, TOTAL - n_ung) == exp_e[nm]),
             "%s: unguarded lanes %s (%d faults): refused at (T05) %d, refused end-to-end at (T03f) %d; guarded-lane faults refused at (T05) %d of %d" % (nm, ung, n_ung, t05_ung, t03_ung, t05_g, TOTAL - n_ung))
        tally2 = fault_tally(m_def, skip_cfg(m_def, sched))
        adm = sum(v for k, v in tally2.items() if k[0] in ung and k[1] == "ADMIT")
        t05_g2 = sum(v for k, v in tally2.items() if k[0] not in ung and "(T05)" in k[1])
        gate(N, "N0.4f-" + nm.replace(" ", "_"), adm == n_ung and t05_g2 == TOTAL - n_ung and (FAST or (n_ung, TOTAL - n_ung) == exp_e[nm]),
             "%s with the defect guard also off: unguarded-lane faults ADMITTED %d of %d; guarded-lane faults refused at (T05) %d of %d" % (nm, adm, n_ung, t05_g2, TOTAL - n_ung))
    for nm, sched, cfg in (("SIX", SIX, None), ("FIVE", FIVE, None)):
        tally3 = fault_tally(m_def, m_def.Config(sched))
        t05 = sum(v for k, v in tally3.items() if "(T05)" in k[1])
        gate(N, "N0.4f-complete-" + nm, t05 == TOTAL, "%s complete schedule, defect guard off: the lock gate alone refuses %d of %d faults at (T05)" % (nm, t05, TOTAL))
    print("   pairwise gcd table of SIX: %s" % {"%d,%d" % (a, b): gcd(a, b) for a, b in combinations(SIX, 2)})
    print("   Lambda per sister (SIX): %s ; (FIVE): %s" % ({A: lcm(gcd(M, A), *[gcd(A, B) for B in SIX if B != A], gcd(A, M - 1)) for A in SIX},
                                                           {A: lcm(gcd(M, A), *[gcd(A, B) for B in FIVE if B != A], gcd(A, M - 1)) for A in FIVE}))
    for nm, sched in (("SIX", SIX), ("FIVE", FIVE)):
        loo = {A: (lcm(*[B // gcd(M, B) for B in sched if B != A]), M * lcm(*[B // gcd(M, B) for B in sched if B != A])) for A in sched}
        record("N0.4 leave-one-out (R, L) for %s: %s" % (nm, loo))


# =====================================================================================================================================
def node_n05(C, cfg6, cfg5):
    N = "N0.5"
    print("--- N0.5 zero violations on clean states and under the Update Law (CRAM run) ---")
    sg = [c * (M * (M + 1) // 8) + r for c in range(-24, 25) for r in (-1, 0, 1, 12345)] + [s * 10 ** n for n in (12, 21, 30, 45, 57) for s in (1, -1)]
    edge = [x for pos in (15015 * M, -15014 * M, -15015 * M) for x in range(pos - 10, pos + 11)]
    V6 = (1, -1, 2, 30030, 30031, -30030, 450915465, 901830930, 10 ** 12)
    V5 = (1, 30030, 901830930)
    tot_steps = 0
    for name, cfg, vs in (("SIX", cfg6, V6), ("FIVE", cfg5, V5)):
        viol = bad = 0
        steps = sbad = 0
        sviol = 0
        for x in ADDR:
            try:
                st = C.State.ingest(cfg, x, "src", 0)
            except C.ContractViolation:
                viol += 1
                continue
            if st.boundary_X() != x or st.K_signed() != 0:
                bad += 1
            for v in vs:
                steps += 1
                try:
                    mv = st.step_add(v, 1)
                except C.ContractViolation:
                    sviol += 1
                    continue
                if mv.boundary_X() != x + v:
                    sbad += 1
        tot_steps += steps
        gate(N, "N0.5a-" + name, viol == 0 and bad == 0, "%s: State.ingest raised for %d of %d clean addresses; boundary_X() != x or K_signed() != 0 for %d" % (name, viol, NADDR, bad))
        gate(N, "N0.5c-" + name, sviol == 0 and sbad == 0 and steps == NADDR * len(vs), "%s: step_add admitted %d of %d address steps (v in %s), boundary_X() == x + v for %d of %d" % (name, steps - sviol, steps, list(vs), steps - sviol - sbad, steps))
        sv = sb = 0
        for x in sg:
            try:
                st = C.State.ingest(cfg, x, "src", 0)
            except C.ContractViolation:
                sv += 1
                continue
            if st.boundary_X() != x:
                sb += 1
        ev = eb = 0
        for x in edge:
            try:
                st = C.State.ingest(cfg, x, "src", 0)
            except C.ContractViolation:
                ev += 1
                continue
            if st.boundary_X() != x:
                eb += 1
        gate(N, "N0.5b-" + name, sv == 0 and sb == 0 and ev == 0 and eb == 0 and len(sg) == 206 and len(edge) == 63,
             "%s: signed list %d states, ingest violations %d, boundary_X mismatches %d; edge window %d states, ingest violations %d, mismatches %d" % (name, len(sg), sv, sb, len(edge), ev, eb))
        es = esb = 0
        for x in edge:
            st = C.State.ingest(cfg, x, "src", 0)
            for v in (1, -1, 30030, -30030):
                es += 1
                try:
                    mv = st.step_add(v, 1)
                except C.ContractViolation:
                    esb += 1
                    continue
                if mv.boundary_X() != x + v:
                    esb += 1
        gate(N, "N0.5d-" + name, es == 252 and esb == 0, "%s: edge steps v in (1, -1, 30030, -30030): %d of %d admitted with boundary_X() == x + v" % (name, es - esb, es))
        kinds = [(x, bool(C.State.ingest(cfg, x, "src", 0).star)) for x in (450900449, 450900450, -450870420, -450870421)]
        gate(N, "N0.5e-" + name, kinds == [(450900449, False), (450900450, True), (-450870420, False), (-450870421, True)], "%s: plain/lifted boundary %s" % (name, kinds))
        cs = 0
        cbad = 0
        for v in (1, -7, 30030, 450915465):
            st = C.State.ingest(cfg, 12345, "src", 0)
            for i in range(1, 501):
                try:
                    st = st.step_add(v, i)
                except C.ContractViolation:
                    cbad += 1
                    break
                cs += 1
                if st.boundary_X() != 12345 + i * v:
                    cbad += 1
        gate(N, "N0.5f-" + name, cs == 2000 and cbad == 0, "%s: four chains of 500 steps (v = 1, -7, 30030, 450915465): %d of 2000 steps admitted, oracle mismatches/refusals %d" % (name, cs, cbad))
        can = 0
        n_can = 0
        for x in range(0, M, 1001):
            base = C.State.ingest(cfg, x, "src", 0)
            n_can += 1
            if gate_of(base.but(sis={**base.sis, 260: plus(C, base.sis[260])})) == "(T05)":
                can += 1
        gate(N, "N0.5g-" + name, can == n_can == 30, "%s: canary, sister 260 wrong by +1 at x = 0 (mod 1001): refused at (T05) for %d of %d" % (name, can, n_can))
    record("N0.5 address steps in all: %d (SIX %d + FIVE %d)" % (tot_steps, NADDR * len(V6), NADDR * len(V5)))


# =====================================================================================================================================
def lam_of(st, A, sisters):
    extra = [r.mod for r in st.star[2:]]
    return lcm(gcd(M, A), *[gcd(A, B) for B in sisters if B != A], gcd(A, M - 1), *[gcd(A, e) for e in extra])


def defect_alone(st):
    """Independent evaluation of the defect equation on the pair (g, adj) for a non-lifted state: True iff some view (a sister or the 30029 reading) has D != 0."""
    k = (st.g.val - st.adj.val) % M
    k = k if 2 * k < M else k - M
    return any((r.val - st.adj.val - st.adj.mod * k) % r.mod for r in (*st.sis.values(), st.low))


def lock_alone(st):
    """Independent evaluation of the primary and pairwise lock rules on values: True iff some lock mismatches."""
    v = [(r.mod, r.val) for r in st.sis.values()] + [(st.low.mod, st.low.val)]
    for m_, x in v:
        if (x - st.g.val) % gcd(M, m_):
            return True
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            if (v[i][1] - v[j][1]) % gcd(v[i][0], v[j][0]):
                return True
    return False


def node_n06(C, cfg6, cfg5):
    N = "N0.6"
    print("--- N0.6 the doc's literal control forms, tray by tray (CRAM run; f is an offline exact-integer toy count) ---")
    for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
        sis = cfg.sisters
        for label, states in (("plain", list(range(-60000, 60000, 1201))), ("lifted", [s * 10 ** n for n in (9, 12, 21, 30, 45, 57) for s in (1, -1)])):
            cnt = Counter()
            bad = 0
            for x in states:
                base = C.State.ingest(cfg, x, "ctl", 0)
                for A in sis:
                    Lam = lam_of(base, A, sis)
                    v0 = base.sis[A].val
                    for d in range(1, A):
                        g = gate_of(base.but(sis={**base.sis, A: C.Reading(A, v0 + d, "ctl", 0)}))
                        cnt[g] += 1
                        if g != ("(T05)" if d % Lam else "(T03f)"):
                            bad += 1
            tot = sum(cnt.values())
            exp = {("SIX", "plain"): (354900, 4700), ("FIVE", "plain"): (225200, 1300), ("SIX", "lifted"): (42588, 564), ("FIVE", "lifted"): (27024, 156)}[(name, label)]
            gate(N, "N0.6a-%s-%s" % (name, label), bad == 0 and cnt["ADMIT"] == 0 and (FAST or (cnt["(T05)"], cnt["(T03f)"]) == exp),
                 "%s %s (%d states): sister +delta sweep T05 %d, T03f %d, admitted %d (total %d); rule mismatches %d; prediction T05 %d, T03f %d" % (name, label, len(states), cnt["(T05)"], cnt["(T03f)"], cnt["ADMIT"], tot, bad, exp[0], exp[1]))
        # (b) T08b sweep
        cnt = Counter()
        bad = 0
        states = list(range(-60000, 60000, 6007))
        for x in states:
            base = C.State.ingest(cfg, x, "ctl", 0)
            cache = {}
            for A in sis:
                Lam = lam_of(base, A, sis)
                for v in range(1, A + 1):
                    if v not in cache:
                        cache[v] = base.step_add(v, 0)
                    moved = cache[v]
                    g = gate_of(moved.but(sis={**moved.sis, A: base.sis[A]}))
                    pred = "ADMIT" if v % A == 0 else ("(T05)" if v % Lam else "(T03f)")
                    cnt[g] += 1
                    if g != pred:
                        bad += 1
        exp = {"SIX": (70980, 940, 120), "FIVE": (45040, 260, 100)}[name]
        gate(N, "N0.6b-" + name, bad == 0 and (cnt["(T05)"], cnt["(T03f)"], cnt["ADMIT"]) == exp,
             "%s (%d states): T08b sweep T05 %d, T03f %d, admitted %d (total %d); rule mismatches %d; prediction %s" % (name, len(states), cnt["(T05)"], cnt["(T03f)"], cnt["ADMIT"], sum(cnt.values()), bad, exp))
        # (c) O8
        o8 = Counter()
        forged = Counter()
        stale = Counter()
        eadv = Counter()
        for x in range(0, M, 97):
            base = C.State.ingest(cfg, x, "src", 0)
            for off in (M, M + 1, M - 1, 1):
                fo = C.State.ingest(cfg, x + off, "foreign", 0)
                for tgt in ("adj", "low"):
                    o8[gate_of(base.but(**{tgt: getattr(fo, tgt)}))] += 1
                    fr = getattr(fo, tgt)
                    rl = C.Reading(fr.mod, fr.val, "src", 0)
                    forged[(rl.val == getattr(base, tgt).val, gate_of(base.but(**{tgt: rl})))] += 1
            s1 = C.State.ingest(cfg, x, "src", 1)
            for tgt in ("adj", "low"):
                stale[gate_of(base.but(**{tgt: getattr(s1, tgt)}))] += 1
            moved = base.step_add(1, 1)
            for A in sis:
                eadv[gate_of(moved.but(sis={**moved.sis, A: base.sis[A]}))] += 1
        b0 = C.State.ingest(cfg, 0, "src", 0)
        f0 = C.State.ingest(cfg, 30030, "foreign", 0)
        lit = [gate_of(b0.but(adj=f0.adj)), gate_of(b0.but(low=f0.low)), gate_of(b0.but(adj=f0.adj, low=f0.low)),
               gate_of(b0.but(adj=C.Reading(f0.adj.mod, f0.adj.val, "src", 0))), gate_of(b0.but(low=C.Reading(f0.low.mod, f0.low.val, "src", 0)))]
        gate(N, "N0.6c-" + name, o8 == Counter({"(O8)": 2480}) and forged == Counter({(False, "(T03f)"): 1860, (True, "ADMIT"): 620}) and stale == Counter({"(O8)": 620})
             and eadv == Counter({"(O8)": 310 * len(sis)}) and lit == ["(O8)", "(O8)", "(O8)", "(T03f)", "(T03f)"],
             "%s: foreign splices refused at (O8) %d of 2480; forged binding: refused at (T03f) %d (value differs), admitted %d (value equals the genuine reading); stale event refused at (O8) %d of 620; event-advanced stale sister refused at (O8) %d of %d; literal case (event 0, foreign 30030): adj %s, low %s, both %s, relabelled adj %s, relabelled low %s" % (
                 name, o8["(O8)"], forged[(False, "(T03f)")], forged[(True, "ADMIT")], stale["(O8)"], eadv["(O8)"], 310 * len(sis), lit[0], lit[1], lit[2], lit[3], lit[4]))
        # (d) +-1 classes and the independent defect function
        cnt = Counter()
        dfire = Counter()
        val = Counter()
        for x in range(-100000, 100000, 97):
            base = C.State.ingest(cfg, x, "src", 0)
            val[("clean fires", defect_alone(base))] += 1
            ap, lp = base.but(adj=plus(C, base.adj)), base.but(low=plus(C, base.low))
            val[("adj+1 fires, contract", defect_alone(ap), gate_of(ap))] += 1
            val[("low+1 fires, contract", defect_alone(lp), gate_of(lp))] += 1
            for d in (1, -1):
                for A in sis:
                    st = base.but(sis={**base.sis, A: plus(C, base.sis[A], d)})
                    cnt[("sister", gate_of(st))] += 1
                    dfire[("sister", defect_alone(st))] += 1
                st = base.but(adj=plus(C, base.adj, d))
                cnt[("adj", gate_of(st))] += 1
                dfire[("adj", defect_alone(st))] += 1
                st = base.but(low=plus(C, base.low, d))
                cnt[("low", gate_of(st))] += 1
                dfire[("low", defect_alone(st))] += 1
                for p in S6:
                    st = base.but(lanes={**base.lanes, p: plus(C, base.lanes[p], d)})
                    cnt[("lane", gate_of(st))] += 1
                    dfire[("lane", defect_alone(st))] += 1
                st = base.but(g=plus(C, base.g, d))
                cnt[("shell", gate_of(st))] += 1
                dfire[("shell", defect_alone(st))] += 1
        ns = 2 * 2062 * len(sis)
        expd = {("sister", "(T05)"): ns, ("adj", "(T03f)"): 4124, ("low", "(T03f)"): 4124, ("lane", "(T05)"): 24744, ("shell", "(T05)"): 4124}
        okv = val[("clean fires", False)] == 2062 and val[("adj+1 fires, contract", True, "(T03f)")] == 2062 and val[("low+1 fires, contract", True, "(T03f)")] == 2062
        okd = all(dfire[(k, True)] == v for k, v in (("sister", ns), ("adj", 4124), ("low", 4124), ("shell", 4124)))
        record("N0.6d %s: independent defect function on the 24744 prime-lane +-1 mutants: fires %d, does not fire %d (it does not read lane readings; not a claim)" % (name, dfire[("lane", True)], dfire[("lane", False)]))
        gate(N, "N0.6d-" + name, dict(cnt) == expd and okv and okd,
             "%s: +-1 mutants over 2062 states: sister T05 %d, 30031 reading T03f %d, 30029 reading T03f %d, lane readings T05 %d, shell T05 %d, admitted %d; independent defect function: validated (clean no fire %d of 2062, +1 on 30031 and 30029 fires %d and %d of 2062), fires on sister %d, 30031 %d, 30029 %d, shell %d; on lane readings %d of 24744 (recorded)" % (
                 name, cnt[("sister", "(T05)")], cnt[("adj", "(T03f)")], cnt[("low", "(T03f)")], cnt[("lane", "(T05)")], cnt[("shell", "(T05)")], sum(v for k, v in cnt.items() if k[1] == "ADMIT"),
                 val[("clean fires", False)], val[("adj+1 fires, contract", True, "(T03f)")], val[("low+1 fires, contract", True, "(T03f)")], dfire[("sister", True)], dfire[("adj", True)], dfire[("low", True)], dfire[("shell", True)], dfire[("lane", True)]))
        # (e) lane-versus-shell guard
        m_lane = mutant_module(["lane_vs_shell"])
        cfgm = m_lane.Config(cfg.sisters)
        adm = ref = 0
        for x in range(-100000, 100000, 97):
            base = m_lane.State.ingest(cfgm, x, "src", 0)
            for d in (1, -1):
                for p in S6:
                    if gate_of(base.but(lanes={**base.lanes, p: plus(m_lane, base.lanes[p], d)})) == "ADMIT":
                        adm += 1
        rc = run_controls_msg(m_lane, cfg.sisters)
        gate(N, "N0.6e-" + name, adm == 24744 and rc == "controls all pass" and cnt[("lane", "(T05)")] == 24744,
             "%s: lane-versus-shell guard off on a private copy: prime-lane +-1 mutants ADMITTED %d of 24744 (genuine contract refuses %d of 24744 at (T05)); run_controls on the copy: %s" % (name, adm, cnt[("lane", "(T05)")], rc))
    # (f) toy ring
    Mt, At, As = 30, 31, (4, 6, 10, 12)
    pairs = set()
    auth_bad = total = refused = pm1 = pm1_ref = 0
    for X in range(Mt * At):
        g, s = X % Mt, X % At
        pairs.add((g, s))
        kappa = (g - s) % Mt
        for a in As:
            r = X % a
            base_part = s + At * (kappa % a)
            if (r - base_part) % a:
                auth_bad += 1
            for dl in range(1, a):
                total += 1
                if ((r + dl) - base_part) % a:
                    refused += 1
            for dl in (1, -1):
                pm1 += 1
                if ((r + dl) - base_part) % a:
                    pm1_ref += 1
    gate(N, "N0.6f", auth_bad == 0 and len(pairs) == 930 and total == 26040 == refused == 930 * (3 + 5 + 9 + 11) and pm1 == pm1_ref == 7440,
         "toy ring (M = 30, A = 31, a in (4, 6, 10, 12), offline exact-integer): authentic readings with D_a != 0: %d; pairs (g, s) realized %d; wrong r_a refused %d of %d (= 930 * 28); +-1 subset refused %d of %d" % (auth_bad, len(pairs), refused, total, pm1_ref, pm1))


# =====================================================================================================================================
def node_n07(C, cfg6, cfg5, store):
    N = "N0.7"
    print("--- N0.7 lane -> controls it activates (CRAM run) ---")
    m_bind = mutant_module(["binding"])
    hist = Counter()
    for name, sched, cfg, stated in (("SIX", SIX, cfg6, STATED6), ("FIVE", FIVE, cfg5, STATED5)):
        tally = store[name + "_tally"]
        rows = {}
        for p in S6:
            nfault = NADDR * (p - 1)
            t05 = sum(v for k, v in tally.items() if k[0] == p and "(T05)" in k[1])
            o8 = sum(v for k, v in tally.items() if k[0] == p and "(O8)" in k[1])
            wit = 0
            for x in ADDR:
                adj = x % A_ADJ
                dres = [x % A for A in sched] + [x % A_LOW]
                dmod = list(sched) + [A_LOW]
                for u in range(1, p):
                    gp = (x + E[p] * u) % M
                    k = (gp - adj) % M
                    k = k if 2 * k < M else k - M
                    dl = [(r - adj - A_ADJ * k) % mo for r, mo in zip(dres, dmod)]
                    if dl[-1]:
                        wit += 1
                    hist[(name, p, sum(1 for d in dl if d))] += 1
            sisters_at_p = set()
            nlock = 0
            for x in ADDR:
                got = set(A for A in sched if ((x % A) - ((x + 1) % M)) % gcd(gcd(M, A), p))
                if got == stated[p]:
                    nlock += 1
                sisters_at_p |= got
            rows[p] = (nfault, t05, wit, nlock, o8, sorted(sisters_at_p))
            print("   %s lane %2d: faults %7d | (T05) %7d | defect witness fires %7d | T08b stale-sister lock mismatch at lane p: sisters %s at %d of %d addresses | (O8) %d" % (
                name, p, nfault, t05, wit, sorted(sisters_at_p), nlock, NADDR, o8))
        ok = all(r[0] == r[1] == r[2] and r[3] == NADDR and r[4] == 0 and set(r[5]) == stated[p] for p, r in rows.items())
        gate(N, "N0.7a-" + name, ok, "%s: for every lane (T05) refuses %d of %d lane faults, the defect witness fires for %d of %d, the stale-sister lock mismatch set equals the signature at %d of %d addresses per lane, (O8) fires for %d lane faults" % (
            name, sum(r[1] for r in rows.values()), sum(r[0] for r in rows.values()), sum(r[2] for r in rows.values()), sum(r[0] for r in rows.values()), sum(r[3] for r in rows.values()), NADDR * 6, sum(r[4] for r in rows.values())))
        for p in S6:
            record("N0.7 %s lane %d: histogram of the number of nonzero defect views (of %d: %d sisters + the 30029 reading) over its %d faults: %s" % (
                name, p, len(sched) + 1, len(sched), NADDR * (p - 1), {n: hist[(name, p, n)] for n in range(len(sched) + 2) if hist[(name, p, n)]}))
        # Lane 1: tag-only mutants
        nref = nlockfire = ndeffire = nadm_bind_off = ntot = 0
        cfgm = m_bind.Config(sched)
        for x in range(0, M, 97):
            base = C.State.ingest(cfg, x, "src", 0)
            basem = m_bind.State.ingest(cfgm, x, "src", 0)
            names = ["adj", "low", "g"] + [("sis", A) for A in sched] + [("lane", p) for p in S6]
            for nm in names:
                for tag in (("foreign", 0), ("src", 1)):
                    def retag(b, mod):
                        def rt(r):
                            return mod.Reading(r.mod, r.val, tag[0], tag[1])
                        if nm == "adj":
                            return b.but(adj=rt(b.adj))
                        if nm == "low":
                            return b.but(low=rt(b.low))
                        if nm == "g":
                            return b.but(g=rt(b.g))
                        if nm[0] == "sis":
                            return b.but(sis={**b.sis, nm[1]: rt(b.sis[nm[1]])})
                        return b.but(lanes={**b.lanes, nm[1]: rt(b.lanes[nm[1]])})
                    st = retag(base, C)
                    ntot += 1
                    if gate_of(st) == "(O8)":
                        nref += 1
                    if lock_alone(st):
                        nlockfire += 1
                    if defect_alone(st):
                        ndeffire += 1
                    if gate_of(retag(basem, m_bind)) == "ADMIT":
                        nadm_bind_off += 1
        exp_tot = len(range(0, M, 97)) * (3 + len(sched) + 6) * 2
        gate(N, "N0.7b-" + name, nref == ntot == exp_tot and nlockfire == 0 and ndeffire == 0 and nadm_bind_off == ntot,
             "%s: Lane 1 tag-only mutants %d: refused at (O8) %d; independent lock evaluation fires %d, defect evaluation fires %d; admitted on a copy with the binding guard off %d" % (name, ntot, nref, nlockfire, ndeffire, nadm_bind_off))
    msgs = []
    for sch, kw in ((SIX + (1,), {}), (SIX, {"extension": (1,)})):
        try:
            C.Config(sch, **kw)
            msgs.append("accepted")
        except C.ContractViolation as e:
            msgs.append(str(e))
    gate(N, "N0.7c", all(m.startswith("gate 1: modulus 1") for m in msgs), "Config refuses a declared modulus 1 (as a sister, as an extension lane): %s" % msgs)


# =====================================================================================================================================
def main():
    print("N0 run: CRAM run (contract preflight first, then data).  WINDOW MODE: %s  (address window %d of %d)" % ("REDUCED (debug, not an official run)" if FAST else "FULL", NADDR, M))
    C, cfg6 = cp.preflight("N0 SIX = (260, 365, 584, 819, 242, 1332)", sisters=SIX, reads=("K_signed / boundary_X at declared readouts", "no transduction"))
    _C5, _cfg5 = cp.preflight("N0 FIVE = (260, 365, 584, 819, 242)", sisters=FIVE, reads=("K_signed / boundary_X at declared readouts", "no transduction"))
    cfg5 = C.Config(FIVE)
    print("preflight done for both schedules; all four controls passed on each; data section begins at %d ms" % ms())
    store = {}
    for nm, fn in (("N0.1", lambda: node_n01()), ("N0.2", lambda: node_n02(C, cfg6, cfg5)), ("N0.3", lambda: store.update(node_n03(C, cfg6, cfg5))),
                   ("N0.4", lambda: node_n04(C, cfg6, cfg5)), ("N0.5", lambda: node_n05(C, cfg6, cfg5)), ("N0.6", lambda: node_n06(C, cfg6, cfg5)),
                   ("N0.7", lambda: node_n07(C, cfg6, cfg5, store))):
        if ONLY and nm not in ONLY:
            continue
        t0 = ms()
        try:
            fn()
        except Exception:
            traceback.print_exc(file=sys.stdout)
            GATES.append((nm, nm + "-ERROR", False))
            print("GATE %s-ERROR FAIL: node raised an exception (see traceback above)" % nm)
        print("   [%s finished in %d ms]" % (nm, ms() - t0))
    print("=== SUMMARY (WINDOW MODE: %s) ===" % ("REDUCED" if FAST else "FULL"))
    nodes = []
    for n, g, ok in GATES:
        if n not in nodes:
            nodes.append(n)
    allok = True
    for n in nodes:
        gs = [(g, ok) for nn, g, ok in GATES if nn == n]
        okn = all(ok for g, ok in gs)
        allok = allok and okn
        print("NODE %s %s (%d gates: %d pass, failing: %s)" % (n, "PASS" if okn else "FAIL", len(gs), sum(1 for g, ok in gs if ok), [g for g, ok in gs if not ok]))
    print("TOTAL gates %d, failing %d, elapsed %d ms" % (len(GATES), sum(1 for g in GATES if not g[2]), ms()))
    sys.exit(0 if allok and not FAST else 1)


main()
