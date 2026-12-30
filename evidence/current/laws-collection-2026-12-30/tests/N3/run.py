# venv
"""N3 run (CRAM run): Phase 3, distributed composites of broken-up primes (tri-tray, schedule, composite floor drop).
Preregistered in prereg.md (registered before this file was written). Exact integers only; numpy int64 only for residue counting.
Usage (debug only): python -I run.py [node numbers]; the official run is `prereg.py run N3` with no arguments (all nodes)."""
import sys, re, time, itertools, collections, traceback
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
from math import gcd, lcm
from fractions import Fraction
import numpy as np
import cram_preflight as cp

S = "/tmp/claude-0/s/331309591101/scratchpad"
PROG = S + "/tests/N3/progress.log"
M = 30030
S6 = (2, 3, 5, 7, 11, 13)
A5 = (260, 365, 584, 819, 242)
T0 = time.monotonic_ns()
ONLY = set(int(a) for a in sys.argv[1:])
RESULT = {}
CRASH = []


def ms():
    return (time.monotonic_ns() - T0) // 10 ** 6


def say(*a):
    print(*a, flush=True)


def stamp(msg):
    with open(PROG, "a") as f:
        f.write("%d ms: %s\n" % (ms(), msg))


def verdict(node, status, detail):
    RESULT[node] = status
    say("NODE %s %s | %s" % (node, status, detail))
    stamp("%s %s" % (node, status))


def grp(n):
    return format(n, ",")


