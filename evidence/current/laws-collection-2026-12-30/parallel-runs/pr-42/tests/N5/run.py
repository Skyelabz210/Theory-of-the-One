# venv
"""N5 run.py: Phase 5, sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f).
Kind: CRAM run. The contract module (repo AGENTS.md) is loaded unchanged through cram_preflight; every configuration is preflighted
(setup print + the four controls T05, T08b, O8, T03f) before any data. Exact integers only (numpy int64 for vector sweeps); no floats,
no random module (seeded integer LCG where a pseudo-random sample is needed). Mutants are copies or in-memory variants named MUTANT_*.
Registered prereg: tests/N5/prereg.md. Developer filter: env N5_ONLY (comma list of node prefixes) is for debugging only; the registered run sets none."""
import sys, os, time, subprocess, traceback
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import numpy as np
import cram_preflight as P
from math import gcd, lcm, prod
from collections import Counter
from multiprocessing import Pool

S_ROOT = "/tmp/claude-0/s/331309591101/scratchpad"
ONLY = [t for t in os.environ.get("N5_ONLY", "").split(",") if t]
M = 30030
A_ADJ = 30031
A_LOW = 30029
S6 = (2, 3, 5, 7, 11, 13)
P1 = M * A_ADJ                                    # 901,830,930: the first lifted shell
T0 = time.monotonic()


def want(tag):
    return (not ONLY) or any(tag.startswith(t) or t.startswith(tag) for t in ONLY)


def fmt(n):
    return format(n, ",")


def sgn(c, n):
    """signed class of c mod n (own copy of the contract's rule)"""
    return c if 2 * c < n else c - n


def egcd_inv(a, m):
    """modular inverse by the extended Euclid (own implementation)"""
    r0, r1 = m, a % m
    s0, s1 = 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
    if r0 != 1:
        raise ValueError("not invertible")
    return s0 % m


class LCG:
    """integer LCG (Knuth MMIX constants); no random module"""
    def __init__(self, seed):
        self.s = seed % (1 << 64)

    def next(self):
        self.s = (6364136223846793005 * self.s + 1442695040888963407) % (1 << 64)
        return self.s >> 11


RESULTS = {}


class Node:
    def __init__(self, nid, title):
        self.nid, self.title, self.fails, self.obs, self.status = nid, title, [], [], None
        print("\n=== %s %s ===" % (nid, title), flush=True)

    def expect(self, cond, text):
        print(("  ok    " if cond else "  FAIL  ") + text, flush=True)
        if not cond:
            self.fails.append(text)
        return cond

    def note(self, text):
        print("  note  " + text, flush=True)

    def finish(self, observed, status=None):
        st = status or ("PASS" if not self.fails else "FAIL")
        RESULTS[self.nid] = (st, observed, list(self.fails))
        print("  RESULT %s %s | %s" % (self.nid, st, observed), flush=True)
        if self.fails:
            print("  first failing instance: %s" % self.fails[0], flush=True)
        return st


def blocked(nid, title, reason, observed):
    n = Node(nid, title)
    n.finish(observed, "BLOCKED(%s)" % reason)


# ---- windows (x0 + i*step, no accumulation) ----
W0 = list(range(M))
W1 = [-450870420 + 30029 * i for i in range(M)]
W2 = [-2 * 10 ** 9 + 133333 * i for i in range(M)]
W3 = [0] + [s * 10 ** n for n in range(9, 58, 3) for s in (1, -1)]
WALL = W0 + W1 + W2


def Wnamed():
    return (("W0", W0), ("W1", W1), ("W2", W2), ("W3", W3))


SIS_A = (260, 365, 584, 819, 242)
SIS_B = SIS_A + (1332,)
SIS_C = SIS_A + (23, 37)
EXT_C = (17, 19)
SIS_D = SIS_A + (11 ** 6,)
EXT_D = (17, 19)

_CONTRACT = {}


def contract():
    """one contract module copy per process"""
    if "C" not in _CONTRACT:
        _CONTRACT["C"] = P.load_contract()
    return _CONTRACT["C"]


def bypass_config(C, sisters, extension=()):
    """NEGATIVE CONTROL only: a Config built without the gate-3 constructor, to measure what a missing guard lets through."""
    c = object.__new__(C.Config)
    c.sisters = tuple(sisters)
    c.extension = tuple(extension)
    c.guarded = sorted(set().union(*[C._primes_of(gcd(M, a)) for a in c.sisters]) if c.sisters else set())
    c.R = lcm(*[a // gcd(M, a) for a in c.sisters + c.extension + (C.A_ADJ, C.A_LOW)])
    return c


def mutant_admit(C, st, t05=True, t03f=True, witness=True):
    """MUTANT copy of the contract's admit() with switches: t05 (locks), t03f (defect check), witness (the P - 1 reading).
    With all switches True it must agree with the contract (checked on a sample). Raises ContractViolation like the original."""
    tag = (st.source, st.event)
    every = list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star)
    if any((r.source, r.event) != tag for r in every):
        raise C.ContractViolation("gate 4 (O8): SameSource / event binding failed")
    if witness:
        views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low, *st.star[2:]]
    else:
        views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension]
    if t05:
        for p in S6:
            if st.g.val % p != st.lanes[p].val:
                raise C.ContractViolation("gate 4 (T05): lane %d disagrees with the shell reading" % p)
        for s in views:
            d = gcd(M, s.mod)
            if (s.val - st.g.val) % d:
                raise C.ContractViolation("gate 4 (T05): sister %d out of lock mod %d" % (s.mod, d))
        for i in range(len(views)):
            for j in range(i + 1, len(views)):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    raise C.ContractViolation("gate 4 (T05): sisters %d and %d out of lock mod %d" % (views[i].mod, views[j].mod, d))
        for r in (st.g, st.adj) if st.star else ():
            if st.star[0].val % r.mod != r.val:
                raise C.ContractViolation("gate 4 (T05): lifted shell out of lock mod %d" % r.mod)
    if t03f:
        G, Aa = st.pair()
        kappa = sgn((G.val - Aa.val) % G.mod, G.mod)
        for r in views:
            if (r.val - Aa.val - Aa.mod * kappa) % r.mod:
                raise C.ContractViolation("gate 4 (T03f): defect D_%d != 0" % r.mod)
    return True


def gate_of(msg):
    """first failing sub-gate named by a ContractViolation message"""
    if "(O8)" in msg:
        return "O8"
    if "(T03f)" in msg:
        return "T03f"
    if "lifted shell" in msg:
        return "T05-lifted"
    if "disagrees with the shell" in msg:
        return "T05-lane"
    if "sisters " in msg and " and " in msg:
        return "T05-pair"
    if "out of lock" in msg:
        return "T05-primary"
    return "other:" + msg[:40]


def try_admit(C, st):
    try:
        st.admit()
        return None
    except C.ContractViolation as e:
        return gate_of(str(e))


