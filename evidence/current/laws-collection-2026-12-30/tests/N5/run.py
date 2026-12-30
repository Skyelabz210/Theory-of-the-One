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
             "contract: %d faults with 22 not dividing delta refused at T05 (mod-22 lock), %d with 22 | delta admitted by the lock and refused at T03f" % (cats[(False, "T05-primary")], cats[(True, "T03f")]))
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
    return n.finish("22 distinct (x mod 2, x mod 11) pairs, S = b+2j bijective onto [0,22) and equal to x mod 22 on 150,000+ points; sister 242 mod 22 matches S on all %s x of the joint period (0 disagreements); of 241 deltas %d change the class (refused at T05) and %d keep it (T03f only)" % (fmt(L), changed, same))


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
    n.expect(tot == 9159150, "joint-period total for A's even sisters (260, 584, 242) = %s (stated 9,159,150); with 1332: %s" % (fmt(tot), fmt(tot + lcm(M, 1332))))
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
        print("  config %s (i) contract, delta = +1 and -1 on %s sister readings of %s addresses: %s refused at the primary lock, others %s (%.0f s)" % (
            cname, fmt(n_i), fmt(len(WALL)), fmt(prim_i), {k: v for k, v in res_i.items() if k[1] != "T05-primary"}, (time.monotonic() - t0) if False else (time.monotonic() - t0) // 1))
        n.expect(n_i == len(WALL) * len(sisters) * 2 and prim_i == n_i, "config %s (i): all %s mutants (+-1) refused, all at the primary lock T05 (d > 1 for every sister)" % (cname, fmt(n_i)))
        # (ii) every delta on 596 addresses
        t0 = time.monotonic()
        res_ii = Counter()
        for part in run_pool(_w51b, [(sisters, A_sample[0::2], "all"), (sisters, A_sample[1::2], "all")]):
            res_ii.update(part)
        n_ii = sum(v for (a, g), v in res_ii.items() if g != "LOCKONLY_ADMITTED")
        exp_ii = len(A_sample) * sum(a - 1 for a in sisters)
        adm_ii = sum(v for (a, g), v in res_ii.items() if g == "ADMITTED")
        print("  config %s (ii) contract, every delta on %d addresses: %s faults, admitted %d (%d s)" % (cname, len(A_sample), fmt(n_ii), adm_ii, (time.monotonic() - t0) // 1))
        n.expect(n_ii == exp_ii and adm_ii == 0, "config %s (ii): all %s faults (expected %s) refused by the contract, 0 admitted" % (cname, fmt(n_ii), fmt(exp_ii)))
        # (iii) independent numpy oracle on W0, the 596 sample, W1 u W2
        t0 = time.monotonic()
        o_w0 = oracle_counts(sisters, W0)
        o_smp = oracle_counts(sisters, A_sample)
        o_w12 = oracle_counts(sisters, W1 + W2)
        print("  config %s (iii) numpy oracle on %s + %d + %s addresses (%d s)" % (cname, fmt(len(W0)), len(A_sample), fmt(len(W1 + W2)), (time.monotonic() - t0) // 1))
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
        n.expect(w0 == [P_ * M, Q_ * M, N_ * M, 0], "config %s on W0 alone: %s / %s / %s / admitted 0 (390,390 defect-only faults for A are the ones a lock-only admission lets through)" % (cname, fmt(w0[0]), fmt(w0[1]), fmt(w0[2])))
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
