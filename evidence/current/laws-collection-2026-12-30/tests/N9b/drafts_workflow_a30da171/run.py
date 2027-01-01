# N9b run.py: Phase 9.1-9.3, operator atlas and subcriticality (N9b.1), blindness removal T30/T30b (N9b.2),
# Ramanujan cascade defect recovery and lane blindness (N9b.3), Holte carry-chain observer (N9b.4).
# Run kind: offline exact-integer batch (not a CRAM run). Nothing here builds a Config/State of the corrected contract.
# Exact integers and Fractions only. No float, no random module, no logarithm. Every window is exhaustive and printed.
# The repo kernel module is loaded read-only from the scratch clone only as the source implementation of the 12
# operators (a cross-check oracle). The Fermat power x^(p-2) is written with the ** operator and a variable exponent
# only where it is the named polynomial under test (D_poly, I_poly); every runtime inverse is extended Euclid pow(a, -1, p).
import hashlib
import importlib.util
import os
import sys
import time
from array import array
from collections import Counter
from fractions import Fraction
from functools import reduce
from itertools import permutations, product
from math import comb, factorial, gcd, lcm

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
CLONE = S + "/replay/repo"
UP = S + "/uploads_txt"
M = 30030
S6 = (2, 3, 5, 7, 11, 13)
B5 = (3, 5, 7, 11, 13)
T0 = time.monotonic_ns()
LOG = {}
CRITS = ["N9b.1a", "N9b.1b", "N9b.1c", "N9b.1d", "N9b.1e", "N9b.1f",
         "N9b.2a", "N9b.2b", "N9b.2c", "N9b.2d", "N9b.2e",
         "N9b.3a", "N9b.3b", "N9b.3c", "N9b.3d", "N9b.3e", "N9b.3f",
         "N9b.4a", "N9b.4b", "N9b.4c", "N9b.4d", "N9b.4e", "N9b.4f", "N9b.4g", "N9b.4h", "N9b.4i"]
BLOCKED = {
    "N9b.1f": "definition of 'non-mutuality' and of the T13 claim not in this repo or the uploads",
    "N9b.2e": "definitions not in this repo: bell x2 dataset, T46 fault set, the ten check moduli of T30",
    "N9b.4i": "definition of the T15e 156 checks and of the T16 to T20r tallies not in this repo; all-n proof is Open Obligation O10",
}


def out(s=""):
    print(s, flush=True)


def fmt(n):
    return format(n, ",")


def ms_since(t):
    return (time.monotonic_ns() - t) // 1000000


def gate(node, gid, ok, text):
    LOG.setdefault(node, []).append((gid, bool(ok), text))
    out("GATE %s %s %s" % (gid, "PASS" if ok else "FAIL", text))
    return bool(ok)


def mutant(node, gid, refused, text):
    LOG.setdefault(node, []).append((gid, bool(refused), "mutant: " + text))
    out("MUTANT %s %s %s" % (gid, "REFUSED" if refused else "NOT-REFUSED (control failed)", text))
    return bool(refused)


