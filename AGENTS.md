
"""CRAM INSTANCE CONTRACT (Corrected, 22 Dec 2026) -- reference module.
Built section by section from Anthony Diaz's contract text. Every gate fails closed: on failure it raises
ContractViolation naming the gate, and nothing runs past it.

1  Safe Basis S6 = (2,3,5,7,11,13), M = 30,030, immutable. Only internal split: 2,730 x 11 (11-sheet foliation).
   Extension lanes ride on top. Initialization from the source's own offset (the caller passes written states).
   Primes coprime to 30,030 that the domain needs are declared as sisters like any other: d = gcd(M, A) = 1.
   Nothing is carried. Their K is derived at the read.
2  No floats, no Garner / mixed radix / DynCRT, no Fermat inverses, no stored K / epoch / rollover,
   no X += step accumulation, no lane-wrap carries, no standalone sisters.
3  Coverage gate (union of primes of gcd(M, A_i) == S6) and readability gate (h_b | A_i/d_i for one sister, no join).
4  Fail-closed phase lock: overlapping sisters s = r (mod d) and pairwise s_i = s_j (mod gcd), extension lanes included;
   SameSource/event binding AND defect check D_a = 0 on the star pair (P, A = P + 1) for every sister, extension lane and P - 1.
   Its other orientation, P - 1, is the witness: a wrong reading at P + 1 always shows there, whatever the sisters are.
   The star pair is (M, M + 1) and lifts itself to P_t = P_(t-1)*A_(t-1), A_t = P_t + 1 before X can pass it.
   Update Law: independent rows are ingested directly; sequential steps move every tray by the same map.
5  Lazy K (star anchor, overlapping sister) and transduction (fifth operator); signed X only at an I/O boundary.
6  Four negative controls before any data, on every configuration: T05, T08b, O8, T03f.
Lane 1 (time): carried here as the event/epoch tag every reading must share (Claude's reading of "hook Lane 1").
"""
from math import gcd, lcm, prod

S6 = (2, 3, 5, 7, 11, 13)
M = prod(S6)                      # 30,030
SHEET_SHELL, SHEET_ANCHOR = 2730, 11   # the one internal split
A_ADJ = M + 1                     # 30,031, adjacent star anchor for the defect check
A_LOW = M - 1                     # 30,029, the opposite star orientation, its witness


class ContractViolation(Exception):
    pass


def _primes_of(n):
    return {p for p in S6 if n % p == 0}


