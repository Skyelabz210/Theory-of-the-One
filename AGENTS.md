
"""CRAM INSTANCE CONTRACT (Corrected, 22 Dec 2026) -- reference module.
Built section by section from Anthony Diaz's contract text. Every gate fails closed: on failure it raises
ContractViolation naming the gate, and nothing runs past it.

1  Safe Basis S6 = (2,3,5,7,11,13), M = 30,030, immutable. Only internal split: 2,730 x 11 (11-sheet foliation).
   Extension lanes ride on top. Initialization from the source's own offset (the caller passes written states).
   Primes coprime to 30,030 that the domain needs are declared as carried registers.
2  No floats, no Garner / mixed radix / DynCRT, no Fermat inverses, no stored K / epoch / rollover,
   no X += step accumulation, no lane-wrap carries, no standalone sisters.
3  Coverage gate (union of primes of gcd(M, A_i) == S6) and readability gate (h_b | R).
4  Fail-closed phase lock: overlapping sisters s = r (mod d) and pairwise s_i = s_j (mod gcd);
   coprime sisters: SameSource/event binding AND defect check D_a = 0 on (M, A = M + 1).
   Update Law: independent rows are ingested directly; sequential steps move every tray by the same map.
5  Lazy K (star anchor, overlapping sister) and transduction (fifth operator); X only at an I/O boundary.
6  Four negative controls before any data: T05, T08b, O8, T03f.
Lane 1 (time): carried here as the event/epoch tag every reading must share (Claude's reading of "hook Lane 1").
"""
from math import gcd, lcm, prod

S6 = (2, 3, 5, 7, 11, 13)
M = prod(S6)                      # 30,030
SHEET_SHELL, SHEET_ANCHOR = 2730, 11   # the one internal split
A_ADJ = M + 1                     # 30,031, adjacent star anchor for the defect check


class ContractViolation(Exception):
    pass


def _primes_of(n):
    return {p for p in S6 if n % p == 0}


