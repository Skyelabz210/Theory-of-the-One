"""Tray engine for the order 5 / 7 run (Claude, 2026-12-26). The same contract formulas as the signed v3.2 kernel
(cram_contract_v3_2_signed.py, Dec 25 local copy), held as one reading array per modulus so a whole 4M-coefficient
series is ingested once. Exact integers only (numpy int64; no floats, no true division, no Garner, no mixed radix,
no stored K, no running total on the number line).

State per source: S6 lanes {2,3,5,7,11,13}, the shell reading g mod M = 30,030, the adjacent star anchor 30,031,
extension lanes 17 and 19, and phase-locked sisters. Every reading carries its source tag and its event (Lane 1).
Gates: T05 (lanes vs shell, sister lock mod gcd(M, A), pairwise sister lock), O8 (SameSource / event on every tray),
signed-window T09 (extension lanes) and T03f (sister defect), as in the signed kernel.
K is read only where asked: K_star on 30,031, K_overlap on a sister. Transduction as in the kernel:
h_b = b / gcd(M, b); h_b = 1 reads g mod b; otherwise q = K mod h_b off a sister whose a = A/d carries h_b.
"""
import numpy as np
from math import gcd, lcm, prod

S6 = (2, 3, 5, 7, 11, 13)
M = prod(S6)
A_ADJ = M + 1
EXT = (17, 19)
W = M * A_ADJ                      # signed window of the adjacent rung
HALF = (W + 1) // 2


class Violation(Exception):
    pass


def s6_primes(n):
    return {p for p in S6 if n % p == 0}


