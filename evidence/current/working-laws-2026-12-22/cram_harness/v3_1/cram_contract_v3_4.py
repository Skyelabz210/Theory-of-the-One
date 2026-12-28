"""[v3.4 PATCH NOTES, built from v3.3 by make_v3_4.py (Claude, 28 Dec 2026):
 (1) step_add() lifts the tower itself, to the next rung (P, P + 1), before a step passes the top rung; v3.3 refused that step.
 (2) Config stores the moduli before checking them, so sisters, carried rails and lanes given as generators are kept.]
[v3.3 PATCH NOTES, built from v3.2 by make_v3_3.py on the owner's 22 Dec 2026 instruction:
 (1) signed sources are native: T03f/T09 test one COMMON rung winding E in {0,-1}, so X in [-W, W) is admitted as written
     (W = M*A_ADJ or the tower top). E is read lazily from the sisters, never stored. Config(signed=False) pins E = 0.
 (2) transduce() and boundary_X() call admit() first: contradicting readings fail closed instead of returning a wrong value.
 (3) boundary_X() returns the authentic signed integer.  (4) transduce() also uses tower-rung readings, matching readable().
 (5) run_controls derives its targets from cfg.R (no preset list, never vacuous), samples both signs, tests every d=1 rail.]
[v3.2 PATCH NOTES, scratch copy of the owner's v3.1: admit() now collects EVERY violated gate via violations(); first-gate
message text is unchanged. run_controls asserts each control's expected gate TAG is among the fired gates (it no longer accepts
any ContractViolation). __main__ prints the real file name. All other code is byte-identical to v3.1.]
CRAM INSTANCE CONTRACT v3 (Full Kernel: Contract + 12-Op Dispatcher + B8 Healer, 22 Dec 2026)
Fail-closed runtime enforcement of the CRAM Instance Contract:
- Safe Basis S6 = (2, 3, 5, 7, 11, 13), M = 30,030 (immutable; only internal split 2,730 x 11)
- Optional extension lanes (e.g. B8 = S6 + (17, 19)) verified in admit() + live T10/T10d healing
- Carried registers coprime to M (e.g. 23, 37, 89) explicitly declared
- Fail-closed phase lock: T05 (overlapping), O8 (SameSource/event on all sisters & A_ADJ),
  T03f (defect D_a = 0 across both sisters and carried rails, even when carried=())
- Multi-sister CRT transduction (Fifth Operator) matching Config.readable(b)
- Tower rungs (A_t = P_t + 1) for unbounded window scaling without epoch counters
- 12-Operator Heterogeneous Dispatcher (A, S, M, D, Q, N, I, _, R, X, Y, C) with typed
  Ok / Undefined(passthrough) results and EmissionLedger receipts
- Static AST compliance gate (A1 zero-float / banned-pattern check)
"""
import ast
from math import gcd, lcm, prod

S6 = (2, 3, 5, 7, 11, 13)
B5 = (3, 5, 7, 11, 13)
B8 = (2, 3, 5, 7, 11, 13, 17, 19)
M = prod(S6)                         # 30,030
SHEET_SHELL, SHEET_ANCHOR = 2730, 11 # only internal split of M
A_ADJ = M + 1                        # 30,031, adjacent star anchor

