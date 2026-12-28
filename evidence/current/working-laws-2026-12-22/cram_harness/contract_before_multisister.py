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
        A, rA, g = st.star.modulus, st.star.value, r.value
        kappa = (g - rA) % M
        for a in st.small:
            if (a.value - rA - A * (kappa % a.modulus)) % a.modulus != 0: codes.add(DEFECT)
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

def transduce(st, b, c=1, e=1):
    """((r mod b) + (M mod b)(q mod b)) mod b with q = K mod h_b; refuses (no CRT) unless h_b
    divides a single known K-modulus."""
    hb = b // gcd(M, b)
    r = st.primary.value
    if hb == 1: return r % b
    cands = []
    if st.star is not None: cands.append((K_star(r, st.star.value, st.star.modulus, c, e), st.star.modulus))
    for s in st.overlap: cands.append(K_overlap(r, s.value, s.modulus))
    for K, mod in cands:
        if mod % hb == 0:
            q = K % hb
            return ((r % b) + (M % b) * (q % b)) % b
    raise ValueError("h_b=%d not carried by a single sister; combination would need CRT -> refused" % hb)