def frac_str(num, den):
    """exact share as a fraction and as parts per million (integer arithmetic only)"""
    return "%s/%s (= %d per million)" % (grp(num), grp(den), num * 1000000 // den)


# ---------------------------------------------------------------- own exact helpers (independent of the contract) ------
def egcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def elcm(*xs):
    r = 1
    for x in xs:
        r = r // egcd(r, x) * x
    return r


def fac(n):
    f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def fac_str(n):
    return "*".join("%d^%d" % (p, e) if e > 1 else str(p) for p, e in sorted(fac(n).items())) or "1"


def is_prime(n):
    return n >= 2 and fac(n) == {n: 1}


def smooth_trial(n):
    """S6-smooth by stripping the six primes one by one"""
    x = n
    for p in S6:
        while x % p == 0:
            x //= p
    return x == 1


def smooth_sat(n):
    """S6-smooth by gcd saturation against M"""
    x = n
    while True:
        g = egcd(x, M)
        if g == 1:
            break
        x //= g
    return x == 1


def ofl_div(X, d):
    """(O-fl) floor(X/d) from sign and magnitude, non-negative floor division only"""
    q = abs(X) // d
    if X >= 0:
        return q
    return -q if q * d == -X else -q - 1


def omod(q, b):
    """(O-fl) q mod b, non-negative result, from sign and magnitude"""
    if q >= 0:
        return q % b
    m = (-q) % b
    return 0 if m == 0 else b - m


def ofl_mod(X, d, b):
    return omod(ofl_div(X, d), b)


def cv_msg(fn):
    """None if fn() returns; the message if it raises the contract's ContractViolation"""
    try:
        fn()
    except Exception as e:
        if type(e).__name__ == "ContractViolation":
            return str(e)
        raise
    return None


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def indep_cover(n, mods):
    """(O-r) the single-sister rule rebuilt from the moduli: first reading whose own reduced modulus covers h"""
    h = n // egcd(M, n)
    return next((a for a in mods if (a // egcd(M, a)) % h == 0), None)


def indep_readable(n, mods):
    return indep_cover(n, mods) is not None


# ---------------------------------------------------------------- probe (zero X reconstruction) ----------------------------
def make_probe(C):
    cnt = {"boundary_X": 0, "K_signed": 0, "K_overlap": 0, "K_star": 0}
    f_bx, f_ks, f_ko, f_kst = C.State.boundary_X, C.State.K_signed, C.State.K_overlap, C.State.K_star

    class PState(C.State):
        def boundary_X(self):
            cnt["boundary_X"] += 1
            return f_bx(self)

        def K_signed(self):
            cnt["K_signed"] += 1
            return f_ks(self)

        def K_overlap(self, a_mod):
            cnt["K_overlap"] += 1
            return f_ko(self, a_mod)

        def K_star(self, A_reading, c, e):
            cnt["K_star"] += 1
            return f_kst(self, A_reading, c, e)
    return PState, cnt


CFGS = {}


def pf(key, label, sisters, reads=()):
    C, cfg = cp.preflight(label, sisters=sisters, reads=reads)
    PS, cnt = make_probe(C)
    CFGS[key] = (C, cfg, PS, cnt)
    return CFGS[key]


# ---------------------------------------------------------------- generic sweep through the contract ------------------------
def tdx_via(st, n, a_mod):
    """the contract's transduction formula with the reading forced to a_mod (what a missing readability gate would let through)"""
    q, _ = st.K_overlap(a_mod)
    return (st.g.val % n + (M % n) * (q % n)) % n


def window(P):
    return range(-(P // 2), P - P // 2)


def sweep(PS, cfg, n, xs, pairs, wrong_mods=()):
    """each x is a written state (ingested once); st.transduce(n) is the reading under test; X is never rebuilt from readings.
    pairs: list of (d, b, shared) with d*b = n. Returns counts."""
    ingest = PS.ingest
    r = {"states": 0, "n_mis": 0, "n_omit": 0, "pair_cmp": 0, "pair_mis": 0, "pair_omit": 0, "lift_mis": 0,
         "shared_cmp": 0, "shared_mis": 0, "wrong": {a: 0 for a in wrong_mods}}
    states = n_mis = n_omit = pair_cmp = pair_mis = pair_omit = lift_mis = shared_cmp = shared_mis = 0
    wrong = {a: 0 for a in wrong_mods}
    for x in xs:
        st = ingest(cfg, x, "N3", 0)
        t = st.transduce(n)
        xn = x % n
        states += 1
        if t != xn:
            n_mis += 1
        gv = st.g.val % n
        if gv != xn:
            n_omit += 1
        for d, b, sh in pairs:
            o = ofl_mod(x, d, b)
            pair_cmp += 1
            if t // d != o:
                pair_mis += 1
            if gv // d != o:
                pair_omit += 1
            if t // d != xn // d:
                lift_mis += 1
            if sh:
                shared_cmp += 1
                if t // d != o:
                    shared_mis += 1
        for a in wrong_mods:
            if tdx_via(st, n, a) != xn:
                wrong[a] += 1
    r.update(states=states, n_mis=n_mis, n_omit=n_omit, pair_cmp=pair_cmp, pair_mis=pair_mis, pair_omit=pair_omit,
             lift_mis=lift_mis, shared_cmp=shared_cmp, shared_mis=shared_mis, wrong=wrong)
    return r


def period_of(cfg, n):
    h = n // egcd(M, n)
    if h == 1:
        return M, None
    cov = cfg.covering(n)
    return lcm(M, cov), cov


# ================================================================ 3A =====================================================
def node_1():
    xs = range(M)
    ok = True
    parts = []
    for Tr in ((6, 35, 143), (10, 21, 143)):
        tl = [tuple(x % c for c in Tr) for x in xs]
        distinct = len(set(tl))
        cells = set(itertools.product(*[range(c) for c in Tr]))
        surj = set(tl) == cells
        idx = {p: next(i for i, c in enumerate(Tr) if c % p == 0) for p in S6}
        mism = 0
        pairs = set()
        lanes = set()
        for x, t in zip(xs, tl):
            lane = tuple(x % p for p in S6)
            if lane != tuple(t[idx[p]] % p for p in S6):
                mism += 1
            pairs.add((t, lane))
            lanes.add(lane)
        good = distinct == M and surj and mism == 0 and len(pairs) == M and len(lanes) == M and M - distinct == 0
        ok &= good
        say("  tri-tray %s: distinct carrier tuples %s of %s, collisions %d, cells hit %s of %s (all cells: %s), lane-from-carrier mismatches %d, "
            "(carrier,lane) pairs %s, distinct lane tuples %s -> %s" % (list(Tr), grp(distinct), grp(M), M - distinct, grp(len(set(tl))),
                                                                       grp(Tr[0] * Tr[1] * Tr[2]), surj, mism, grp(len(pairs)), grp(len(lanes)), "ok" if good else "BAD"))
        say("    carriers' gcd with M and hooked lanes: %s" % ", ".join("%d: gcd %d lanes %s" % (c, egcd(M, c), [p for p in S6 if c % p == 0]) for c in Tr))
        parts.append("%s %s distinct/%d collisions" % (list(Tr), grp(distinct), M - distinct))
    for Tr in ((4, 6, 10), (6, 10, 143), (6, 35, 13)):
        d = len(set(tuple(x % c for c in Tr) for x in xs))
        L = elcm(*Tr)
        lanes = sorted({p for c in Tr for p in S6 if c % p == 0})
        good = d == L and d < M
        ok &= good
        say("  MUTANT %s (non-coprime / lane-losing): distinct tuples %s, lcm %s, collisions %s, lanes covered %s -> %s" %
            (list(Tr), grp(d), grp(L), grp(M - d), lanes, "fails as it must" if good else "BAD"))
        parts.append("mutant %s %s distinct (lcm %s)" % (list(Tr), grp(d), grp(L)))
        if Tr == (4, 6, 10):
            ok &= d == 60
    verdict("N3.1", "PASS" if ok else "FAIL", "; ".join(parts))


NEIGH_STATED = {
    (6, 35, 143): {"plus": {7: {7: 1}, 36: {2: 2, 3: 2}, 144: {2: 4, 3: 2}}, "minus": {5: {5: 1}, 34: {2: 1, 17: 1}, 142: {2: 1, 71: 1}}},
    (10, 21, 143): {"plus": {11: {11: 1}, 22: {2: 1, 11: 1}, 144: {2: 4, 3: 2}}, "minus": {9: {3: 2}, 20: {2: 2, 5: 1}, 142: {2: 1, 71: 1}}},
}


def closed_plus(Tr):
    return all(smooth_trial(c + 1) for c in Tr)


def node_2():
    ok = True
    parts = []
    for Tr, exp in NEIGH_STATED.items():
        plus = {c + 1: fac(c + 1) for c in Tr}
        minus = {c - 1: fac(c - 1) for c in Tr}
        e1 = plus == exp["plus"]
        e2 = minus == exp["minus"]
        ext = sorted({p for f in minus.values() for p in f if p not in S6})
        sup = sorted({p for f in plus.values() for p in f})
        cl = closed_plus(Tr)
        ok &= e1 and e2 and cl
        say("  %s: +1 neighbours %s; supports %s; closed inside S6: %s; -1 neighbours %s; exterior primes %s; per-tray exterior exits %d of 3 "
            "(equal to the stated values: +1 %s, -1 %s)" % (list(Tr), {k: fac_str(k) for k in plus}, sup, cl, {k: fac_str(k) for k in minus}, ext,
                                                         sum(1 for f in minus.values() if any(p not in S6 for p in f)), e1, e2))
        parts.append("%s +1 %s closed=%s, -1 %s exterior %s" % (list(Tr), list(plus), cl, list(minus), ext))
    mut = (26, 33, 35)
    mc = closed_plus(mut)
    say("  MUTANT tri-tray %s (valid coprime repacking): +1 neighbours %s, closed inside S6: %s (must be False)" %
        (list(mut), {c + 1: fac_str(c + 1) for c in mut}, mc))
    ok &= not mc
    # oracle: two independent smoothness methods on [1,100000]
    cnt_t = sum(1 for n in range(1, 100001) if smooth_trial(n))
    cnt_s = sum(1 for n in range(1, 100001) if smooth_sat(n))
    dis = sum(1 for n in range(1, 100001) if smooth_trial(n) != smooth_sat(n))
    say("  oracle: S6-smooth numbers in [1,100000]: by stripping %s, by gcd saturation %s, disagreements %d" % (grp(cnt_t), grp(cnt_s), dis))
    ok &= dis == 0 and cnt_t == cnt_s
    comp = {"71 prime": is_prime(71), "73 prime": is_prime(73), "73-71": 73 - 71, "2M+1": 2 * M + 1, "60061 = %s" % fac_str(60061): fac(60061) == {17: 1, 3533: 1},
            "3533 prime": is_prime(3533), "365 = %s" % fac_str(365): fac(365) == {5: 1, 73: 1}, "584 = %s" % fac_str(584): fac(584) == {2: 3, 73: 1}}
    say("  companions: %s" % comp)
    ok &= comp["71 prime"] and comp["73 prime"] and comp["73-71"] == 2 and comp["2M+1"] == 60061 and all(v for k, v in comp.items() if "=" in k) and comp["3533 prime"]
    say("  FRICTION: 'the -1 side opens exterior gateways' holds for 2 of 3 trays of {6,35,143} (34, 142) and 1 of 3 of {10,21,143} (142); 6-1 = 5 stays internal (the source says so)")
    verdict("N3.2", "PASS" if ok else "FAIL", "; ".join(parts) + "; mutant %s closed=%s; smooth counts %s/%s disagreements %d" % (list(mut), mc, grp(cnt_t), grp(cnt_s), dis))


def node_3():
    CA, cfgA, PSA, cntA = CFGS["A"]
    mods = list(A5) + [30031, 30029]
    NB = [5, 7, 9, 11, 20, 22, 34, 36, 142, 144]
    exits_expected = {34, 142}
    ok = True
    rows = []
    for n in NB:
        h = n // egcd(M, n)
        sf = CA.sister_for(n)
        supp = sorted(fac(sf)) if sf > 1 else []
        rd_c = cfgA.readable(n)
        rd_i = indep_readable(n, mods)
        row_ok = rd_c == rd_i
        msg = None
        if rd_c:
            C, cfg, PS, cnt = CFGS["A"]
            cfgname = "CFG-A"
        else:
            msg = cv_msg(lambda n=n: PSA.ingest(cfgA, 12345, "N3", 0).transduce(n))
            row_ok &= msg is not None and "gate 3 readability" in msg and ("declare a sister at %d" % sf) in msg
            C, cfg, PS, cnt = CFGS["X%d" % n]
            cfgname = "CFG-X(%d) = CFG-A + sister %d" % (n, sf)
            row_ok &= cfg.readable(n)
        P, cov = period_of(cfg, n)
        res = sweep(PS, cfg, n, window(P), [])
        pred = P * (h - 1) // h
        row_ok &= res["n_mis"] == 0
        if h > 1:
            row_ok &= res["n_omit"] > 0 and res["n_omit"] == pred
        else:
            row_ok &= res["n_omit"] == 0
        is_exit = any(p not in S6 for p in supp)
        row_ok &= is_exit == (n in exits_expected)
        ok &= row_ok
        say("  n=%d h=%d sister_for=%d support=%s needs_exterior_prime=%s | contract readable under CFG-A: %s (independent %s)%s | read under %s: covering %s, period %s "
            "(%s states), transduce mismatches %d, omit-winding mismatches %s (predicted P(h-1)/h = %s) -> %s" %
            (n, h, sf, supp, is_exit, rd_c, rd_i, ("; REFUSED under CFG-A: '%s'" % msg) if msg else "", cfgname, cov, grp(P), grp(res["states"]),
             res["n_mis"], grp(res["n_omit"]), grp(pred), "ok" if row_ok else "BAD"))
        rows.append("n=%d h=%d period %s mismatches %d omit %s" % (n, h, grp(P), res["n_mis"], grp(res["n_omit"])))
    # the source's example anchor A = 60,061 = 2M + 1
    CZ, cfgZ, PSZ, cntZ = CFGS["Z"]
    shard = list(range(-100000, 100000)) + [10007 * i for i in range(-30000, 30000)] + [s * (10 ** j + 12345) for j in range(9, 58, 3) for s in (1, -1)]
    PZ = lcm(M, 60061)
    rz = cfgZ.readable(34) and cfgZ.covering(34) == 60061
    mis = omit = kmis = 0
    for x in shard:
        st = PSZ.ingest(cfgZ, x, "N3", 0)
        if st.transduce(34) != x % 34:
            mis += 1
        if st.g.val % 34 != x % 34:
            omit += 1
        if st.K_star(st.sis[60061], 2, 1) != omod(ofl_div(x, M), 60061):
            kmis += 1
    cls = len({x % PZ for x in shard})
    ok &= rz and mis == 0 and kmis == 0 and omit > 0 and PZ == 1803631830
    say("  anchor A = 60061 = 2M+1 (CFG-Z): readable(34) %s via covering %s; shard %s states (dense [-100000,100000), stride 10007*i for i in [-30000,30000), +/-(10^j+12345) j=9..57 step 3); "
        "transduce(34) mismatches %d, omit-winding mismatches %s, K_star(A,2,1) vs floor(x/M) mod 60061 mismatches %d; joint period %s, distinct classes covered %s, share %s" %
        (rz, cfgZ.covering(34), grp(len(shard)), mis, grp(omit), kmis, grp(PZ), grp(cls), frac_str(cls, PZ)))
    verdict("N3.3", "PASS" if ok else "FAIL", "10 neighbours: " + "; ".join(rows) + "; CFG-Z shard %s states mismatches %d, K_star mismatches %d, joint period %s covered %s" %
            (grp(len(shard)), mis, kmis, grp(PZ), frac_str(cls, PZ)))


def node_4():
    f1, f2 = fac(30031), fac(30029)
    sm1, sm2 = smooth_trial(30031), smooth_trial(30029)
    ext2 = any(p not in S6 for p in f2)
    say("  30031 = %s, S6-smooth: %s; 30029 = %s, S6-smooth: %s, has exterior prime: %s; 2M+1 = 60061 = %s" % (fac_str(30031), sm1, fac_str(30029), sm2, ext2, fac_str(60061)))
    say("  hypothesis halves: (a) product+1 closes inside S6: %s; (b) product-1 leaves S6: %s" % (sm1, ext2))
    ok = sm1 and ext2
    say("  contract view: A_ADJ = 30031 and A_LOW = 30029 are declared star readings outside S6 on purpose")
    verdict("N3.4", "PASS" if ok else "FAIL", "30031 = %s (S6-smooth %s); 30029 = %s (exterior prime %s); half (a) %s, half (b) %s" %
            (fac_str(30031), sm1, fac_str(30029), ext2, "holds" if sm1 else "fails", "holds" if ext2 else "fails"))


def set_partitions(items):
    items = list(items)
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for p in set_partitions(rest):
        yield [[first]] + p
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]


def bell_triangle(n):
    row = [1]
    for _ in range(n - 1):
        nxt = [row[-1]]
        for v in row:
            nxt.append(nxt[-1] + v)
        row = nxt
    return row[-1]


def stirling2(n, k):
    S2 = [[0] * (k + 1) for _ in range(n + 1)]
    S2[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, min(i, k) + 1):
            S2[i][j] = j * S2[i - 1][j] + S2[i - 1][j - 1]
    return S2[n][k]


def node_5():
    parts = list(set_partitions(S6))
    three = [p for p in parts if len(p) == 3]
    bell = bell_triangle(6)
    s63 = stirling2(6, 3)
    res = {}
    xs = range(M)

    def lst(c):
        if c not in res:
            res[c] = [x % c for x in xs]
        return res[c]

    def prod(b):
        r = 1
        for v in b:
            r *= v
        return r
    lossless = 0
    mut_ok = 0
    mut_counts = collections.Counter()
    closed = 0
    closed3 = 0
    ext_primes = collections.Counter()
    src_closed = {}
    for p in parts:
        car = sorted(prod(b) for b in p)
        d = len(set(zip(*[lst(c) for c in car])))
        if d == M:
            lossless += 1
        # negative control: delete prime 13 from its carrier
        mc = sorted(prod([v for v in b if v != 13]) for b in p if [v for v in b if v != 13])
        dm = len(set(zip(*[lst(c) for c in mc])))
        mut_counts[dm] += 1
        if dm == M // 13:
            mut_ok += 1
        cl = closed_plus(car)
        closed += cl
        if len(p) == 3:
            closed3 += cl
        for c in car:
            for q in (fac(c - 1) if c > 1 else {}):
                if q not in S6:
                    ext_primes[q] += 1
        if tuple(car) in ((6, 35, 143), (10, 21, 143)):
            src_closed[tuple(car)] = cl
    ok = len(parts) == bell == 203 and len(three) == s63 == 90 and lossless == len(parts) and mut_ok == len(parts)
    ok &= src_closed.get((6, 35, 143)) is True and src_closed.get((10, 21, 143)) is True
    say("  partitions of S6 into coprime carriers: %d by generation, %d by Bell triangle (expected 203); three-carrier: %d by generation, %d by Stirling recurrence (expected 90)" %
        (len(parts), bell, len(three), s63))
    say("  lossless (0 collisions): %d of %d; negative control 'delete prime 13 from its carrier' gives distinct counts %s (expected all %s)" %
        (lossless, len(parts), dict(mut_counts), grp(M // 13)))
    say("  RECORDED: partitions with every +1 neighbour S6-smooth: %d of %d; three-carrier: %d of %d; source triples closed: %s; exterior primes met on the -1 side (count of carriers): %s" %
        (closed, len(parts), closed3, len(three), {str(k): v for k, v in src_closed.items()}, dict(sorted(ext_primes.items()))))
    verdict("N3.5", "PASS" if ok else "FAIL", "Bell(6)=%d, S(6,3)=%d, lossless %d of %d, delete-13 control %s of %d give %s; +1-closed %d of %d (three-carrier %d of %d)" %
            (bell, s63, lossless, len(parts), grp(mut_ok), len(parts), grp(M // 13), closed, len(parts), closed3, len(three)))


def node_6():
    CA = CFGS["A"][0]
    ok = True
    parts = []
    adm_tot = ref_tot = 0
    for key, Tr in (("T1", (6, 35, 143)), ("T2", (10, 21, 143))):
        C, cfg, PS, cnt = CFGS[key]
        cov = cfg.guarded == list(S6) and 2 in cfg.guarded and 11 in cfg.guarded
        red = [a // egcd(M, a) for a in cfg.sisters]
        adm = 0
        for x in range(-30030, 30030):
            C.State.ingest(cfg, x, "N3", 0)
            adm += 1
        mut_ref = mut_adm = wrong = 0
        for x in range(M):
            st = C.State.ingest(cfg, x, "N3", 0)
            for c in Tr:
                r = st.sis[c]
                m = st.but(sis={**st.sis, c: C.Reading(r.mod, r.val + 1, r.source, r.event)})
                msg = cv_msg(m.admit)
                if msg is None:
                    mut_adm += 1
                else:
                    mut_ref += 1
                    if "(T05)" not in msg:
                        wrong += 1
        good = cov and red == [1, 1, 1] and cfg.R == 30031 * 30029 and adm == 60060 and mut_ref == 3 * M and mut_adm == 0 and wrong == 0
        ok &= good
        adm_tot += adm
        ref_tot += mut_ref
        say("  %s carriers %s: coverage union %s, reduced moduli %s, R = %s (30031*30029 = %s); admitted %s of 60,060 states in [-30030,30030); carrier +1 mutants: refused %s, admitted %d, refused at a gate other than T05: %d -> %s" %
            (key, list(Tr), cfg.guarded, red, grp(cfg.R), grp(30031 * 30029), grp(adm), grp(mut_ref), mut_adm, wrong, "ok" if good else "BAD"))
        say("    gcd with M and hooked lanes: %s" % ", ".join("%d: %d -> %s" % (c, egcd(M, c), [p for p in S6 if c % p == 0]) for c in Tr))
        parts.append("%s admitted %s, mutants refused %s admitted %d" % (key, grp(adm), grp(mut_ref), mut_adm))
    ctl = [((4, 6, 10), None), ((6, 35), None), ((6, 143), None), ((35, 143), None), ((10, 21), None), ((6, 35, 13), None)]
    nref = 0
    for sis, _ in ctl:
        miss = sorted(set(S6) - {p for a in sis for p in S6 if egcd(M, a) % p == 0})
        msg = cv_msg(lambda sis=sis: CA.Config(sis))
        good = msg is not None and "gate 3 coverage" in msg and ("missing %s" % miss) in msg
        ok &= good
        nref += msg is not None
        say("  NEGATIVE CONTROL coverage gate, carriers %s: independent missing set %s; contract: %s -> %s" % (list(sis), miss, msg, "refused as it must" if good else "BAD"))
    verdict("N3.6", "PASS" if ok else "FAIL", "; ".join(parts) + "; coverage-gate controls refused %d of 6; total admissions %s, refused mutants %s" % (nref, grp(adm_tot), grp(ref_tot)))


# ================================================================ 3B =====================================================
def node_7():
    CA, cfgA, PSA, cntA = CFGS["A"]
    ok = True
    red = [a // egcd(M, a) for a in A5]
    R = elcm(*red)
    L = M * R
    hand = 4 * 3 * 11 * 73
    L2 = elcm(M, *A5)
    cov_ok = cfgA.guarded == list(S6) and 2 in cfgA.guarded and 11 in cfgA.guarded
    say("  coverage union %s (lanes 2 and 11 hooked: %s); reduced moduli %s; R = lcm = %s (by hand 4*3*11*73 = %s); L = M*R = %s; lcm(M,%s) = %s" %
        (cfgA.guarded, 2 in cfgA.guarded and 11 in cfgA.guarded, red, grp(R), grp(hand), grp(L), list(A5), grp(L2)))
    ok &= cov_ok and R == 9636 == hand and L == 289369080 == L2
    # brute force R for every shell residue g
    ks = np.arange(9636, dtype=np.int64) * M
    good_g = 0
    t0 = ms()
    for g in range(M):
        x = ks + g
        key = ((((x % 260) * 365 + x % 365) * 584 + x % 584) * 819 + x % 819) * 242 + x % 242
        if np.unique(key).size == 9636:
            good_g += 1
    say("  brute force: for %s of %s shell residues g the reading tuples over x = g + 30030k, k in [0,9636) number exactly 9,636 distinct (%d ms)" % (grp(good_g), grp(M), ms() - t0))
    ok &= good_g == M
    # kernel
    kk = np.arange(9637, dtype=np.int64)
    x = kk * M
    div = (x % 260 == 0) & (x % 365 == 0) & (x % 584 == 0) & (x % 819 == 0) & (x % 242 == 0)
    kern_in = int(np.count_nonzero(div[:9636]))
    kern_at = bool(div[9636])
    Rp = 2 * 73 * 292 * 3 * 11
    kk2 = np.arange(Rp, dtype=np.int64)
    x2 = kk2 * M
    div2 = (x2 % 260 == 0) & (x2 % 365 == 0) & (x2 % 584 == 0) & (x2 % 819 == 0) & (x2 % 242 == 0)
    kern_prod = int(np.count_nonzero(div2))
    say("  kernel: sister multiples among k in [0,9636): %d (k = 0 only); k = 9636 divisible by all five: %s -> the period is exactly L" % (kern_in, kern_at))
    say("  MUTANT R := product of reduced moduli = %s: kernel count over k in [0,%s) = %d (must not be 1)" % (grp(Rp), grp(Rp), kern_prod))
    ok &= kern_in == 1 and kern_at and Rp == 1406856 and kern_prod == 146
    # single-sister drops
    drops = []
    for i, a in enumerate(A5):
        sub = A5[:i] + A5[i + 1:]
        miss = sorted(set(S6) - {p for b in sub for p in S6 if egcd(M, b) % p == 0})
        msg = cv_msg(lambda sub=sub: CA.Config(sub))
        good = (msg is not None) == bool(miss) and (msg is None or ("missing %s" % miss) in msg)
        ok &= good
        drops.append("drop %d: %s" % (a, ("refused, missing %s" % miss) if msg else "admitted"))
        say("  NEGATIVE CONTROL drop sister %d: independent missing set %s; contract: %s -> %s" % (a, miss, msg if msg else "admitted (coverage holds)", "ok" if good else "BAD"))
    friction = cfgA.R == 9636 * 30031 * 30029
    say("  FRICTION: document R = 9,636 and L = 289,369,080 are the five-sister values; contract cfg.R for CFG-A = %s = 9,636 x 30,031 x 30,029 (%s)" % (grp(cfgA.R), friction))
    ok &= friction
    verdict("N3.7", "PASS" if ok else "FAIL", "R = %s, L = %s, brute-force R holds for %s of %s g, kernel %d, product mutant kernel %d, drops %s, cfg.R = %s" %
            (grp(R), grp(L), grp(good_g), grp(M), kern_in, kern_prod, "; ".join(drops), grp(cfgA.R)))


def pair_table(sis):
    rows = []
    for i in range(len(sis)):
        for j in range(i + 1, len(sis)):
            g1 = egcd(sis[i], sis[j])
            g2 = gcd(sis[i], sis[j])
            rows.append((sis[i], sis[j], g1, g2))
    return rows


def node_8():
    rows = pair_table(A5)
    agree = all(r[2] == r[3] for r in rows)
    nontriv = [(a, b, g) for a, b, g, _ in rows if g > 1]
    mult = sorted(g for _, _, g in nontriv)
    dist = sorted(set(mult))
    DOC = [4, 9, 13, 5, 2, 73]
    say("  all %d pairs: %s" % (len(rows), "; ".join("(%d,%d)=%d" % (a, b, g) for a, b, g, _ in rows)))
    say("  nontrivial: %s; multiset %s; distinct lock moduli %s; the two gcd implementations agree on all pairs: %s" % (nontriv, mult, dist, agree))
    present = [m for m in DOC if m in dist]
    absent = [m for m in DOC if m not in dist]
    say("  document list %s: occurring %s, absent %s; computed multiset has %s where the document has %s" % (DOC, present, absent,
                                                                                                            sorted(collections.Counter(mult).items()), "mod 9"))
    say("  FRICTION: the document's mod 9 occurs only with 1332 (gcd(819,1332) = %d)" % egcd(819, 1332))
    # inherited versus independent of the shell locks, by brute force over constant shifts
    inh = []
    rule_ok = True
    for a, b, g in nontriv:
        shell_blind = False
        for (i, j) in ((a, b), (b, a)):                       # shift reading j; shell lock mod gcd(M, j) must hold
            dj = egcd(M, j)
            for dl in range(dj, j, dj):
                if dl % g:
                    shell_blind = True
        implied = not shell_blind
        inh.append((a, b, g, "implied by the shell locks" if implied else "independent of the shell locks"))
        rule_ok &= implied == (M % g == 0)
    say("  lock origin: %s; rule 'implied iff the lock modulus divides M' agrees with the brute force: %s" % ("; ".join("(%d,%d) mod %d: %s" % q for q in inh), rule_ok))
    ok = rule_ok and agree and len(rows) == 10 and len(nontriv) == 6 and dist == [2, 4, 5, 13, 73] and mult == [2, 2, 4, 5, 13, 73] and absent == [9]
    verdict("N3.8", "PASS" if ok else "FAIL", "five-sister pairs %d, nontrivial %d, locks %s (multiset %s), document entries absent %s (mod 9 needs 1332)" % (len(rows), len(nontriv), dist, mult, absent))


def node_9():
    CB, cfgB, PSB, cntB = CFGS["B"]
    A6 = A5 + (1332,)
    rows = pair_table(A6)
    nontriv = [(a, b, g) for a, b, g, _ in rows if g > 1]
    dist = sorted({g for _, _, g in nontriv})
    DOC = sorted([4, 9, 13, 5, 2, 73])
    agree = all(r[2] == r[3] for r in rows)
    say("  all %d pairs: %s" % (len(rows), "; ".join("(%d,%d)=%d" % (a, b, g) for a, b, g, _ in rows)))
    say("  nontrivial %d: %s; distinct %s; document set %s; equal: %s; gcd implementations agree: %s" % (len(nontriv), nontriv, dist, DOC, dist == DOC, agree))
    red = [a // egcd(M, a) for a in A6]
    R6 = elcm(*red)
    L6 = M * R6
    say("  CFG-B coverage %s; reduced moduli %s; R(six) = %s, L(six) = %s (= 37 x 289,369,080: %s); contract cfg.R = %s" % (cfgB.guarded, red, grp(R6), grp(L6), L6 == 37 * 289369080, grp(cfgB.R)))
    ks = np.arange(R6, dtype=np.int64) * M
    good = 0
    gs = []
    for j in range(16):
        g = (1877 * j) % M
        gs.append(g)
        x = ks + g
        key = (((((x % 260) * 365 + x % 365) * 584 + x % 584) * 819 + x % 819) * 242 + x % 242) * 1332 + x % 1332
        if np.unique(key).size == R6:
            good += 1
    say("  brute force on 16 deterministic g = 1877*j mod 30030 (j=0..15) %s: %d of 16 give exactly %s distinct tuples over k in [0,%s)" % (gs, good, grp(R6), grp(R6)))
    # hook signatures
    def sig(sis):
        return {p: [a for a in sis if egcd(M, a) % p == 0] for p in S6}
    s6 = sig(A6)
    s5 = sig(A5)
    BASE = {2: [260, 584, 242, 1332], 3: [819, 1332], 5: [260, 365], 7: [819], 11: [242], 13: [260, 819]}
    eq = all(sorted(s6[p]) == sorted(BASE[p]) for p in S6)
    dist6 = len({tuple(v) for v in s6.values()}) == 6
    say("  hook signatures with 1332: %s; equal to the baseline lists (rid 0093): %s; all six pairwise distinct: %s" % (s6, eq, dist6))
    say("  hook signatures of the five sisters alone: %s; lanes sharing a signature: %s" % (s5, [(p, q) for p in S6 for q in S6 if p < q and s5[p] == s5[q]]))
    ok = dist == DOC and agree and len(rows) == 15 and len(nontriv) == 10 and R6 == 356532 and L6 == 10706655960 and good == 16 and eq and dist6 and cfgB.guarded == list(S6)
    verdict("N3.9", "PASS" if ok else "FAIL", "CFG-B pairs %d, nontrivial %d, locks %s equal the document's set: %s, R(six) %s, L(six) %s, brute force %d of 16, signatures equal baseline %s distinct %s, five-sister lanes 3 and 7 share %s" %
            (len(rows), len(nontriv), dist, dist == DOC, grp(R6), grp(L6), good, eq, dist6, s5[3]))


def node_10():
    L = elcm(M, *A5)
    locks_pair = [(i, j, gcd(A5[i], A5[j])) for i in range(5) for j in range(i + 1, 5) if gcd(A5[i], A5[j]) > 1]
    shell = [(i, gcd(M, A5[i])) for i in range(5)]
    muts = {"584+4": (2, 4), "584+146": (2, 146), "584+292(blind)": (2, 292)}
    names = ["pair(%d,%d)%%%d" % (A5[i], A5[j], g) for i, j, g in locks_pair] + ["shell(%d)%%%d" % (A5[i], d) for i, d in shell]
    viol = {n: 0 for n in names}
    mviol = {m: {n: 0 for n in names} for m in muts}
    kernel = 0
    CH = 1000000
    t0 = ms()
    start = 0
    nchunks = 0
    while start < L:
        stop = min(start + CH, L)
        x = np.arange(start, stop, dtype=np.int64)
        rM = x % M
        r = [x % a for a in A5]
        kernel += int(np.count_nonzero((rM == 0) & (r[0] == 0) & (r[1] == 0) & (r[2] == 0) & (r[3] == 0) & (r[4] == 0)))
        for k, (i, j, g) in enumerate(locks_pair):
            viol[names[k]] += int(np.count_nonzero((r[i] - r[j]) % g))
        for k, (i, d) in enumerate(shell):
            viol[names[len(locks_pair) + k]] += int(np.count_nonzero((r[i] - rM) % d))
        for m, (mi, dl) in muts.items():
            rm = (r[mi] + dl) % A5[mi]
            rr = list(r)
            rr[mi] = rm
            for k, (i, j, g) in enumerate(locks_pair):
                if mi in (i, j):
                    mviol[m][names[k]] += int(np.count_nonzero((rr[i] - rr[j]) % g))
            for k, (i, d) in enumerate(shell):
                if i == mi:
                    mviol[m][names[len(locks_pair) + k]] += int(np.count_nonzero((rr[i] - rM) % d))
        start = stop
        nchunks += 1
    say("  full period [0, %s): %s addresses in %d chunks, %d ms" % (grp(L), grp(L), nchunks, ms() - t0))
    say("  unmutated violations per lock: %s; kernel count (all six residues zero): %d" % ({n: v for n, v in viol.items()}, kernel))
    ok = all(v == 0 for v in viol.values()) and kernel == 1
    exp = {"584+4": ["pair(365,584)%73"], "584+146": ["pair(260,584)%4"], "584+292(blind)": []}
    for m in muts:
        broken = {n: v for n, v in mviol[m].items() if v}
        say("  MUTANT %s over the same %s addresses: lock violations %s" % (m, grp(L), broken))
        good = sorted(broken) == sorted(exp[m]) and all(v == L for v in broken.values())
        ok &= good
    # per-pair full periods for CFG-B, every shift
    A6 = A5 + (1332,)
    tab = []
    pair_ok = True
    for i in range(6):
        for j in range(i + 1, 6):
            g = gcd(A6[i], A6[j])
            if g == 1:
                continue
            P = lcm(A6[i], A6[j])
            x = np.arange(P, dtype=np.int64)
            ra, rb = x % A6[i], x % A6[j]
            for dl in range(0, g + 1):
                v = int(np.count_nonzero((ra + dl - rb) % g))
                want = P if dl % g else 0
                if v != want:
                    pair_ok = False
            tab.append("(%d,%d) mod %d period %s shifts 0..%d exact" % (A6[i], A6[j], g, grp(P), g))
    say("  per-pair full-period shift tables (CFG-B, %d nontrivial pairs): %s -> all exact: %s" % (len(tab), "; ".join(tab), pair_ok))
    ok &= pair_ok and len(tab) == 10
    verdict("N3.10", "PASS" if ok else "FAIL", "all %s addresses of [0,%s): violations %d on all 11 locks, kernel %d; mutants 584+4 -> %s, 584+146 -> %s, blind 584+292 -> %s; per-pair tables %d exact=%s" %
            (grp(L), grp(L), sum(viol.values()), kernel, {n: grp(v) for n, v in mviol["584+4"].items() if v}, {n: grp(v) for n, v in mviol["584+146"].items() if v},
             {n: v for n, v in mviol["584+292(blind)"].items() if v} or "no lock broken", len(tab), pair_ok))


def admit_copy(C, st, pairwise=True, defect=True, shell=True, lanes=True, bind=True):
    """my own copy of State.admit with per-gate switches (the contract is never edited); validated as faithful in N3.11"""
    cfg = st.cfg
    tag = (st.source, st.event)
    every = list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star)
    if bind and any((r.source, r.event) != tag for r in every):
        raise C.ContractViolation("gate 4 (O8): SameSource / event binding failed")
    if lanes:
        for p in S6:
            if st.g.val % p != st.lanes[p].val:
                raise C.ContractViolation(f"gate 4 (T05): lane {p} disagrees with the shell reading")
    views = list(st.sis.values()) + [st.lanes[p] for p in cfg.extension] + [st.low, *st.star[2:]]
    if shell:
        for s in views:
            d = gcd(M, s.mod)
            if (s.val - st.g.val) % d:
                raise C.ContractViolation(f"gate 4 (T05): sister {s.mod} out of lock mod {d}")
    if pairwise:
        for i in range(len(views)):
            for j in range(i + 1, len(views)):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    raise C.ContractViolation(f"gate 4 (T05): sisters {views[i].mod} and {views[j].mod} out of lock mod {d}")
    for r in (st.g, st.adj) if st.star else ():
        if st.star[0].val % r.mod != r.val:
            raise C.ContractViolation(f"gate 4 (T05): lifted shell out of lock mod {r.mod}")
    if defect:
        G, A = st.star[:2] or (st.g, st.adj)
        kappa = C._signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                raise C.ContractViolation(f"gate 4 (T03f): defect D_{r.mod} != 0")
    return True


def shifted(C, st, a, dl):
    r = st.sis[a]
    return st.but(sis={**st.sis, a: C.Reading(a, r.val + dl, r.source, r.event)})


def battery(C, cfg):
    cases = []
    xs = [7919 * j - 30000 for j in range(6)] + [10 ** 12 + 17, -(10 ** 15) - 5]
    for x in xs:
        st = C.State.ingest(cfg, x, "bat", 0)
        other = C.State.ingest(cfg, x + 1, "foreign", 0)
        cases.append(st)
        for a in cfg.sisters:
            for dl in (1, 2, 4, 146, 292, a - 1):
                cases.append(shifted(C, st, a, dl))
            cases.append(st.but(sis={**st.sis, a: other.sis[a]}))
        for p in S6:
            r = st.lanes[p]
            cases.append(st.but(lanes={**st.lanes, p: C.Reading(p, r.val + 1, r.source, r.event)}))
        cases.append(st.but(adj=C.Reading(st.adj.mod, st.adj.val + 1, st.source, st.event)))
        cases.append(st.but(low=C.Reading(st.low.mod, st.low.val + 1, st.source, st.event)))
        cases.append(st.but(g=C.Reading(st.g.mod, st.g.val + 1, st.source, st.event)))
        cases.append(st.but(adj=other.adj))
        for i in range(len(st.star)):
            r = st.star[i]
            cases.append(st.but(star=st.star[:i] + (C.Reading(r.mod, r.val + 1, r.source, r.event),) + st.star[i + 1:]))
    return cases


def isolating(sis):
    out = []
    for j, aj in enumerate(sis):
        dj = egcd(M, aj)
        for dl in range(1, aj):
            if dl % dj:
                continue
            viol = [i for i, ai in enumerate(sis) if i != j and dl % egcd(ai, aj)]
            if len(viol) == 1:
                out.append((j, dl, viol[0]))
    return out


def blind_shifts(sis):
    out = []
    for j, aj in enumerate(sis):
        mods = [egcd(M, aj)] + [egcd(ai, aj) for i, ai in enumerate(sis) if i != j]
        step = elcm(*mods)
        out.extend((j, dl) for dl in range(step, aj, step))
    return out


def node_11():
    ok = True
    parts = []
    states_x = [7919 * j - 30000 for j in range(8)]
    for key in ("A", "B"):
        C, cfg, PS, cnt = CFGS[key]
        sis = cfg.sisters
        iso = isolating(sis)
        blind = blind_shifts(sis)
        # faithfulness of my copy against the contract
        cases = battery(C, cfg)
        mism = 0
        n_ref = 0
        for st in cases:
            a = cv_msg(st.admit)
            b = cv_msg(lambda st=st: admit_copy(C, st))
            if a != b:
                mism += 1
            n_ref += a is not None
        say("  CFG-%s: faithfulness of my admit copy on %d cases (%d refused by the contract): disagreements %d" % (key, len(cases), n_ref, mism))
        ok &= mism == 0 and len(cases) > 300
        by = collections.Counter()
        real_ok = real_bad = 0
        off_pair_t03f = off_pair_other = 0
        off_both_adm = off_both_ref = 0
        for (j, dl, i) in iso:
            a_j = sis[j]
            lo, hi = sorted((i, j))
            g = egcd(sis[lo], sis[hi])
            want = "gate 4 (T05): sisters %d and %d out of lock mod %d" % (sis[lo], sis[hi], g)
            by[(sis[lo], sis[hi], g)] += 1
            for x in states_x:
                st = shifted(C, C.State.ingest(cfg, x, "N3", 0), a_j, dl)
                m1 = cv_msg(st.admit)
                if m1 == want:
                    real_ok += 1
                else:
                    real_bad += 1
                m2 = cv_msg(lambda st=st: admit_copy(C, st, pairwise=False))
                if m2 is not None and "(T03f)" in m2 and ("D_%d " % a_j) in m2:
                    off_pair_t03f += 1
                else:
                    off_pair_other += 1
                m3 = cv_msg(lambda st=st: admit_copy(C, st, pairwise=False, defect=False))
                if m3 is None:
                    off_both_adm += 1
                else:
                    off_both_ref += 1
        tot = len(iso) * len(states_x)
        say("  CFG-%s isolating single-reading shifts (exactly one pairwise lock breaks, every sister-vs-shell lock holds): %d, by broken pair %s" %
            (key, len(iso), {"(%d,%d) mod %d" % k: v for k, v in sorted(by.items())}))
        say("    on %d states each (%d mutated states): real State.admit refuses at (T05) naming the pair: %d, otherwise: %d" % (len(states_x), tot, real_ok, real_bad))
        say("    ABLATION pairwise gate off: refused at (T03f) naming the shifted sister: %d, other outcome: %d (redundancy of the defect gate)" % (off_pair_t03f, off_pair_other))
        say("    ABLATION pairwise and defect gates off (lane and sister-vs-shell locks only): ADMITTED %d, refused %d (the expected-admitted negative control)" % (off_both_adm, off_both_ref))
        bl_real_t03f = bl_real_other = bl_nodef_adm = bl_nodef_ref = 0
        for (j, dl) in blind:
            for x in states_x:
                st = shifted(C, C.State.ingest(cfg, x, "N3", 0), sis[j], dl)
                m1 = cv_msg(st.admit)
                if m1 is not None and "(T03f)" in m1 and ("D_%d " % sis[j]) in m1:
                    bl_real_t03f += 1
                else:
                    bl_real_other += 1
                m3 = cv_msg(lambda st=st: admit_copy(C, st, defect=False))
                if m3 is None:
                    bl_nodef_adm += 1
                else:
                    bl_nodef_ref += 1
        say("  CFG-%s blind shifts (multiples of the lcm of every lock modulus of that sister, %d of them: %s): real contract refuses at (T03f): %d, other: %d; "
            "copy with only the defect gate off ADMITS %d, refuses %d" % (key, len(blind), [(sis[j], dl) for j, dl in blind], bl_real_t03f, bl_real_other, bl_nodef_adm, bl_nodef_ref))
        good = (len(iso) > 0 and real_bad == 0 and real_ok == tot and off_pair_other == 0 and off_pair_t03f == tot and off_both_adm == tot and off_both_ref == 0
                and bl_real_other == 0 and bl_real_t03f == len(blind) * len(states_x) and bl_nodef_adm == len(blind) * len(states_x) and len(blind) > 0)
        ok &= good
        parts.append("CFG-%s isolating %d: real T05 %d of %d, pairwise-off T03f %d, both-off admitted %d; blind %d: real T03f %d, defect-off admitted %d" %
                     (key, len(iso), real_ok, tot, off_pair_t03f, off_both_adm, len(blind), bl_real_t03f, bl_nodef_adm))
    verdict("N3.11", "PASS" if ok else "FAIL", "; ".join(parts))


def node_12():
    CA, cfgA, PSA, cntA = CFGS["A"]
    L = elcm(M, *A5)
    n = (L + 96) // 97
    adm = ref = 0
    inj = inj_ref = inj_adm = 0
    other = C_other = CA.State.ingest(cfgA, 54321, "foreign", 0)
    t0 = ms()
    for i in range(n):
        x = 97 * i
        st = CA.State.ingest(cfgA, x, "N3", 0)
        adm += 1
        if i % 10007 == 0:
            m1 = st.but(adj=other.adj)
            r = st.sis[819]
            m2 = st.but(sis={**st.sis, 819: CA.Reading(819, r.val + 1, r.source, r.event)})
            for m in (m1, m2):
                inj += 1
                if cv_msg(m.admit) is None:
                    inj_adm += 1
                else:
                    inj_ref += 1
    adm2 = 0
    for x in range(-60060, 60060):
        CA.State.ingest(cfgA, x, "N3", 0)
        adm2 += 1
    say("  CFG-A stride shard x = 97*i, i in [0,%s): %s states admitted of %s addresses (share %s); dense window [-60060,60060): %s admitted; %d ms" %
        (grp(n), grp(adm), grp(L), frac_str(adm, L), grp(adm2), ms() - t0))
    say("  injected mutants every 10,007th state (foreign adj splice, sister 819 +1): %d injected, refused %d, admitted %d" % (inj, inj_ref, inj_adm))
    ok = n == 2983187 and adm == n and adm2 == 120120 and inj > 0 and inj_adm == 0
    verdict("N3.12", "PASS" if ok else "FAIL", "shard %s states of L = %s (share %s) admitted, dense window %s admitted, injected %d refused %d admitted %d" %
            (grp(adm), grp(L), frac_str(adm, L), grp(adm2), inj, inj_ref, inj_adm))


def node_13():
    pairs = [(u, v) for u in range(77) for v in range(143)]
    comp = {(u, v) for (u, v) in pairs if (u - v) % 11 == 0}
    img = [(x % 77, x % 143) for x in range(1001)]
    inj = len(set(img)) == 1001
    eq = set(img) == comp
    coprime_pairs = [(u, v) for u in range(35) for v in range(143)]
    img2 = {(x % 35, x % 143) for x in range(5005)}
    ok = len(pairs) == 11011 and len(comp) == 1001 and inj and eq and elcm(77, 143) == 1001 and elcm(30, 1001) == 30030 and len(img2) == 5005 == len(coprime_pairs)
    say("  pairs (u mod 77, v mod 143): %s; compatible mod 11: %s; image of x in [0,1001): %s distinct, equals the compatible set: %s; lcm(77,143) = %s; lcm(30,1001) = %s" %
        (grp(len(pairs)), grp(len(comp)), grp(len(set(img))), eq, grp(elcm(77, 143)), grp(elcm(30, 1001))))
    say("  MUTANT no lock: coprime carriers (35,143): %s pairs, image of x in [0,5005) has %s distinct (all compatible; 1,001 is specific to gcd 11)" % (grp(len(coprime_pairs)), grp(len(img2))))
    verdict("N3.13", "PASS" if ok else "FAIL", "%s of %s pairs compatible, image %s equals the compatible set %s, lcm(77,143) %s, lcm(30,1001) %s, coprime control %s of %s" %
            (grp(len(comp)), grp(len(pairs)), grp(len(set(img))), eq, grp(elcm(77, 143)), grp(elcm(30, 1001)), grp(len(img2)), grp(len(coprime_pairs))))


# ================================================================ 3C =====================================================
IDENT = {}


def identity_sweep():
    if IDENT:
        return IDENT
    t0 = ms()
    tot = viol = nat_dis = 0
    m1 = m2 = m3 = m3neg = m3pos = 0
    cls = {"coprime": [0, 0, 0, 0], "shared": [0, 0, 0, 0]}          # triples, M1, M2, M3 failures
    route_def = route_undef = 0
    route_cmp = route_mis = 0
    lift_cmp = lift_mis = 0
    for d in range(1, 41):
        for b in range(1, 41):
            n = d * b
            co = egcd(d, b) == 1
            c = cls["coprime" if co else "shared"]
            try:
                inv = pow(d, -1, b)
                route_def += 1
            except ValueError:
                inv = None
                route_undef += 1
            for X in range(-3 * n, 3 * n):
                aX = X if X >= 0 else -X
                q = aX // d
                if X < 0:
                    q = -q if q * d == aX else -q - 1
                if q >= 0:
                    lhs = q % b
                else:
                    mm = (-q) % b
                    lhs = (b - mm) if mm else 0
                rhs = (X % n) // d
                tot += 1
                c[0] += 1
                if lhs != rhs:
                    viol += 1
                if lhs != (X // d) % b:
                    nat_dis += 1
                if (X % b) // d != lhs:
                    m1 += 1
                    c[1] += 1
                if ((X % d) * b) // d != lhs:
                    m2 += 1
                    c[2] += 1
                rem_t = X % n if X >= 0 else -((-X) % n)
                if rem_t // d != lhs:
                    m3 += 1
                    c[3] += 1
                    if X < 0:
                        m3neg += 1
                    else:
                        m3pos += 1
                lift_cmp += 1
                if (X % n) // d != lhs:
                    lift_mis += 1
                if inv is not None:
                    route_cmp += 1
                    if ((X % b) - (X % d)) * inv % b != lhs:
                        route_mis += 1
    IDENT.update(tot=tot, viol=viol, nat_dis=nat_dis, m1=m1, m2=m2, m3=m3, m3neg=m3neg, m3pos=m3pos, cls=cls, route_def=route_def, route_undef=route_undef,
                 route_cmp=route_cmp, route_mis=route_mis, lift_cmp=lift_cmp, lift_mis=lift_mis, ms=ms() - t0)
    return IDENT


def node_14():
    r = identity_sweep()
    co, sh = r["cls"]["coprime"], r["cls"]["shared"]
    say("  d,b in [1,40], X in [-3db,3db): %s triples (6*820^2 = %s): coprime-pair triples %s, shared-factor-pair triples %s; %d ms" %
        (grp(r["tot"]), grp(6 * 820 * 820), grp(co[0]), grp(sh[0]), r["ms"]))
    say("  identity floor(X/d) mod b == (X mod (d*b)) // d: violations %d (oracle sign-magnitude vs native floor semantics disagreements: %d)" % (r["viol"], r["nat_dis"]))
    say("  MUTANT M1 (X mod b)//d: fails on %s triples (coprime pairs %s, shared pairs %s)" % (grp(r["m1"]), grp(co[1]), grp(sh[1])))
    say("  MUTANT M2 ((X mod d)*b)//d, the misparse of 'X mod d.b': fails on %s triples (coprime %s, shared %s)" % (grp(r["m2"]), grp(co[2]), grp(sh[2])))
    say("  MUTANT M3 truncating remainder // d: fails on %s triples (coprime %s, shared %s); on X < 0: %s, on X >= 0: %s" % (grp(r["m3"]), grp(co[3]), grp(sh[3]), grp(r["m3neg"]), grp(r["m3pos"])))
    ok = r["tot"] == 4034400 and r["viol"] == 0 and r["nat_dis"] == 0 and r["m1"] > 0 and r["m2"] > 0 and r["m3"] > 0 and r["m3pos"] == 0
    verdict("N3.14", "PASS" if ok else "FAIL", "identity violations %d in %s triples (%s coprime-pair, %s shared-pair); M1 fails on %s, M2 on %s, M3 on %s (X<0 %s, X>=0 %s)" %
            (r["viol"], grp(r["tot"]), grp(co[0]), grp(sh[0]), grp(r["m1"]), grp(r["m2"]), grp(r["m3"]), grp(r["m3neg"]), grp(r["m3pos"])))


def node_15():
    r = identity_sweep()
    state = [20261230]

    def nxt():
        state[0] = (6364136223846793005 * state[0] + 1442695040888963407) & (2 ** 64 - 1)
        return state[0]
    viol = m1 = nat = 0
    big = 0
    N = 100000
    for _ in range(N):
        X = (nxt() << 192) | (nxt() << 128) | (nxt() << 64) | nxt()
        if (nxt() >> 40) & 1:
            X = -X
        d = 1 + (nxt() >> 20) % 10 ** 6
        b = 1 + (nxt() >> 20) % 10 ** 6
        lhs = ofl_mod(X, d, b)
        if lhs != (X % (d * b)) // d:
            viol += 1
        if lhs != (X // d) % b:
            nat += 1
        if (X % b) // d != lhs:
            m1 += 1
        if abs(X) > 2 ** 250:
            big += 1
    say("  LCG seed 20261230: %s triples, X signed up to 2^256 (|X| > 2^250 in %s of them), d,b in [1,10^6]: identity violations %d (native floor disagreements %d); MUTANT M1 fails on %s" %
        (grp(N), grp(big), viol, nat, grp(m1)))
    say("  routes over d,b in [1,40]: unit inverse pow(d,-1,b) defined for %d pairs, raises ValueError for %d pairs (gcd(d,b)>1: 621 expected); unit-inverse route compared on %s triples, mismatches %d; "
        "lift route (X mod (d*b))//d compared on %s triples, mismatches %d" % (r["route_def"], r["route_undef"], grp(r["route_cmp"]), r["route_mis"], grp(r["lift_cmp"]), r["lift_mis"]))
    ok = viol == 0 and nat == 0 and m1 > 0 and r["route_def"] == 979 and r["route_undef"] == 621 and r["route_mis"] == 0 and r["lift_mis"] == 0
    verdict("N3.15", "PASS" if ok else "FAIL", "big-X identity violations %d in %s samples, M1 fails on %s; unit-inverse defined %d / undefined %d pairs, route mismatches %d on %s triples, lift mismatches %d on %s" %
            (viol, grp(N), grp(m1), r["route_def"], r["route_undef"], r["route_mis"], grp(r["route_cmp"]), r["lift_mis"], grp(r["lift_cmp"])))


TGT = (77, 143, 242, 484, 260, 365)
F2 = [(d, n // d) for n in TGT for d in divisors(n)]
F1 = [(d, b) for b in TGT for d in range(1, 41)]


def node_16():
    CA, cfgA, PSA, cntA = CFGS["A"]
    CC, cfgC, PSC, cntC = CFGS["C"]
    modsA = list(A5) + [30031, 30029]
    modsC = list(A5) + [484, 30031, 30029]
    R5 = elcm(*[a // egcd(M, a) for a in A5])
    ok = True
    ns = sorted({d * b for d, b in F1} | {d * b for d, b in F2})
    bad = 0
    tab = {}
    for n in ns:
        h = n // egcd(M, n)
        ra, rc = cfgA.readable(n), cfgC.readable(n)
        ia, ic = indep_readable(n, modsA), indep_readable(n, modsC)
        pooled = R5 % h == 0
        if ra != ia or rc != ic or cfgA.covering(n) != indep_cover(n, modsA) or cfgC.covering(n) != indep_cover(n, modsC):
            bad += 1
        tab[n] = (h, ra, rc, pooled, cfgA.covering(n), cfgC.covering(n))
    ok &= bad == 0
    say("  F2 (primary): %d ordered divisor pairs (d,b) with d*b in %s" % (len(F2), list(TGT)))
    for n in TGT:
        h, ra, rc, pooled, covA, covC = tab[n]
        pr = [(d, n // d) for d in divisors(n)]
        say("    n=%d h=%d readable CFG-A %s (covering %s) CFG-C %s (covering %s) pooled %s | pairs: %s" %
            (n, h, ra, covA, rc, covC, pooled, " ".join("(%d,%d)%s" % (d, b, "*" if egcd(d, b) > 1 else "") for d, b in pr)))
    f2_read = sum(1 for d, b in F2 if tab[d * b][1])
    f2_sh = [(d, b) for d, b in F2 if egcd(d, b) > 1]
    f2_sh_read = sum(1 for d, b in f2_sh if tab[d * b][1])
    f2_readC = sum(1 for d, b in F2 if tab[d * b][2])
    f1_read = sum(1 for d, b in F1 if tab[d * b][1])
    f1_sh = sum(1 for d, b in F1 if egcd(d, b) > 1)
    f1_both = sum(1 for d, b in F1 if egcd(d, b) > 1 and tab[d * b][1])
    f1_pool = sum(1 for d, b in F1 if tab[d * b][3])
    f1_pool_only = sum(1 for d, b in F1 if tab[d * b][3] and not tab[d * b][1])
    f1_dist = len({d * b for d, b in F1 if tab[d * b][1]})
    f1_readC = sum(1 for d, b in F1 if tab[d * b][2])
    say("  F2 counts: pairs %d, readable under CFG-A %d, NOT readable %d (all n = 484: %s), shared-factor pairs %d (readable %d, not %d), readable under CFG-C %d of %d" %
        (len(F2), f2_read, len(F2) - f2_read, sorted({d * b for d, b in F2 if not tab[d * b][1]}), len(f2_sh), f2_sh_read, len(f2_sh) - f2_sh_read, f2_readC, len(F2)))
    say("  F1 (extension, b in %s, d in [1,40]): pairs %d, readable under CFG-A %d (distinct products %d), not readable %d, shared-factor pairs %d (readable %d), pooled-rule readable %d (pooled-only %d), readable under CFG-C %d" %
        (list(TGT), len(F1), f1_read, f1_dist, len(F1) - f1_read, f1_sh, f1_both, f1_pool, f1_pool_only, f1_readC))
    say("  F1 not readable under CFG-A, by b: %s" % {b: sorted(d for d, bb in F1 if bb == b and not tab[d * bb][1]) for b in TGT})
    msg = cv_msg(lambda: PSA.ingest(cfgA, 12345, "N3", 0).transduce(484))
    ref = msg is not None and "gate 3 readability" in msg and "declare a sister at 484" in msg
    say("  CFG-A State.transduce(484): %s" % msg)
    ok &= ref
    say("  design-time values reproduced (F2 39 pairs / 30 readable / 11 shared; F1 240 / 83 readable / 92 shared / 10 both / 76 products / pooled 120, pooled-only 37): %s" %
        (len(F2) == 39 and f2_read == 30 and len(f2_sh) == 11 and len(F1) == 240 and f1_read == 83 and f1_sh == 92 and f1_both == 10 and f1_dist == 76 and f1_pool == 120 and f1_pool_only == 37))
    verdict("N3.16", "PASS" if ok else "FAIL", "contract equals the independent rule on %d products under CFG-A and CFG-C (disagreements %d); F2 %d pairs: %d readable, %d not readable (n=484), shared-factor %d (%d readable); "
            "F1 %d pairs: %d readable (%d distinct), %d shared-factor, pooled-only %d; 484 refusal shown: %s" %
            (len(ns), bad, len(F2), f2_read, len(F2) - f2_read, len(f2_sh), f2_sh_read, len(F1), f1_read, f1_dist, f1_sh, f1_pool_only, ref))


def node_17():
    CA, cfgA, PSA, cntA = CFGS["A"]
    ok = True
    parts = []
    tot_pairs = 0
    for n, wrongs in ((77, ()), (143, ()), (242, (365,)), (260, (242,)), (365, (242,))):
        pairs = [(d, n // d, egcd(d, n // d) > 1) for d in divisors(n)]
        P, cov = period_of(cfgA, n)
        h = n // egcd(M, n)
        t0 = ms()
        r = sweep(PSA, cfgA, n, window(P), pairs, wrongs)
        pred = P * (h - 1) // h
        good = r["n_mis"] == 0 and r["pair_mis"] == 0 and r["lift_mis"] == 0 and r["states"] == P
        if h > 1:
            good &= r["n_omit"] == pred and r["pair_omit"] > 0 and all(v > 0 for v in r["wrong"].values())
        else:
            good &= r["n_omit"] == 0 and r["pair_omit"] == 0
        ok &= good
        tot_pairs += len(pairs)
        say("  n=%d h=%d covering %s period %s: states %s, pairs %d (shared-factor %d), pair comparisons %s (shared %s), transduce mismatches %d, pair mismatches %d, (x mod n)//d mismatches %d | "
            "MUTANT omit-winding: n-level %s (predicted P(h-1)/h = %s), pair-level %s | MUTANT wrong sister %s | %d ms -> %s" %
            (n, h, cov, grp(P), grp(r["states"]), len(pairs), sum(1 for p in pairs if p[2]), grp(r["pair_cmp"]), grp(r["shared_cmp"]), r["n_mis"], r["pair_mis"], r["lift_mis"],
             grp(r["n_omit"]), grp(pred), grp(r["pair_omit"]), {a: grp(v) for a, v in r["wrong"].items()}, ms() - t0, "ok" if good else "BAD"))
        parts.append("n=%d period %s mismatches %d/%d omit %s" % (n, grp(P), r["n_mis"], r["pair_mis"], grp(r["n_omit"])))
    ok &= tot_pairs == 4 + 4 + 6 + 12 + 4
    verdict("N3.17", "PASS" if ok else "FAIL", "%d readable pairs, 0 mismatches over each full period; " % tot_pairs + "; ".join(parts))


def node_18():
    CC, cfgC, PSC, cntC = CFGS["C"]
    CA, cfgA, PSA, cntA = CFGS["A"]
    n = 484
    pairs = [(d, n // d, egcd(d, n // d) > 1) for d in divisors(n)]
    P, cov = period_of(cfgC, n)
    t0 = ms()
    r = sweep(PSC, cfgC, n, window(P), pairs, (242,))
    refusedA = cv_msg(lambda: PSA.ingest(cfgA, 12345, "N3", 0).transduce(n))
    R5 = elcm(*[a // egcd(M, a) for a in A5])
    say("  pooled rule: h = 22 divides R(five) = %s: %s; contract (single sister) under CFG-A: %s" % (grp(R5), R5 % 22 == 0, refusedA))
    say("  CFG-C: readable(484) %s, covering %s, period lcm(30030,484) = %s, states %s, divisor pairs %d (shared-factor %d: %s), pair comparisons %s, transduce mismatches %d, pair mismatches %d, (x mod n)//d mismatches %d, %d ms" %
        (cfgC.readable(n), cov, grp(P), grp(r["states"]), len(pairs), sum(1 for p in pairs if p[2]), [(d, b) for d, b, s in pairs if s], grp(r["pair_cmp"]), r["n_mis"], r["pair_mis"], r["lift_mis"], ms() - t0))
    say("  MUTANT omit-winding: %s wrong X mod 484 (predicted P(h-1)/h = %s); MUTANT wrong sister 242 (reduced 11, h = 22): %s wrong X mod 484 ADMITTED by a missing readability gate" %
        (grp(r["n_omit"]), grp(P * 21 // 22), grp(r["wrong"][242])))
    say("  FRICTION: the Winding Engine row for 484 says coupled sisters 4 and 121 (pooled); the contract needs one reading whose own reduced modulus covers h")
    ok = (cfgC.readable(n) and cov == 484 and P == 660660 and r["states"] == P and len(pairs) == 9 and sum(1 for p in pairs if p[2]) == 5 and r["n_mis"] == 0 and r["pair_mis"] == 0 and r["lift_mis"] == 0
          and r["n_omit"] == P * 21 // 22 and r["wrong"][242] > 0 and refusedA is not None and "gate 3 readability" in refusedA and R5 % 22 == 0)
    verdict("N3.18", "PASS" if ok else "FAIL", "CFG-A refuses 484 (pooled rule would admit: 22 divides %s); CFG-C: %s states x 9 pairs, mismatches %d, omit-winding %s wrong, wrong-sister 242 admits %s wrong values" %
            (grp(R5), grp(P), r["pair_mis"] + r["n_mis"], grp(r["n_omit"]), grp(r["wrong"][242])))


def node_19():
    CA, cfgA, PSA, cntA = CFGS["A"]
    modsA = list(A5) + [30031, 30029]
    rd = [(d, b) for d, b in F1 if cfgA.readable(d * b)]
    by_n = collections.defaultdict(list)
    for d, b in rd:
        by_n[d * b].append((d, b, egcd(d, b) > 1))
    shard = list(range(-60060, 60060)) + [9973 * i for i in range(-45000, 45000)] + [s * (10 ** j + 12345) for j in range(9, 58, 3) for s in (1, -1)]
    ns = sorted(by_n)
    Ps = {n: period_of(cfgA, n)[0] for n in ns}
    t0 = ms()
    mism = pair_cmp = 0
    omit_n = {n: 0 for n in ns}
    n_mis = 0
    ingest = PSA.ingest
    for x in shard:
        st = ingest(cfgA, x, "N3", 0)
        gv = st.g.val
        for n in ns:
            t = st.transduce(n)
            xn = x % n
            if t != xn:
                n_mis += 1
            if gv % n != xn:
                omit_n[n] += 1
            for d, b, sh in by_n[n]:
                pair_cmp += 1
                if t // d != ofl_mod(x, d, b):
                    mism += 1
    cover = {}
    for P in sorted(set(Ps.values())):
        cover[P] = len({x % P for x in shard})
    full = [n for n in ns if cover[Ps[n]] == Ps[n]]
    part = [n for n in ns if cover[Ps[n]] != Ps[n]]
    say("  F1 readable pairs %d over %d distinct products; shard = %s states (dense [-60060,60060) 120,120 + stride 9973*i, i in [-45000,45000) 90,000 + 34 large samples); %d ms" %
        (len(rd), len(ns), grp(len(shard)), ms() - t0))
    say("  pair comparisons %s, mismatches %d, transduce(n) vs X mod n mismatches %d" % (grp(pair_cmp), mism, n_mis))
    say("  coverage by period: %s" % "; ".join("P=%s covered %s %s" % (grp(P), grp(c), frac_str(c, P)) + (" EXHAUSTIVE" if c == P else " SHARD") for P, c in sorted(cover.items())))
    say("  products with a fully covered period (EXHAUSTIVE): %d %s; shard only: %d %s" % (len(full), full, len(part), part))
    nh = [n for n in ns if n // egcd(M, n) > 1]
    om_ok = all(omit_n[n] > 0 for n in nh) and all(omit_n[n] == 0 for n in ns if n not in nh)
    say("  MUTANT omit-winding: fails on %d of %d products with h > 1 (counts %s); invisible on the %d with h = 1" %
        (sum(1 for n in nh if omit_n[n] > 0), len(nh), {n: omit_n[n] for n in nh}, len(ns) - len(nh)))
    ok = mism == 0 and n_mis == 0 and om_ok
    say("  design-time values reproduced (83 readable pairs, 76 products): %s" % (len(rd) == 83 and len(ns) == 76))
    verdict("N3.19", "PASS" if ok else "FAIL", "F1 readable pairs %d (%d products) on a shard of %s states: mismatches %d; EXHAUSTIVE products %d, shard-only %d; omit-winding fails on %d of %d h>1 products" %
            (len(rd), len(ns), grp(len(shard)), mism, len(full), len(part), sum(1 for n in nh if omit_n[n] > 0), len(nh)))


def node_20():
    tot = collections.Counter()
    for key, (C, cfg, PS, cnt) in CFGS.items():
        for k, v in cnt.items():
            tot[k] += v
    b0, s0 = tot["boundary_X"], tot["K_signed"]
    C, cfg, PS, cnt = CFGS["A"]
    st = PS.ingest(cfg, 123456, "N3", 0)
    bx = st.boundary_X()                                                  # PROBE-CONTROL
    b1, s1 = cnt["boundary_X"], cnt["K_signed"]
    src = open(__file__, encoding="utf-8").read().splitlines()
    pat = re.compile(r"\.(boundary_X|K_signed)\(")
    hits = [i + 1 for i, l in enumerate(src) if pat.search(l)]
    ctl = [i for i in hits if "PROBE-CONTROL" in src[i - 1]]
    say("  probe counters over every sweep, before the control: boundary_X %d, K_signed %d; lazy-K reads (residues only): K_overlap %s, K_star %s" %
        (b0, s0, grp(tot["K_overlap"]), grp(tot["K_star"])))
    say("  PROBE-CONTROL on CFG-A: one deliberate boundary_X() moved the counters to boundary_X %d, K_signed %d (it calls K_signed); it returned %d (equals the written 123456: %s)" % (b1, s1, bx, bx == 123456))
    say("  static scan of run.py: attribute calls to boundary_X or K_signed on lines %s; labelled PROBE-CONTROL: %s" % (hits, ctl))
    ok = b0 == 0 and s0 == 0 and b1 == cnt["boundary_X"] and b1 == 1 and s1 == 1 and len(hits) == 1 and hits == ctl and tot["K_overlap"] > 0
    verdict("N3.20", "PASS" if ok else "FAIL", "boundary_X %d and K_signed %d across every sweep, positive control moved boundary_X from 0 to %d, K_overlap reads %s, K_star reads %s, static scan %d line(s) all labelled" %
            (b0, s0, b1, grp(tot["K_overlap"]), grp(tot["K_star"]), len(hits)))


def node_21():
    r = identity_sweep()
    shared_pairs = sum(1 for d in range(1, 41) for b in range(1, 41) if egcd(d, b) > 1)
    sh_triples = r["cls"]["shared"][0]
    sh_exact = sum(6 * b for d in range(1, 41) for b in range(1, 41) if egcd(d, b) > 1)
    nonneg_triples = sum(d * b for d in range(1, 41) for b in range(1, 41) if egcd(d, b) > 1)
    nonneg_exact = sum(b for d in range(1, 41) for b in range(1, 41) if egcd(d, b) > 1)
    STATED = {"shared-factor cases (Winding Engine)": 26064, "shared-factor triples (T31)": 695364, "exhaustive checks (FPD, T31)": 1789314,
              "pairs (d,b) (FPD)": 111, "exact-division triples with d | X": 24342, "refusals (rns_fhe.rs)": 105760, "cases (rns_fhe.rs)": 190368}
    say("  stated counts: %s" % {k: grp(v) for k, v in STATED.items()})
    say("  own windows (d,b in [1,40]): shared-factor ordered pairs %s; shared-factor triples over X in [-3db,3db) %s of which d | X: %s; over X in [0,db) %s of which d | X: %s; "
        "F2 pairs %d (shared-factor %d); F1 pairs %d (shared-factor %d)" % (grp(shared_pairs), grp(sh_triples), grp(sh_exact), grp(nonneg_triples), grp(nonneg_exact), len(F2),
                                                                         sum(1 for d, b in F2 if egcd(d, b) > 1), len(F1), sum(1 for d, b in F1 if egcd(d, b) > 1)))
    eq = {k: v in (shared_pairs, sh_triples, sh_exact, nonneg_triples, nonneg_exact) for k, v in STATED.items()}
    say("  equal to any of my own counts: %s" % eq)
    say("  the windows of the source counts (range of d, b, X; which cases) are not stated, the ledger entry T31 and the Rust sources are not in the repository: not reproducible here")
    verdict("N3.21", "BLOCKED(T31 ledger and Rust source absent, windows of the source counts not stated)",
            "stated 26,064 / 695,364 / 1,789,314 / 111 pairs / 24,342 / 105,760 of 190,368 against own windows: %s shared-factor pairs, %s shared triples, %s with d|X; none equal: %s" %
            (grp(shared_pairs), grp(sh_triples), grp(sh_exact), not any(eq.values())))


# ================================================================ main ===================================================
def main():
    say("N3 run: CRAM run. Phase 3 distributed composites (tri-tray, schedule, composite floor drop). Exact integers; numpy int64 only for residue counting.")
    say("preregistered claims N3.1 to N3.21; every configuration below gets its contract preflight (setup + the four controls T05, T08b, O8, T03f) BEFORE any data")
    stamp("start")
    CA, cfgA, _, _ = pf("A", "CFG-A five-sister schedule (260, 365, 584, 819, 242)", A5, reads=("State.transduce on written states", "K_star at A = 2M+1"))
    pf("B", "CFG-B = CFG-A + 1332", A5 + (1332,))
    pf("C", "CFG-C = CFG-A + 484", A5 + (484,))
    pf("T1", "CFG-T1 tri-tray (6, 35, 143)", (6, 35, 143))
    pf("T2", "CFG-T2 tri-tray (10, 21, 143)", (10, 21, 143))
    for n in (34, 36, 142, 144):
        sf = CA.sister_for(n)
        pf("X%d" % n, "CFG-X(%d) = CFG-A + sister_for(%d) = %d" % (n, n, sf), A5 + (sf,), reads=("State.transduce(%d)" % n,))
    pf("Z", "CFG-Z = CFG-A + 60061 (the source's exterior anchor 2M+1)", A5 + (60061,), reads=("State.transduce(34)", "State.K_star(A, 2, 1)"))
    say("preflights done: %s; elapsed %d ms" % (sorted(CFGS), ms()))
    nodes = [(1, node_1), (2, node_2), (3, node_3), (4, node_4), (5, node_5), (6, node_6), (7, node_7), (8, node_8), (9, node_9), (10, node_10), (11, node_11),
             (12, node_12), (13, node_13), (14, node_14), (15, node_15), (16, node_16), (17, node_17), (18, node_18), (19, node_19), (20, node_20), (21, node_21)]
    for k, fn in nodes:
        if ONLY and k not in ONLY:
            continue
        say("--- N3.%d (%s) at %d ms" % (k, fn.__name__, ms()))
        stamp("begin N3.%d" % k)
        try:
            fn()
        except Exception:
            CRASH.append(k)
            say("NODE N3.%d CRASH | %s" % (k, traceback.format_exc().replace("\n", " | ")))
    c = collections.Counter(("BLOCKED" if v.startswith("BLOCKED") else v) for v in RESULT.values())
    say("SUMMARY nodes run %d: PASS %d, FAIL %d, BLOCKED %d, crashed %d; total %d ms" % (len(RESULT) + len(CRASH), c["PASS"], c["FAIL"], c["BLOCKED"], len(CRASH), ms()))
    for k in sorted(RESULT, key=lambda s: int(s.split(".")[1])):
        say("  %s %s" % (k, RESULT[k]))
    if CRASH:
        sys.exit(2)
    sys.exit(1 if c["FAIL"] else 0)


main()
