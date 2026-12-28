"""CRAM INSTANCE CONTRACT (corrected 22 Dec 2026) -- enforcement module.
PRECEDENCE: this contract overrides docs/ARCHITECTURE.md wherever they differ
(e.g. its 'explicitly named alternative' to S6 and its 'S8 separately named profile').
Integer arithmetic only. No floats, no true division, no Fermat inverses, no Garner/CRT,
no stored K / epoch counter in State, no lane-wrap carry triggers, no X += step.
Every validator collects ALL failure codes (no early return) so one control cannot mask another.
The only readings a validator receives are residues + opaque (source, event_tag) labels."""
from dataclasses import dataclass, field, fields
from math import gcd

S6 = (2, 3, 5, 7, 11, 13)
M = 30030
ONLY_SPLIT = (2730, 11)            # the only internal split of 30,030 (11-sheet foliation)

# failure codes
OVERLAP, PAIRWISE, SOURCE, DEFECT, STEP, RANGE, SPLIT, COVER, HOOKS, CARRIED, BASIS, OFFSET = (
    "OVERLAP_MISMATCH", "PAIRWISE_MISMATCH", "SOURCE_MISMATCH", "DEFECT_NONZERO",
    "STEP_UNCOUPLED", "RANGE", "BAD_SPLIT", "COVERAGE", "HOOKS_UNDECLARED",
    "CARRIED_UNDECLARED", "BASIS", "OFFSET_UNDECLARED")

def _primes(n):
    out, d = set(), 2
    while d * d <= n:
        while n % d == 0:
            out.add(d); n //= d
        d += 1
    if n > 1: out.add(n)
    return out

@dataclass(frozen=True)
class Reading:
    modulus: int
    value: int
    source: str          # SameSource label (opaque, equality only)
    event_tag: str       # event-epoch binding label (opaque, equality only; never incremented)

@dataclass(frozen=True)
class State:             # NO K, NO counters. Sisters are read-only views.
    primary: Reading                                   # X mod M
    overlap: tuple = ()                                # sisters with d = gcd(M,A) > 1
    star: object = None                                # A = 30031 style coprime star sister
    small: tuple = ()                                  # coprime 'a' sisters (37, 73, 59, ...)

@dataclass(frozen=True)
class Config:
    overlap_moduli: tuple
    star_modulus: int
    small_moduli: tuple
    carried_primes: tuple = ()       # primes coprime to M that the domain needs (e.g. 23): DECLARE
    required_carried: tuple = ()     # what the domain says it needs
    hooks: dict = field(default_factory=dict)   # {'time': prime, 'parity': prime, 'shadow': prime}
    splits: tuple = ()               # any (shell, anchor) split the run uses
    start_offset_source: str = ""   # where the true starting offset comes from (never 0 by choice)

def check_basis():
    c = []
    if S6 != (2, 3, 5, 7, 11, 13) or M != 30030: c.append(BASIS)
    p = 1
    for q in S6: p *= q
    if p != M: c.append(BASIS)
    return c

def check_config(cfg):
    c = check_basis()
    if any(tuple(sp) != ONLY_SPLIT for sp in cfg.splits): c.append(SPLIT)
    cover = set()
    for A in cfg.overlap_moduli: cover |= _primes(gcd(M, A))
    if not set(S6) <= cover: c.append(COVER)
    if 11 not in cover: c.append(COVER)                       # Lane 11 shadow hook
    # Lane 1 (time) is the modulus-1 lane: x mod 1 = 0, trivially covered, carries no prime.
    # Lane 2 (parity/overflow) is prime 2; Lane 11 (shadow / K-Elimination disambiguation) is prime 11.
    if cfg.hooks.get("time") != 1: c.append(HOOKS)
    if cfg.hooks.get("parity") != 2: c.append(HOOKS)
    if cfg.hooks.get("shadow") != 11: c.append(HOOKS)
    if 2 not in cover: c.append(COVER)
    if not cfg.start_offset_source: c.append(OFFSET)
    for p in cfg.required_carried:
        if p not in cfg.carried_primes or gcd(p, M) != 1: c.append(CARRIED)
    return sorted(set(c))