class Config:
    """Section 3: configuration-time gates. sisters: any moduli the domain needs, sharing lanes with M or not
    (declared, never assumed derivable from S6). A sister with gcd(M, a) = 1 guards no lane; the defect check covers it."""
    def __init__(self, sisters, extension=()):
        for v in list(sisters) + list(extension):
            if not isinstance(v, int) or v < 2:
                raise ContractViolation(f"gate 1: modulus {v!r} is not an integer >= 2")
        self.sisters = tuple(sisters)
        self.extension = tuple(extension)
        guarded = set().union(*[_primes_of(gcd(M, a)) for a in self.sisters]) if self.sisters else set()
        if guarded != set(S6):
            raise ContractViolation(f"gate 3 coverage: sisters guard {sorted(guarded)}, missing {sorted(set(S6) - guarded)}")
        for lane in (2, 11):
            if lane not in guarded:
                raise ContractViolation(f"gate 3 coverage: lane {lane} not hooked")
        self.guarded = sorted(guarded)
        # What all readings resolve together. A target is read through one of them (covering), never by joining classes.
        self.R = lcm(*[a // gcd(M, a) for a in self.sisters + self.extension + (A_ADJ, A_LOW)])

    def covering(self, b):
        """The one reading whose own reduced modulus covers h_b = b / gcd(M, b), or None. No joining of two K classes (A2)."""
        h = b // gcd(M, b)
        return next((a for a in self.sisters + self.extension + (A_ADJ, A_LOW) if (a // gcd(M, a)) % h == 0), None)

    def readable(self, b):
        return self.covering(b) is not None


def sister_for(b):
    """The smallest sister that reads target b by itself: h_b, times each S6 prime that divides h_b."""
    h = b // gcd(M, b)
    return h * prod(_primes_of(h))


class Reading:
    """One observation of one source: value mod modulus, with SameSource and event (Lane 1) binding."""
    __slots__ = ("mod", "val", "source", "event")
    def __init__(self, mod, val, source, event):
        self.mod, self.val, self.source, self.event = mod, val % mod, source, event


def _signed(c, n):
    """The signed member of a class mod n: c up to n/2, c - n above it."""
    return c if 2 * c < n else c - n


def _inside(k, P):
    """True while a winding k over shell P is read exactly by the star pair (P, P + 1), either sign."""
    return -P // 2 < k < P // 2


class State:
    """Section 3 state layout: primary residues, shell reading g = X mod M, sister / adjacent readings and, once X
    needs it, the readings on the lifted star (P, P + 1, P - 1). Never X, never K, never a counter."""
    def __init__(self, cfg, lanes, g, sis, adj, low, source, event, star=()):
        self.cfg, self.lanes, self.g, self.sis, self.adj, self.low = cfg, lanes, g, sis, adj, low
        self.source, self.event, self.star = source, event, star

    @classmethod
    def ingest(cls, cfg, x, source, event):
        """Boundary ingest, once, of a written signed state x (Update Law, independent-state datasets)."""
        if not isinstance(x, int):
            raise ContractViolation("gate 2: ingest takes an exact integer")
        lanes = {p: Reading(p, x, source, event) for p in S6 + cfg.extension}
        g = Reading(M, x, source, event)
        sis = {a: Reading(a, x, source, event) for a in cfg.sisters}
        adj, low = Reading(A_ADJ, x, source, event), Reading(A_LOW, x, source, event)
        P = M
        while not _inside(x // P, P):                        # bind the rung that holds x
            P *= P + 1
        star = () if P == M else tuple(Reading(n, x, source, event) for n in (P, P + 1, P - 1))
        st = cls(cfg, lanes, g, sis, adj, low, source, event, star)
        st.admit()
        return st

    def but(self, **kw):
        """A copy with the named readings replaced (used by the update law and the controls)."""
        f = dict(cfg=self.cfg, lanes=self.lanes, g=self.g, sis=self.sis, adj=self.adj, low=self.low,
                 source=self.source, event=self.event, star=self.star)
        f.update(kw)
        return State(**f)

    def pair(self):
        """The active star pair: readings mod P and mod P + 1."""
        return self.star[:2] or (self.g, self.adj)

    # ---- Section 4: fail-closed admission ------------------------------------------------------------
    def admit(self):
        tag = (self.source, self.event)
        every = list(self.lanes.values()) + [self.g, self.adj, self.low] + list(self.sis.values()) + list(self.star)
        if any((r.source, r.event) != tag for r in every):
            raise ContractViolation("gate 4 (O8): SameSource / event binding failed")
        for p in S6:                                         # primary lanes agree with the shell reading
            if self.g.val % p != self.lanes[p].val:
                raise ContractViolation(f"gate 4 (T05): lane {p} disagrees with the shell reading")
        views = list(self.sis.values()) + [self.lanes[p] for p in self.cfg.extension] + [self.low, *self.star[2:]]
        for s in views:                                      # overlapping sisters: s = r (mod d)
            d = gcd(M, s.mod)
            if (s.val - self.g.val) % d:
                raise ContractViolation(f"gate 4 (T05): sister {s.mod} out of lock mod {d}")
        for i in range(len(views)):                          # pairwise locks, extension lanes included
            for j in range(i + 1, len(views)):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    raise ContractViolation(f"gate 4 (T05): sisters {views[i].mod} and {views[j].mod} out of lock mod {d}")
        for r in (self.g, self.adj) if self.star else ():    # a lifted pair stays locked to (M, M + 1)
            if self.star[0].val % r.mod != r.val:
                raise ContractViolation(f"gate 4 (T05): lifted shell out of lock mod {r.mod}")
        G, A = self.pair()                                   # defect check on (P, P + 1), signed
        kappa = _signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                raise ContractViolation(f"gate 4 (T03f): defect D_{r.mod} != 0")
        return True

    # ---- Update Law for sequential runs: one map on every tray ---------------------------------------
    def step_add(self, v, event):
        st = self
        while not _inside(st.K_signed() + (st.pair()[0].val + v) // st.pair()[0].mod, st.pair()[0].mod):
            st = st._lifted()                                # the pair lifts itself before the step
        def mv(r): return Reading(r.mod, r.val + v, r.source, event)
        st = st.but(lanes={p: mv(r) for p, r in st.lanes.items()}, g=mv(st.g), adj=mv(st.adj), low=mv(st.low),
                    sis={a: mv(r) for a, r in st.sis.items()}, event=event, star=tuple(mv(r) for r in st.star))
        st.admit()
        return st

    def _lifted(self):
        """The next star, P' = P*(P + 1) with P' + 1 and P' - 1, each read by transduction from the active pair."""
        G, A = self.pair()
        k = self.K_signed()
        def read(b): return Reading(b, (G.val % b) + (G.mod % b) * (k % b), self.source, self.event)
        P = G.mod * A.mod
        return self.but(star=(read(P), read(P + 1), read(P - 1)))

    # ---- Section 5: lazy K and transduction ----------------------------------------------------------
    def K_star(self, A_reading, c, e):
        """Star anchor A = c*M + e: K = e*c*(r - s) mod A."""
        A = A_reading.mod
        if A != c * M + e or e not in (1, -1):
            raise ContractViolation("gate 5: not a star anchor c*M + e")
        return (e * c * (self.g.val - A_reading.val)) % A

    def K_signed(self):
        """Signed K over the active star pair: (g - s) mod (P + 1), one subtraction, read as the signed class."""
        G, A = self.pair()
        return _signed((G.val - A.val) % A.mod, A.mod)

    def K_overlap(self, a_mod):
        """Any sister (d = 1 is the coprime case): K mod a = ((s - r)/d) * (M/d)^-1 mod a."""
        s = next(r for r in (*self.sis.values(), *self.lanes.values(), self.adj, self.low) if r.mod == a_mod)
        d = gcd(M, a_mod); a = a_mod // d
        if a == 1:
            return 0, 1
        return (((s.val - self.g.val) // d) * pow(M // d, -1, a)) % a, a

    def transduce(self, b):
        """Fifth operator: X mod b from the shell view and a winding class from one sister, X never formed."""
        if b // gcd(M, b) == 1:
            return self.g.val % b
        a_mod = self.cfg.covering(b)
        if a_mod is None:
            raise ContractViolation(f"gate 3 readability: no single sister resolves target {b} (h = {b // gcd(M, b)}); "
                                    f"declare a sister at {sister_for(b)}")
        q, _ = self.K_overlap(a_mod)
        return ((self.g.val % b) + (M % b) * (q % b)) % b

    def sheet11(self):
        """The one internal split: 2,730 x 11. k = 6*((x mod 11) - (x mod 2730)) mod 11."""
        return (pow(SHEET_SHELL, -1, SHEET_ANCHOR) * (self.lanes[11].val - self.g.val % SHEET_SHELL)) % SHEET_ANCHOR

    def boundary_X(self):
        """I/O boundary only: signed X = g + P*K, K from the active star pair, which lifts itself."""
        G, _ = self.pair()
        return G.val + G.mod * self.K_signed()


# ---- Section 6: mandatory negative controls ---------------------------------------------------------
def _refused_by(st, gate):
    """True only when admission refuses, and refuses at the gate under test."""
    try:
        st.admit()
    except ContractViolation as v:
        return gate in str(v)
    return False


def _plus(r, n=1):
    return Reading(r.mod, r.val + n, r.source, r.event)


def run_controls(cfg):
    """All four controls plus the 30,030-tuple and oracle checks. Raises on any failure; returns a report."""
    rep = {}
    if len({tuple(x % p for p in S6) for x in range(M)}) != M:
        raise ContractViolation("control: primary tuples not distinct")
    rep["distinct primary tuples"] = M
    base = State.ingest(cfg, 12345, "ctl", 0)
    # T05: incompatible pair
    a = next(a for a in cfg.sisters if gcd(M, a) > 1)
    if not _refused_by(base.but(sis={**base.sis, a: _plus(base.sis[a])}), "(T05)"):
        raise ContractViolation("control T05 failed: mismatched sister admitted")
    rep["T05 incompatible pair refused"] = True
    # T08b: single-tray step mutant: every tray steps +1 by the Update Law except sister a, which stays put
    moved = base.step_add(1, 0)
    if not _refused_by(moved.but(sis={**moved.sis, a: base.sis[a]}), "(T05)"):
        raise ContractViolation("control T08b failed")
    rep["T08b single-tray step refused"] = True
    # O8: foreign-source splice on every d = 1 reading. 30,031 and 30,029 are always among them.
    other = State.ingest(cfg, 54321, "foreign", 0)
    coprime = [c for c in cfg.sisters if gcd(M, c) == 1]
    lanes = [p for p in cfg.extension if gcd(M, p) == 1]
    spliced = [base.but(adj=other.adj), base.but(low=other.low)] + [base.but(sis={**base.sis, c: other.sis[c]}) for c in coprime] \
        + [base.but(lanes={**base.lanes, p: other.lanes[p]}) for p in lanes]
    if not all(_refused_by(st, "(O8)") for st in spliced):
        raise ContractViolation("control O8 failed")
    rep["O8 foreign splice refused"] = True
    # T03f: off-by-one defect mutant on every d = 1 reading (same source, so only the defect check can catch it)
    caught = total = 0
    for x in [*range(-100000, 100000, 97), *(s * 10 ** n for n in range(9, 60, 3) for s in (1, -1))]:   # past the first lift too
        st = State.ingest(cfg, x, "ctl", 0)
        muts = [st.but(adj=_plus(st.adj)), st.but(low=_plus(st.low))] + [st.but(sis={**st.sis, c: _plus(st.sis[c])}) for c in coprime] \
            + [st.but(lanes={**st.lanes, p: _plus(st.lanes[p])}) for p in lanes]
        muts += [st.but(star=st.star[:i] + (_plus(st.star[i]),) + st.star[i + 1:]) for i in range(len(st.star))]
        total += len(muts)
        caught += sum(_refused_by(m, "gate 4 (T0") for m in muts)
    if caught != total:
        raise ContractViolation(f"control T03f failed: {total - caught} of {total} mutants admitted")
    rep["T03f off-by-one caught"] = f"{caught}/{total}"
    # oracle check of transduction and boundary read (verification only), both signs, across the first lift
    step = 2 * M * (M + 1) // 2000
    for x in [*range(-15000, 15000, 7), *range(-M * (M + 1), M * (M + 1), step)]:
        st = State.ingest(cfg, x, "ctl", 1)
        for b in (23, 37, 89, 178, 260, 11960):
            if cfg.readable(b) and st.transduce(b) != x % b:
                raise ContractViolation(f"control: transduction to {b} disagrees with the oracle at {x}")
        if st.boundary_X() != x:
            raise ContractViolation("control: boundary read disagrees with the oracle")
    rep["oracle (transduction, boundary read)"] = "agree"
    return rep
