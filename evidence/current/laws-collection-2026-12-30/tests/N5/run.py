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