def readable(cfg, b):
    """b readable for all signed sources iff h_b = b/gcd(M,b) divides R = lcm_i(A_i/d_i)."""
    R = 1
    for A in tuple(cfg.overlap_moduli) + (cfg.star_modulus,) + tuple(cfg.small_moduli):
        x = A // gcd(M, A)
        R = R * x // gcd(R, x)
    return R % (b // gcd(M, b)) == 0, R

def windings(st):
    """Signed defect check. X = r_A + A*kappa_full + E*(M*A) with one COMMON E: 0 for [0, M*A), -1 for [-M*A, 0).
    Returns the E values that fit every small sister and every in-lock overlap sister ([] = contradiction).
    Out-of-lock overlap sisters are T05's job and are skipped here. A is never inverted mod a; E is never stored."""
    A, rA, g = st.star.modulus, st.star.value, st.primary.value
    kappa = (g - rA) % M
    ev = list(st.small) + [s for s in st.overlap if (s.value - g) % gcd(M, s.modulus) == 0]
    return [E for E in (0, -1) if all((s.value - rA - A * (kappa % s.modulus) - E * (M * A % s.modulus)) % s.modulus == 0 for s in ev)]

def validate_state(st, cfg, check_binding=True):
    """Every check always runs. Returns the set of failure codes."""
    codes = set()
    r = st.primary
    allr = [r] + list(st.overlap) + ([st.star] if st.star else []) + list(st.small)
    for x in allr:
        if not (0 <= x.value < x.modulus): codes.add(RANGE)
    if check_binding and len({(x.source, x.event_tag) for x in allr}) != 1: codes.add(SOURCE)
    for s in st.overlap:                                              # T05 path
        d = gcd(M, s.modulus)
        if (s.value - r.value) % d != 0: codes.add(OVERLAP)
    for i, s in enumerate(st.overlap):
        for t in st.overlap[i + 1:]:
            if (s.value - t.value) % gcd(s.modulus, t.modulus) != 0: codes.add(PAIRWISE)
    if st.star is not None:                                           # T03f path (no inversion of A mod a)
        if not windings(st): codes.add(DEFECT)
    return codes

def check_step(old, new):
    """T08b path: all trays must have stepped by the same map; on every overlap sister the
    sister delta must equal the primary delta modulo d_i = gcd(M, A_i)."""
    codes = set()
    dr = (new.primary.value - old.primary.value) % M
    for so, sn in zip(old.overlap, new.overlap):
        d = gcd(M, so.modulus)
        if ((sn.value - so.value) - dr) % d != 0: codes.add(STEP)
    return codes

# ---- lazy K (declared readout boundary only; nothing is stored) ----
def K_star(r, s, A, c, e):
    assert e in (1, -1) and A == c * M + e
    return (e * c * (r - s)) % A

def K_overlap(r, s, A):
    d = gcd(M, A); m, a = M // d, A // d
    if (s - r) % d: raise ValueError("OVERLAP_MISMATCH")
    return (((s - r) // d) * pow(m, -1, a)) % a, a      # raises ValueError if m not a unit mod a

def K_residues(st, c=1, e=1):
    """(q, a): K mod a from every sister that carries winding: overlap (K_overlap), star (K_star),
    and coprime small sisters (d=1: K = (s - r) * M^-1 mod a, a unit inverse via extended Euclid)."""
    r = st.primary.value
    out = []
    for s in st.overlap:
        K, a = K_overlap(r, s.value, s.modulus)
        if a > 1: out.append((K, a))
    if st.star is not None:
        out.append((K_star(r, st.star.value, st.star.modulus, c, e), st.star.modulus))
    for sm in st.small:
        a = sm.modulus
        if gcd(M, a) != 1: raise ValueError("small sister %d shares a factor with M" % a)
        out.append((((sm.value - r) * pow(M, -1, a)) % a, a))
    return out

def check_consistent(res):
    """Every pair of K residues must agree modulo gcd of their moduli (they are views of ONE K).
    A state that violates this has contradicting sisters: refuse; never floor-divide through it."""
    for i in range(len(res)):
        for j in range(i + 1, len(res)):
            (Ki, ai), (Kj, aj) = res[i], res[j]
            g = gcd(ai, aj)
            if (Ki - Kj) % g != 0:
                raise ValueError("INCONSISTENT_K: sister K residues disagree mod %d (moduli %d, %d)" % (g, ai, aj))

def transduce(st, b, c=1, e=1):
    """((r mod b) + (M mod b)(q mod b)) mod b with q = K mod h_b (declared readout boundary).
    1) h_b = 1 -> r mod b.  2) single-sister fast path.  3) pairwise combination of K residues
    (the owner's multi-sister Fifth Operator, matches readable(b)); inconsistent residues are refused,
    never floor-divided."""
    hb = b // gcd(M, b)
    r = st.primary.value
    if hb == 1: return r % b
    res = K_residues(st, c, e)
    if st.star is not None and not windings(st):
        raise ValueError("INCONSISTENT_K: no common winding E in (0, -1) fits the sister readings")
    check_consistent(res)          # global, order-independent: runs BEFORE the fast path can return
    for K, a in res:
        if a % hb == 0:
            return ((r % b) + (M % b) * ((K % hb) % b)) % b
    k_acc, mod_acc = 0, 1
    for K, a in res:
        g = gcd(mod_acc, a); a_new = a // g
        if (K - k_acc) % g != 0: raise ValueError("inconsistent sister K residues (mod %d)" % g)
        if a_new == 1: continue
        t = ((((K - k_acc) // g) % a_new) * pow(mod_acc // g, -1, a_new)) % a_new
        k_acc = k_acc + mod_acc * t
        mod_acc = mod_acc * a_new
        if mod_acc % hb == 0:
            return ((r % b) + (M % b) * ((k_acc % hb) % b)) % b
    raise ValueError("h_b=%d not resolvable from the declared sisters (readable(b) is False)" % hb)