class Config:
    """Section 3: configuration-time gates. sisters: overlapping or composite moduli; carried: moduli coprime
    to M that the domain needs (declared, never assumed derivable from S6)."""
    def __init__(self, sisters, carried=(), extension=()):
        for v in list(sisters) + list(carried) + list(extension):
            if not isinstance(v, int) or v < 2:
                raise ContractViolation(f"gate 1: modulus {v!r} is not an integer >= 2")
        self.sisters = tuple(sisters)
        self.carried = tuple(carried)
        self.extension = tuple(extension)
        for c in self.carried:
            if gcd(M, c) != 1:
                raise ContractViolation(f"gate 1: carried register {c} shares a factor with 30,030; declare it as a sister")
        guarded = set().union(*[_primes_of(gcd(M, a)) for a in self.sisters]) if self.sisters else set()
        if guarded != set(S6):
            raise ContractViolation(f"gate 3 coverage: sisters guard {sorted(guarded)}, missing {sorted(set(S6) - guarded)}")
        for lane in (2, 11):
            if lane not in guarded:
                raise ContractViolation(f"gate 3 coverage: lane {lane} not hooked")
        self.guarded = sorted(guarded)
        self.R = lcm(*[a // gcd(M, a) for a in self.sisters + self.carried + (A_ADJ,)])

    def readable(self, b):
        return self.R % (b // gcd(M, b)) == 0


class Reading:
    """One observation of one source: value mod modulus, with SameSource and event (Lane 1) binding."""
    __slots__ = ("mod", "val", "source", "event")
    def __init__(self, mod, val, source, event):
        self.mod, self.val, self.source, self.event = mod, val % mod, source, event


class State:
    """Section 3 state layout: primary residues, shell reading g = X mod M, sister / carried / adjacent readings.
    Never X, never K, never a counter."""
    def __init__(self, cfg, lanes, g, sis, car, adj, source, event):
        self.cfg, self.lanes, self.g, self.sis, self.car, self.adj = cfg, lanes, g, sis, car, adj
        self.source, self.event = source, event

    @classmethod
    def ingest(cls, cfg, x, source, event):
        """Boundary ingest, once, of a written state x (Update Law, independent-state datasets)."""
        if not isinstance(x, int):
            raise ContractViolation("gate 2: ingest takes an exact integer")
        lanes = {p: Reading(p, x, source, event) for p in S6 + cfg.extension}
        g = Reading(M, x, source, event)
        sis = {a: Reading(a, x, source, event) for a in cfg.sisters}
        car = {a: Reading(a, x, source, event) for a in cfg.carried}
        adj = Reading(A_ADJ, x, source, event)
        st = cls(cfg, lanes, g, sis, car, adj, source, event)
        st.admit()
        return st

    # ---- Section 4: fail-closed admission ------------------------------------------------------------
    def admit(self):
        tag = (self.source, self.event)
        every = list(self.lanes.values()) + [self.g, self.adj] + list(self.sis.values()) + list(self.car.values())
        if any((r.source, r.event) != tag for r in every):
            raise ContractViolation("gate 4 (O8): SameSource / event binding failed")
        for p in S6:                                         # primary lanes agree with the shell reading
            if self.g.val % p != self.lanes[p].val:
                raise ContractViolation(f"gate 4 (T05): lane {p} disagrees with the shell reading")
        for a, s in self.sis.items():                        # overlapping sisters: s = r (mod d)
            d = gcd(M, a)
            if (s.val - self.g.val) % d:
                raise ContractViolation(f"gate 4 (T05): sister {a} out of lock mod {d}")
        sl = list(self.sis.values())
        for i in range(len(sl)):                             # pairwise sister locks
            for j in range(i + 1, len(sl)):
                d = gcd(sl[i].mod, sl[j].mod)
                if (sl[i].val - sl[j].val) % d:
                    raise ContractViolation(f"gate 4 (T05): sisters {sl[i].mod} and {sl[j].mod} out of lock mod {d}")
        kappa = (self.g.val - self.adj.val) % M              # defect check on (M, M+1) for every carried rail
        for a, r in self.car.items():
            if (r.val - self.adj.val - A_ADJ * (kappa % a)) % a:
                raise ContractViolation(f"gate 4 (T03f): defect D_{a} != 0")
        return True

    # ---- Update Law for sequential runs: one map on every tray ---------------------------------------
    def step_add(self, v, event):
        def mv(r): return Reading(r.mod, r.val + v, r.source, event)
        st = State(self.cfg, {p: mv(r) for p, r in self.lanes.items()}, mv(self.g),
                   {a: mv(r) for a, r in self.sis.items()}, {a: mv(r) for a, r in self.car.items()},
                   mv(self.adj), self.source, event)
        st.admit()
        return st

    # ---- Section 5: lazy K and transduction ----------------------------------------------------------
    def K_star(self, A_reading, c, e):
        """Star anchor A = c*M + e: K = e*c*(r - s) mod A (exact for 0 <= X < M*A)."""
        A = A_reading.mod
        if A != c * M + e or e not in (1, -1):
            raise ContractViolation("gate 5: not a star anchor c*M + e")
        return (e * c * (self.g.val - A_reading.val)) % A

    def K_overlap(self, a_mod):
        """Sister or carried register (d = 1 is the coprime case): K mod a = ((s - r)/d) * (M/d)^-1 mod a."""
        s = self.sis[a_mod] if a_mod in self.sis else self.car[a_mod]; d = gcd(M, a_mod); a = a_mod // d
        if a == 1:
            return 0, 1
        return (((s.val - self.g.val) // d) * pow(M // d, -1, a)) % a, a

    def transduce(self, b):
        """Fifth operator: X mod b from the shell view and a winding class from a sister, X never formed."""
        h = b // gcd(M, b)
        if h == 1:
            return self.g.val % b
        for a_mod in list(self.sis) + list(self.car):     # one reading whose reduced modulus covers h
            q, a = self.K_overlap(a_mod)
            if a % h == 0:
                return ((self.g.val % b) + (M % b) * (q % b)) % b
        raise ContractViolation(f"gate 3 readability: no sister resolves target {b} (h = {h})")

    def sheet11(self):
        """The one internal split: 2,730 x 11. k = 6*((x mod 11) - (x mod 2730)) mod 11."""
        return (pow(SHEET_SHELL, -1, SHEET_ANCHOR) * (self.lanes[11].val - self.g.val % SHEET_SHELL)) % SHEET_ANCHOR

    def boundary_X(self):
        """I/O boundary only: X = g + M*K, K from the adjacent anchor (window [0, M*(M+1)))."""
        return self.g.val + M * self.K_star(self.adj, 1, 1)


# ---- Section 6: mandatory negative controls ---------------------------------------------------------
def run_controls(cfg):
    """All four controls plus the 30,030-tuple and oracle checks. Raises on any failure; returns a report."""
    rep = {}
    if len({tuple(x % p for p in S6) for x in range(M)}) != M:
        raise ContractViolation("control: primary tuples not distinct")
    rep["distinct primary tuples"] = M
    base = State.ingest(cfg, 12345, "ctl", 0)
    # T05: incompatible pair
    a = next(a for a in cfg.sisters if gcd(M, a) > 1)
    bad = State(cfg, base.lanes, base.g, {**base.sis, a: Reading(a, base.sis[a].val + 1, "ctl", 0)},
                base.car, base.adj, "ctl", 0)
    try: bad.admit(); raise RuntimeError
    except ContractViolation: rep["T05 incompatible pair refused"] = True
    except RuntimeError: raise ContractViolation("control T05 failed: mismatched sister admitted")
    # T08b: single-tray step mutant: every tray steps +1 by the Update Law except sister a, which stays put
    moved = base.step_add(1, 0)
    lone = State(cfg, moved.lanes, moved.g, {**moved.sis, a: base.sis[a]}, moved.car, moved.adj, "ctl", 0)
    try: lone.admit(); raise RuntimeError
    except ContractViolation: rep["T08b single-tray step refused"] = True
    except RuntimeError: raise ContractViolation("control T08b failed")
    if cfg.carried:
        c = cfg.carried[0]
        # O8: foreign-source splice on a coprime sister
        other = State.ingest(cfg, 54321, "foreign", 0)
        spl = State(cfg, base.lanes, base.g, base.sis, {**base.car, c: other.car[c]}, base.adj, "ctl", 0)
        try: spl.admit(); raise RuntimeError
        except ContractViolation: rep["O8 foreign splice refused"] = True
        except RuntimeError: raise ContractViolation("control O8 failed")
        # T03f: off-by-one defect mutant (same source, so only the defect check can catch it)
        caught = 0; total = 0
        for x in range(0, 200000, 97):
            st = State.ingest(cfg, x, "ctl", 0)
            mut = State(cfg, st.lanes, st.g, st.sis, {**st.car, c: Reading(c, st.car[c].val + 1, "ctl", 0)}, st.adj, "ctl", 0)
            total += 1
            try: mut.admit()
            except ContractViolation: caught += 1
        if caught != total:
            raise ContractViolation(f"control T03f failed: {total - caught} of {total} mutants admitted")
        rep["T03f off-by-one caught"] = f"{caught}/{total}"
    # oracle check of transduction and boundary read (verification only)
    for x in range(0, 30000, 7):
        st = State.ingest(cfg, x, "ctl", 1)
        for b in (23, 37, 89, 178, 260, 11960):
            if cfg.readable(b) and st.transduce(b) != x % b:
                raise ContractViolation(f"control: transduction to {b} disagrees with the oracle at {x}")
        if st.boundary_X() != x:
            raise ContractViolation("control: boundary read disagrees with the oracle")
    rep["oracle (transduction, boundary read)"] = "agree"
    return rep