def sister_closed_form(sisters):
    """per sister: d, L = lcm(d, pairwise gcds), and (primary, pair, defect) fault counts per address from the closed form"""
    out = {}
    for a in sisters:
        d = gcd(M, a)
        L = lcm(d, *[gcd(a, b) for b in sisters if b != a])
        out[a] = (d, L, a - a // d, a // d - a // L, a // L - 1)
    return out


def contract_first_failure_cats(C, cfg, st, a, delta):
    """one sister fault through the contract; returns the first failing gate (None = admitted)"""
    r = st.sis[a]
    st2 = st.but(sis={**st.sis, a: C.Reading(a, r.val + delta, r.source, r.event)})
    return try_admit(C, st2)


# ======================================================================================================================
# setup: preflight of every configuration, before any data
# ======================================================================================================================
def do_preflights():
    print("##### CRAM setup: configurations A, B, C, D are preflighted (setup print + controls T05, T08b, O8, T03f) before any data #####", flush=True)
    C, cfgA = P.preflight("A: five sisters (260, 365, 584, 819, 242)", sisters=SIS_A,
                          reads=("sheet index k = 6(s - r0) mod 11", "defect check kappa on the star pair", "transduction-free lock checks"))
    _CONTRACT["C"] = C
    P.preflight("B: A + 1332 (agenda baseline)", sisters=SIS_B, reads=("lock checks", "fault localisation"))
    P.preflight("C: A + coprime sisters (23, 37) + extension lanes (17, 19)", sisters=SIS_C, extension=EXT_C, reads=("defect check on d = 1 views",))
    P.preflight("D: A + 11^6 sister + extension lanes (17, 19) (SD-11 carrier)", sisters=SIS_D, extension=EXT_D, reads=("replay witnesses",))
    cfgB, cfgC, cfgD = C.Config(SIS_B), C.Config(SIS_C, EXT_C), C.Config(SIS_D, EXT_D)
    print("\n  windows: W0 = [0, 30,030) (%s points); W1 = -450,870,420 + 30,029*i (%s points, last %s); W2 = -2,000,000,000 + 133,333*i (%s points, last %s); W3 = 0 and +-10^n, n = 9..57 step 3 (%s points)"
          % (fmt(len(W0)), fmt(len(W1)), fmt(W1[-1]), fmt(len(W2)), fmt(W2[-1]), fmt(len(W3))), flush=True)
    print("  M*A_ADJ = %s ; first lift (contract) at x = 15,015*M = %s and x = -15,014*M - 1 = %s" % (fmt(P1), fmt(15015 * M), fmt(-15014 * M - 1)), flush=True)
    return C, cfgA, cfgB, cfgC, cfgD


# ======================================================================================================================
# N5.3 Lane 11 sheet index (T04)
# ======================================================================================================================
def node_5_3(C, cfgA):
    n = Node("N5.3", "Lane 11 sheet index k = 6(s - r0) mod 11 on 2,730 x 11 (T04)")
    inv_b, inv_o = pow(2730, -1, 11), egcd_inv(2730, 11)
    print("  2730 mod 11 = %d ; pow(2730, -1, 11) = %d ; own extended-Euclid inverse = %d ; 2730*6 mod 11 = %d ; 2730 = 11*248 + 2" % (2730 % 11, inv_b, inv_o, 2730 * 6 % 11))
    n.expect(2730 % 11 == 2 and inv_b == 6 and inv_o == 6 and 2730 * 6 % 11 == 1, "2730 = 2 (mod 11) and its inverse is 6 (builtin and own extended Euclid)")
    n.expect(C.SHEET_SHELL == 2730 and C.SHEET_ANCHOR == 11 and 2730 * 11 == M, "contract split SHEET_SHELL x SHEET_ANCHOR = 2730 x 11 = 30,030")
    print("  sample table: x, r0 = x mod 2730, s = x mod 11, k_true = x // 2730, formula 6(s-r0) mod 11, State.sheet11(), V1 (r0-s), V2 (s-r0), V3 6(r0-s)")
    for x in (0, 1, 2729, 2730, 5460, 12345, 27299, 27300, 30029):
        r0, s = x % 2730, x % 11
        st = C.State.ingest(cfgA, x, "n5", 0)
        print("    x=%-6d r0=%-5d s=%-2d k_true=%-2d formula=%-2d sheet11=%-2d | V1=%-2d V2=%-2d V3=%-2d" % (x, r0, s, x // 2730, 6 * (s - r0) % 11, st.sheet11(), (r0 - s) % 11, (s - r0) % 11, 6 * (r0 - s) % 11))
    bad = Counter()
    seen = set()
    for x in W0:
        r0, s = x % 2730, x % 11
        k_true = x // 2730
        k_f = 6 * (s - r0) % 11
        k_search = next(k for k in range(11) if r0 + 2730 * k == x)
        k_c = C.State.ingest(cfgA, x, "n5", 0).sheet11()
        bad["formula!=x//2730"] += k_f != k_true
        bad["search!=x//2730"] += k_search != k_true
        bad["State.sheet11!=x//2730"] += k_c != k_true
        bad["inverse s=2k+r0 fails"] += (2 * k_true + r0) % 11 != s
        bad["MUTANT V1 (r0-s) wrong"] += (r0 - s) % 11 != k_true
        bad["MUTANT V2 (s-r0) wrong"] += (s - r0) % 11 != k_true
        bad["MUTANT V3 6(r0-s) wrong"] += 6 * (r0 - s) % 11 != k_true
        seen.add(r0 + 2730 * k_true)
    for k, v in bad.items():
        print("    W0 (30,030 addresses): %-28s %s" % (k, fmt(v)))
    n.expect(bad["formula!=x//2730"] == 0, "formula k = 6(s - r0) mod 11 equals x // 2730 on all 30,030 addresses")
    n.expect(bad["search!=x//2730"] == 0, "independent search k with r0 + 2730 k = x equals x // 2730 on all 30,030 addresses")
    n.expect(bad["State.sheet11!=x//2730"] == 0, "State.sheet11() of the contract equals x // 2730 on all 30,030 addresses")
    n.expect(bad["inverse s=2k+r0 fails"] == 0, "inverse s = 2k + r0 (mod 11) holds on all 30,030 addresses")
    n.expect(len(seen) == M, "(r0, k) -> x = r0 + 2730 k is a bijection onto [0, 30,030): %s distinct" % fmt(len(seen)))
    for key in ("MUTANT V1 (r0-s) wrong", "MUTANT V2 (s-r0) wrong", "MUTANT V3 6(r0-s) wrong"):
        n.expect(bad[key] == 27300, "%s disagrees with the truth on %s of 30,030 (right only on the 2,730 addresses with k = 0)" % (key, fmt(bad[key])))
    cnt = Counter()
    for wn, W in (("W1", W1), ("W2", W2), ("W3", W3)):
        for x in W:
            st = C.State.ingest(cfgA, x, "n5", 0)
            cnt[wn] += st.sheet11() != (x % M) // 2730
    print("  signed windows: State.sheet11() != (x mod M) // 2730 on W1: %d, W2: %d, W3: %d (of %s, %s, %s points)" % (cnt["W1"], cnt["W2"], cnt["W3"], fmt(len(W1)), fmt(len(W2)), fmt(len(W3))))
    n.expect(sum(cnt.values()) == 0, "State.sheet11() equals the sheet index of the shell reading (x mod M) // 2730 on W1, W2, W3")
    print("  FRICTION: Prime_family_forced Prop 3.2 prints k = (r - s) mod 11 'since 2730 = -1 mod 11'; 2730 = 2 (mod 11), so V1 is right only when k = 0 (2,730 of 30,030); correct form k = 6(s - r0) mod 11 (own recomputation above)")
    return n.finish("k = 6(s-r0) mod 11 equals x//2730, the search and State.sheet11 on 30,030 of 30,030 addresses; 2730 mod 11 = 2, inverse 6; mutants V1, V2, V3 wrong on %s of 30,030 each; signed windows W1/W2/W3 0 disagreements" % fmt(bad["MUTANT V1 (r0-s) wrong"]))


# ======================================================================================================================
# N5.4 22-state 2/11 hook tray (T08c)
# ======================================================================================================================
def tray_S(b, s):
    j = 6 * (s - b) % 11
    return b + 2 * j


def node_5_4(C, cfgA):
    n = Node("N5.4", "22-state 2/11 hook tray S = b + 2j (T08c), reading j = 6(s - b) mod 11")
    pairs = {(x % 2, x % 11) for x in range(22)}
    n.expect(len(pairs) == 22, "x -> (x mod 2, x mod 11) maps [0, 22) onto %d distinct pairs of Z/2 x Z/11" % len(pairs))
    Svals = {tray_S(b, s) for (b, s) in pairs}
    n.expect(Svals == set(range(22)), "(b, j) -> S = b + 2j is a bijection onto [0, 22): %d distinct values" % len(Svals))
    ok22 = sum(1 for b2 in range(2) for j2 in range(11) if (6 * ((((b2 + 2 * j2) % 22) % 11) - b2)) % 11 == j2)
    n.expect(ok22 == 22, "j = 6((S mod 11) - b) mod 11 recovers j for %d of the 22 pairs (b, j)" % ok22)
    bad = sum(1 for x in WALL if tray_S(x % 2, x % 11) != x % 22) + sum(1 for x in W3 if tray_S(x % 2, x % 11) != x % 22)
    n.expect(bad == 0, "S = x mod 22 on W0, W1, W2, W3 (%s points): %d failures" % (fmt(len(WALL) + len(W3)), bad))
    L = lcm(M, 242)
    xs = np.arange(L, dtype=np.int64)
    b, s = xs % 2, xs % 11
    S = b + 2 * (6 * (s - b) % 11)
    dis = int(np.count_nonzero(S != (xs % 242) % 22))
    n.expect(dis == 0, "sister-242 reading mod 22 equals S on every x in [0, lcm(M, 242) = %s): %d disagreements (d = gcd(M, 242) = %d)" % (fmt(L), dis, gcd(M, 242)))
    # contract lock on W0 through the State: tray from lanes 2 and 11, sister 242 from the state
    dis2 = 0
    for x in W0:
        st = C.State.ingest(cfgA, x, "n5", 0)
        if tray_S(st.lanes[2].val, st.lanes[11].val) != st.sis[242].val % 22:
            dis2 += 1
    n.expect(dis2 == 0, "State on W0: tray S built from lanes 2 and 11 equals sis[242] mod 22 on 30,030 addresses: %d disagreements" % dis2)
    # (iv) 241 deltas on sister 242: lock predicate exhaustively over the joint period (numpy), contract on 298 addresses
    changed = same = 0
    for delta in range(1, 242):
        rprime = (xs % 242 + delta) % 242
        fails = int(np.count_nonzero((rprime - S) % 22 != 0))
        if fails == L:
            changed += 1
        elif fails == 0:
            same += 1
        else:
            n.expect(False, "delta %d: lock fails on %d of %d (not X-independent)" % (delta, fails, L))
    n.expect(changed == 231 and same == 10, "of 241 nonzero deltas on sister 242: %d change the class mod 22 on every x (lock refuses), %d keep it (lock admits); predicted 231 / 10" % (changed, same))
    cats = Counter()
    for j in range(298):
        x = 101 * j
        st = C.State.ingest(cfgA, x, "n5", 0)
        for delta in range(1, 242):
            cats[(delta % 22 == 0, contract_first_failure_cats(C, cfgA, st, 242, delta))] += 1
    print("  contract, 298 addresses x 241 deltas on sister 242 (key: 22 | delta, first failing gate): %s" % dict(cats))
    n.expect(cats[(False, "T05-primary")] == 298 * 231 and cats[(True, "T03f")] == 298 * 10 and sum(cats.values()) == 298 * 241,
             "contract: %s faults with 22 not dividing delta refused at T05 (mod-22 lock), %s with 22 | delta admitted by the lock and refused at T03f" % (fmt(cats[(False, "T05-primary")]), fmt(cats[(True, "T03f")])))
    # mutants
    Sbad = {(b2 + j2) % 22 for b2 in range(2) for j2 in range(11)}
    n.expect(len(Sbad) == 12, "MUTANT S_bad = (b + j) mod 22 takes %d values (not a bijection)" % len(Sbad))
    h1 = sum(1 for x in range(22) if (x % 2) + 2 * (x % 11) == x)
    h1_bij = len({(x % 2) + 2 * (x % 11) for x in range(22)})
    print("  reading H1 (j = x mod 11, S1 = b + 2*(x mod 11)): %d distinct values on [0, 22) (bijection), but S1 = x mod 22 only for %d of 22 residues" % (h1_bij, h1))
    n.expect(h1_bij == 22 and h1 < 22, "MUTANT H1 is a bijection but is not x mod 22 (equal on %d of 22 residues)" % h1)
    per = {}
    for x in W0:
        k = x // 2730
        per.setdefault(x % 22, set()).add((x % 2) + 2 * k)
    sizes = sorted({len(v) for v in per.values()})
    print("  reading H2 (j = the 2730 x 11 sheet index): distinct S values per class x mod 22 over W0: %s" % sizes)
    n.expect(min(sizes) > 1, "MUTANT H2 is not a function of x mod 22 (at least %d distinct S values in every one of 22 classes), so sister 242 does not carry it" % min(sizes))
    print("  note: the source gives S = b_2 + 2 j_11 (mod 22) and does not define b_2, j_11 (T08c not in repo); this node tests the reading j = 6(s - b) mod 11, nothing more.")
    pa = repo_file_lines("evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/prerun_checks_out.txt", ["PhaseLock22"])
    print("  prior art: the tracked repo has %d line(s) that state the same reading as a formula check (cram_skill_v2/prerun_checks.py A7: S = (b2 + 2*j) %% 22 and j = 6((S mod 11) - b2) mod 11, 22/22); the test id T08c itself is not located" % len(pa))
    return n.finish("22 distinct (x mod 2, x mod 11) pairs, S = b+2j bijective onto [0,22) and equal to x mod 22 on 90,125 points; sister 242 mod 22 matches S on all %s x of the joint period (0 disagreements); of 241 deltas %d change the class (refused at T05) and %d keep it (T03f only)" % (fmt(L), changed, same))


# ======================================================================================================================
# N5.2 Lane 2 parity
# ======================================================================================================================
def node_5_2(C, cfgA, cfgB):
    n = Node("N5.2", "Lane 2 parity: sister readings of even moduli keep the parity of the primary reading")
    tot = 0
    for a in (260, 584, 242, 1332):
        L = lcm(M, a)
        xs = np.arange(L, dtype=np.int64)
        dis = int(np.count_nonzero((xs % a) % 2 != (xs % M) % 2))
        dis_lane = int(np.count_nonzero((xs % a) % 2 != xs % 2))
        tot += L if a != 1332 else 0
        n.expect(dis == 0 and dis_lane == 0, "even sister %d: parity of (x mod %d) equals parity of x mod M and of x mod 2 on all %s x of its joint period lcm(M, %d): %d disagreements" % (a, a, fmt(L), a, dis + dis_lane))
    n.expect(tot == 9159150, "joint-period total for A's even sisters (260, 584, 242) = %s (the sum 60,060 + 8,768,760 + 330,330, computed here, no source states it); with 1332: %s" % (fmt(tot), fmt(tot + lcm(M, 1332))))
    for a in (365, 819):
        L = lcm(M, a)
        xs = np.arange(L, dtype=np.int64)
        bad = int(np.count_nonzero((xs % a) % 2 != xs % 2))
        n.expect(bad > 0, "MUTANT parity predicate on the odd sister %d fails on %s of %s states of its joint period (must fail)" % (a, fmt(bad), fmt(L)))
    cnt = Counter()
    for cname, cfg in (("A", cfgA), ("B", cfgB)):
        evens = [a for a in cfg.sisters if a % 2 == 0]
        for wn, W in Wnamed():
            for x in W:
                st = C.State.ingest(cfg, x, "n5", 0)
                for a in evens:
                    cnt[(cname, "bad")] += (st.sis[a].val % 2 != st.lanes[2].val) or (st.g.val % 2 != st.lanes[2].val)
                    cnt[(cname, "checked")] += 1
    print("  State objects on W0..W3: parity checks %s, disagreements %s" % (dict((k[0], v) for k, v in cnt.items() if k[1] == "checked"), dict((k[0], v) for k, v in cnt.items() if k[1] == "bad")))
    n.expect(cnt[("A", "bad")] == 0 and cnt[("B", "bad")] == 0, "State objects: lane-2 reading, shell parity and every even sister agree on W0, W1, W2, W3 (A and B)")
    # parity flip: primary x + 15015 changes lane 2 only
    def flip(cfg, x):
        st = C.State.ingest(cfg, x, "n5", 0)
        rp = (x + 15015) % M
        return st.but(lanes={q: C.Reading(q, rp, "n5", 0) for q in S6 + cfg.extension}, g=C.Reading(M, rp, "n5", 0))
    print("  parity flip: primary reading x + 15,015 (15,015 = M/2 is odd and divisible by 3, 5, 7, 11, 13): changes lane 2 only")
    for e in (260, 584, 242):
        cfgE = bypass_config(C, (e, 365, 819))
        cats = Counter(try_admit(C, flip(cfgE, x)) for x in W0)
        n.expect(cats == Counter({"T05-primary": M}), "NEGATIVE-CONTROL config (%d, 365, 819): parity flip refused at T05 by the lock of %d on all %s addresses: %s" % (e, e, fmt(M), dict(cats)))
    cfgN = bypass_config(C, (365, 819))
    full = Counter(try_admit(C, flip(cfgN, x)) for x in W0)
    lockonly = Counter()
    for x in W0:
        try:
            mutant_admit(C, flip(cfgN, x), t03f=False)
            lockonly["admitted"] += 1
        except C.ContractViolation as e_:
            lockonly[gate_of(str(e_))] += 1
    print("  NEGATIVE-CONTROL config (365, 819) (no sister guards lane 2): full contract %s ; MUTANT_LockOnly %s" % (dict(full), dict(lockonly)))
    n.expect(lockonly == Counter({"admitted": M}) and full == Counter({"T03f": M}), "with no lane-2 guard MUTANT_LockOnly admits %s of 30,030 parity flips (expected admitted); the full contract refuses all at T03f" % fmt(lockonly["admitted"]))
    try:
        C.Config((365, 819))
        n.expect(False, "real Config((365, 819)) was NOT refused")
    except C.ContractViolation as e_:
        print("  real gate 3 on (365, 819): %s" % e_)
        n.expect("2" in str(e_) and "11" in str(e_), "real Config gate 3 refuses sisters (365, 819) naming the missing lanes: %s" % e_)
    print("  compare_bit (half-period compare attributed to lane 2): git grep finds it only in NINE65 CODE_TRACE.md, which is not tracked here: BLOCKED(source not in repo), DAG node")
    return n.finish("every even sister (260, 584, 242, 1332) keeps the parity of x on its whole joint period (A total %s states, 0 disagreements); State objects on %s points x configs A, B: 0 disagreements; mutant odd-sister parity predicate fails (365, 819); parity flip refused at T05 with a lane-2 guard, admitted by lock-only without one (30,030 of 30,030)" % (fmt(tot), fmt(len(WALL) + len(W3))))


# ======================================================================================================================
# text scan of the tracked repository (git grep at HEAD of the scratch clone) and of the uploaded texts
# ======================================================================================================================
_SCAN = {}
SCAN_TOKENS = ["549,120", "549120", "952,380", "952380", "67,995", "67995", "26,461,631", "26461631", "1,501,500", "T32", "T08c", "T25", "E-X4",
               "nnp_arrow", "compare_bit", "7438784639", "1771561", "PhaseLock22", "SD-11"]


def prescan():
    """one git grep at HEAD of the scratch clone for all tokens (whole-word, fixed string), and a scan of the uploaded texts"""
    repo = S_ROOT + "/replay/repo"
    cmd = ["git", "-C", repo, "grep", "-n", "-I", "-F", "-w"]
    for t in SCAN_TOKENS:
        cmd += ["-e", t]
    cmd += ["HEAD"]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    for t in SCAN_TOKENS:
        _SCAN[t] = ([l for l in lines if t in l], [])
    updir = S_ROOT + "/uploads_txt"
    for fn in sorted(os.listdir(updir)):
        with open(updir + "/" + fn, encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh, 1):
                for t in SCAN_TOKENS:
                    if t in line:
                        _SCAN[t][1].append((fn[:40], i, " ".join(line.split())[:170]))
    print("  prescan: one git grep at HEAD (rc %d, %d lines) over the tracked files of the scratch clone and a scan of %d uploaded texts, for %d tokens" % (p.returncode, len(lines), len(os.listdir(updir)), len(SCAN_TOKENS)), flush=True)


def scan_token(tok):
    if not _SCAN:
        prescan()
    return _SCAN[tok]


def show_scan(tokens, limit_repo=4, limit_up=6):
    for tok in tokens:
        rh, uh = scan_token(tok)
        print("  scan %-12s repo (tracked, HEAD): %d line(s); uploads: %d line(s)" % (repr(tok), len(rh), len(uh)))
        for l in rh[:limit_repo]:
            print("      repo   %s" % " ".join(l.split())[:170])
        for fn, i, t in uh[:limit_up]:
            print("      upload %s:%d  %s" % (fn, i, t))


def repo_file_lines(path, needles, maxn=4):
    """print the lines of a tracked file at HEAD of the scratch clone that contain a needle (read-only prior-art lookup)"""
    p = subprocess.run(["git", "-C", S_ROOT + "/replay/repo", "show", "HEAD:" + path], capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        print("      (git show %s failed, rc %d)" % (path, p.returncode))
        return []
    out = [(i, " ".join(line.split())[:200]) for i, line in enumerate(p.stdout.splitlines(), 1) if any(nd in line for nd in needles)]
    for i, t in out[:maxn]:
        print("      prior art %s:%d  %s" % (path.rsplit("/", 1)[-1], i, t))
    return out


# ======================================================================================================================
# N5.1c stated T32 / T05 counts
# ======================================================================================================================
def node_5_1c():
    n = Node("N5.1c", "stated T32 / T05 counts: 549,120 caught, 952,380 missed, 67,995 inauthentic pairs, 26,461,631 checks")
    toks = ["549,120", "549120", "952,380", "952380", "67,995", "67995", "26,461,631", "26461631", "1,501,500"]
    show_scan(toks)
    def unrelated(l):
        return (".jp2" in l) or ("source_pages" in l)
    cands = [l for t in toks for l in scan_token(t)[0] if not unrelated(l)]
    unrel = [l for t in toks for l in scan_token(t)[0] if unrelated(l)]
    print("  tracked repo lines at HEAD that contain a stated count: %d (of which %d are file-size columns of scanned-page CSVs, unrelated to locks); candidate definitions: %d" % (len(cands) + len(unrel), len(unrel), len(cands)))
    for l in cands[:6]:
        print("      candidate  %s" % " ".join(l.split())[:200])
    for tok in ("T32", "T08c", "E-X4", "nnp_arrow"):
        rh, uh = scan_token(tok)
        files_up = Counter(f for f, _, _ in uh)
        print("  scan %-10s repo lines %d ; upload lines %d in %s" % (repr(tok), len(rh), len(uh), dict(files_up)))
        for l in rh[:3]:
            print("      repo   %s" % " ".join(l.split())[:200])
    for fn, i, t in scan_token("T32")[1][:8]:
        print("      upload T32  %s:%d  %s" % (fn, i, t))
    tot = 549120 + 952380
    print("  arithmetic: 549,120 + 952,380 = %s ; stated T32 total '1.50M checks': %s // 10,000 = %d (hundredths of a million) -> 1.50M consistent: %s" % (fmt(tot), fmt(tot), tot // 10000, tot // 10000 == 150))
    print("  arithmetic: 26,461,631 // 10,000 = %d -> '26.46M' consistent: %s" % (26461631 // 10000, 26461631 // 10000 == 2646))
    print("  arithmetic facts only: 549,120 = %s ; 952,380 = %s ; 67,995 = %s ; 26,461,631 = %s ; 1,501,500 = 30,030 * %d" % (
        factor_str(549120), factor_str(952380), factor_str(67995), factor_str(26461631), tot // M))
    n.expect(tot // 10000 == 150 and 26461631 // 10000 == 2646, "the stated totals are consistent with their rounded statements (1.50M, 26.46M); recorded only")
    n.note("no definition of the T32 / T05 experiment (universe, fault model, schedule) is in the tracked repo or the uploads; nothing is fitted to the numbers")
    return n.finish("BLOCKED: no tracked repo line at HEAD defines the T32 / T05 experiment (candidate definitions %d; %d unrelated file-size hits for the bare number 67995); the uploads state 549,120 / 952,380 / 67,995 / 26,461,631 without defining it; 549,120 + 952,380 = 1,501,500 matches the stated 1.50M"
                    % (len(cands), len(unrel)), "BLOCKED(experiment not located in the repo or the uploads)")


def factor_str(v):
    out, p, w = [], 2, v
    while p * p <= w:
        e = 0
        while w % p == 0:
            w //= p
            e += 1
        if e:
            out.append("%d^%d" % (p, e) if e > 1 else str(p))
        p += 1
    if w > 1:
        out.append(str(w))
    return "*".join(out)


# ======================================================================================================================
# N5.1a locks hold on every written state
# ======================================================================================================================
def readings_of(st):
    return list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star)


def recheck(st, x, oracle=True):
    """independent re-check from the readings with plain %: returns (violations, lane locks, sister primary locks, sister pair locks)"""
    v = 0
    if oracle:
        for r in readings_of(st):
            if r.val != x % r.mod:
                v += 1
    nl = 0
    for p in S6:
        nl += 1
        if st.lanes[p].val != st.g.val % p:
            v += 1
    sl = list(st.sis.values())
    ns = len(sl)
    for s in sl:
        if (s.val - st.g.val) % gcd(M, s.mod):
            v += 1
    extra = [st.lanes[p] for p in st.cfg.extension] + [st.low] + list(st.star[2:])
    for s in extra:
        if (s.val - st.g.val) % gcd(M, s.mod):
            v += 1
    views = sl + extra
    npair = 0
    for i in range(len(views)):
        for j in range(i + 1, len(views)):
            if i < len(sl) and j < len(sl):
                npair += 1
            if (views[i].val - views[j].val) % gcd(views[i].mod, views[j].mod):
                v += 1
    if st.star:
        for r in (st.g, st.adj):
            if st.star[0].val % r.mod != r.val:
                v += 1
    return v, nl, ns, npair


def node_5_1a(C, cfgA, cfgB):
    n = Node("N5.1a", "locks hold on every written state (configs A and B; windows W0, W1, W2, W3)")
    summary = []
    for cname, cfg in (("A", cfgA), ("B", cfgB)):
        tot = Counter()
        sizes = Counter()
        for wn, W in Wnamed():
            c = Counter()
            for x in W:
                try:
                    st = C.State.ingest(cfg, x, "n5", 0)
                except C.ContractViolation as e:
                    c["refused"] += 1
                    if c["refused"] == 1:
                        print("    first refusal %s x=%d: %s" % (cname, x, e))
                    continue
                v, nl, ns, npair = recheck(st, x)
                c["states"] += 1
                c["violations"] += v
                c["lane_locks"] += nl
                c["sister_primary_locks"] += ns
                c["sister_pair_locks"] += npair
                sizes[(len(readings_of(st)), bool(st.star))] += 1
            print("    config %s window %s: states %s, refused %d, violations %d, lane locks %s, sister-vs-shell locks %s, sister-sister locks %s" % (
                cname, wn, fmt(c["states"]), c["refused"], c["violations"], fmt(c["lane_locks"]), fmt(c["sister_primary_locks"]), fmt(c["sister_pair_locks"])))
            tot.update(c)
        locks = tot["lane_locks"] + tot["sister_primary_locks"] + tot["sister_pair_locks"]
        print("    config %s total: states %s, readings per state (count, lifted): %s, lock checks %s (per state %d)" % (
            cname, fmt(tot["states"]), dict(sizes), fmt(locks), locks // max(1, tot["states"])))
        n.expect(tot["refused"] == 0 and tot["violations"] == 0 and tot["states"] == 90125, "config %s: %s of 90,125 written states admitted by State.ingest, %d refused, %d independent violations" % (cname, fmt(tot["states"]), tot["refused"], tot["violations"]))
        summary.append((cname, tot["states"], locks))
    # mutant: +1 on each A sister at every x of W0, independent lock re-check must flag all
    flagged = total = 0
    for x in W0:
        st = C.State.ingest(cfgA, x, "n5", 0)
        for a in SIS_A:
            r = st.sis[a]
            st2 = st.but(sis={**st.sis, a: C.Reading(a, r.val + 1, r.source, r.event)})
            v, _, _, _ = recheck(st2, x, oracle=False)
            total += 1
            flagged += v > 0
    n.expect(total == 150150 and flagged == total, "MUTANT +1 on each of the five A sisters at all 30,030 addresses: independent lock re-check flags %s of %s" % (fmt(flagged), fmt(total)))
    # recorded (not gated): the schedule's joint reduced capacity R and period L as the source prints them, beside the contract's cfg.R
    R_doc = lcm(*[a // gcd(M, a) for a in SIS_A])
    L_doc = lcm(*SIS_A)
    print("  recorded: schedule A joint reduced capacity R = lcm(a/d) = %s and period L = lcm of the five sisters = %s (source U05-fifth2-offbyone:0056 / U03-fifth-operator:0112 state R = 9,636, L = 289,369,080); the contract's cfg.R printed at setup = %s = R x 30,031 x 30,029: %s" % (
        fmt(R_doc), fmt(L_doc), fmt(cfgA.R), cfgA.R == R_doc * A_ADJ * A_LOW))
    obs = "A: %s states admitted, %s lock checks, 0 violations; B: %s states, %s lock checks, 0 violations (90,125 states each over W0..W3); mutant +1 on A sisters flagged %s of %s" % (
        fmt(summary[0][1]), fmt(summary[0][2]), fmt(summary[1][1]), fmt(summary[1][2]), fmt(flagged), fmt(total))
    return n.finish(obs)


# ======================================================================================================================
# N5.1b fail closed under broken locks
# ======================================================================================================================
def run_pool(fn, jobs):
    with Pool(2) as pool:
        return pool.map(fn, jobs)


def _w51b(args):
    sisters, addrs, mode = args
    C = contract()
    cfg = C.Config(sisters)
    cnt = Counter()
    for x in addrs:
        st = C.State.ingest(cfg, x, "n5", 0)
        for a in sisters:
            r = st.sis[a]
            deltas = (1, a - 1) if mode == "pm1" else range(1, a)
            for delta in deltas:
                st2 = st.but(sis={**st.sis, a: C.Reading(a, r.val + delta, r.source, r.event)})
                try:
                    st2.admit()
                    cnt[(a, "ADMITTED")] += 1
                except C.ContractViolation as e:
                    cnt[(a, gate_of(str(e)))] += 1
                if mode == "all":
                    try:
                        mutant_admit(C, st2, t03f=False)
                        cnt[(a, "LOCKONLY_ADMITTED")] += 1
                    except C.ContractViolation:
                        pass
    return cnt


def _w51b_variant_check(args):
    """MUTANT variant with all switches on must agree with the contract's own admit on a sample of faults (oracle check of the copy)"""
    sisters, addrs = args
    C = contract()
    cfg = C.Config(sisters)
    dis = tot = 0
    for x in addrs:
        st = C.State.ingest(cfg, x, "n5", 0)
        for a in sisters:
            r = st.sis[a]
            for delta in range(1, a, 7):
                st2 = st.but(sis={**st.sis, a: C.Reading(a, r.val + delta, r.source, r.event)})
                g1 = try_admit(C, st2)
                try:
                    mutant_admit(C, st2)
                    g2 = None
                except C.ContractViolation as e:
                    g2 = gate_of(str(e))
                tot += 1
                dis += g1 != g2
    return dis, tot


def oracle_counts(sisters, xs, lock_scale=None):
    """independent numpy re-implementation of the three checks, every fault delta in [1, a-1] at every x of xs:
    returns {a: [primary-lock, pair-lock, defect-only, admitted]} (first failing check in the contract's order)"""
    xs = np.asarray(xs, dtype=np.int64)
    n_x = len(xs)
    g = xs % M
    K = xs // M
    inside0 = (K > -(M // 2)) & (K < (M // 2))
    Pm = np.where(inside0, M, P1).astype(np.int64)
    Av = xs % (Pm + 1)
    Gv = xs % Pm
    kap0 = (Gv - Av) % Pm
    kap = np.where(2 * kap0 < Pm, kap0, kap0 - Pm)
    base = {a: xs % a for a in sisters}
    res = {}
    for a in sisters:
        d = gcd(M, a)
        dl = d if lock_scale is None else lock_scale(d)
        others = [(b, gcd(a, b)) for b in sisters if b != a and gcd(a, b) > 1]
        cnt = [0, 0, 0, 0]
        for delta in range(1, a):
            r = (base[a] + delta) % a
            prim = ((r - g) % dl) != 0 if dl > 1 else np.zeros(n_x, dtype=bool)
            pair = np.zeros(n_x, dtype=bool)
            for b, gb in others:
                pair |= ((r - base[b]) % gb) != 0
            dfc = ((r - Av - (Pm + 1) * kap) % a) != 0
            c2 = (~prim) & pair
            c3 = (~prim) & (~pair) & dfc
            cnt[0] += int(np.count_nonzero(prim))
            cnt[1] += int(np.count_nonzero(c2))
            cnt[2] += int(np.count_nonzero(c3))
            cnt[3] += int(np.count_nonzero((~prim) & (~pair) & (~dfc)))
        res[a] = cnt
    return res


def lock_quiet_deltas(a, sisters):
    """deltas the locks of sister a cannot see: brute force over delta, no closed form"""
    gs = [gcd(M, a)] + [gcd(a, b) for b in sisters if b != a]
    return [dl for dl in range(1, a) if all(dl % gg == 0 for gg in gs)]


def node_5_1b(C):
    n = Node("N5.1b", "fail closed under broken locks: every wrong sister reading is refused; where, and what a lock-only admission lets through")
    A_sample = [101 * j for j in range(298)] + [W2[101 * j] for j in range(298)]
    chk = run_pool(_w51b_variant_check, [(SIS_A, A_sample[:60]), (SIS_B, A_sample[300:360])])
    n.expect(sum(c[0] for c in chk) == 0, "MUTANT copy of admit with every switch on equals the contract's admit on %s sampled faults (%d disagreements)" % (fmt(sum(c[1] for c in chk)), sum(c[0] for c in chk)))
    out = {}
    for cname, sisters in (("A", SIS_A), ("B", SIS_B)):
        cf = sister_closed_form(sisters)
        print("  config %s closed form per address (sister: d, L, primary-lock, pair-lock, defect-only): %s" % (cname, cf))
        for a in sisters:
            q = lock_quiet_deltas(a, sisters)
            L = cf[a][1]
            n.expect(q == [L * k for k in range(1, a // L)], "config %s sister %d: deltas invisible to every lock (brute force) = multiples of L = %d: %d value(s)%s" % (cname, a, L, len(q), (" " + str(q[:6]) + (" ..." if len(q) > 6 else "")) if q else ""))
        # (i) +-1 on all of W0 u W1 u W2
        t0 = time.monotonic()
        res_i = Counter()
        for part in run_pool(_w51b, [(sisters, WALL[0::2], "pm1"), (sisters, WALL[1::2], "pm1")]):
            res_i.update(part)
        n_i = sum(res_i.values())
        prim_i = sum(v for (a, g), v in res_i.items() if g == "T05-primary")
        print("  config %s (i) contract, delta = +1 and -1 on %s sister readings of %s addresses: %s refused at the primary lock, others %s (%d s)" % (
            cname, fmt(n_i), fmt(len(WALL)), fmt(prim_i), {k: v for k, v in res_i.items() if k[1] != "T05-primary"}, int(time.monotonic() - t0)))
        n.expect(n_i == len(WALL) * len(sisters) * 2 and prim_i == n_i, "config %s (i): all %s mutants (+-1) refused, all at the primary lock T05 (d > 1 for every sister)" % (cname, fmt(n_i)))
        # (ii) every delta on 596 addresses
        t0 = time.monotonic()
        res_ii = Counter()
        for part in run_pool(_w51b, [(sisters, A_sample[0::2], "all"), (sisters, A_sample[1::2], "all")]):
            res_ii.update(part)
        n_ii = sum(v for (a, g), v in res_ii.items() if g != "LOCKONLY_ADMITTED")
        exp_ii = len(A_sample) * sum(a - 1 for a in sisters)
        adm_ii = sum(v for (a, g), v in res_ii.items() if g == "ADMITTED")
        print("  config %s (ii) contract, every delta on %d addresses: %s faults, admitted %d (%d s)" % (cname, len(A_sample), fmt(n_ii), adm_ii, int(time.monotonic() - t0)))
        n.expect(n_ii == exp_ii and adm_ii == 0, "config %s (ii): all %s faults (expected %s) refused by the contract, 0 admitted" % (cname, fmt(n_ii), fmt(exp_ii)))
        # (iii) independent numpy oracle on W0, the 596 sample, W1 u W2
        t0 = time.monotonic()
        o_w0 = oracle_counts(sisters, W0)
        o_smp = oracle_counts(sisters, A_sample)
        o_w12 = oracle_counts(sisters, W1 + W2)
        print("  config %s (iii) numpy oracle on %s + %d + %s addresses (%d s)" % (cname, fmt(len(W0)), len(A_sample), fmt(len(W1 + W2)), int(time.monotonic() - t0)))
        tot = [0, 0, 0, 0]
        for a in sisters:
            for k in range(4):
                tot[k] += o_w0[a][k] + o_w12[a][k] + 0
        n_all = sum(tot)
        exp_all = len(WALL) * sum(a - 1 for a in sisters)
        P_, Q_, N_ = (sum(cf[a][2] for a in sisters), sum(cf[a][3] for a in sisters), sum(cf[a][4] for a in sisters))
        n.expect(n_all == exp_all and tot[3] == 0, "config %s (iii): %s faults over 90,090 addresses (expected %s), admitted %d" % (cname, fmt(n_all), fmt(exp_all), tot[3]))
        n.expect(tot[:3] == [P_ * len(WALL), Q_ * len(WALL), N_ * len(WALL)],
                 "config %s (iii): first failing check primary-lock / pair-lock / defect = %s / %s / %s ; closed form %d / %d / %d per address x 90,090 = %s / %s / %s" % (
                     cname, fmt(tot[0]), fmt(tot[1]), fmt(tot[2]), P_, Q_, N_, fmt(P_ * len(WALL)), fmt(Q_ * len(WALL)), fmt(N_ * len(WALL))))
        w0 = [sum(o_w0[a][k] for a in sisters) for k in range(4)]
        n.expect(w0 == [P_ * M, Q_ * M, N_ * M, 0], "config %s on W0 alone: %s / %s / %s / admitted 0 (the %s defect-only faults are the ones a lock-only admission lets through)" % (cname, fmt(w0[0]), fmt(w0[1]), fmt(w0[2]), fmt(w0[2])))
        # agreement contract vs oracle on the same 596 addresses, per sister and category
        agree = True
        for a in sisters:
            c_ = [res_ii[(a, "T05-primary")], res_ii[(a, "T05-pair")], res_ii[(a, "T03f")], res_ii[(a, "ADMITTED")]]
            if c_ != o_smp[a] or c_ != [cf[a][2] * len(A_sample), cf[a][3] * len(A_sample), cf[a][4] * len(A_sample), 0]:
                agree = False
                print("    DISAGREE sister %d contract %s oracle %s closed form %s" % (a, c_, o_smp[a], [cf[a][2], cf[a][3], cf[a][4]]))
        n.expect(agree, "config %s: contract = numpy oracle = closed form for every sister and category on the %d shared addresses" % (cname, len(A_sample)))
        lo = sum(v for (a, g), v in res_ii.items() if g == "LOCKONLY_ADMITTED")
        n.expect(lo == N_ * len(A_sample), "config %s MUTANT_LockOnly (T03f removed) admits %s of %s faults on the shared addresses = exactly the %d defect-only faults per address; the full contract refuses the same faults at T03f (negative control, shown admitted)" % (cname, fmt(lo), fmt(exp_ii), N_))
        # mutant for the oracle: lock modulus d -> gcd(d, 2)
        o_mut = oracle_counts(sisters, A_sample, lock_scale=lambda d: gcd(d, 2))
        changed = [a for a in sisters if o_mut[a] != o_smp[a]]
        print("  config %s MUTANT oracle lock modulus gcd(d, 2): primary-lock counts %s vs %s" % (cname, {a: o_mut[a][0] for a in sisters}, {a: o_smp[a][0] for a in sisters}))
        n.expect(len(changed) >= 1, "config %s MUTANT oracle (lock modulus gcd(d, 2)) changes the category counts for sisters %s (must differ)" % (cname, changed))
        out[cname] = (n_i, n_ii, n_all, tot, lo)
    n.note("first failing gate names one gate only: a state with two simultaneous breaks is named by the first (the source asks for non-masking collection); recorded, see DAG")
    A, B = out["A"], out["B"]
    obs = ("A: %s +-1 mutants and %s every-delta mutants refused by the contract, 0 admitted; oracle %s faults over 90,090 addresses: %s primary-lock / %s pair-lock / %s defect-only (= 1,889 / 363 / 13 per address); "
           "B: %s / %s / %s ; lock-only admission lets through %s (A) and %s (B) of the shared-address faults, the full contract refuses them at T03f") % (
        fmt(A[0]), fmt(A[1]), fmt(A[2]), fmt(A[3][0]), fmt(A[3][1]), fmt(A[3][2]), fmt(B[3][0]), fmt(B[3][1]), fmt(B[3][2]), fmt(A[4]), fmt(B[4]))
    return n.finish(obs)


# ======================================================================================================================
# N5.1d lane-fault detection by lock (single-lane faults of the primary reading), lock-only and defect-only variants
# ======================================================================================================================
DOC_SIGNATURES_B = {2: (242, 260, 584, 1332), 3: (819, 1332), 5: (260, 365), 7: (819,), 11: (242,), 13: (260, 819)}


def predicate_counts(sisters, xs):
    """independent numpy predicate: a single-lane fault of the primary reading is seen by the locks iff some sister's primary lock fails.
    returns (caught, missed, per-lane missed)"""
    xs = np.asarray(xs, dtype=np.int64)
    caught = missed = 0
    per_lane = Counter()
    for p in S6:
        for t in range(1, p):
            rp = (xs + t * (M // p)) % M
            det = np.zeros(len(xs), dtype=bool)
            for a in sisters:
                d = gcd(M, a)
                if d > 1:
                    det |= (((xs % a) - rp) % d) != 0
            c = int(np.count_nonzero(det))
            caught += c
            missed += len(xs) - c
            per_lane[p] += len(xs) - c
    return caught, missed, dict(per_lane)


def single_sister_check(a, xs):
    """per fault (p, t): lock of the single sister a detects the fault at every x iff p | gcd(M, a), at none otherwise; returns (caught, disagreements)"""
    xs = np.asarray(xs, dtype=np.int64)
    d = gcd(M, a)
    caught = dis = 0
    for p in S6:
        for t in range(1, p):
            rp = (xs + t * (M // p)) % M
            det = int(np.count_nonzero((((xs % a) - rp) % d) != 0)) if d > 1 else 0
            expect = len(xs) if d % p == 0 else 0
            dis += abs(det - expect)
            caught += det
    return caught, dis


def _w51d(args):
    sisters, ext, real, addrs = args
    C = contract()
    cfg = C.Config(sisters, ext) if real else bypass_config(C, sisters, ext)
    cnt = Counter()
    for x in addrs:
        st = C.State.ingest(cfg, x, "n5", 0)
        for p in S6:
            m = M // p
            for t in range(1, p):
                rp = (x + t * m) % M
                st2 = st.but(lanes={q: C.Reading(q, rp, "n5", 0) for q in S6 + cfg.extension}, g=C.Reading(M, rp, "n5", 0))
                cnt[("faults", 0)] += 1
                cnt[("full", try_admit(C, st2) or "ADMITTED")] += 1
                for vname, kw in (("lock", {"t03f": False}), ("defect", {"t05": False}), ("nowit", {"t05": False, "witness": False})):
                    try:
                        mutant_admit(C, st2, **kw)
                        cnt[(vname, "adm")] += 1
                        cnt[(vname, "adm", p)] += 1
                    except C.ContractViolation:
                        cnt[(vname, "ref")] += 1
    return cnt


def node_5_1d(C):
    n = Node("N5.1d", "lane-fault detection by lock: 'detects lane-p faults iff p | d' (T32 analogue, own definition); lock-only vs defect-only vs full")
    U = M * sum(p - 1 for p in S6)
    n.expect(U == 1051050, "fault universe: %s single-lane faults of the primary reading over all 30,030 addresses (35 per address; T30's stated total 1,051,050)" % fmt(U))
    # per sister alone, independent predicate over every fault
    pred_expect = {260: 510510, 365: 120120, 584: 30030, 819: 600600, 242: 330330, 1332: 90090, 11: 300300, 121: 300300, 30031: 0, 30029: 0}
    for a in (260, 365, 584, 819, 242, 1332, 11, 121, 30031, 30029):
        caught, dis = single_sister_check(a, W0)
        d = gcd(M, a)
        lanes = [p for p in S6 if d % p == 0]
        n.expect(dis == 0 and caught == pred_expect[a], "sister %d alone: lock sees %s of %s faults (lanes %s), %d disagreements with 'p | gcd(M, a)'; predicted %s" % (a, fmt(caught), fmt(U), lanes, dis, fmt(pred_expect[a])))
    # configurations: predicate (exhaustive) and contract
    cfgs = [("A", SIS_A, True), ("B", SIS_B, True), ("A-242 (NEG)", tuple(a for a in SIS_A if a != 242), False), ("A-819 (NEG)", tuple(a for a in SIS_A if a != 819), False),
            ("lone 242 (NEG)", (242,), False), ("lone 11 (NEG)", (11,), False), ("lone 121 (NEG)", (121,), False)]
    exp_missed = {"A": 0, "B": 0, "A-242 (NEG)": 300300, "A-819 (NEG)": 240240, "lone 242 (NEG)": 720720, "lone 11 (NEG)": 750750, "lone 121 (NEG)": 750750}
    exp_lane_missed = {"A-242 (NEG)": {11: 300300}, "A-819 (NEG)": {3: 60060, 7: 180180}, "lone 242 (NEG)": {3: 60060, 5: 120120, 7: 180180, 13: 360360}}
    addrs7 = [7 * j + (j % 7) for j in range(4290)]
    n.expect(len(set(addrs7)) == 4290 and max(addrs7) < M, "stride-7 address sample for the contract-level sweeps: 4,290 distinct addresses 7j + (j mod 7)")
    table = {}
    for name, sis, real in cfgs:
        caught, missed, per_lane = predicate_counts(sis, W0)
        if real:
            try:
                C.Config(sis)
            except C.ContractViolation as e:
                n.expect(False, "real Config refused %s: %s" % (name, e))
        else:
            try:
                C.Config(sis)
                n.expect(False, "NEGATIVE CONTROL %s was not refused by the real gate 3" % name)
            except C.ContractViolation as e:
                print("  %s: real gate 3 refuses it: %s (object built by bypassing the constructor, measurement only)" % (name, e))
        n.expect(caught + missed == U and missed == exp_missed[name], "%s: lock-only (predicate, all 30,030 addresses): caught %s, missed %s of %s ; predicted missed %s ; missed per lane %s" % (name, fmt(caught), fmt(missed), fmt(U), fmt(exp_missed[name]), per_lane))
        if name in exp_lane_missed:
            nz = {p_: v_ for p_, v_ in per_lane.items() if v_}
            n.expect(nz == exp_lane_missed[name], "%s: the lanes with misses are exactly the unguarded ones %s (observed %s)" % (name, exp_lane_missed[name], nz))
        table[name] = (caught, missed, per_lane)
    # contract-level
    for name, sis, real in cfgs:
        addrs = W0 if name == "A" else addrs7
        t0 = time.monotonic()
        res = Counter()
        for part in run_pool(_w51d, [(sis, (), real, addrs[0::2]), (sis, (), real, addrs[1::2])]):
            res.update(part)
        nf = res[("faults", 0)]
        scale = M // len(addrs)
        refused_full = nf - res[("full", "ADMITTED")]
        gates = {k[1]: v for k, v in res.items() if k[0] == "full"}
        adm = {v: res[(v, "adm")] for v in ("lock", "defect", "nowit")}
        print("  %-15s contract on %s addresses (%s faults, %d s): full refuses %s %s ; admitted by MUTANT_LockOnly %s (lanes %s), MUTANT_DefectOnly %s, MUTANT_NoWitness %s" % (
            name, fmt(len(addrs)), fmt(nf), int(time.monotonic() - t0), fmt(refused_full), gates, fmt(adm["lock"]),
            {p: res[("lock", "adm", p)] for p in S6 if res[("lock", "adm", p)]}, fmt(adm["defect"]), fmt(adm["nowit"])))
        n.expect(nf == len(addrs) * 35 and refused_full == nf, "%s: the full contract refuses %s of %s faults (the P-1 witness / T03f covers what the lock misses)" % (name, fmt(refused_full), fmt(nf)))
        n.expect(adm["lock"] * scale == table[name][1] and adm["lock"] == res[("full", "T03f")], "%s: MUTANT_LockOnly admits %s faults on this sample (x %d = %s = the predicate's missed count; equal to the faults the full contract refuses at T03f)" % (name, fmt(adm["lock"]), scale, fmt(adm["lock"] * scale)))
    # failing-sister signatures per lane from the contract readings
    for cname, sis in (("A", SIS_A), ("B", SIS_B)):
        cfg = C.Config(sis)
        sigs = {p: set() for p in S6}
        stable = True
        for x in (0, 1, 12345, 30029):
            st = C.State.ingest(cfg, x, "n5", 0)
            for p in S6:
                for t in range(1, p):
                    rp = (x + t * (M // p)) % M
                    fails = tuple(sorted(s.mod for s in st.sis.values() if (s.val - rp) % gcd(M, s.mod)))
                    if len(sigs[p]) and fails not in sigs[p]:
                        stable = False
                    sigs[p].add(fails)
        sigd = {p: next(iter(v)) for p, v in sigs.items()}
        print("  config %s failing-sister signature per lane (contract readings, 4 addresses x every fault): %s" % (cname, sigd))
        n.expect(stable, "config %s: the signature of each lane is the same for every fault value and address" % cname)
        if cname == "B":
            n.expect(sigd == DOC_SIGNATURES_B and len(set(sigd.values())) == 6, "config B signatures equal the agenda's {2: 260,584,242,1332; 3: 819,1332; 5: 260,365; 7: 819; 11: 242; 13: 260,819} and the six are distinct")
        else:
            n.expect(sigd[3] == sigd[7] == (819,), "config A: lanes 3 and 7 collapse onto the identical failing-sister signature {819} (the Localization Control, 1332 dropped)")
    gs = sorted({gcd(a, b) for i, a in enumerate(SIS_B) for b in SIS_B[i + 1:] if gcd(a, b) > 1})
    n.expect(gs == [2, 4, 5, 9, 13, 73], "distinct non-trivial pairwise gcds of B = %s (agenda Test 3B: mod 4, 9, 13, 5, 2, 73)" % gs)
    n.note("T30 calibration: a lone check modulus guarding only lane 11 misses %s of %s (stated 750,750 of 1,051,050)" % (fmt(table["lone 11 (NEG)"][1]), fmt(U)))
    return n.finish("lock sees a lane-p fault iff p | gcd(M, a): 260: 510,510 ; 365: 120,120 ; 584: 30,030 ; 819: 600,600 ; 242: 330,330 ; 1332: 90,090 of 1,051,050; A and B miss 0; NEGATIVE CONTROLS lock-only miss A-242: %s, A-819: %s, lone 242: %s, lone 11: %s (stated T30 750,750); the full contract refuses 1,051,050 of 1,051,050 faults on A (all addresses) and 150,150 of 150,150 on each stride-7 sample configuration" % (
        fmt(table["A-242 (NEG)"][1]), fmt(table["A-819 (NEG)"][1]), fmt(table["lone 242 (NEG)"][1]), fmt(table["lone 11 (NEG)"][1])))


# ======================================================================================================================
# N5.1e inauthentic pairs (analogue), generalized-CRT criterion by brute force
# ======================================================================================================================
def pair_sets(u, v, glock=None):
    """exhaustive: pairs (r, s) in Z/u x Z/v realised by one integer vs pairs accepted by the lock s = r (mod glock)"""
    g = gcd(u, v)
    gl = g if glock is None else glock
    L = lcm(u, v)
    x = np.arange(L, dtype=np.int64)
    realized = np.zeros(u * v, dtype=bool)
    realized[(x % u) * v + (x % v)] = True
    n_real = int(np.count_nonzero(realized))
    adm_bad = rej_good = lock_ok = 0
    sv = np.arange(v, dtype=np.int64)[None, :]
    blk = max(1, 2000000 // v)
    for r0 in range(0, u, blk):
        r1 = min(u, r0 + blk)
        r = np.arange(r0, r1, dtype=np.int64)[:, None]
        ok = ((r - sv) % gl) == 0
        real = realized[r0 * v:r1 * v].reshape(-1, v)
        adm_bad += int(np.count_nonzero(ok & ~real))
        rej_good += int(np.count_nonzero((~ok) & real))
        lock_ok += int(np.count_nonzero(ok))
    return L, n_real, u * v - L, adm_bad, rej_good, lock_ok


def family_check(ms):
    prodm, L = prod(ms), lcm(*ms)
    strides, s_ = [], 1
    for m in reversed(ms):
        strides.append(s_)
        s_ *= m
    strides = list(reversed(strides))
    x = np.arange(L, dtype=np.int64)
    idx = np.zeros(L, dtype=np.int64)
    for m, st in zip(ms, strides):
        idx += (x % m) * st
    realized = np.zeros(prodm, dtype=bool)
    realized[idx] = True
    f = np.arange(prodm, dtype=np.int64)
    cons = np.ones(prodm, dtype=bool)
    digs = [(f // st) % m for m, st in zip(ms, strides)]
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            cons &= ((digs[i] - digs[j]) % gcd(ms[i], ms[j])) == 0
    return prodm, L, int(np.count_nonzero(realized)), int(np.count_nonzero(cons)), bool(np.array_equal(realized, cons))


def least_prime(g):
    p = 2
    while g % p:
        p += 1
    return p


def node_5_1e():
    n = Node("N5.1e", "inauthentic pairs (analogue of the 67,995) and the pairwise-gcd criterion, exhaustive")
    L, n_real, inauth, adm_bad, rej_good, lock_ok = pair_sets(77, 143)
    print("  source (5th_2 lines 104-107): 1,001 of 11,011 pairs compatible (T05); 10,010 = 11,011 - 1,001 is derived here ; computed pairs %s, realised %s, lock-accepted %s, inauthentic %s" % (fmt(77 * 143), fmt(n_real), fmt(lock_ok), fmt(inauth)))
    n.expect(77 * 143 == 11011 and lock_ok == 1001 and n_real == 1001 and inauth == 10010 and adm_bad == 0 and rej_good == 0, "77 x 143: 11,011 pairs, 1,001 compatible (both stated in the source), 10,010 inauthentic (derived), set equality realised = lock-accepted")
    repo_file_lines("evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/prerun_checks_out.txt", ["77/143 pullback"])
    predicted = {(260, 365): 75920, (260, 584): 113880, (260, 819): 196560, (260, 242): 31460, (365, 584): 210240, (584, 242): 70664}
    tot_inauth = 0
    for i, a in enumerate(SIS_A):
        for b in SIS_A[i + 1:]:
            L, n_real, inauth, adm_bad, rej_good, lock_ok = pair_sets(a, b)
            tot_inauth += inauth
            ok = adm_bad == 0 and rej_good == 0 and n_real == L and lock_ok == L
            n.expect(ok and (inauth == predicted.get((a, b), 0)), "sister pair (%d, %d): gcd %d, pairs %s, authentic %s, inauthentic %s rejected, admitted-inauthentic %d, rejected-authentic %d" % (a, b, gcd(a, b), fmt(a * b), fmt(L), fmt(inauth), adm_bad, rej_good))
    print("  ten sister pairs of A: inauthentic pairs in total %s" % fmt(tot_inauth))
    shell = {242: 6936930, 260: 7747740, 365: 8768760, 584: 8768760, 819: 24504480}
    for a in (242, 260, 365, 584, 819):
        L, n_real, inauth, adm_bad, rej_good, lock_ok = pair_sets(M, a)
        n.expect(adm_bad == 0 and rej_good == 0 and n_real == L and inauth == shell[a], "(M, %d): d = %d, pairs %s, authentic lcm %s, inauthentic %s rejected (predicted %s), admitted-inauthentic %d, rejected-authentic %d" % (a, gcd(M, a), fmt(M * a), fmt(L), fmt(inauth), fmt(shell[a]), adm_bad, rej_good))
        q = least_prime(gcd(M, a))
        d = gcd(M, a)
        _, _, _, ab, rg, _ = pair_sets(M, a, glock=d // q)
        _, _, _, ab2, rg2, _ = pair_sets(M, a, glock=d * q)
        n.expect(ab > 0 and rg == 0 and ab2 == 0 and rg2 > 0, "(M, %d) MUTANT lock modulus d / %d = %d admits %s inauthentic pairs; MUTANT lock modulus d * %d = %d rejects %s authentic pairs (both must fail)" % (a, q, d // q, fmt(ab), q, d * q, fmt(rg2)))
    fams = [(4, 6, 10, 12), (6, 10, 15), (12, 18, 20), (30, 31, 4, 6, 10, 12)]
    for ms in fams:
        prodm, L, nr, nc, eq = family_check(ms)
        n.expect(eq and nr == L and nc == L, "readings mod %s: tuples %s, realised by one integer %s (= lcm %s), pairwise-gcd consistent %s, sets equal: %s" % (ms, fmt(prodm), fmt(nr), fmt(L), fmt(nc), eq))
    mut = family_check((4, 6, 10, 12))
    print("  note: the 67,995 inauthentic pairs and 26,461,631 checks of the source are not reproduced here (experiment not located, see N5.1c)")
    return n.finish("pairs (r, s) with r != s mod gcd are exactly the unrealised ones: 77 x 143 = 11,011 pairs, 1,001 compatible (as stated), 10,010 inauthentic (derived); ten sister pairs of A and (M, a) for a in 242, 260, 365, 584, 819 have 0 admitted-inauthentic and 0 rejected-authentic; mutants d/q and d*q fail; four families confirm the pairwise criterion by brute force")


# ======================================================================================================================
# N5.5 SD-11 (T25): {11^6, 13, 17, 19}
# ======================================================================================================================
SIGMA = 11 ** 6 * 13 * 17 * 19
MODS4 = (11 ** 6, 13, 17, 19)


def reads4(x):
    return tuple(x % m for m in MODS4)


def flat_distinct(ms, count):
    """number of distinct reading tuples of x in [0, count), by flat index (exact)"""
    strides, s_ = [], 1
    for m in reversed(ms):
        strides.append(s_)
        s_ *= m
    strides = list(reversed(strides))
    x = np.arange(count, dtype=np.int64)
    idx = np.zeros(count, dtype=np.int64)
    for m, st in zip(ms, strides):
        idx += (x % m) * st
    return int(np.unique(idx).size)


def node_5_5a():
    n = Node("N5.5a", "SD-11 anchor tuple {11^6, 13, 17, 19}: the stated arithmetic")
    e6 = 11 ** 6
    print("  11^6 = %s ; 13*17*19 = %s ; product = %s ; 11^6 * 4,199 = %s" % (fmt(e6), fmt(13 * 17 * 19), fmt(SIGMA), fmt(e6 * 4199)))
    n.expect(e6 == 1771561 and 13 * 17 * 19 == 4199 and SIGMA == 7438784639 == 1771561 * 4199, "11^6 = 1,771,561 ; 13*17*19 = 4,199 ; product = 7,438,784,639 = 1,771,561 * 4,199")
    n.expect(all(gcd(a, b) == 1 for i, a in enumerate(MODS4) for b in MODS4[i + 1:]), "the four moduli are pairwise coprime")
    n.expect(factor_str(SIGMA) == "11^6*13*17*19", "trial-division factorisation of the product: %s" % factor_str(SIGMA))
    n.expect(gcd(M, SIGMA) == 143 and M // 143 == 210 and lcm(M, SIGMA) == 210 * SIGMA == 1562144774190, "gcd(M, product) = %d ; M / 143 = %d ; lcm(M, product) = 210 * product = %s" % (gcd(M, SIGMA), M // 143, fmt(lcm(M, SIGMA))))
    n.expect(gcd(SIGMA, A_ADJ) == 1 and gcd(SIGMA, A_LOW) == 1, "the product is coprime to 30,031 and to 30,029")
    qr = sorted({x * x % 11 for x in range(11)})
    n.expect(qr == [0, 1, 3, 4, 5, 9], "the SD-11 Sector {0, 1, 3, 4, 5, 9} equals the squares mod 11: %s (distinct from the anchor tuple)" % qr)
    show_scan(["7438784639", "1771561"], limit_repo=5, limit_up=2)
    print("  prior art in the repo: D9_factor_table.csv row X6 records SHADOW_ANCHOR_PRODUCT 7438784639 = 11^6*13*17*19 and SHADOW_ANCHOR_11_POW_6 1771561 = 11^6 by trial division")
    return n.finish("11^6 = 1,771,561 ; 13*17*19 = 4,199 ; product 7,438,784,639 = 11^6*13*17*19, pairwise coprime ; gcd(M, product) = 143, lcm(M, product) = 210*product = 1,562,144,774,190 ; squares mod 11 = {0,1,3,4,5,9}")


def node_5_5b():
    n = Node("N5.5b", "E-X4 / phase-lock SD-11 check: is the machinery in the repo?")
    show_scan(["E-X4", "nnp_arrow"], limit_repo=3, limit_up=4)
    rh1, uh1 = scan_token("E-X4")
    rh2, uh2 = scan_token("nnp_arrow")
    n.note("E-X4 is named only in the uploaded 5th_operator / 5th_2 texts; nnp_arrow_scale.py is not tracked in the repo")
    return n.finish("E-X4 appears in %d tracked repo lines and %d upload lines; nnp_arrow in %d repo lines and %d upload lines: no implementation of the wrap-around replay check is present" % (len(rh1), len(uh1), len(rh2), len(uh2)),
                    "BLOCKED(source not in repo: nnp_arrow_scale.py / E-X4)")


def node_5_5c(C, cfgD):
    n = Node("N5.5c", "SD-11 witnesses: what the four readings can and cannot reject (replays at multiples of the product)")
    lcg = LCG(20261230)
    pts = [(lcg.next() % (2 * 10 ** 12 + 1)) - 10 ** 12 for _ in range(2000)]
    js = (1, 2, 3, 210, 10 ** 6, -1)
    same4 = ctrl_same = bad_m = adj_same = total = m_equal_cnt = 0
    for x in pts:
        rx = reads4(x)
        for j in js:
            y = x + j * SIGMA
            total += 1
            same4 += reads4(y) == rx
            ctrl_same += reads4(y + 1) == rx
            m_eq = (x % M == y % M)
            m_equal_cnt += m_eq
            bad_m += m_eq != (j % 210 == 0)
            adj_same += (x % A_ADJ == y % A_ADJ) or (x % A_LOW == y % A_LOW)
    print("  seeded points: LCG seed 20261230, 2,000 points in [-10^12, 10^12], j in %s: %s pairs (x, x + j*Sigma)" % (list(js), fmt(total)))
    n.expect(same4 == total, "x and x + j*Sigma agree on all four moduli (11^6, 13, 17, 19) in %s of %s pairs: indistinguishable replays" % (fmt(same4), fmt(total)))
    n.expect(ctrl_same == 0, "control x + j*Sigma + 1 agrees on all four moduli in %d of %s pairs (must be 0)" % (ctrl_same, fmt(total)))
    n.expect(bad_m == 0, "the M-readings agree exactly when 210 | j: %d disagreements with that rule (agree in %s of %s pairs)" % (bad_m, fmt(m_equal_cnt), fmt(total)))
    n.expect(adj_same == 0, "the readings mod 30,031 and 30,029 differ in every pair (%d equal)" % adj_same)
    lcg2 = LCG(77)
    nd = 0
    for _ in range(100000):
        x = (lcg2.next() % (2 * 10 ** 12 + 1)) - 10 ** 12
        dl = 1 + lcg2.next() % (SIGMA - 1)
        nd += reads4(x) != reads4(x + dl)
    n.expect(nd == 100000, "100,000 seeded pairs with 0 < delta < Sigma (seed 77): readings differ in %s of 100,000 (CRT; sampled, full coverage not claimed)" % fmt(nd))
    ms = (121, 13, 17, 19)
    pi_ = prod(ms)
    d1 = flat_distinct(ms, pi_)
    coll = sum(1 for x in range(1000) if tuple(x % m for m in ms) == tuple((x + pi_) % m for m in ms))
    n.expect(d1 == pi_ and coll == 1000, "scaled analogue {121, 13, 17, 19}: %s distinct tuples on [0, %s) (injective) and x, x + %s collide for %d of 1,000 x" % (fmt(d1), fmt(pi_), fmt(pi_), coll))
    mm = (121, 143, 17, 19)
    pm_, lm_ = prod(mm), lcm(*mm)
    d2 = flat_distinct(mm, pm_)
    n.expect(d2 == lm_ and pm_ - d2 == 5080790, "MUTANT non-coprime {121, 143, 17, 19}: product %s, lcm %s; %s distinct tuples on [0, %s): %s collisions (predicted %s)" % (fmt(pm_), fmt(lm_), fmt(d2), fmt(pm_), fmt(pm_ - d2), fmt(pm_ - lm_)))
    # contract, config D
    x0 = 12345
    x1 = x0 + 210 * SIGMA
    S0 = C.State.ingest(cfgD, x0, "n5", 0)
    S1 = C.State.ingest(cfgD, x1, "n5", 1)
    n.expect(S1.boundary_X() == x1 and S0.boundary_X() == x0, "config D: x0 = %s and x0 + 210*Sigma = %s are each admitted and read back exactly (each state is authentic)" % (fmt(x0), fmt(x1)))
    sig_same = S0.sis[11 ** 6].val == S1.sis[11 ** 6].val and S0.lanes[17].val == S1.lanes[17].val and S0.lanes[19].val == S1.lanes[19].val and S0.lanes[13].val == S1.lanes[13].val
    shell_same = S0.g.val == S1.g.val
    print("  config D: SD-11 readings of the two states equal: %s ; shell readings equal: %s ; adj readings %d vs %d ; low %d vs %d" % (sig_same, shell_same, S0.adj.val, S1.adj.val, S0.low.val, S1.low.val))
    n.expect(sig_same and shell_same and S0.adj.val != S1.adj.val, "config D: the signature readings and the shell reading cannot tell the two states apart; the adjacent reading does")
    spliced = S1.but(sis={**S1.sis, 11 ** 6: S0.sis[11 ** 6]}, lanes={**S1.lanes, 17: S0.lanes[17], 19: S0.lanes[19]})
    g_spl = try_admit(C, spliced)
    n.expect(g_spl == "O8", "config D: splice of the 11^6 / 17 / 19 readings of event 0 into the state of event 1 is refused at %s (SameSource / event binding)" % g_spl)
    rt = lambda r: C.Reading(r.mod, r.val, r.source, S1.event)
    forged = S1.but(sis={**S1.sis, 11 ** 6: rt(S0.sis[11 ** 6])}, lanes={**S1.lanes, 17: rt(S0.lanes[17]), 19: rt(S0.lanes[19])})
    g_forged = try_admit(C, forged)
    n.expect(g_forged is None, "config D: the same splice with the event tag forged to equal is %s (the readings are identical, so the readings alone cannot see the replay; recorded, not a failure)" % ("admitted" if g_forged is None else "refused at " + str(g_forged)))
    print("  so 'rejects wrap-around replays' holds as: any two integers closer than Sigma = %s differ in some SD-11 reading; integers Sigma apart do not; the contract separates replays by (source, event), not by this signature" % fmt(SIGMA))
    return n.finish("x and x + j*Sigma agree on all four SD-11 moduli in %s of %s seeded pairs (j in 1, 2, 3, 210, 10^6, -1); control +1 agrees in %d; 100,000 pairs with 0 < delta < Sigma differ in %s; scaled {121,13,17,19} injective on 508,079, non-coprime mutant has %s collisions; contract config D: both states admitted, splice refused at O8, forged-tag splice admitted" % (
        fmt(same4), fmt(total), ctrl_same, fmt(nd), fmt(pm_ - d2)))


# ======================================================================================================================
# N5.6 defect equation (T03d, T03f)
# ======================================================================================================================
SWEEP_VIEWS = (30029, 23, 37, 584)
SWEEP_CHUNK = 1000000
T03D_MODS = (260, 365, 584, 819, 242, 1332, 23, 37, 17, 19, 30029, 11 ** 6)


def _w56a(args):
    """numpy sweep of one chunk of x in [c0, c1) inside [0, M*A_ADJ): kappa = (g - s) mod M; D_a for the true kappa and for three MUTANT kappas"""
    c0, c1 = args
    x = np.arange(c0, c1, dtype=np.int64)
    s = x % A_ADJ
    g = x % M
    kap = (g - s) % M
    bad_k = int(np.count_nonzero(kap != x // A_ADJ))
    Ak = A_ADJ * kap
    Akf = A_ADJ * ((s - g) % M)                       # MUTANT: kappa with the sign flipped
    sp, sm = (s + 1) % A_ADJ, (s - 1) % A_ADJ         # MUTANT: the adjacent reading off by +1 / -1
    kp, km = (g - sp) % M, (g - sm) % M
    res = [c1 - c0, bad_k]
    for a in SWEEP_VIEWS:
        r = x % a
        res.append(int(np.count_nonzero((r - s - Ak) % a)))
        res.append(int(np.count_nonzero((r - s - Akf) % a)))
        res.append(int(np.count_nonzero((r - sp - A_ADJ * kp) % a)))
        res.append(int(np.count_nonzero((r - sm - A_ADJ * km) % a)))
    return res


def sweep_oracle(c0, c1):
    """the same quantities by plain Python integers (oracle for the numpy worker)"""
    res = [c1 - c0, 0] + [0] * (4 * len(SWEEP_VIEWS))
    for x in range(c0, c1):
        s, g = x % A_ADJ, x % M
        kap = (g - s) % M
        res[1] += kap != x // A_ADJ
        kf = (s - g) % M
        sp, sm = (s + 1) % A_ADJ, (s - 1) % A_ADJ
        kp, km = (g - sp) % M, (g - sm) % M
        for i, a in enumerate(SWEEP_VIEWS):
            r = x % a
            res[2 + 4 * i] += (r - s - A_ADJ * kap) % a != 0
            res[3 + 4 * i] += (r - s - A_ADJ * kf) % a != 0
            res[4 + 4 * i] += (r - sp - A_ADJ * kp) % a != 0
            res[5 + 4 * i] += (r - sm - A_ADJ * km) % a != 0
    return res


def flip_nonzero_expected(a):
    """closed form of the sign-flipped-kappa mutant over [0, M*A): q = floor(x/A) takes each value of [0, M) exactly A times; D' = A*(2q - M) mod a for q >= 1, 0 for q = 0"""
    zero = A_ADJ
    for q in range(1, M):
        if (A_ADJ * (2 * q - M)) % a == 0:
            zero += A_ADJ
    return P1 - zero


def indep_D(st):
    """plain-arithmetic recomputation of the defect from the readings of an admitted state, and of the sign-flipped MUTANT"""
    G, Aa = st.pair()
    kappa = sgn((G.val - Aa.val) % G.mod, G.mod)
    views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low] + list(st.star[2:])
    nz = sum(1 for r in views if (r.val - Aa.val - Aa.mod * kappa) % r.mod)
    nzf = sum(1 for r in views if (r.val - Aa.val + Aa.mod * kappa) % r.mod)
    return kappa, nz, nzf, len(views)


def node_5_6a(C, cfgC):
    n = Node("N5.6a", "defect equation D_a = (r_a - s - A*kappa) mod a = 0 inside [0, M*A_ADJ), kappa = (g - s) mod M: exhaustive sweep, contract windows, outside-window closed form")
    # oracle check of the numpy worker first
    ok_or = True
    for (c0, c1) in ((0, 3000), (450900000, 450903000), (P1 - 3000, P1), (123456789, 123459789)):
        if _w56a((c0, c1)) != sweep_oracle(c0, c1):
            ok_or = False
    n.expect(ok_or, "numpy sweep worker equals the plain-Python oracle on 4 ranges of 3,000 x (counts of kappa errors, D != 0 and the three mutants, 4 views): %s" % ("equal" if ok_or else "DIFFERENT"))
    # (1) exhaustive sweep
    chunks = [(c0, min(c0 + SWEEP_CHUNK, P1)) for c0 in range(0, P1, SWEEP_CHUNK)]
    tot = [0] * (2 + 4 * len(SWEEP_VIEWS))
    t0 = time.monotonic()
    done = 0
    with Pool(2) as pool:
        for res in pool.imap_unordered(_w56a, chunks):
            for i, v in enumerate(res):
                tot[i] += v
            done += 1
            if done % 150 == 0 or done == len(chunks):
                print("    sweep progress: %d of %d chunks, %s x done, %d s" % (done, len(chunks), fmt(tot[0]), int(time.monotonic() - t0)), flush=True)
    n.expect(tot[0] == P1 == 901830930, "exhaustive sweep covered %s of %s x of [0, M*A_ADJ) = [0, 901,830,930) (share covered 100%%)" % (fmt(tot[0]), fmt(P1)))
    n.expect(tot[1] == 0, "(g - s) mod M = floor(x / 30,031) for every x: %d exceptions in %s x" % (tot[1], fmt(tot[0])))
    for i, a in enumerate(SWEEP_VIEWS):
        nz, fl, pl, mi = tot[2 + 4 * i], tot[3 + 4 * i], tot[4 + 4 * i], tot[5 + 4 * i]
        fexp = flip_nonzero_expected(a)
        n.expect(nz == 0, "view %d: D_%d != 0 for %d of %s x (must be 0)" % (a, a, nz, fmt(tot[0])))
        n.expect(fl == fexp and fl > 0, "view %d MUTANT sign-flipped kappa: D != 0 for %s of %s x (closed form %s, from q = floor(x/A) and D' = A(2q - M) mod %d)" % (a, fmt(fl), fmt(tot[0]), fmt(fexp), a))
        n.expect(pl == tot[0] and mi == tot[0], "view %d MUTANT adjacent reading +1 / -1: D != 0 for %s / %s of %s x (100%%)" % (a, fmt(pl), fmt(mi), fmt(tot[0])))
    # (2) contract windows
    stats = Counter()
    first_bad = None
    t1 = time.monotonic()
    for label, xs in Wnamed():
        for x in xs:
            try:
                st = C.State.ingest(cfgC, x, "n5", 0)
            except C.ContractViolation as e:
                stats[(label, "refused")] += 1
                first_bad = first_bad or (x, str(e))
                continue
            kappa, nz, nzf, nv = indep_D(st)
            Aa = st.pair()[1]
            stats[(label, "states")] += 1
            stats[(label, "views")] += nv
            stats[(label, "D!=0")] += nz
            stats[(label, "kappa!=floor(x/A)")] += kappa != x // Aa.mod
            stats[(label, "boundary!=x")] += st.boundary_X() != x
            stats[(label, "kappa!=0")] += kappa != 0
            stats[(label, "flip D!=0")] += nzf > 0
    for label, _ in Wnamed():
        print("  contract config C, window %s: %s states, %s views, D != 0 in %d, kappa != floor(x / A) in %d, boundary_X != x in %d, refused %d ; sign-flipped MUTANT has D != 0 in %s of the %s states with kappa != 0" % (
            label, fmt(stats[(label, "states")]), fmt(stats[(label, "views")]), stats[(label, "D!=0")], stats[(label, "kappa!=floor(x/A)")], stats[(label, "boundary!=x")], stats[(label, "refused")],
            fmt(stats[(label, "flip D!=0")]), fmt(stats[(label, "kappa!=0")])))
    allst = sum(stats[(l, "states")] for l, _ in Wnamed())
    allbad = sum(stats[(l, k)] for l, _ in Wnamed() for k in ("D!=0", "kappa!=floor(x/A)", "boundary!=x", "refused"))
    flipped = sum(stats[(l, "flip D!=0")] for l, _ in Wnamed())
    knz = sum(stats[(l, "kappa!=0")] for l, _ in Wnamed())
    n.expect(allst == 90125 and allbad == 0, "contract (config C, %s states of W0, W1, W2, W3, %d s): all admitted; independent D recomputed from the readings = 0 for every view; kappa = floor(x/A) and boundary_X = x everywhere (%d exceptions)" % (fmt(allst), int(time.monotonic() - t1), allbad))
    n.expect(flipped == knz and knz > 0, "contract windows MUTANT sign-flipped kappa: D != 0 in %s of the %s states with kappa != 0 (every one)" % (fmt(flipped), fmt(knz)))
    # (3) outside [0, M*A): closed form
    lcg = LCG(5600)
    big = [((lcg.next() << 53) + lcg.next()) % (2 * 10 ** 24 + 1) - 10 ** 24 for _ in range(3000)]
    sample = W2 + W3 + big
    mism = badE = nz_no = tot_chk = wrongE_nz = outside_states = 0
    states_nz = 0
    for x in sample:
        s, g = x % A_ADJ, x % M
        ku = (g - s) % M
        E = x // P1
        outside_states += E != 0
        any_nz = False
        for a in T03D_MODS:
            r = x % a
            d_no = (r - s - A_ADJ * ku) % a
            closed = (P1 * E) % a
            d_E = (r - s - A_ADJ * (ku + M * E)) % a
            d_wrong = (r - s - A_ADJ * (ku - M * E)) % a
            tot_chk += 1
            mism += d_no != closed
            badE += d_E != 0
            nz_no += d_no != 0
            wrongE_nz += d_wrong != 0
            any_nz = any_nz or d_no != 0
        states_nz += any_nz
    print("  outside-window sample: W2 (%s) + W3 (%d) + %s seeded points in [-10^24, 10^24] (LCG seed 5600) = %s states, %s with E != 0, %s (state, modulus) checks over the 12 moduli %s" % (fmt(len(W2)), len(W3), fmt(len(big)), fmt(len(sample)), fmt(outside_states), fmt(tot_chk), list(T03D_MODS)))
    n.expect(mism == 0, "D without E = (M*A*E) mod a (E = floor(x / (M*A))): closed form equals the direct value in %s of %s checks (%d differences)" % (fmt(tot_chk - mism), fmt(tot_chk), mism))
    n.expect(badE == 0, "D with E (kappa + M*E) = 0 in %s of %s checks (%d nonzero)" % (fmt(tot_chk - badE), fmt(tot_chk), badE))
    n.expect(nz_no > 0 and states_nz > 0, "NEGATIVE CONTROL without E: D != 0 in %s of %s checks, %s of %s states have a nonzero D; with the wrong sign of E: D != 0 in %s checks" % (fmt(nz_no), fmt(tot_chk), fmt(states_nz), fmt(len(sample)), fmt(wrongE_nz)))
    return n.finish("exhaustive over all 901,830,930 x of [0, M*A_ADJ): (g - s) mod M = floor(x/A) with %d exceptions, D = 0 for views 30,029, 23, 37, 584 (%d nonzero); sign-flipped kappa gives D != 0 for %s / %s / %s / %s of 901,830,930 x on those views, adjacent reading +-1 for 100%%; contract config C on 90,125 states: %d nonzero D; outside the window D without E = M*A*E mod a in %s of %s checks and D with E = 0" % (
        tot[1], sum(tot[2 + 4 * i] for i in range(4)), fmt(tot[3]), fmt(tot[7]), fmt(tot[11]), fmt(tot[15]), allbad, fmt(tot_chk - mism), fmt(tot_chk)))


def _w56b(args):
    label, xs = args
    C = contract()
    cfg = C.Config(SIS_C, EXT_C)
    cnt = Counter()
    for x in xs:
        st = C.State.ingest(cfg, x, "n5", 0)
        muts = []
        for a in (23, 37):
            r = st.sis[a]
            for dl in (1, -1):
                muts.append(("sister %d" % a, st.but(sis={**st.sis, a: C.Reading(a, r.val + dl, r.source, r.event)})))
        for p in (17, 19):
            r = st.lanes[p]
            for dl in (1, -1):
                muts.append(("lane %d" % p, st.but(lanes={**st.lanes, p: C.Reading(p, r.val + dl, r.source, r.event)})))
        for nm, attr in (("adj 30031", "adj"), ("low 30029", "low")):
            r = getattr(st, attr)
            for dl in (1, -1):
                muts.append((nm, st.but(**{attr: C.Reading(r.mod, r.val + dl, r.source, r.event)})))
        for nm, m in muts:
            cnt[(label, nm, try_admit(C, m) or "ADMITTED")] += 1
            try:
                mutant_admit(C, m, t03f=False)
                cnt[(label, nm, "LOCKONLY_ADMITTED")] += 1
            except C.ContractViolation:
                pass
    return cnt


def _w56b_o8(xs):
    C = contract()
    cfg = C.Config(SIS_C, EXT_C)
    cnt = Counter()
    for x in xs:
        base = C.State.ingest(cfg, x, "n5", 0)
        oth = C.State.ingest(cfg, (7 * x + 1234) % M, "foreign", 0)
        sp = [("sister 23", base.but(sis={**base.sis, 23: oth.sis[23]})), ("sister 37", base.but(sis={**base.sis, 37: oth.sis[37]})),
              ("lane 17", base.but(lanes={**base.lanes, 17: oth.lanes[17]})), ("lane 19", base.but(lanes={**base.lanes, 19: oth.lanes[19]})),
              ("adj 30031", base.but(adj=oth.adj)), ("low 30029", base.but(low=oth.low))]
        for nm, m in sp:
            cnt[(nm, try_admit(C, m) or "ADMITTED")] += 1
    return cnt


def node_5_6b(C, cfgC):
    n = Node("N5.6b", "off-by-one mutants flagged: config C (23, 37 sisters; 17, 19 extension lanes; 30,031 adj; 30,029 low), +-1 on every reading of 90,125 states")
    rep = C.run_controls(cfgC)
    print("  preflight's own T03f control on config C: %s ; T05: %s ; O8: %s ; T08b: %s" % (rep.get("T03f off-by-one caught"), rep.get("T05 incompatible pair refused"), rep.get("O8 foreign splice refused"), rep.get("T08b single-tray step refused")))
    t0 = time.monotonic()
    jobs = []
    for label, xs in Wnamed():
        jobs += [(label, xs[0::2]), (label, xs[1::2])]
    cnt = Counter()
    for part in run_pool(_w56b, jobs):
        cnt.update(part)
    names = ["sister 23", "sister 37", "lane 17", "lane 19", "adj 30031", "low 30029"]
    tot = sum(v for (l, nm, g), v in cnt.items() if g != "LOCKONLY_ADMITTED")
    admitted = sum(v for (l, nm, g), v in cnt.items() if g == "ADMITTED")
    states = sum(len(xs) for _, xs in Wnamed())
    print("  contract, config C: %s +-1 mutants (%s states x 6 readings x 2 signs) in %d s ; admitted: %d" % (fmt(tot), fmt(states), int(time.monotonic() - t0), admitted))
    n.expect(tot == 1081500 == states * 12 and admitted == 0, "all %s mutants refused, %d admitted (expected 1,081,500 = 90,125 x 12)" % (fmt(tot), admitted))
    lifted_n = sum(1 for _, xs in Wnamed() for x in xs if x >= 15015 * M or x <= -15014 * M - 1)
    for nm in names:
        gates = {g: sum(v for (l, nm2, g2), v in cnt.items() if nm2 == nm and g2 == g) for g in ("T03f", "T05-lifted", "T05-primary", "T05-pair", "T05-lane", "O8", "ADMITTED")}
        gates = {k: v for k, v in gates.items() if v}
        lo = sum(v for (l, nm2, g), v in cnt.items() if nm2 == nm and g == "LOCKONLY_ADMITTED")
        print("  %-10s first failing gate %s ; MUTANT_LockOnly (T03f removed) admits %s of %s" % (nm, gates, fmt(lo), fmt(2 * states)))
        if nm == "adj 30031":
            n.expect(gates == {"T03f": 2 * (states - lifted_n), "T05-lifted": 2 * lifted_n} and lifted_n == 23301, "%s: refused at T03f in the %s unlifted states (x2 signs) and at the lifted-pair lock T05 in the %s lifted states (x2) (predicted from the code: the adjacent reading is part of the lifted-pair lock)" % (nm, fmt(states - lifted_n), fmt(lifted_n)))
            n.expect(lo == 2 * (states - lifted_n), "%s MUTANT_LockOnly admits %s unlifted-state mutants (T03f is their only guard); lifted ones stay refused at T05" % (nm, fmt(lo)))
        else:
            n.expect(gates == {"T03f": 2 * states}, "%s: all %s mutants refused at T03f (d = 1 view: no lock can see it)" % (nm, fmt(2 * states)))
            n.expect(lo == 2 * states, "%s MUTANT_LockOnly (T03f removed) admits all %s mutants (negative control shown admitted)" % (nm, fmt(lo)))
    for label, xs in Wnamed():
        bywin = {nm: {g: sum(v for (l, nm2, g2), v in cnt.items() if l == label and nm2 == nm and g2 == g) for g in ("T03f", "T05-lifted") if sum(v for (l, nm2, g2), v in cnt.items() if l == label and nm2 == nm and g2 == g)} for nm in ("adj 30031",)}
        print("  window %s (%s states): adj mutants by first failing gate %s" % (label, fmt(len(xs)), bywin["adj 30031"]))
    # O8 splices
    t1 = time.monotonic()
    o8 = Counter()
    for part in run_pool(_w56b_o8, [W0[0::2], W0[1::2]]):
        o8.update(part)
    o8_tot = sum(o8.values())
    print("  O8 foreign-source splices of the same six readings on W0: %s splices in %d s, by first failing gate %s" % (fmt(o8_tot), int(time.monotonic() - t1), dict(Counter({g: sum(v for (nm, g2), v in o8.items() if g2 == g) for g in ("O8", "ADMITTED")}))))
    n.expect(o8_tot == 180180 and sum(v for (nm, g), v in o8.items() if g == "O8") == 180180, "all %s foreign-source splices (30,030 x 6) refused at O8" % fmt(o8_tot))
    return n.finish("config C: %s +-1 mutants on 23, 37, 17, 19, 30,031, 30,029 over 90,125 states, 0 admitted; T03f is the first gate for every reading except the adjacent reading of the %s lifted states (T05 lifted-pair lock); MUTANT_LockOnly admits %s of them; %s foreign splices refused at O8" % (
        fmt(tot), fmt(lifted_n), fmt(sum(v for (l, nm, g), v in cnt.items() if g == "LOCKONLY_ADMITTED")), fmt(o8_tot)))


def lifted_at(C, cfg, x):
    return len(C.State.ingest(cfg, x, "n5", 0).star) > 0


def bisect_lift(C, cfg, positive):
    """first lifted x on the positive side (smallest) or last lifted x on the negative side (largest), through State.ingest only; returns (x, ingest calls)"""
    calls = 0
    if positive:
        lo, hi = 0, P1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            calls += 1
            if lifted_at(C, cfg, mid):
                hi = mid
            else:
                lo = mid
        return hi, calls
    lo, hi = -P1, 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        calls += 1
        if lifted_at(C, cfg, mid):
            lo = mid
        else:
            hi = mid
    return lo, calls


def common_readings(st):
    return (tuple(sorted((p, r.val) for p, r in st.lanes.items())), st.g.val, st.adj.val, st.low.val, tuple(sorted((a, r.val) for a, r in st.sis.items())))


def node_5_6c(C, cfgA):
    n = Node("N5.6c", "the star lifts before M*A_ADJ: thresholds by bisection, boundary points, step_add vs ingest, MUTANT_NoLift")
    Tp, cp = bisect_lift(C, cfgA, True)
    Tn, cn = bisect_lift(C, cfgA, False)
    print("  bisection through State.ingest: first lifted x on the positive side = %s (%d ingest calls) ; last lifted x on the negative side = %s (%d calls)" % (fmt(Tp), cp, fmt(Tn), cn))
    n.expect(Tp == 15015 * M == 450900450 and Tn == -15014 * M - 1 == -450870421, "lift thresholds: +%s = 15,015*M and %s = -15,014*M - 1" % (fmt(Tp), fmt(Tn)))
    n.expect(-P1 < Tn and Tp < P1, "both thresholds lie strictly inside (-M*A_ADJ, M*A_ADJ) = (-%s, %s): the star lifts before the first window ends" % (fmt(P1), fmt(P1)))
    n.expect(Tp < 15015 * A_ADJ and -(15015 * A_ADJ) - 1 < Tn, "the lift comes before the no-lift alias points +%s = 15,015*30,031 and %s" % (fmt(15015 * A_ADJ), fmt(-(15015 * A_ADJ) - 1)))
    pts = [P1 - 1, P1, P1 + 1, -(P1 - 1), -P1, -(P1 + 1), Tp - 1, Tp, Tp + 1, Tn - 1, Tn, Tn + 1]
    VS = (1, 2, 30030, -1, -2, -30030)
    bad_adm = bad_pair = bad_step = bad_bx = star_differs = nstep = 0
    for x in pts:
        st = C.State.ingest(cfgA, x, "n5", 0)
        G, Aa = st.pair()
        want_base = Tn < x < Tp
        pair_ok = (G.mod, Aa.mod) == ((M, A_ADJ) if want_base else (P1, P1 + 1)) and len(st.star) == (0 if want_base else 3)
        wit = st.star[2].mod if st.star else A_LOW
        bad_pair += not pair_ok
        bad_bx += st.boundary_X() != x
        row = []
        for v in VS:
            nstep += 1
            try:
                s_st = st.step_add(v, 1)
            except C.ContractViolation as e:
                bad_step += 1
                row.append("%d:REFUSED(%s)" % (v, e))
                continue
            i_st = C.State.ingest(cfgA, x + v, "n5", 1)
            same = common_readings(s_st) == common_readings(i_st)
            bxs = s_st.boundary_X() == x + v == i_st.boundary_X()
            bad_step += not (same and bxs)
            star_differs += len(s_st.star) != len(i_st.star)
            row.append("%d:%s%s" % (v, "=" if same and bxs else "DIFF", "" if len(s_st.star) == len(i_st.star) else "*"))
        print("    x = %s: lifted %s, pair (%s, %s), witness %s, boundary_X = x %s ; step_add vs ingest(x + v) %s" % (fmt(x), bool(st.star), fmt(G.mod), fmt(Aa.mod), fmt(wit), st.boundary_X() == x, " ".join(row)))
    n.expect(bad_pair == 0 and bad_bx == 0, "12 boundary points (+-(M*A-1), +-M*A, +-(M*A+1), thresholds and neighbours): all admitted, boundary_X = x (%d wrong), active pair (30,030, 30,031) strictly below a threshold and (901,830,930, 901,830,931) with the P-1 witness at and beyond (%d wrong)" % (bad_bx, bad_pair))
    n.expect(bad_step == 0, "step_add(v) lands on the same lanes, shell, adjacent, low and sister readings and the same boundary_X as ingest(x + v): %d of %d steps differ (v in +1, +2, +30,030, -1, -2, -30,030); %d steps end with a different star presence (marked *: a lifted pair stays lifted)" % (bad_step, nstep, star_differs))
    # MUTANT_NoLift: second contract copy with the lift test forced True
    C2 = P.load_contract()
    C2._inside = lambda k, Pp: True
    cfg2 = C2.Config(SIS_A)
    n.expect(C2.State.ingest(cfg2, 12345, "n5", 0).boundary_X() == 12345 and len(C2.State.ingest(cfg2, Tp, "n5", 0).star) == 0, "MUTANT_NoLift copy built: inside-test forced True; x = 12,345 reads back, x = %s is not lifted" % fmt(Tp))
    def nolift_outcome(x):
        try:
            st = C2.State.ingest(cfg2, x, "n5", 0)
        except C2.ContractViolation as e:
            return "refused"
        return "ok" if st.boundary_X() == x else "misread"
    fails = Counter()
    fail_pts = []
    real_bad = 0
    for x in W2:
        o = nolift_outcome(x)
        fails[o] += 1
        if o != "ok":
            fail_pts.append((x, o))
        try:
            sr = C.State.ingest(cfgA, x, "n5", 0)
            real_bad += sr.boundary_X() != x
        except C.ContractViolation:
            real_bad += 1
    ok_lo, ok_hi = -15015 * M, 15015 * A_ADJ - 1          # my derivation: defect check aliases from +15,015*A_ADJ, the boundary read from -15,015*M - 1
    pred_fail = sum(1 for x in W2 if not (ok_lo <= x <= ok_hi))
    neg_f = [x for x, o in fail_pts if x < 0]
    pos_f = [x for x, o in fail_pts if x >= 0]
    print("  MUTANT_NoLift on W2 (%s points): %s ; real contract on the same points: %d refused or misread" % (fmt(len(W2)), dict(fails), real_bad))
    print("  failing W2 point of least magnitude: negative %s, non-negative %s (W2 spacing 133,333 may jump over the narrow bands)" % (fmt(max(neg_f)) if neg_f else "none", fmt(min(pos_f)) if pos_f else "none"))
    n.expect(real_bad == 0, "the real contract admits and reads back all %s W2 points exactly (%d failures)" % (fmt(len(W2)), real_bad))
    n.expect(fails["refused"] + fails["misread"] == pred_fail and pred_fail > 0, "MUTANT_NoLift fails %s of %s W2 points (%s refused, %s misread); predicted %s = the W2 points outside [-15,015*M, 15,015*30,031 - 1] = [%s, %s]" % (fmt(fails["refused"] + fails["misread"]), fmt(len(W2)), fmt(fails["refused"]), fmt(fails["misread"]), fmt(pred_fail), fmt(ok_lo), fmt(ok_hi)))
    # exact first failures of the mutant, by bisection on its own outcome
    lo, hi = 0, 10 ** 10
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if nolift_outcome(mid) == "ok":
            lo = mid
        else:
            hi = mid
    lo2, hi2 = -10 ** 10, 0
    while hi2 - lo2 > 1:
        mid = (lo2 + hi2) // 2
        if nolift_outcome(mid) == "ok":
            hi2 = mid
        else:
            lo2 = mid
    print("  MUTANT_NoLift: first failing x by bisection: +%s (last good %s, outcome %s) and %s (last good %s, outcome %s)" % (fmt(hi), fmt(lo), nolift_outcome(hi), fmt(lo2), fmt(hi2), nolift_outcome(lo2)))
    n.expect(hi == 15015 * A_ADJ and nolift_outcome(hi) == "refused" and lo2 == -15015 * M - 1 and nolift_outcome(lo2) == "misread",
             "MUTANT_NoLift first failures: +%s = 15,015*30,031 (defect check aliases: refused) and %s = -15,015*M - 1 (boundary read aliases: K = -15,016 reads as +15,015: misread, admitted)" % (fmt(hi), fmt(lo2)))
    big3 = Counter(nolift_outcome(x) for x in W3)
    print("  MUTANT_NoLift on W3 (35 points up to 10^57): %s" % dict(big3))
    return n.finish("the star lifts at +450,900,450 = 15,015*M and -450,870,421 = -15,014*M - 1, both inside (-M*A_ADJ, M*A_ADJ) = (-901,830,930, 901,830,930); 12 boundary points admitted with boundary_X = x and %d of %d step_add steps differ from ingest(x + v); MUTANT_NoLift fails %s of %s W2 points (first failures at +%s refused and %s misread) while the real contract fails %d" % (
        bad_step, nstep, fmt(fails["refused"] + fails["misread"]), fmt(len(W2)), fmt(hi), fmt(lo2), real_bad))


def node_5_6d(C):
    n = Node("N5.6d", "toy and analogue near the stated T03f 26,040 and T03d 24,000 / 3,576-of-6,000 counts (the toy and the 12 moduli are the tester's own parameters)")
    Mt, At = 30, 31
    views = (4, 6, 10, 12)
    wrong = flagged = auth = auth_flag = 0
    mut_omit = mut_flip = 0
    for x in range(Mt * At):
        g, s = x % Mt, x % At
        kap = (g - s) % Mt
        kf = (s - g) % Mt
        for a in views:
            r = x % a
            auth += 1
            auth_flag += (r - s - At * kap) % a != 0
            mut_omit += (r - s) % a != 0                                 # MUTANT: the defect term A*kappa left out
            mut_flip += (r - s - At * kf) % a != 0                       # MUTANT: kappa sign flipped
            for w in range(a):
                if w != r:
                    wrong += 1
                    flagged += (w - s - At * kap) % a != 0
    print("  toy (M, A) = (30, 31), views %s, x in [0, 930): %s authentic checks, %s inauthentic (x, a, wrong value) triples" % (list(views), fmt(auth), fmt(wrong)))
    n.expect(wrong == 26040 == 930 * (3 + 5 + 9 + 11) and flagged == 26040, "toy T03f: %s of %s inauthentic (x, a, wrong value) triples flagged (the source states 26,040 of 26,040 without parameters; here 26,040 = 930 x 28 by construction of the toy)" % (fmt(flagged), fmt(wrong)))
    n.expect(auth == 3720 and auth_flag == 0, "toy: %d of %s authentic checks flagged (3,720 = 930 x 4 by construction, not a source number; must be 0)" % (auth_flag, fmt(auth)))
    n.expect(mut_omit > 0 and mut_flip > 0, "toy MUTANT defect term omitted flags %s of %s authentic checks; MUTANT sign-flipped kappa flags %s (both must be > 0)" % (fmt(mut_omit), fmt(auth), fmt(mut_flip)))
    lcg = LCG(5601)
    inside = [lcg.next() % P1 for _ in range(2000)]
    chk = bad = 0
    for x in inside:
        s, g = x % A_ADJ, x % M
        ku = (g - s) % M
        for a in T03D_MODS:
            chk += 1
            bad += (x % a - s - A_ADJ * ku) % a != 0
    n.expect(chk == 24000 and bad == 0, "T03d analogue inside [0, M*A_ADJ): %s checks (2,000 states x 12 moduli %s, seeded LCG 5601), D != 0 in %d" % (fmt(chk), list(T03D_MODS), bad))
    lcg2 = LCG(5602)
    out_states = out_bad_closed = out_nz_checks = out_nz_states = out_E_bad = out_checks = 0
    for i in range(6000):
        E = ((i % 6) + 1) * (1 if (i // 6) % 2 == 0 else -1)
        x = P1 * E + lcg2.next() % P1
        s, g = x % A_ADJ, x % M
        ku = (g - s) % M
        any_nz = False
        for a in T03D_MODS:
            out_checks += 1
            d_no = (x % a - s - A_ADJ * ku) % a
            out_bad_closed += d_no != (P1 * E) % a
            out_nz_checks += d_no != 0
            any_nz = any_nz or d_no != 0
            out_E_bad += (x % a - s - A_ADJ * (ku + M * E)) % a != 0
        out_nz_states += any_nz
        out_states += 1
    print("  outside [0, M*A_ADJ): %s states with E in +-1..+-6, %s checks: D without E nonzero in %s checks and in %s of %s states (the source, Off_by_one.txt line 356, states 3,576 of 6,000 samples without giving them); D with E nonzero in %d checks" % (
        fmt(out_states), fmt(out_checks), fmt(out_nz_checks), fmt(out_nz_states), fmt(out_states), out_E_bad))
    n.expect(out_bad_closed == 0 and out_E_bad == 0 and out_nz_states > 0, "T03d analogue outside: D without E equals (M*A*E) mod a in all %s checks (%d differences); D with E = 0 in all (%d nonzero); %s of 6,000 states have a nonzero D without E" % (fmt(out_checks), out_bad_closed, out_E_bad, fmt(out_nz_states)))
    n.note("the toy (30, 31) with views 4, 6, 10, 12 and the 12 moduli are the tester's own parameters: the sources give none, so 26,040 = 930 x 28 and 3,720 = 930 x 4 hold by construction and are not evidence about the source's own experiments; the stated 3,576 of 6,000 is not reproduced: its sample is not given and the fraction depends on the sample (see DAG)")
    return n.finish("toy (30, 31) views 4, 6, 10, 12: %s of 26,040 inauthentic triples flagged and %d of 3,720 authentic flagged (the 26,040 and 3,720 hold by construction of the toy; the source states 26,040 of 26,040 without parameters); analogue inside the window: %d nonzero D in 24,000 checks; outside: D without E = M*A*E mod a in all %s checks, %s of 6,000 states nonzero, D with E nonzero in %d" % (
        fmt(flagged), auth_flag, bad, fmt(out_checks), fmt(out_nz_states), out_E_bad))


# ======================================================================================================================
# driver
# ======================================================================================================================
def main():
    print("N5 run: Phase 5, sister-tray phase locking and satisfaction checks (CRAM run). Contract: repo AGENTS.md through cram_preflight.", flush=True)
    C, cfgA, cfgB, cfgC, cfgD = do_preflights()
    plan = [("N5.1a", lambda: node_5_1a(C, cfgA, cfgB)), ("N5.1b", lambda: node_5_1b(C)), ("N5.1c", node_5_1c), ("N5.1d", lambda: node_5_1d(C)), ("N5.1e", node_5_1e),
            ("N5.2", lambda: node_5_2(C, cfgA, cfgB)), ("N5.3", lambda: node_5_3(C, cfgA)), ("N5.4", lambda: node_5_4(C, cfgA)),
            ("N5.5a", node_5_5a), ("N5.5b", node_5_5b), ("N5.5c", lambda: node_5_5c(C, cfgD)),
            ("N5.6a", lambda: node_5_6a(C, cfgC)), ("N5.6b", lambda: node_5_6b(C, cfgC)), ("N5.6c", lambda: node_5_6c(C, cfgA)), ("N5.6d", lambda: node_5_6d(C))]
    crashed = 0
    for tag, fn in plan:
        if not want(tag):
            continue
        t0 = time.monotonic()
        try:
            fn()
        except Exception:
            crashed += 1
            tb = traceback.format_exc().strip().splitlines()
            print("  FAIL  node %s raised an exception: %s" % (tag, tb[-1]), flush=True)
            print("\n".join("      " + l for l in tb[-8:]), flush=True)
            RESULTS[tag] = ("FAIL", "exception: " + tb[-1], [tb[-1]])
        print("  (node %s: %d s ; run time so far %d s)" % (tag, int(time.monotonic() - t0), int(time.monotonic() - T0)), flush=True)
    print("\n##### SUMMARY (one line per node) #####", flush=True)
    for tag, (st, obs, fl) in RESULTS.items():
        print("NODE %s %s | %s" % (tag, st, obs), flush=True)
    nfail = sum(1 for v in RESULTS.values() if v[0] == "FAIL")
    npass = sum(1 for v in RESULTS.values() if v[0] == "PASS")
    nblk = sum(1 for v in RESULTS.values() if v[0].startswith("BLOCKED"))
    print("TOTAL nodes %d: PASS %d, FAIL %d, BLOCKED %d ; crashed %d ; run time %d s" % (len(RESULTS), npass, nfail, nblk, crashed, int(time.monotonic() - T0)), flush=True)
    sys.exit(1 if (nfail or crashed) else 0)


if __name__ == "__main__":
    main()