def banner(title):
    out("")
    out("=" * 100)
    out(title)
    out("=" * 100)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def primes_upto(n):
    sieve = [True] * (n + 1)
    sieve[0:2] = [False, False]
    for i in range(2, n + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False
    return [i for i in range(2, n + 1) if sieve[i]]


# ----------------------------------------------------------------------------------------------------------------
banner("N9b run.py: offline exact-integer batch (NOT a CRAM run); no contract Config/State is built")
out("Python %s" % sys.version.split()[0])
out("prereg.md sha256 %s" % sha_file(os.path.join(os.getcwd(), "prereg.md")))
out("Ledger friction (stated once): the test ids T11..T49 (T11-T14, T15, T15e, T16-T20r, T17c, T30, T30b, T33, T46) belong to a notebook")
out("ledger (CRAM_Developer_Architect_Guide_v9_1.md / NINE65_v7) that is not in this repository; the statements themselves are tested.")
out("")
out("SEARCH RECORD: what exists where (path, exists, sha256 prefix)")
SEARCH = [
    ("kernel v3_4 (12-letter atlas)", CLONE + "/evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_4.py"),
    ("kernel v3_2 copy in cram_skill_v2", CLONE + "/evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/kernel/cram_contract_v3_2.py"),
    ("cram_skill_v2 REPORT (Q not bijective)", CLONE + "/evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/REPORT.md"),
    ("f05 README (T30 model)", CLONE + "/evidence/current/cram-research-cycle/f05/README.md"),
    ("f05 PROOF", CLONE + "/evidence/current/cram-research-cycle/f05/PROOF.md"),
    ("f05 check_exact.py", CLONE + "/evidence/current/cram-research-cycle/f05/check_exact.py"),
    ("f05 receipts/exact-controls.log", CLONE + "/evidence/current/cram-research-cycle/f05/receipts/exact-controls.log"),
    ("cascade REPORT", CLONE + "/evidence/current/universal-cascade-2026-12-27/REPORT.md"),
    ("cascade paper (repo copy)", CLONE + "/evidence/current/universal-cascade-2026-12-27/paper/universal_cascade_corrected.md"),
    ("cascade scripts/check_core.py (Table 3 rows)", CLONE + "/evidence/current/universal-cascade-2026-12-27/scripts/check_core.py"),
    ("cascade scripts/check_arith.py", CLONE + "/evidence/current/universal-cascade-2026-12-27/scripts/check_arith.py"),
    ("cascade scripts/eisenstein_fit.py", CLONE + "/evidence/current/universal-cascade-2026-12-27/scripts/eisenstein_fit.py"),
    ("cascade lean/UniversalCascade.lean", CLONE + "/evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean"),
    ("Holte checks A16a-A16k", CLONE + "/tools/check_compendium_claims.py"),
    ("compendium audit review", CLONE + "/docs/reviews/2026-12-22-compendium-audit.md"),
    ("compendium audit groupA", CLONE + "/evidence/current/compendium-audit/groupA.txt"),
    ("upload 5th operator doc (Phase 9 items)", UP + "/2b252e83-5th_operator_dec_30.txt"),
    ("upload cascade paper a", UP + "/4c4150a3-universal_cascade_corrected.txt"),
    ("upload cascade paper b", UP + "/b8bfee48-universal_cascade_corrected_2.txt"),
    ("upload Off_by_one (T11,T12,T30,T46,Holte table)", UP + "/8471fae9-Off_by_one.txt"),
    ("upload 5th_2 (lane table, cascade 4.1, Holte 6.2)", UP + "/d55a71ce-5th_2.txt"),
    ("upload Cram December 30 (Holte section 4)", UP + "/a058e47c-Cram__December_30.txt"),
    ("upload Prime_family_forced (ledger rows)", UP + "/e64003ed-Prime_family_forced.txt"),
]
SHAS = {}
for label, path in SEARCH:
    ex = os.path.exists(path)
    sh = sha_file(path) if ex else "-"
    SHAS[label] = sh
    out("  %-52s %-6s %s  %s" % (label, "exists" if ex else "MISSING", sh[:16], path.replace(S, "S").replace(CLONE, "clone")))
out("  cascade upload a and b byte-identical: %s" % (SHAS["upload cascade paper a"] == SHAS["upload cascade paper b"]))
out("  No repo hit (git grep, read-only, run before this script) for: D_poly, I_poly, subcritical, 248,832, 2,985,984, 10,510,500, bell x2, T46.")

# ----------------------------------------------------------------------------------------------------------------
# PART 1: N9b.1 operator atlas
# ----------------------------------------------------------------------------------------------------------------
banner("PART 1  N9b.1 operator atlas and subcriticality (offline exact-integer batch)")
t_part = time.monotonic_ns()
spec = importlib.util.spec_from_file_location("kernel_v34", SEARCH[0][1])
KERNEL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(KERNEL)
OPS12 = ("A", "S", "M", "D", "Q", "N", "I", "_", "R", "X", "Y", "C")

# ---- N9b.1a schema counts ----
out("--- N9b.1a schema counts (arithmetic)")
p5 = 1
for _ in range(5):
    p5 *= 12
p6 = 1
for _ in range(6):
    p6 *= 12
words5 = sum(1 for _ in product(range(12), repeat=5))
words6 = sum(1 for _ in product(range(12), repeat=6))
gate("N9b.1a", "1a.1", p5 == 248832 and words5 == 248832, "12^5 = %s by repeated multiplication, %s words enumerated (stated 248,832)" % (fmt(p5), fmt(words5)))
gate("N9b.1a", "1a.2", p6 == 2985984 and words6 == 2985984, "12^6 = %s by repeated multiplication, %s words enumerated (stated 2,985,984)" % (fmt(p6), fmt(words6)))
only5 = [k for k in range(2, 201) if k ** 5 == 248832]
only6 = [k for k in range(2, 201) if k ** 6 == 2985984]
gate("N9b.1a", "1a.3", only5 == [12] and only6 == [12], "k in [2,200] with k^5 = 248,832: %s; with k^6 = 2,985,984: %s; 12^5 = 2^10 3^5 = %s, 12^6 = 2^12 3^6 = %s" % (only5, only6, fmt(2 ** 10 * 3 ** 5), fmt(2 ** 12 * 3 ** 6)))
alpha_ok = (tuple(KERNEL.ALPHABET_12) == OPS12 and len(set(KERNEL.ALPHABET_12)) == 12
            and len(KERNEL.RING_CORE_OPS) == 6 and len(KERNEL.UNIT_INV_OPS) == 2 and len(KERNEL.BRANCH_OPS) == 1
            and len(KERNEL.REPRESENTATIVE_OPS) == 3)
gate("N9b.1a", "1a.4", alpha_ok, "kernel ALPHABET_12 = %s: 12 distinct letters = 6 ring-core %s + 2 unit-inverse %s + 1 branch %s + 3 representative %s"
     % ("".join(KERNEL.ALPHABET_12), "".join(KERNEL.RING_CORE_OPS), "".join(KERNEL.UNIT_INV_OPS), "".join(KERNEL.BRANCH_OPS), "".join(KERNEL.REPRESENTATIVE_OPS)))
m11 = 11 ** 5
m13 = 13 ** 5
mutant("N9b.1a", "1a.m1", m11 != 248832 and m13 != 248832, "alphabets of 11 and 13 letters give 11^5 = %s and 13^5 = %s, both differ from 248,832" % (fmt(m11), fmt(m13)))
out("  recorded (HYPOTHESIS, meaning not stated in the sources): 12^5 and 12^6 read as one-letter-per-lane operator words for the 5 lanes of B5 and the 6 lanes of S6.")


# ---- reduced polynomials ----
def red1_A(f, p):
    c = [0] * p
    c[0] = f(0) % p
    for i in range(1, p):
        e = p - 1 - i
        c[i] = (-sum(f(a) * (a ** e) for a in range(p))) % p
    return c


def red1_B(f, p):
    c = [0] * p
    for a in range(p):
        fa = f(a)
        for i in range(p):
            w = comb(p - 1, i) * ((-a) ** (p - 1 - i))
            c[i] += fa * ((1 if i == 0 else 0) - w)
    return [x % p for x in c]


def weights_A(p):
    W = [[0] * p for _ in range(p)]
    for a in range(p):
        W[0][a] = 1 if a == 0 else 0
        for i in range(1, p):
            W[i][a] = (-(a ** (p - 1 - i))) % p
    return W


def weights_B(p):
    W = [[0] * p for _ in range(p)]
    for a in range(p):
        for i in range(p):
            W[i][a] = ((1 if i == 0 else 0) - comb(p - 1, i) * ((-a) ** (p - 1 - i))) % p
    return W


def red2(f, p, W):
    g = [[sum(f(a, b) * W[j][b] for b in range(p)) % p for j in range(p)] for a in range(p)]
    return [[sum(W[i][a] * g[a][j] for a in range(p)) % p for j in range(p)] for i in range(p)]


def ev1(c, p, x):
    return sum(c[i] * (x ** i) for i in range(p)) % p


def ev2(c, p, x, y):
    return sum(c[i][j] * (x ** i) * (y ** j) for i in range(p) for j in range(p)) % p


def tdeg1(c):
    nz = [i for i, v in enumerate(c) if v]
    return max(nz) if nz else None


def tdeg2(c):
    nz = [i + j for i, row in enumerate(c) for j, v in enumerate(row) if v]
    return max(nz) if nz else None


def vdeg2(c):
    nz = [(i, j) for i, row in enumerate(c) for j, v in enumerate(row) if v]
    return (max(i for i, _ in nz), max(j for _, j in nz)) if nz else None


def ref_root(a, p, br):
    roots = [x for x in range(p) if (x * x) % p == a % p]
    return roots[br % len(roots)] if roots else None


def ref_op(op, p, a, b, br):
    """Independent table of the 12 operators (D1). Returns (status, value); status 'Ok' or 'U' (Undefined(passthrough))."""
    a %= p
    b %= p
    if op == "A":
        return ("Ok", (a + b) % p)
    if op == "S":
        return ("Ok", (a - b) % p)
    if op == "M":
        return ("Ok", (a * b) % p)
    if op == "Q":
        return ("Ok", (a * a) % p)
    if op == "N":
        return ("Ok", (-a) % p)
    if op == "_":
        return ("Ok", a)
    if op == "D":
        if gcd(b, p) != 1:
            return ("U", a)
        return ("Ok", (a * pow(b, -1, p)) % p)
    if op == "I":
        if gcd(a, p) != 1:
            return ("U", 0)
        return ("Ok", pow(a, -1, p))
    if op == "R":
        r = ref_root(a, p, br)
        return ("U", a) if r is None else ("Ok", r)
    if op == "X":
        return ("Ok", a if a >= b else b)
    if op == "Y":
        return ("Ok", a if a <= b else b)
    if op == "C":
        return ("Ok", 1 if 2 * a >= p else 0)
    raise ValueError(op)


UNARY_FUN = {"Q": 1, "N": 1, "I": 1, "_": 1, "C": 1, "R0": 1, "R1": 1}
BINARY_OPS = ("A", "S", "M", "D", "X", "Y")


def table_fun(name, p):
    if name in ("R0", "R1"):
        br = int(name[1])
        return lambda a: ref_op("R", p, a, 0, br)[1]
    if name in UNARY_FUN:
        return lambda a: ref_op(name, p, a, 0, 0)[1]
    if name == "Dpoly":
        return lambda a, b: (a * (b ** (p - 2))) % p        # named polynomial a*b^(p-2); not a runtime inverse
    if name == "Ipoly":
        return lambda a: (a ** (p - 2)) % p                  # named polynomial x^(p-2); not a runtime inverse
    return lambda a, b: ref_op(name, p, a, b, 0)[1]


NAMES = ("A", "S", "M", "D", "Q", "N", "I", "_", "R0", "R1", "X", "Y", "C", "Dpoly", "Ipoly")
BIN_NAMES = ("A", "S", "M", "D", "X", "Y", "Dpoly")
DEG = {}
POLY = {}
VDEG = {}
oracle_pts = 0
oracle_polys = 0
routes_equal = 0
routes_total = 0
for p in S6:
    WA, WB = weights_A(p), weights_B(p)
    for name in NAMES:
        f = table_fun(name, p)
        if name in BIN_NAMES:
            cA, cB = red2(f, p, WA), red2(f, p, WB)
            ok_eval = all(ev2(cA, p, x, y) == f(x, y) % p for x in range(p) for y in range(p))
            oracle_pts += p * p
            DEG[(name, p)] = tdeg2(cA)
            VDEG[(name, p)] = vdeg2(cA)
        else:
            cA, cB = red1_A(f, p), red1_B(f, p)
            ok_eval = all(ev1(cA, p, x) == f(x) % p for x in range(p))
            oracle_pts += p
            DEG[(name, p)] = tdeg1(cA)
            VDEG[(name, p)] = None
        POLY[(name, p)] = cA
        routes_total += 1
        routes_equal += (cA == cB)
        oracle_polys += (1 if ok_eval else 0)
t_deg = ms_since(t_part)
out("--- N9b.1b reduced polynomial degrees")
out("  (operators x primes) computed: %d; route A == route B coefficientwise: %d; polynomial reproduces the function table at every point: %d (points evaluated %s)"
    % (routes_total, routes_equal, oracle_polys, fmt(oracle_pts)))
gate("N9b.1b", "1b.0", routes_equal == routes_total and oracle_polys == routes_total,
     "oracles: route A = route B on %d/%d, evaluation oracle exact on %d/%d (points %s)" % (routes_equal, routes_total, oracle_polys, routes_total, fmt(oracle_pts)))
out("  total degree table (rows p; Dpoly = a*b^(p-2); Ipoly = x^(p-2); D = kernel D with passthrough value a at b = 0):")
out("   p   " + " ".join("%6s" % n for n in NAMES))
for p in S6:
    out("  %2d   " % p + " ".join("%6s" % str(DEG[(n, p)]) for n in NAMES))
out("  per-variable degrees (binary ops), as (deg in a, deg in b):")
for p in S6:
    out("  p=%2d  " % p + "  ".join("%s=%s" % (n, VDEG[(n, p)]) for n in BIN_NAMES))
ring_ok = all(DEG[(n, p)] == (2 if n in ("M", "Q") else 1) for p in B5 for n in ("A", "S", "N", "_", "M", "Q"))
gate("N9b.1b", "1b.1", ring_ok, "A,S,N,_ degree 1 and M,Q degree 2 on every p in B5 (all <= 2); 30 (operator,prime) values checked: %s"
     % {n: [DEG[(n, p)] for p in B5] for n in ("A", "S", "N", "_", "M", "Q")})
gate("N9b.1b", "1b.2", DEG[("Q", 2)] == 1 and POLY[("Q", 2)] == [0, 1], "Q on F_2: reduced polynomial %s, degree %s (x^2 = x)" % (POLY[("Q", 2)], DEG[("Q", 2)]))
dp_ok = all(DEG[("Dpoly", p)] == p - 1 for p in B5)
dp_agree = all(ref_op("D", p, a, b, 0)[1] == table_fun("Dpoly", p)(a, b) for p in B5 for a in range(p) for b in range(1, p))
dp_dis = {p: sum(1 for a in range(p) if ref_op("D", p, a, 0, 0)[1] != table_fun("Dpoly", p)(a, 0)) for p in S6}
gate("N9b.1b", "1b.3", dp_ok and dp_agree, "D_poly = a*b^(p-2): degree %s = p-1 for p in B5; equals kernel D on every (a, b != 0); disagreements with the kernel D at b = 0 per prime: %s"
     % ([DEG[("Dpoly", p)] for p in B5], dp_dis))
ip_ok = all(DEG[("I", p)] == p - 2 and POLY[("I", p)] == [0] * (p - 2) + [1] + [0] * 1 for p in B5)
ip_same = all(POLY[("I", p)] == POLY[("Ipoly", p)] for p in B5)
gate("N9b.1b", "1b.4", ip_ok and ip_same, "reduced polynomial of the kernel I (I(0) = 0) = x^(p-2) coefficientwise on p in B5; degrees %s = p-2" % [DEG[("I", p)] for p in B5])
gate("N9b.1b", "1b.5", all(DEG[("X", p)] == p + 1 and DEG[("Y", p)] == p + 1 for p in B5), "X and Y total degree p+1 on p in B5: X %s, Y %s (p+1 = %s)"
     % ([DEG[("X", p)] for p in B5], [DEG[("Y", p)] for p in B5], [p + 1 for p in B5]))
gate("N9b.1b", "1b.6", all(DEG[("C", p)] == p - 1 for p in B5), "C total degree p-1 on p in B5: %s (T11 lists 2,4,6,10,12)" % [DEG[("C", p)] for p in B5])
wrong = {"X": lambda p: p, "Y": lambda p: p, "C": lambda p: p - 2, "I": lambda p: p - 1, "Dpoly": lambda p: p, "M": lambda p: 1, "Q": lambda p: 1}
refuted = sum(1 for n, g in wrong.items() for p in B5 if DEG[(n, p)] != g(p))
mutant("N9b.1b", "1b.m1", refuted == 35, "wrong degree claims (X p, Y p, C p-2, I p-1, D_poly p, M 1, Q 1) refuted on %d of 35 (claim,prime) pairs" % refuted)
pert = {}
for p in (5, 7, 11, 13):
    fq = table_fun("Q", p)
    tab = [fq(a) for a in range(p)]
    tab[1] = (tab[1] + 1) % p
    pert[p] = tdeg1(red1_A(lambda a, t=tab: t[a], p))
mutant("N9b.1b", "1b.m2", all(v is not None and v > 2 for v in pert.values()), "Q table with one value perturbed has degree %s (> 2 for p in 5,7,11,13)" % pert)
out("  recorded: kernel D with passthrough has degree %s for p = 2,3,5,7,11,13 (p-1 would be %s): the stated D_poly degree p-1 is the degree of a*b^(p-2), which equals D only on b != 0 (FRICTION)"
    % ([DEG[("D", p)] for p in S6], [p - 1 for p in S6]))
out("  recorded: p = 2 values: Q %s, I %s, Ipoly %s, C %s, X %s, Y %s, M %s, Dpoly %s (p+1 = 3 and p-2 = 0 do not apply: lane 2 is parked outside B5)"
    % (DEG[("Q", 2)], DEG[("I", 2)], DEG[("Ipoly", 2)], DEG[("C", 2)], DEG[("X", 2)], DEG[("Y", 2)], DEG[("M", 2)], DEG[("Dpoly", 2)]))
out("  recorded: R (not in the source's degree list) with branch 0 / branch 1 per prime: %s / %s" % ([DEG[("R0", p)] for p in S6], [DEG[("R1", p)] for p in S6]))
out("  [time] degree part %d ms" % t_deg)

# ---- N9b.1c passthrough ledger ----
out("--- N9b.1c Undefined(passthrough) ledger entries")


def kernel_call(op, p, a, b, br, ledger=None):
    r = KERNEL.dispatch_lane(op, p, a, b, br, ledger)
    return ("Ok" if r.ok else "U", r.val)


grid_calls = 0
mism = 0
for op in OPS12:
    for p in S6:
        for a in range(p):
            for b in range(p):
                for br in (0, 1):
                    grid_calls += 1
                    if kernel_call(op, p, a, b, br) != ref_op(op, p, a, b, br):
                        mism += 1
gate("N9b.1c", "1c.1", grid_calls == 9048 and mism == 0, "independent operator table equals kernel dispatch_lane on %s calls (12 ops x 377 (a,b) pairs x 2 branch bits); mismatches %d" % (fmt(grid_calls), mism))
d_und = [(p, a) for p in S6 for a in range(p) if kernel_call("D", p, a, 0, 0) == ("U", a)]
d_ok = sum(1 for p in S6 for a in range(p) for b in range(1, p) if kernel_call("D", p, a, b, 0)[0] == "Ok")
i_und = [p for p in S6 if kernel_call("I", p, 0, 0, 0) == ("U", 0)]
i_ok = sum(1 for p in S6 for a in range(1, p) if kernel_call("I", p, a, 0, 0)[0] == "Ok")
gate("N9b.1c", "1c.2", len(d_und) == 41 and d_ok == 336 and i_und == list(S6) and i_ok == 35,
     "D(a,0) Undefined(passthrough) with value a: %d entries over S6 (sum p = 41); D(a,b!=0) Ok: %d (sum p(p-1) = 336); I(0) Undefined(passthrough) value 0: %d primes %s; I(a!=0) Ok: %d (sum p-1 = 35)"
     % (len(d_und), d_ok, len(i_und), i_und, i_ok))
led = KERNEL.EmissionLedger()
exp = Counter()
for p in S6:
    for op in OPS12:
        pairs = [(a, b, br) for a in range(p) for b in range(p) for br in (0,)] if op in BINARY_OPS else \
                ([(a, 0, br) for a in range(p) for br in (0, 1)] if op == "R" else [(a, 0, 0) for a in range(p)])
        for a, b, br in pairs:
            kernel_call(op, p, a, b, br, led)
            st, _ = ref_op(op, p, a, b, br)
            exp["Undefined(passthrough)" if st == "U" else ("RepresentativeLoss" if op in ("X", "Y", "C") else "LaneLocal")] += 1
got = Counter(k for k, _ in led.entries)
gate("N9b.1c", "1c.3", got == exp and sum(got.values()) == 2549, "kernel EmissionLedger tallies %s equal tallies derived from D1 %s (total %d entries)" % (dict(got), dict(exp), sum(got.values())))


def mutated(op, p, a, b, br, kind):
    st, v = ref_op(op, p, a, b, br)
    if kind == "D0ok" and op == "D" and b % p == 0:
        return ("Ok", 0)
    if kind == "I0ok" and op == "I" and a % p == 0:
        return ("Ok", 0)
    if kind == "Rswap" and op == "R":
        return ref_op("R", p, a, b, br ^ 1)
    return (st, v)


for kind in ("D0ok", "I0ok", "Rswap"):
    cnt = 0
    for op in OPS12:
        for p in S6:
            for a in range(p):
                for b in range(p):
                    for br in (0, 1):
                        if mutated(op, p, a, b, br, kind) != kernel_call(op, p, a, b, br):
                            cnt += 1
    mutant("N9b.1c", "1c.m_" + kind, cnt > 0, "kernel-dispatcher mutant %s differs from the kernel on %d of %s calls (detected)" % (kind, cnt, fmt(grid_calls)))
r_und = {p: sum(1 for a in range(p) if kernel_call("R", p, a, 0, 0)[0] == "U") for p in S6}
out("  recorded: R non-residue Undefined(passthrough) entries per prime (one branch): %s (total over both branches %d)" % (r_und, 2 * sum(r_und.values())))
out("  recorded: ledger kinds are LaneLocal %d, RepresentativeLoss %d, Undefined(passthrough) %d (distinct-input grid, R with both branches)" % (got["LaneLocal"], got["RepresentativeLoss"], got["Undefined(passthrough)"]))

# ---- N9b.1d subcriticality ----
out("--- N9b.1d subcriticality arithmetic (rho(B5) = min(B5) = 3, STATED in d55a71ce line 86)")
rho = min(B5)
maxdeg = max(DEG[(n, p)] for n in ("A", "S", "M", "Q", "N", "_") for p in B5)
att = all(DEG[("M", p)] == maxdeg and DEG[("Q", p)] == maxdeg for p in B5)
gate("N9b.1d", "1d.1", maxdeg == 2 and att, "max degree over {A,S,M,Q,N,_} x B5 = %d, attained by M and Q at every p in B5" % maxdeg)
gate("N9b.1d", "1d.2", all(maxdeg < p for p in B5) and maxdeg < rho and rho == 3, "2 < p for every p in B5 %s and 2 < min(B5) = %d" % (list(B5), rho))
drop = {p: min(tuple(q for q in B5 if q != p)) for p in B5}
gate("N9b.1d", "1d.3", drop[3] == 5 and all(drop[p] == 3 for p in B5 if p != 3), "negative control (drop a lane): min(B5 without p) = %s; only dropping lane 3 moves the floor (3 -> 5)" % drop)
gate("N9b.1d", "1d.4", DEG[("M", 2)] == 2 and not (DEG[("M", 2)] < 2), "negative control (lane 2 inside): deg M on F_2 = %d and %d < 2 is false, so the floor condition fails at p = 2 (lane 2 is parked outside B5)" % (DEG[("M", 2)], DEG[("M", 2)]))
out("  not tested (DAG N9b.D2): the DKAM subcritical-degree theorem itself (Lean t_infinite_dkam_ns, notebook repo)")

# ---- N9b.1e Sqr ----
out("--- N9b.1e squaring (T12)")
sq_rows = {}
for p in S6 + (37,):
    img = Counter((a * a) % p for a in range(p))
    sq_rows[p] = (len(img), sorted(set(img.values())), img[0])
out("  p: (image size, preimage counts, preimages of 0): %s" % sq_rows)
two_to_one = all(sq_rows[p][0] == (p + 1) // 2 and sq_rows[p][1] == [1, 2] and sq_rows[p][2] == 1 for p in (3, 5, 7, 11, 13, 37))
gate("N9b.1e", "1e.1", two_to_one and [sq_rows[p][0] for p in B5] == [2, 3, 4, 6, 7], "image sizes %s = (p+1)/2 for p = %s; each nonzero image has 2 preimages, 0 has 1" % ([sq_rows[p][0] for p in B5], list(B5)))
gate("N9b.1e", "1e.2", sq_rows[13][0] == 7 and sq_rows[37][0] == 19, "stated fractions: %d/13 mod 13 and %d/37 mod 37" % (sq_rows[13][0], sq_rows[37][0]))
gate("N9b.1e", "1e.3", sq_rows[2][0] == 2 and sq_rows[2][1] == [1], "p = 2: squaring is the identity (image %d of 2, every value has 1 preimage)" % sq_rows[2][0])


def bijective1(f, p):
    return len({f(a) for a in range(p)}) == p


bij = {n: [bijective1(table_fun(n, p), p) for p in S6] for n in ("A", "S", "N", "_", "I", "Q")}
bij_a = [all(bijective1(lambda a, b=b: table_fun("A", p)(a, b), p) for b in range(p)) for p in S6]
bij_s = [all(bijective1(lambda a, b=b: table_fun("S", p)(a, b), p) for b in range(p)) for p in S6]
bij_m = [[bijective1(lambda a, b=b: table_fun("M", p)(a, b), p) for b in range(p)] for p in S6]
m_rule = all(row == [False] + [True] * (len(row) - 1) for row in bij_m)
gate("N9b.1e", "1e.4", all(bij[n][k] for n in ("N", "_", "I") for k in range(6)) and all(bij_a) and all(bij_s) and m_rule and not any(bij["Q"][k] for k in range(1, 6)),
     "N, _, I bijective on all 6 primes; A(.,b) and S(.,b) bijective for every b; M(.,b) bijective iff b != 0; Q not injective for the 5 odd primes (bijective on F_2: %s)" % bij["Q"][0])
mutant("N9b.1e", "1e.m1", not any(bij["Q"][1:]) and all(sq_rows[p][0] != (p - 1) // 2 for p in B5), "'Q is bijective' (the skill-text wording corrected by cram_skill_v2/REPORT.md line 36) and image size (p-1)/2 are both false on every odd prime")

# ---- N9b.1f (X,Y) ----
out("--- N9b.1f the pair (X,Y): computed facts; the word 'non-mutuality' has no definition (BLOCKED)")
xy = {}
for p in S6:
    fx, fy = table_fun("X", p), table_fun("Y", p)
    fib = Counter((fx(a, b), fy(a, b)) for a in range(p) for b in range(p))
    unordered = Counter((fx(a, b), fy(a, b)) for a in range(p) for b in range(a, p))
    sums = all(fx(a, b) + fy(a, b) == a + b and fx(a, b) * fy(a, b) == a * b for a in range(p) for b in range(p))
    xbij = [b for b in range(p) if bijective1(lambda a, b=b: fx(a, b), p)]
    ybij = [b for b in range(p) if bijective1(lambda a, b=b: fy(a, b), p)]
    dual = all(fx(a, b) == p - 1 - fy(p - 1 - a, p - 1 - b) for a in range(p) for b in range(p))
    xy[p] = (len(fib), sorted(set(fib.values())), sum(1 for v in fib.values() if v == 2), sorted(set(unordered.values())), sums, xbij, ybij, dual)
    out("  p=%2d: |image(X,Y)| = %3d (p(p+1)/2 = %3d); fiber sizes %s, two-element fibers %d (p(p-1)/2 = %d); unordered-pair fiber sizes %s; X+Y=a+b and X*Y=a*b: %s; X(.,b) bijective for b in %s; Y(.,b) bijective for b in %s; X = p-1-Y(p-1-a,p-1-b): %s"
        % (p, xy[p][0], p * (p + 1) // 2, xy[p][1], xy[p][2], p * (p - 1) // 2, xy[p][3], sums, xbij, ybij, dual))
facts_ok = all(xy[p][0] == p * (p + 1) // 2 and xy[p][2] == p * (p - 1) // 2 and xy[p][3] == [1] and xy[p][4] and xy[p][5] == [0] and xy[p][6] == [p - 1] and xy[p][7] for p in S6)
gate("N9b.1f", "1f.facts", facts_ok, "computed facts hold on all six primes (these do NOT decide the criterion; 'non-mutuality' / T13 is undefined, see DAG N9b.D1)")
out("[time] PART 1 %d ms" % ms_since(t_part))