# Precomputed S6 CRT basis weights for single-step boundary read (no chained combines)
_S6_CRT_WEIGHTS = {p: (M // p) * pow(M // p, -1, p) for p in S6}

ALPHABET_12 = ("A", "S", "M", "D", "Q", "N", "I", "_", "R", "X", "Y", "C")
RING_CORE_OPS = ("A", "S", "M", "Q", "N", "_")
UNIT_INV_OPS = ("D", "I")
BRANCH_OPS = ("R",)
REPRESENTATIVE_OPS = ("X", "Y", "C")
UNARY_OPS = ("Q", "N", "I", "_", "R", "C")
BINARY_OPS = ("A", "S", "M", "D", "X", "Y")


class ContractViolation(Exception):
    pass


def _is_prime(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def _primes_of_s6(n):
    return {p for p in S6 if n % p == 0}


def check_static_compliance(source_code):
    """Static AST gate: rejects float literals, float() calls, and banned RNS/Fermat patterns."""
    tree = ast.parse(source_code)
    banned_names = {"float", "garner", "mixed_radix", "dyncrt", "fermat_inv"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and type(node.value).__name__ == "float":
            raise ContractViolation(f"static gate (A1): float literal {node.value!r} forbidden")
        if isinstance(node, ast.Name) and node.id.lower() in banned_names:
            raise ContractViolation(f"static gate: banned identifier {node.id!r} detected")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "pow" and len(node.args) == 3:
                exp = node.args[1]
                if (
                    isinstance(exp, ast.BinOp)
                    and isinstance(exp.op, ast.Sub)
                    and isinstance(exp.right, ast.Constant)
                    and exp.right.value == 2
                ):
                    raise ContractViolation("static gate (F02): Fermat inverse pow(x, m-2, m) forbidden")
    return True


class Config:
    """Configuration-time coverage and readability gates (Section 3)."""

    def __init__(self, sisters, carried=(), extension=(), tower_rungs=0, signed=True):
        self.sisters = tuple(sisters)       # stored before the check, so a generator is read once
        self.carried = tuple(carried)
        self.extension = tuple(extension)

        for v in self.sisters + self.carried + self.extension:
            if not isinstance(v, int) or isinstance(v, bool) or v < 2:
                raise ContractViolation(f"gate 1: modulus {v!r} is not an integer >= 2")

        for p in self.extension:
            if not _is_prime(p) or p in S6:
                raise ContractViolation(f"gate 1: extension lane {p} must be a prime outside S6")
        if len(set(self.extension)) != len(self.extension):
            raise ContractViolation("gate 1: duplicate extension lanes")

        for c in self.carried:
            if gcd(M, c) != 1:
                raise ContractViolation(
                    f"gate 1: carried register {c} shares a factor with 30,030; declare it as a sister"
                )

        guarded = set().union(*[_primes_of_s6(gcd(M, a)) for a in self.sisters]) if self.sisters else set()
        if guarded != set(S6):
            raise ContractViolation(
                f"gate 3 coverage: sisters guard {sorted(guarded)}, missing {sorted(set(S6) - guarded)}"
            )
        for hook in (2, 11):
            if hook not in guarded:
                raise ContractViolation(f"gate 3 coverage: hook lane {hook} not guarded")

        self.guarded = sorted(guarded)

        if not isinstance(tower_rungs, int) or isinstance(tower_rungs, bool) or tower_rungs < 0:
            raise ContractViolation("gate 1: tower_rungs must be a non-negative integer")
        rungs = []
        p_cur = M
        for _ in range(tower_rungs):
            a_t = p_cur + 1
            rungs.append((p_cur, a_t))
            p_cur = p_cur * a_t
        self.tower = tuple(rungs)
        self.window_limit = p_cur if self.tower else M * A_ADJ

        all_k_moduli = [a // gcd(M, a) for a in self.sisters + self.carried + (A_ADJ,)]
        for _, a_t in self.tower:
            all_k_moduli.append(a_t)
        self.R = lcm(*all_k_moduli)
        self.k_moduli = tuple(sorted({a for a in all_k_moduli if a > 1}))
        self.signed = bool(signed)
        self.windings = (0, -1) if self.signed else (0,)
        # the sisters can tell E = 0 from E = -1 iff some reading modulus does not divide the window W
        self.sign_resolvable = (not self.signed) or any(
            self.window_limit % m for m in self.sisters + self.carried + self.extension)

    def readable(self, b):
        if not isinstance(b, int) or isinstance(b, bool) or b < 2:
            return False
        return self.R % (b // gcd(M, b)) == 0


class Reading:
    """One observation of one source: value mod modulus, with SameSource and event (Lane 1) binding."""
    __slots__ = ("mod", "val", "source", "event")

    def __init__(self, mod, val, source, event):
        if not isinstance(val, int) or isinstance(val, bool):
            raise ContractViolation(f"gate 2 (A1): non-integer value {val!r}")
        self.mod = mod
        self.val = val % mod
        self.source = source
        self.event = event


class EmissionLedger:
    """Records operation classifications: LaneLocal, EliminationFirst, Materialization,
    Undefined(passthrough), RepresentativeLoss."""

    def __init__(self):
        self.entries = []

    def record(self, kind, detail):
        self.entries.append((kind, detail))


class OpResult:
    """Typed result for 12-operator lane execution (never returns bare residue on undefined)."""
    __slots__ = ("status", "val", "op", "lane", "branch_bit")

    def __init__(self, status, val, op, lane, branch_bit=None):
        self.status = status  # "Ok" or "Undefined(passthrough)"
        self.val = val
        self.op = op
        self.lane = lane
        self.branch_bit = branch_bit

    @property
    def ok(self):
        return self.status == "Ok"

    def __repr__(self):
        return f"OpResult({self.status}, val={self.val}, op={self.op!r}, lane={self.lane})"


def _mod_sqrt_prime(a, p, branch_bit=0):
    """Exact modular square root on prime p; returns None if a is a non-residue."""
    a %= p
    if a == 0:
        return 0
    if p == 2:
        return a
    roots = [x for x in range(1, p) if (x * x) % p == a]
    if not roots:
        return None
    return roots[branch_bit % len(roots)]


def dispatch_lane(op, p, a, b=0, branch_bit=0, ledger=None):
    """Executes one of the 12 CRAM operators on prime lane p with exact integer arithmetic."""
    if op not in ALPHABET_12:
        raise ContractViolation(f"operator {op!r} not in 12-letter CRAM alphabet")
    a = a % p
    b = b % p

    if op == "A":
        res = OpResult("Ok", (a + b) % p, op, p)
    elif op == "S":
        res = OpResult("Ok", (a - b) % p, op, p)
    elif op == "M":
        res = OpResult("Ok", (a * b) % p, op, p)
    elif op == "Q":
        res = OpResult("Ok", (a * a) % p, op, p)
    elif op == "N":
        res = OpResult("Ok", (p - a) % p, op, p)
    elif op == "_":
        res = OpResult("Ok", a, op, p)
    elif op == "D":
        if gcd(b, p) != 1:
            res = OpResult("Undefined(passthrough)", a, op, p)
        else:
            res = OpResult("Ok", (a * pow(b, -1, p)) % p, op, p)
    elif op == "I":
        if gcd(a, p) != 1:
            res = OpResult("Undefined(passthrough)", 0, op, p)
        else:
            res = OpResult("Ok", pow(a, -1, p), op, p)
    elif op == "R":
        root = _mod_sqrt_prime(a, p, branch_bit=branch_bit)
        if root is None:
            res = OpResult("Undefined(passthrough)", a, op, p)
        else:
            res = OpResult("Ok", root, op, p, branch_bit=branch_bit % 2)
    elif op == "X":
        res = OpResult("Ok", a if a >= b else b, op, p)
    elif op == "Y":
        res = OpResult("Ok", a if a <= b else b, op, p)
    elif op == "C":
        res = OpResult("Ok", 1 if 2 * a >= p else 0, op, p)

    if ledger is not None:
        if not res.ok:
            ledger.record("Undefined(passthrough)", f"op={op} p={p} val={res.val}")
        elif op in REPRESENTATIVE_OPS:
            ledger.record("RepresentativeLoss", f"op={op} p={p} val={res.val}")
        else:
            ledger.record("LaneLocal", f"op={op} p={p} val={res.val}")
    return res


class HeterogeneousDispatcher:
    """Executes a per-lane 12-letter schema over B5 (lane 2 parked '_') or S6."""

    def __init__(self, schema, lanes=B5):
        if isinstance(schema, str):
            if len(schema) != len(lanes):
                raise ContractViolation(f"schema length {len(schema)} != lane count {len(lanes)}")
            self.schema = dict(zip(lanes, schema))
        elif isinstance(schema, dict):
            self.schema = dict(schema)
        else:
            raise ContractViolation("schema must be a string or dict")
        for p, op in self.schema.items():
            if op not in ALPHABET_12:
                raise ContractViolation(f"unknown operator {op!r} on lane {p}")

    def apply(self, state_a, state_b=None, branch_bits=None):
        """Applies the heterogeneous schema across lanes, returning {p: OpResult}."""
        branch_bits = branch_bits or {}
        results = {}
        for p in S6:
            op = self.schema.get(p, "_")
            a_val = state_a.lanes[p].val
            b_val = state_b.lanes[p].val if state_b is not None else 0
            b_bit = branch_bits.get(p, 0)
            results[p] = dispatch_lane(op, p, a_val, b_val, branch_bit=b_bit, ledger=state_a.ledger)
        return results


def crt_s6_read(lane_vals):
    """Single-step boundary read of the 6-lane S6 tuple (no chained combines)."""
    return sum(lane_vals[p] * _S6_CRT_WEIGHTS[p] for p in S6) % M


def heal_b8(lanes_dict, mode="correct", ledger=None):
    """Lanewise-hypothesis B8 ({2,3,5,7,11,13,17,19}) fault detector/healer (T10, T10u, T10d).
    - mode='detect': returns ('CLEAN', r, None) or ('DETECTED_NOT_CORRECTED', None, None).
    - mode='correct': evaluates all 70 hypotheses (1 no-fault + 69 single-lane) independently
      in parallel without chained combines.
    """
    for p in B8:
        if p not in lanes_dict:
            raise ContractViolation(f"B8 healer requires lane {p}")
    vals = {p: lanes_dict[p].val if isinstance(lanes_dict[p], Reading) else lanes_dict[p] % p for p in B8}

    r0 = crt_s6_read(vals)
    no_fault_valid = (r0 % 17 == vals[17]) and (r0 % 19 == vals[19])

    if mode == "detect":
        if no_fault_valid:
            if ledger is not None:
                ledger.record("Materialization", "heal_b8 detect=CLEAN")
            return "CLEAN", r0, None
        if ledger is not None:
            ledger.record("LaneLocal", "heal_b8 detect=FAULT_DETECTED")
        return "DETECTED_NOT_CORRECTED", None, None

    if mode != "correct":
        raise ContractViolation(f"unknown B8 heal mode {mode!r}")

    valid_hypotheses = []
    if no_fault_valid:
        valid_hypotheses.append(("CLEAN", r0, None))

    # 69 independent single-lane hypotheses (no chained combines)
    for p in B8:
        orig = vals[p]
        for delta in range(1, p):
            cand = dict(vals)
            cand[p] = (orig - delta) % p
            r_cand = crt_s6_read(cand)
            if (r_cand % 17 == cand[17]) and (r_cand % 19 == cand[19]):
                valid_hypotheses.append(("CORRECTED", r_cand, (p, delta)))

    if len(valid_hypotheses) == 1:
        status, r_out, fix = valid_hypotheses[0]
        if ledger is not None:
            ledger.record("Materialization", f"heal_b8 {status} fix={fix}")
        return status, r_out, fix

    return "DETECTED_NOT_CORRECTED", None, None


class State:
    """Primary S6 residues, shell view g, extension lanes, sisters, carried rails, adjacent/tower anchors.
    Never stores X, K, epoch, or rollover counters."""

    def __init__(self, cfg, lanes, g, sis, car, adj, tower_readings, source, event, ledger=None):
        self.cfg = cfg
        self.lanes = lanes
        self.g = g
        self.sis = sis
        self.car = car
        self.adj = adj
        self.tower_readings = tower_readings
        self.source = source
        self.event = event
        self.ledger = ledger if ledger is not None else EmissionLedger()

    @classmethod
    def ingest(cls, cfg, x, source, event):
        if not isinstance(x, int) or isinstance(x, bool):
            raise ContractViolation("gate 2 (A1): ingest takes an exact integer")
        lanes = {p: Reading(p, x, source, event) for p in S6 + cfg.extension}
        g = Reading(M, x, source, event)
        sis = {a: Reading(a, x, source, event) for a in cfg.sisters}
        car = {a: Reading(a, x, source, event) for a in cfg.carried}
        adj = Reading(A_ADJ, x, source, event)
        twr = {a_t: Reading(a_t, x, source, event) for _, a_t in cfg.tower}
        ledger = EmissionLedger()
        ledger.record("LaneLocal", f"ingest event={event}")
        st = cls(cfg, lanes, g, sis, car, adj, twr, source, event, ledger)
        st.admit()
        return st

    def _tower_value(self):
        cur_r = self.g.val
        cur_p = M
        for _, a_t in self.cfg.tower:
            s_t = self.tower_readings[a_t].val
            k_t = (cur_r - s_t) % a_t
            cur_r = cur_r + cur_p * k_t
            cur_p = cur_p * a_t
        return cur_r

    def violations(self):
        """Every violated gate, no early exit: list of (tag, message). Same checks and order as v3.1."""
        v = []
        tag = (self.source, self.event)
        every = (
            list(self.lanes.values())
            + [self.g, self.adj]
            + list(self.sis.values())
            + list(self.car.values())
            + list(self.tower_readings.values())
        )
        if any((r.source, r.event) != tag for r in every):
            v.append(("O8", "gate 4 (O8): SameSource / event (Lane 1) binding failed"))

        for p in S6:
            if self.g.val % p != self.lanes[p].val:
                v.append(("T05", f"gate 4 (T05): lane {p} disagrees with shell reading"))

        for a, s in self.sis.items():
            d = gcd(M, a)
            if (s.val - self.g.val) % d:
                v.append(("T05", f"gate 4 (T05): sister {a} out of lock mod {d}"))

        sl = list(self.sis.values())
        for i in range(len(sl)):
            for j in range(i + 1, len(sl)):
                d = gcd(sl[i].mod, sl[j].mod)
                if (sl[i].val - sl[j].val) % d:
                    v.append(("T05", f"gate 4 (T05): sisters {sl[i].mod} and {sl[j].mod} out of lock mod {d}"))

        if self.cfg.tower and self._tower_value() % A_ADJ != self.adj.val:
            v.append(("Tower", "gate 4 (Tower): tower rungs disagree with adjacent anchor"))

        fits = self._winding_misfits()
        if all(fits.values()):              # no common E fits every reading: name the misfits of the best E
            e_best = min(fits, key=lambda e: (len(fits[e]), -e))
            for tag, m in fits[e_best]:
                what = f"extension lane {m} fault detected" if tag == "T09" else f"defect D_{m} != 0"
                v.append((tag, f"gate 4 ({tag}): {what} (no common winding E in {self.cfg.windings})"))
        return v

    def _rung_residue(self, m):
        """Residue mod m of the rung representative in [0, W): r_A + A*kappa_full (never inverts A mod m)."""
        if self.cfg.tower:
            return self._tower_value() % m
        kappa = (self.g.val - self.adj.val) % M
        return (self.adj.val + A_ADJ * (kappa % m)) % m

    def _winding_misfits(self):
        """{E: [(tag, modulus), ...]} readings that contradict X = rung + E*W. An empty list means E fits every reading."""
        w = self.cfg.window_limit
        reads = [("T09", p, self.lanes[p].val) for p in self.cfg.extension]
        reads += [("T03f", a, r.val) for a, r in list(self.sis.items()) + list(self.car.items())]
        base = [(tag, m, val, self._rung_residue(m), w % m) for tag, m, val in reads]
        return {e: [(tag, m) for tag, m, val, r0, wm in base if (val - r0 - e * wm) % m] for e in self.cfg.windings}

    def winding_E(self):
        """Next rung's winding, read lazily from the sisters: 0 for [0, W), -1 for [-W, 0)."""
        ok = [e for e, bad in self._winding_misfits().items() if not bad]
        if not ok:
            raise ContractViolation("gate 4 (T03f): no winding E fits the sister readings")
        if len(ok) > 1:
            raise ContractViolation("gate 5: sign not resolvable, every sister modulus divides W; add a sister or use signed=False")
        self.ledger.record("EliminationFirst", "winding_E")
        return ok[0]

    def admit(self):
        v = self.violations()
        if v:
            first = v[0]
            others = sorted({t for t, _ in v} - {first[0]})
            raise ContractViolation(first[1] + (f" [also fired: {', '.join(others)}]" if others else ""))
        return True

    def _source_read(self):
        """rung + E*W of the admitted readings, or None when the sisters cannot tell the sign. Nothing is stored."""
        self.admit()
        fits = [e for e, bad in self._winding_misfits().items() if not bad]
        if len(fits) > 1:
            return None
        rung = self._tower_value() if self.cfg.tower else self.g.val + M * ((self.g.val - self.adj.val) % A_ADJ)
        return rung + fits[0] * self.cfg.window_limit

    def _lifted(self, x):
        """The same source on the next rung (P, P + 1). Every other tray keeps its reading."""
        c = self.cfg
        cfg = Config(c.sisters, c.carried, c.extension, len(c.tower) + 1, c.signed)
        a_t = cfg.tower[-1][1]
        rungs = {**self.tower_readings, a_t: Reading(a_t, x, self.source, self.event)}
        return State(cfg, self.lanes, self.g, self.sis, self.car, self.adj, rungs, self.source, self.event, self.ledger)

    def step_add(self, v, event):
        if not isinstance(v, int) or isinstance(v, bool):
            raise ContractViolation(f"gate 2 (A1): step_add requires an exact integer, got {v!r}")

        # the tower lifts itself before the step passes the top rung (AGENTS.md, Update Law)
        x, w = self._source_read(), self.cfg.window_limit
        if x is not None and (x + v >= w or (self.cfg.signed and x + v < -w)):
            return self._lifted(x).step_add(v, event)

        def mv(r):
            return Reading(r.mod, r.val + v, r.source, event)

        ledger = EmissionLedger()
        ledger.entries = list(self.ledger.entries)
        ledger.record("LaneLocal", f"step_add v={v} event={event}")
        st = State(
            self.cfg,
            {p: mv(r) for p, r in self.lanes.items()},
            mv(self.g),
            {a: mv(r) for a, r in self.sis.items()},
            {a: mv(r) for a, r in self.car.items()},
            mv(self.adj),
            {a_t: mv(r) for a_t, r in self.tower_readings.items()},
            self.source,
            event,
            ledger,
        )
        st.admit()
        return st

    def sqr_shadow(self, p):
        """Theorem 6 [DC]/[CRAM]: the one single-lane channel not blind under uniform input."""
        if p in self.lanes:
            r = self.lanes[p].val
        elif p in self.car:
            r = self.car[p].val
        else:
            raise ContractViolation(f"gate 5: modulus {p} not present for sqr_shadow")
        self.ledger.record("LaneLocal", f"sqr_shadow p={p}")
        return (r * r) // p

    def K_star(self, A_reading, c, e):
        A = A_reading.mod
        if A != c * M + e or e not in (1, -1):
            raise ContractViolation("gate 5: not a star anchor c*M + e")
        self.ledger.record("EliminationFirst", f"K_star A={A}")
        return (e * c * (self.g.val - A_reading.val)) % A

    def K_overlap(self, a_mod):
        if a_mod == A_ADJ:
            return self.K_star(self.adj, 1, 1), A_ADJ
        s = next(d_[a_mod] for d_ in (self.sis, self.car, self.tower_readings) if a_mod in d_)
        d = gcd(M, a_mod)
        a = a_mod // d
        if a == 1:
            return 0, 1
        self.ledger.record("EliminationFirst", f"K_overlap mod={a_mod} a={a}")
        return (((s.val - self.g.val) // d) * pow(M // d, -1, a)) % a, a

    def transduce(self, b):
        if not isinstance(b, int) or isinstance(b, bool) or b < 2:
            raise ContractViolation(f"gate 5: invalid target modulus {b!r}")
        self.admit()                        # fail closed on contradicting readings
        h = b // gcd(M, b)
        if h == 1:
            return self.g.val % b

        all_mods = list(self.sis) + list(self.car) + [A_ADJ] + [a_t for a_t in self.tower_readings if a_t != A_ADJ]
        for a_mod in all_mods:
            q, a = self.K_overlap(a_mod)
            if a % h == 0:
                return ((self.g.val % b) + (M % b) * (q % b)) % b

        k_acc, mod_acc = 0, 1
        for a_mod in all_mods:
            q, a = self.K_overlap(a_mod)
            if a <= 1:
                continue
            g = gcd(mod_acc, a)
            a_new = a // g
            if a_new == 1:
                continue
            t = (((q - k_acc) // g) * pow(mod_acc // g, -1, a_new)) % a_new
            k_acc = k_acc + mod_acc * t
            mod_acc = mod_acc * a_new
            if mod_acc % h == 0:
                q_h = k_acc % h
                return ((self.g.val % b) + (M % b) * (q_h % b)) % b

        raise ContractViolation(f"gate 3 readability: sisters cannot resolve target {b} (h = {h})")

    def sheet11(self):
        return (pow(SHEET_SHELL, -1, SHEET_ANCHOR) * (self.lanes[11].val - self.g.val % SHEET_SHELL)) % SHEET_ANCHOR

    def boundary_X(self):
        """Authentic signed integer X = rung + E*W."""
        self.admit()
        self.ledger.record("Materialization", "boundary_X")
        rung = self._tower_value() if self.cfg.tower else self.g.val + M * self.K_star(self.adj, 1, 1)
        return rung + self.winding_E() * self.cfg.window_limit


def _expect(state, tag, name):
    """Control passes only if the EXPECTED gate tag is among the gates that fired (not merely 'some violation')."""
    tags = sorted({t for t, _ in state.violations()})
    if tag not in tags:
        raise ContractViolation(f"control {name} failed: expected gate {tag}, fired {tags or 'NONE (admitted)'}")
    return f"REJECTED by {tag} (all gates fired: {tags})"


def implied_targets(cfg):
    """Targets the config itself implies: every K modulus, every pair product (needs multi-sister combination),
    every declared modulus, R and L = M*R."""
    ks = cfg.k_moduli
    t = set(ks) | {lcm(p, q) for p in ks for q in ks} | set(cfg.sisters) | set(cfg.carried) | {A_ADJ, cfg.R, M * cfg.R}
    return tuple(sorted(t))


def _signed_samples(cfg, count):
    """Exact integers across the whole declared window, both signs when signed, plus the edges."""
    w = cfg.window_limit
    lo = -w if cfg.signed else 0
    span = w - lo
    pts = {0, 1, M - 1, M, w - 1, lo, lo + 1} | set(range(0, 700, 7))
    if cfg.signed:
        pts |= {-1, -M, -M - 1} | set(range(-700, 0, 7))
    return sorted(pts | {lo + (i * span) // count for i in range(count)})


def run_controls(cfg, oracle_targets=()):
    """Runs all 4 fail-closed controls + tuple uniqueness + oracle check."""
    rep = {}
    if len({tuple(x % p for p in S6) for x in range(M)}) != M:
        raise ContractViolation("control: primary tuples not distinct")
    rep["distinct_primary_tuples"] = M

    base = State.ingest(cfg, 12345, "ctl", 0)
    a = next(a for a in cfg.sisters if gcd(M, a) > 1)

    bad = State(
        cfg, base.lanes, base.g,
        {**base.sis, a: Reading(a, base.sis[a].val + 1, "ctl", 0)},
        base.car, base.adj, base.tower_readings, "ctl", 0,
    )
    rep["T05_incompatible_pair"] = _expect(bad, "T05", "T05")

    moved = base.step_add(1, 1)
    lone = State(
        cfg, moved.lanes, moved.g,
        {**moved.sis, a: Reading(a, base.sis[a].val, "ctl", 1)},
        moved.car, moved.adj, moved.tower_readings, "ctl", 1,
    )
    rep["T08b_single_tray_step"] = _expect(lone, "T05", "T08b")   # d>1 lock mismatch (same gate as T05 by construction)

    other = State.ingest(cfg, 54321, "foreign", 0)
    spl_adj = State(
        cfg, base.lanes, base.g, base.sis, base.car,
        other.adj, base.tower_readings, "ctl", 0,
    )
    rep["O8_foreign_coprime_splice"] = _expect(spl_adj, "O8", "O8")

    caught, total = 0, 0
    rails = [("car", c) for c in cfg.carried] + [("sis", c) for c in cfg.sisters if gcd(M, c) == 1] + [("adj", A_ADJ)]
    for x in _signed_samples(cfg, 2000):
        st = State.ingest(cfg, x, "ctl", 0)
        for kind, c in rails:
            car, sis, adj = st.car, st.sis, st.adj
            if kind == "car":
                car = {**car, c: Reading(c, car[c].val + 1, "ctl", 0)}
            elif kind == "sis":
                sis = {**sis, c: Reading(c, sis[c].val + 1, "ctl", 0)}
            else:
                adj = Reading(A_ADJ, adj.val + 1, "ctl", 0)
            mut = State(cfg, st.lanes, st.g, sis, car, adj, st.tower_readings, "ctl", 0)
            total += 1
            want = "Tower" if kind == "adj" and cfg.tower else "T03f"   # with a tower, A_ADJ is checked by the rung gate
            if want in {t for t, _ in mut.violations()}:
                caught += 1
    if caught != total:
        raise ContractViolation(f"control T03f failed: {total - caught}/{total} mutants not caught (K is derived from A_ADJ alone here; no sister gives a second derivation to compare)")
    rep["T03f_off_by_one_defect"] = f"{caught}/{total} REJECTED BY T03f over rails {[c for _, c in rails]}"

    targets = sorted(set(implied_targets(cfg)) | set(oracle_targets))
    tested = [b for b in targets if cfg.readable(b)]
    skipped = [b for b in targets if not cfg.readable(b)]
    if not tested:
        raise ContractViolation("oracle: no target tested (vacuous control)")
    samples = _signed_samples(cfg, 1500)
    for x in samples:
        st = State.ingest(cfg, x, "ctl", 1)
        for b in tested:
            if st.transduce(b) != x % b:
                raise ContractViolation(f"oracle: transduction to {b} failed at {x}")
        if cfg.sign_resolvable and st.boundary_X() != x:
            raise ContractViolation(f"oracle: boundary_X failed at {x}")
    unreadable = [b for b in range(2, 200) if not cfg.readable(b)][:5]
    for b in unreadable:
        try:
            base.transduce(b)
        except ContractViolation:
            continue
        raise ContractViolation(f"oracle: unreadable target {b} was answered")

    rep["oracle_tested_targets"] = tested
    rep["oracle_samples"] = f"{len(samples)} ({sum(x < 0 for x in samples)} negative)"
    rep["oracle_unreadable_refused"] = unreadable
    rep["oracle_skipped_unreadable"] = skipped
    return rep


if __name__ == "__main__":
    with open(__file__, "r", encoding="utf-8") as fh:
        assert check_static_compliance(fh.read())
    print(f"Static AST compliance on {__import__('os').path.basename(__file__)}: PASS")

    # Verify static gate rejects float and Fermat inverse
    for bad_src in ("x = 1.5", "y = pow(a, p - 2, p)"):
        try:
            check_static_compliance(bad_src)
            raise AssertionError(f"Should have rejected {bad_src}")
        except ContractViolation:
            pass
    print("Static AST negative controls (float, Fermat): REJECTED")

    cfg = Config(sisters=(260, 365, 584, 819, 242, 11960, 36, 530), carried=(23, 37), extension=(17, 19))
    print("Dresden Config controls:", run_controls(cfg))

    # 12-Operator Heterogeneous Dispatcher test
    st_a = State.ingest(cfg, 11959, "dresden", 1)
    st_b = State.ingest(cfg, 177, "dresden", 1)
    disp = HeterogeneousDispatcher("ASMDX", lanes=B5)  # lane 2 parked '_'
    res_b5 = disp.apply(st_a, st_b)
    assert res_b5[2].ok and res_b5[2].val == 11959 % 2
    assert res_b5[3].ok and res_b5[3].val == (11959 + 177) % 3
    assert res_b5[5].ok and res_b5[5].val == (11959 - 177) % 5
    assert res_b5[7].ok and res_b5[7].val == (11959 * 177) % 7
    assert res_b5[11].ok and res_b5[11].val == ((11959 % 11) * pow(177 % 11, -1, 11)) % 11
    assert res_b5[13].ok and res_b5[13].val == max(11959 % 13, 177 % 13)
    # Undefined(passthrough) check on D(a, 0) and I(0) and non-QR R
    st_zero = State.ingest(cfg, 0, "zero", 0)
    assert not dispatch_lane("D", 7, 5, 0, ledger=st_a.ledger).ok
    assert not dispatch_lane("I", 7, 0, ledger=st_a.ledger).ok
    assert not dispatch_lane("R", 7, 3, ledger=st_a.ledger).ok  # 3 is non-QR mod 7
    print("12-Operator Heterogeneous Dispatcher + Undefined(passthrough): PASS")

    # B8 Lanewise-Hypothesis Healer (T10u, T10, T10d)
    status_u, r_u, fix_u = heal_b8(st_a.lanes, mode="correct", ledger=st_a.ledger)
    assert status_u == "CLEAN" and r_u == 11959 and fix_u is None

    healed_count = 0
    for x in (0, 177, 1034, 11959, 29999):
        st_x = State.ingest(cfg, x, "heal_test", 0)
        for p in B8:
            for delta in range(1, p):
                corrupted = {k: v.val for k, v in st_x.lanes.items()}
                corrupted[p] = (corrupted[p] + delta) % p
                status, r_h, fix = heal_b8(corrupted, mode="correct")
                assert status == "CORRECTED" and r_h == x and fix == (p, delta)
                st_det, _, _ = heal_b8(corrupted, mode="detect")
                assert st_det == "DETECTED_NOT_CORRECTED"
                healed_count += 1
    print(f"B8 Single-Fault Healing (T10) & Detect (T10d): {healed_count}/{healed_count} PASS")