class Cfg:
    def __init__(self, sisters, extension=EXT):
        self.sisters = tuple(sisters)
        self.extension = tuple(extension)
        guarded = set().union(*[s6_primes(gcd(M, a)) for a in self.sisters])
        if guarded != set(S6):
            raise Violation(f"gate 3 coverage: sisters guard {sorted(guarded)}, missing {sorted(set(S6) - guarded)}")
        self.d = {a: gcd(M, a) for a in self.sisters}
        self.a = {a: a // gcd(M, a) for a in self.sisters}
        self.R = lcm(*([self.a[a] for a in self.sisters] + [A_ADJ]))

    def readable(self, b):
        return self.R % (b // gcd(M, b)) == 0


class Trays:
    """One written state per entry of the source array (all entries share the source tag; event = index)."""

    def __init__(self, cfg, read, source, event):
        self.cfg, self.read, self.source, self.event = cfg, read, source, event

    @classmethod
    def ingest(cls, cfg, x, source, event):
        x = np.asarray(x, dtype=np.int64)
        mods = list(S6) + [M, A_ADJ] + list(cfg.extension) + list(cfg.sisters)
        read = {m: np.mod(x, m) for m in mods}
        st = cls(cfg, read, {m: source for m in mods}, {m: np.asarray(event, dtype=np.int64) for m in mods})
        st.admit()
        return st

    # ---- gates (vector masks, no early exit) ----
    def window_rep(self):
        g = self.read[M]
        k = np.mod(g - self.read[A_ADJ], A_ADJ)
        x = g + M * k
        return np.where(x >= HALF, x - W, x)

    def violations(self):
        v = {}
        tags = set(self.source.values())
        ev0 = self.event[M]
        bad = np.zeros(len(ev0), dtype=bool)
        for m in self.event:
            bad |= self.event[m] != ev0
        if len(tags) != 1:
            bad |= True
        v["O8"] = bad
        g = self.read[M]
        t05 = np.zeros(len(g), dtype=bool)
        for p in S6:
            t05 |= np.mod(g, p) != self.read[p]
        sl = list(self.cfg.sisters)
        for a in sl:
            t05 |= np.mod(self.read[a] - g, self.cfg.d[a]) != 0
        for i in range(len(sl)):
            for j in range(i + 1, len(sl)):
                dd = gcd(sl[i], sl[j])
                t05 |= np.mod(self.read[sl[i]] - self.read[sl[j]], dd) != 0
        v["T05"] = t05
        cur = self.window_rep()
        t09 = np.zeros(len(g), dtype=bool)
        for p in self.cfg.extension:
            t09 |= self.read[p] != np.mod(cur, p)
        v["T09"] = t09
        t03 = np.zeros(len(g), dtype=bool)
        for a in sl:
            t03 |= self.read[a] != np.mod(cur, a)
        v["T03f"] = t03
        return v

    def admit(self):
        v = self.violations()
        fired = {k: int(m.sum()) for k, m in v.items() if m.any()}
        if fired:
            raise Violation(f"admit refused: {fired}")
        return True

    # ---- the same map on every tray (T08): lanewise linear combination of two admitted states ----
    def combine(self, other, c_other, source, event=None):
        """r = self + c_other * other on every modulus (A / S / M lane ops), then admit."""
        if self.cfg is not other.cfg:
            raise Violation("combine across configs")
        ev = self.event[M] if event is None else np.asarray(event, dtype=np.int64)
        read = {m: np.mod(self.read[m] + c_other * other.read[m], m) for m in self.read}
        st = Trays(self.cfg, read, {m: source for m in read}, {m: ev for m in read})
        st.admit()
        return st

    def scale(self, c, source):
        read = {m: np.mod(c * self.read[m], m) for m in self.read}
        st = Trays(self.cfg, read, {m: source for m in read}, {m: self.event[M] for m in read})
        st.admit()
        return st

    def take(self, idx, source=None, event=None):
        idx = np.asarray(idx)
        read = {m: r[idx] for m, r in self.read.items()}
        ev = self.event[M][idx] if event is None else np.asarray(event, dtype=np.int64)
        src = self.source if source is None else {m: source for m in read}
        return Trays(self.cfg, read, src, {m: ev for m in read})

    # ---- reads ----
    def zero(self):
        """X == 0 in the signed window: every S6 lane, the shell and the adjacent anchor read 0 (so K_star = 0)."""
        z = (self.read[M] == 0) & (self.read[A_ADJ] == 0)
        for p in S6:
            z &= self.read[p] == 0
        return z

    def K_star(self):
        return np.mod(self.read[M] - self.read[A_ADJ], A_ADJ)

    def K_overlap(self, a_mod):
        d = self.cfg.d[a_mod]; a = self.cfg.a[a_mod]
        if a == 1:
            return np.zeros_like(self.read[M]), 1
        inv = pow(M // d, -1, a)                      # extended Euclid, not Fermat
        return np.mod(((self.read[a_mod] - self.read[M]) // d) * inv, a), a

    def transduce(self, b):
        h = b // gcd(M, b)
        g = self.read[M]
        if h == 1:
            return np.mod(g, b)
        for a_mod in self.cfg.sisters:
            if self.cfg.a[a_mod] % h == 0:
                q, _ = self.K_overlap(a_mod)
                return np.mod(np.mod(g, b) + (M % b) * np.mod(q, b), b)
        if A_ADJ % h == 0:
            return np.mod(np.mod(g, b) + (M % b) * np.mod(self.K_star(), b), b)
        raise Violation(f"gate 3 readability: target {b} (h = {h}) not carried by any sister")

    def boundary_X(self):
        return self.window_rep()


def controls(cfg):
    """The contract's four fail-closed controls on the tray engine, plus an oracle check over a signed range."""
    rep = {}
    xs = np.arange(-60000, 60000, 7, dtype=np.int64)
    base = Trays.ingest(cfg, xs, "ctl", np.zeros(len(xs), dtype=np.int64))
    a0 = next(a for a in cfg.sisters if cfg.d[a] > 1)
    # 1. T05 incompatible pair
    bad = Trays(cfg, {**base.read, a0: np.mod(base.read[a0] + 1, a0)}, base.source, base.event)
    rep["T05_incompatible_pair"] = int(bad.violations()["T05"].sum()) == len(xs)
    # 2. T08b single-tray step
    moved = {m: np.mod(r + 1, m) for m, r in base.read.items()}
    moved[a0] = base.read[a0]
    lone = Trays(cfg, moved, base.source, base.event)
    rep["T08b_single_tray_step"] = int(lone.violations()["T05"].sum()) == len(xs)
    # 3. O8 foreign coprime splice on the adjacent anchor (d = 1)
    other = Trays.ingest(cfg, xs + 54321, "foreign", np.zeros(len(xs), dtype=np.int64))
    src = dict(base.source); src[A_ADJ] = "foreign"
    spl = Trays(cfg, {**base.read, A_ADJ: other.read[A_ADJ]}, src, base.event)
    rep["O8_foreign_coprime_splice"] = int(spl.violations()["O8"].sum()) == len(xs)
    # 4. T03f off-by-one defect on a sister reading against the signed window
    c0 = cfg.sisters[-1]
    mut = Trays(cfg, {**base.read, c0: np.mod(base.read[c0] + 1, c0)}, base.source, base.event)
    vv = mut.violations()
    rep["T03f_off_by_one_defect"] = int((vv["T03f"] | vv["T05"]).sum()) == len(xs) and int(vv["T03f"].sum()) == len(xs)
    # oracle: boundary and transduction equal the source
    rep["oracle_boundary_X"] = bool((base.boundary_X() == xs).all())
    tg = [b for b in (2, 3, 4, 5, 7, 11, 13, 17, 19, 34) + tuple(cfg.a[a] for a in cfg.sisters if cfg.a[a] > 1) if cfg.readable(b)]
    rep["oracle_transduce_targets"] = tg
    rep["oracle_transduce_ok"] = all(bool((base.transduce(b) == np.mod(xs, b)).all()) for b in tg)
    return rep
