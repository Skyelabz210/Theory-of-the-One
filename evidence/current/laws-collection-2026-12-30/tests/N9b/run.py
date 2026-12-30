"""N9b run.py -- offline exact-integer batch (NOT a CRAM run): no Config or State of the corrected contract is built, so no preflight and
no contract controls run. Registered preregistration: tests/N9b/prereg.md (unchanged after registration).
Phase 9.1-9.3 of the nine-phase agenda: operator atlas and subcriticality, blindness removal (T30, T30b), Ramanujan cascade defect recovery,
Holte carry-chain observer. Exact integers and Fractions only; standard library only; no sampling (every sweep is exhaustive on its printed
window); every runtime inverse is pow(a, -1, p) (extended Euclid); the power x**(p-2) appears only as the named polynomial whose degree is
tested. The repository's historical kernel cram_contract_v3_4.py is imported read-only from the replay clone as the source implementation of
the 12 operators; nothing in it is edited or called except dispatch_lane, EmissionLedger and its constants.
"""
import hashlib
import importlib.util
import os
import sys
import time
from fractions import Fraction as F
from functools import reduce
from itertools import product
from math import comb, factorial, gcd

sys.dont_write_bytecode = True
S = "/tmp/claude-0/s/331309591101/scratchpad"
REPLAY = S + "/replay/repo"
KERNEL = REPLAY + "/evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_4.py"
M30 = 30030
S6 = (2, 3, 5, 7, 11, 13)
B5 = (3, 5, 7, 11, 13)
T_START = time.monotonic_ns()

RESULTS = {}   # cid -> list of (gid, ok)
FORCED = {}    # cid -> BLOCKED(...) status


def P(*a):
    print(*a, flush=True)


def G(cid, gid, ok, text):
    RESULTS.setdefault(cid, []).append((gid, bool(ok)))
    P("GATE %s %s %s" % (gid, "PASS" if ok else "FAIL", text))


def head(cid, title):
    P("")
    P("=" * 8 + " %s %s " % (cid, title) + "=" * 8)


def secs():
    return (time.monotonic_ns() - T_START) // 10 ** 9


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fmt(n):
    return "{:,}".format(n)


# =====================================================================================================================
P("N9b run: offline exact-integer batch (not a CRAM run). No contract Config/State is built; no preflight, no contract controls.")
P("Safe Basis S6 = (2, 3, 5, 7, 11, 13), M = 30,030, used only as the list of moduli the statements name; every dropped lane is a negative control.")
P("Ledger friction (once): the test ids T11..T49 belong to a notebook ledger (CRAM_Developer_Architect_Guide_v9_1.md / NINE65_v7) not in this repository; the statements are tested.")

head("SEARCH", "search record (path existence and sha256)")
repo_files = [
    "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_1.py",
    "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_2.py",
    "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_3.py",
    "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_4.py",
    "evidence/current/cram-research-cycle/f05/README.md",
    "evidence/current/cram-research-cycle/f05/PROOF.md",
    "evidence/current/cram-research-cycle/f05/check_exact.py",
    "evidence/current/cram-research-cycle/f05/receipts/exact-controls.log",
    "evidence/current/universal-cascade-2026-12-27/REPORT.md",
    "evidence/current/universal-cascade-2026-12-27/paper/universal_cascade_corrected.md",
    "evidence/current/universal-cascade-2026-12-27/scripts/qseries.py",
    "evidence/current/universal-cascade-2026-12-27/scripts/check_core.py",
    "evidence/current/universal-cascade-2026-12-27/scripts/check_arith.py",
    "evidence/current/universal-cascade-2026-12-27/scripts/eisenstein_fit.py",
    "evidence/current/universal-cascade-2026-12-27/scripts/check_eis_closed.py",
    "evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean",
    "tools/check_compendium_claims.py",
    "docs/reviews/2026-12-22-compendium-audit.md",
    "evidence/current/compendium-audit/claims.json",
    "evidence/current/compendium-audit/groupA.txt",
    "docs/ARCHITECTURE.md",
]
for rf in repo_files:
    p = REPLAY + "/" + rf
    P("  repo %-95s %s" % (rf, ("sha256 " + sha(p)) if os.path.exists(p) else "MISSING"))
man = {}
for line in open(S + "/work/inputs_manifest.tsv"):
    parts = line.rstrip("\n").split("\t")
    if len(parts) == 3 and parts[0] != "extracted_text_file":
        man[parts[0]] = parts[2]
for up in ("2b252e83-5th_operator_dec_30.txt", "8471fae9-Off_by_one.txt", "d55a71ce-5th_2.txt", "a058e47c-Cram__December_30.txt",
           "4c4150a3-universal_cascade_corrected.txt", "b8bfee48-universal_cascade_corrected_2.txt", "e64003ed-Prime_family_forced.txt"):
    p = S + "/uploads_txt/" + up
    if os.path.exists(p):
        h = sha(p)
        P("  upload %-55s %s" % (up, "OK sha256 %s (manifest %s)" % (h, "equal" if man.get(up) == h else "DIFFERENT")))
    else:
        P("  upload %-55s BLOCKED(input missing: %s); no gate reads it" % (up, up))
P("  grep note: no repository hit for D_poly, I_poly, subcritical, 248,832, 2,985,984 (search made before registration; recorded, not a gate)")

spec = importlib.util.spec_from_file_location("kernel_v3_4", KERNEL)
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
P("  kernel imported read-only: %s sha256 %s" % (KERNEL, sha(KERNEL)))


# =====================================================================================================================
# Part 1: operator atlas
# =====================================================================================================================
def inv_or0(a, p):
    a %= p
    return 0 if a == 0 else pow(a, -1, p)


def sqrt_roots(a, p):
    return [x for x in range(1, p) if (x * x) % p == a % p]


def my_op(op, p, a, b=0, bit=0):
    """independent table of D1: returns (status, value)"""
    a %= p
    b %= p
    if op == "A": return ("Ok", (a + b) % p)
    if op == "S": return ("Ok", (a - b) % p)
    if op == "M": return ("Ok", (a * b) % p)
    if op == "Q": return ("Ok", (a * a) % p)
    if op == "N": return ("Ok", (-a) % p)
    if op == "_": return ("Ok", a)
    if op == "D": return ("Ok", (a * pow(b, -1, p)) % p) if b else ("Undefined(passthrough)", a)
    if op == "I": return ("Ok", pow(a, -1, p)) if a else ("Undefined(passthrough)", 0)
    if op == "R":
        if a == 0: return ("Ok", 0)
        if p == 2: return ("Ok", a)
        r = sqrt_roots(a, p)
        return ("Ok", r[bit % len(r)]) if r else ("Undefined(passthrough)", a)
    if op == "X": return ("Ok", max(a, b))
    if op == "Y": return ("Ok", min(a, b))
    if op == "C": return ("Ok", 1 if 2 * a >= p else 0)
    raise ValueError(op)


def red1_A(f, p):
    """route A: c_0 = f(0), c_i = -sum_a f(a) a^(p-1-i) (i >= 1)"""
    c = [f(0) % p] + [0] * (p - 1)
    for i in range(1, p):
        e = p - 1 - i
        c[i] = (-sum(f(a) * (1 if e == 0 else pow(a, e, p)) for a in range(p))) % p
    return c


def ind_poly(a, p):
    """coefficients of 1 - (x - a)^(p-1) mod p (indicator of x = a)"""
    c = [0] * p
    for k in range(p):
        c[k] = (-comb(p - 1, k) * pow(-a, p - 1 - k, p)) % p
    c[0] = (c[0] + 1) % p
    return c


def red1_B(f, p):
    c = [0] * p
    for a in range(p):
        v = f(a) % p
        if v:
            ip = ind_poly(a, p)
            for k in range(p):
                c[k] = (c[k] + v * ip[k]) % p
    return c


def red2_A(f, p):
    def w(i, a):
        if i == 0:
            return 1 if a == 0 else 0
        e = p - 1 - i
        return (-(1 if e == 0 else pow(a, e, p))) % p
    c = {}
    for i in range(p):
        for j in range(p):
            s = 0
            for a in range(p):
                wa = w(i, a)
                if wa:
                    for b in range(p):
                        wb = w(j, b)
                        if wb:
                            s += f(a, b) * wa * wb
            c[(i, j)] = s % p
    return c


def red2_B(f, p):
    IP = [ind_poly(a, p) for a in range(p)]
    c = {(i, j): 0 for i in range(p) for j in range(p)}
    for a in range(p):
        for b in range(p):
            v = f(a, b) % p
            if v:
                for i in range(p):
                    if IP[a][i]:
                        for j in range(p):
                            if IP[b][j]:
                                c[(i, j)] = (c[(i, j)] + v * IP[a][i] * IP[b][j]) % p
    return c


def ev1(c, x, p):
    return sum(ci * pow(x, i, p) for i, ci in enumerate(c)) % p


def ev2(c, a, b, p):
    return sum(v * pow(a, i, p) * pow(b, j, p) for (i, j), v in c.items() if v) % p


def deg1(c):
    d = [i for i, v in enumerate(c) if v]
    return max(d) if d else -1


def deg2(c):
    d = [i + j for (i, j), v in c.items() if v]
    return max(d) if d else -1


def vdeg2(c):
    di = [i for (i, j), v in c.items() if v]
    dj = [j for (i, j), v in c.items() if v]
    return (max(di) if di else -1, max(dj) if dj else -1)


UN = ("Q", "N", "I", "_", "C")
BI = ("A", "S", "M", "D", "X", "Y")

head("N9b.1a", "schema counts (arithmetic)")
c5 = 1
for _ in range(5): c5 *= 12
c6 = 1
for _ in range(6): c6 *= 12
n5 = sum(1 for _ in product(range(12), repeat=5))
n6 = sum(1 for _ in product(range(12), repeat=6))
G("N9b.1a", "1a.1", c5 == 248832 and n5 == 248832, "12^5 = %s by multiplication, streamed words of length 5 over 12 letters = %s (stated 248,832)" % (fmt(c5), fmt(n5)))
G("N9b.1a", "1a.2", c6 == 2985984 and n6 == 2985984, "12^6 = %s, streamed words of length 6 = %s (stated 2,985,984)" % (fmt(c6), fmt(n6)))
k5 = [k for k in range(2, 201) if k ** 5 == 248832]
k6 = [k for k in range(2, 201) if k ** 6 == 2985984]
G("N9b.1a", "1a.3", k5 == [12] and k6 == [12] and 2 ** 10 * 3 ** 5 == 248832 and 2 ** 12 * 3 ** 6 == 2985984,
  "k in [2,200] with k^5 = 248,832: %s; with k^6 = 2,985,984: %s; 2^10*3^5 = %s, 2^12*3^6 = %s" % (k5, k6, fmt(2 ** 10 * 3 ** 5), fmt(2 ** 12 * 3 ** 6)))
alph = K.ALPHABET_12
ok4 = (len(set(alph)) == 12 and len(K.RING_CORE_OPS) == 6 and len(K.UNIT_INV_OPS) == 2 and len(K.BRANCH_OPS) == 1 and len(K.REPRESENTATIVE_OPS) == 3
       and set(K.RING_CORE_OPS) | set(K.UNIT_INV_OPS) | set(K.BRANCH_OPS) | set(K.REPRESENTATIVE_OPS) == set(alph))
G("N9b.1a", "1a.4", ok4, "kernel ALPHABET_12 = %s: %d distinct; ring-core %s, unit-inverse %s, branch %s, representative %s" % (
    "".join(alph), len(set(alph)), K.RING_CORE_OPS, K.UNIT_INV_OPS, K.BRANCH_OPS, K.REPRESENTATIVE_OPS))
G("N9b.1a", "1a.m", 11 ** 5 == 161051 and 13 ** 5 == 371293 and 161051 != 248832 and 371293 != 248832,
  "MUTANT alphabets 11 and 13 letters on 5 lanes give %s and %s, both != 248,832 (refused)" % (fmt(11 ** 5), fmt(13 ** 5)))
P("  recorded (HYPOTHESIS, not in the sources): what is counted is read as operator-assignment words, one letter per lane of B5 (5 lanes) and of S6 (6 lanes)")

head("N9b.1b", "reduced polynomial degrees (two routes, every point)")
t1 = secs()
TAB = {}     # (op, p) -> (deg, vdeg or None, poly)
checks_pts = 0
route_ok = True
fun1 = {}
fun2 = {}
for p in S6:
    fun1[p] = {
        "Q": (lambda p: lambda a: a * a % p)(p), "N": (lambda p: lambda a: (-a) % p)(p), "_": (lambda p: lambda a: a % p)(p),
        "I": (lambda p: lambda a: inv_or0(a, p))(p), "C": (lambda p: lambda a: 1 if 2 * a >= p else 0)(p),
        "R0": (lambda p: lambda a: my_op("R", p, a, 0, 0)[1])(p), "R1": (lambda p: lambda a: my_op("R", p, a, 0, 1)[1])(p),
        "Ipoly": (lambda p: lambda a: (a ** (p - 2)) % p if p > 2 else 1)(p),
    }
    fun2[p] = {
        "A": (lambda p: lambda a, b: (a + b) % p)(p), "S": (lambda p: lambda a, b: (a - b) % p)(p), "M": (lambda p: lambda a, b: a * b % p)(p),
        "X": (lambda p: lambda a, b: max(a, b))(p), "Y": (lambda p: lambda a, b: min(a, b))(p),
        "Dpass": (lambda p: lambda a, b: K.dispatch_lane("D", p, a, b).val)(p),
        "Dpoly": (lambda p: lambda a, b: (a * b ** (p - 2)) % p if p > 2 else a % p)(p),
    }
for p in S6:
    for nm, f in fun1[p].items():
        ca, cb = red1_A(f, p), red1_B(f, p)
        okp = all(ev1(ca, x, p) == f(x) % p for x in range(p))
        checks_pts += p
        route_ok &= (ca == cb) and okp
        TAB[(nm, p)] = (deg1(ca), None, ca)
    for nm, f in fun2[p].items():
        ca, cb = red2_A(f, p), red2_B(f, p)
        okp = all(ev2(ca, a, b, p) == f(a, b) % p for a in range(p) for b in range(p))
        checks_pts += p * p
        route_ok &= (ca == cb) and okp
        TAB[(nm, p)] = (deg2(ca), vdeg2(ca), ca)
G("N9b.1b", "1b.0", route_ok, "route A = route B coefficientwise and evaluation reproduces the table at every point: %d (function, prime) pairs, %s point evaluations" % (
    len(TAB), fmt(checks_pts)))
G("N9b.1b", "1b.1", all(TAB[(o, p)][0] == 1 for o in ("A", "S", "N", "_") for p in B5) and all(TAB[(o, p)][0] == 2 for o in ("M", "Q") for p in B5),
  "degrees on B5: A %s, S %s, N %s, _ %s (all 1); M %s, Q %s (all 2)" % tuple([TAB[(o, p)][0] for p in B5] for o in ("A", "S", "N", "_", "M", "Q")))
G("N9b.1b", "1b.2", TAB[("Q", 2)][0] == 1, "Q on F_2 has degree %d (x^2 = x)" % TAB[("Q", 2)][0])
dis = {}
agree = True
for p in B5:
    agree &= all((a * pow(b, -1, p)) % p == (a * b ** (p - 2)) % p == K.dispatch_lane("D", p, a, b).val for a in range(p) for b in range(1, p))
    dis[p] = sum(1 for a in range(p) if (a * 0 ** (p - 2)) % p != K.dispatch_lane("D", p, a, 0).val)
G("N9b.1b", "1b.3", all(TAB[("Dpoly", p)][0] == p - 1 for p in B5) and agree,
  "D_poly = a*b^(p-2): total degree %s on B5 (p-1 = %s); agrees with kernel D on every (a, b != 0); disagreements with kernel D at b = 0 (recorded): %s" % (
      [TAB[("Dpoly", p)][0] for p in B5], [p - 1 for p in B5], dis))
ip_ok = all(TAB[("I", p)][2] == TAB[("Ipoly", p)][2] and TAB[("I", p)][0] == p - 2 for p in B5)
G("N9b.1b", "1b.4", ip_ok, "reduced polynomial of kernel I (I(0) = 0) equals x^(p-2) coefficientwise; degree %s on B5 (p-2 = %s)" % (
    [TAB[("I", p)][0] for p in B5], [p - 2 for p in B5]))
G("N9b.1b", "1b.5", all(TAB[(o, p)][0] == p + 1 for o in ("X", "Y") for p in B5),
  "X degrees %s, Y degrees %s on B5 (p+1 = %s)" % ([TAB[("X", p)][0] for p in B5], [TAB[("Y", p)][0] for p in B5], [p + 1 for p in B5]))
G("N9b.1b", "1b.6", [TAB[("C", p)][0] for p in B5] == [2, 4, 6, 10, 12], "C degrees on B5 %s (stated T11 list 2, 4, 6, 10, 12)" % [TAB[("C", p)][0] for p in B5])
wrong = [("X", lambda p: p), ("Y", lambda p: p), ("C", lambda p: p - 2), ("I", lambda p: p - 1), ("Dpoly", lambda p: p), ("M", lambda p: 1), ("Q", lambda p: 1)]
ref = sum(1 for o, fd in wrong for p in B5 if TAB[(o, p)][0] != fd(p))
pert = []
for p in (5, 7, 11, 13):
    f = fun1[p]["Q"]
    g = (lambda f, p: lambda a: (f(a) + (1 if a == 1 else 0)) % p)(f, p)
    pert.append(deg1(red1_A(g, p)))
G("N9b.1b", "1b.m", ref == 35 and all(d > 2 for d in pert),
  "MUTANT statements refuted: %d of 35 (X deg p, Y deg p, C deg p-2, I deg p-1, D_poly deg p, M deg 1, Q deg 1 on 5 primes); Q table perturbed at one point has degree %s on p = 5, 7, 11, 13 (> 2)" % (ref, pert))
P("  recorded: full degree table (total degree, per-variable degrees for binary):")
for p in S6:
    row = []
    for o in ("A", "S", "M", "Dpass", "Dpoly", "X", "Y", "Q", "N", "_", "I", "C", "R0", "R1"):
        d, vd, _c = TAB[(o, p)]
        row.append("%s:%d%s" % (o, d, ("(%d,%d)" % vd) if vd else ""))
    P("   p=%2d " % p + " ".join(row))
P("  recorded: reduced degree of the kernel D with passthrough value a at b = 0: %s on S6 (= p for odd p; the stated p-1 is for D_poly)" % [TAB[("Dpass", p)][0] for p in S6])
if any(TAB[("Dpass", p)][0] == p for p in B5):
    P("  FRICTION: the kernel's D (passthrough value a at b = 0) has reduced degree p, not p-1; the stated p-1 holds for D_poly = a*b^(p-2) (value 0 at b = 0)")
P("  (N9b.1b: %d s)" % (secs() - t1))

head("N9b.1c", "Undefined(passthrough) ledger entries")
mism = 0
calls = 0
for op in alph:
    for p in S6:
        for a in range(p):
            for b in range(p):
                for bit in (0, 1):
                    calls += 1
                    r = K.dispatch_lane(op, p, a, b, branch_bit=bit)
                    if (r.status, r.val) != my_op(op, p, a, b, bit):
                        mism += 1
G("N9b.1c", "1c.1", mism == 0 and calls == 9048, "independent table vs kernel dispatch_lane (status and value): %s calls, %d mismatches" % (fmt(calls), mism))
dU = sum(1 for p in S6 for a in range(p) if K.dispatch_lane("D", p, a, 0).status == "Undefined(passthrough)" and K.dispatch_lane("D", p, a, 0).val == a)
dOk = all(K.dispatch_lane("D", p, a, b).status == "Ok" for p in S6 for a in range(p) for b in range(1, p))
iU = sum(1 for p in S6 if K.dispatch_lane("I", p, 0).status == "Undefined(passthrough)" and K.dispatch_lane("I", p, 0).val == 0)
iOk = all(K.dispatch_lane("I", p, a).status == "Ok" for p in S6 for a in range(1, p))
G("N9b.1c", "1c.2", dU == 41 and dOk and iU == 6 and iOk, "D(a,0) Undefined(passthrough) with value a: %d entries over S6 (sum p = 41), Ok for every b != 0: %s; I(0) Undefined(passthrough) value 0: %d entries, Ok for a != 0: %s" % (dU, dOk, iU, iOk))


def grid(p):
    for op in UN:
        for a in range(p):
            yield op, a, 0, 0
    for op in BI:
        for a in range(p):
            for b in range(p):
                yield op, a, b, 0
    for a in range(p):
        for bit in (0, 1):
            yield "R", a, 0, bit


L = K.EmissionLedger()
pred = {"Undefined(passthrough)": 0, "RepresentativeLoss": 0, "LaneLocal": 0}
ng = 0
for p in S6:
    for op, a, b, bit in grid(p):
        ng += 1
        K.dispatch_lane(op, p, a, b, branch_bit=bit, ledger=L)
        st, _v = my_op(op, p, a, b, bit)
        pred["Undefined(passthrough)" if st != "Ok" else ("RepresentativeLoss" if op in ("X", "Y", "C") else "LaneLocal")] += 1
obs = {k: sum(1 for e in L.entries if e[0] == k) for k in pred}
G("N9b.1c", "1c.3", obs == pred, "EmissionLedger tallies over the distinct-input grid (%s inputs: unary p each, binary p^2, R with two branch bits): kernel %s ; from D1 %s" % (fmt(ng), obs, pred))
Rnon = sum(1 for p in S6 for a in range(p) for bit in (0, 1) if my_op("R", p, a, 0, bit)[0] != "Ok")
P("  recorded: R non-residue Undefined(passthrough) entries over S6 with both bits = %d (R is not in the source's list)" % Rnon)


def mutant_dispatch(kind):
    def f(op, p, a, b=0, bit=0):
        r = K.dispatch_lane(op, p, a, b, branch_bit=bit)
        st, v = r.status, r.val
        if kind == "D0" and op == "D" and b % p == 0: st, v = "Ok", 0
        if kind == "I0" and op == "I" and a % p == 0: st, v = "Ok", 0
        if kind == "Rswap" and op == "R" and st == "Ok":
            rr = sqrt_roots(a, p)
            if len(rr) == 2: v = rr[(bit + 1) % 2]
        return st, v
    return f


det = {}
for kind in ("D0", "I0", "Rswap"):
    f = mutant_dispatch(kind)
    det[kind] = sum(1 for op in alph for p in S6 for a in range(p) for b in range(p) for bit in (0, 1) if f(op, p, a, b, bit) != my_op(op, p, a, b, bit))
G("N9b.1c", "1c.m", all(v > 0 for v in det.values()), "MUTANT dispatchers detected (mismatching calls vs the independent table): D(a,0)->Ok(0) %d, I(0)->Ok(0) %d, R branch swapped %d" % (det["D0"], det["I0"], det["Rswap"]))

head("N9b.1d", "subcriticality floor, arithmetic only")
mx = max(TAB[(o, p)][0] for o in ("A", "S", "M", "Q", "N", "_") for p in B5)
att = all(TAB[("M", p)][0] == 2 and TAB[("Q", p)][0] == 2 for p in B5)
G("N9b.1d", "1d.1", mx == 2 and att, "maximum degree over {A,S,M,Q,N,_} x B5 = %d, attained by M and Q on every p in B5: %s" % (mx, att))
G("N9b.1d", "1d.2", all(2 < p for p in B5) and 2 < min(B5) == 3, "2 < p for every p in B5 and 2 < min(B5) = %d (rho(B5) = 3, STATED in 5th_2 line 86)" % min(B5))
drops = {q: min(x for x in B5 if x != q) for q in B5}
G("N9b.1d", "1d.3", drops[3] == 5 and all(drops[q] == 3 for q in (5, 7, 11, 13)), "NEGATIVE CONTROL drop one lane of B5: min after dropping %s" % drops)
G("N9b.1d", "1d.4", TAB[("M", 2)][0] == 2 and not (2 < 2), "NEGATIVE CONTROL lane 2 inside: M has degree %d on F_2 and 2 < 2 is False (why lane 2 sits outside B5)" % TAB[("M", 2)][0])
P("  not tested here: the DKAM subcriticality theorem itself (DAG N9b.D2)")

head("N9b.1e", "squaring is 2-to-1")
img = {p: len({a * a % p for a in range(p)}) for p in S6 + (37,)}
pre_ok = all(sum(1 for a in range(p) if a * a % p == v) == (1 if v == 0 else 2) for p in (3, 5, 7, 11, 13, 37) for v in {a * a % p for a in range(p)})
G("N9b.1e", "1e.1", [img[p] for p in B5] == [2, 3, 4, 6, 7] and pre_ok, "image sizes of r -> r^2 on p = 3, 5, 7, 11, 13: %s; nonzero images have 2 preimages and 0 has 1 (also p = 37): %s" % ([img[p] for p in B5], pre_ok))
G("N9b.1e", "1e.2", F(img[13], 13) == F(7, 13) and F(img[37], 37) == F(19, 37), "image fractions %s/13 and %s/37 (stated 7/13, 19/37)" % (img[13], img[37]))
G("N9b.1e", "1e.3", all(a * a % 2 == a for a in range(2)), "p = 2: squaring is the identity (bijective)")


def bij(f, p):
    return len({f(a) for a in range(p)}) == p


b4 = all(bij(lambda a: (a + b) % p, p) and bij(lambda a: (a - b) % p, p) for p in S6 for b in range(p)) and all(bij(lambda a: (-a) % p, p) and bij(lambda a: a, p) and bij(lambda a: inv_or0(a, p), p) for p in S6)
mb = all(bij(lambda a: a * b % p, p) == (b != 0) for p in S6 for b in range(p))
qn = all(not bij(lambda a: a * a % p, p) for p in (3, 5, 7, 11, 13))
G("N9b.1e", "1e.4", b4 and mb and qn, "A(.,b), S(.,b), N, _, I bijective on every p of S6: %s; M(.,b) bijective iff b != 0: %s; Q not injective for odd p: %s" % (b4, mb, qn))
G("N9b.1e", "1e.m", (not all(bij(lambda a: a * a % p, p) for p in B5)) and all(img[p] != (p - 1) // 2 for p in B5),
  "MUTANT 'Q is bijective' refuted on B5; MUTANT image size (p-1)/2 refuted: %s vs %s" % ([img[p] for p in B5], [(p - 1) // 2 for p in B5]))

head("N9b.1f", "(X, Y) facts; the word 'non-mutuality'")
fx = True
for p in S6:
    ims = {}
    for a in range(p):
        for b in range(p):
            ims.setdefault((max(a, b), min(a, b)), []).append((a, b))
    two = sum(1 for v in ims.values() if len(v) == 2)
    unord = len({frozenset((a, b)) for a in range(p) for b in range(p)}) == len(ims)
    sums = all(max(a, b) + min(a, b) == a + b and max(a, b) * min(a, b) == a * b for a in range(p) for b in range(p))
    xb = [b for b in range(p) if bij(lambda a: max(a, b), p)]
    yb = [b for b in range(p) if bij(lambda a: min(a, b), p)]
    refl = all(max(a, b) == p - 1 - min(p - 1 - a, p - 1 - b) for a in range(p) for b in range(p))
    okp = len(ims) == p * (p + 1) // 2 and two == p * (p - 1) // 2 and unord and sums and xb == [0] and yb == [p - 1] and refl
    fx &= okp
    P("  p=%2d |image| = %d = p(p+1)/2, two-element fibers %d = p(p-1)/2, injective on unordered pairs %s, X+Y = a+b and XY = ab %s, a->X(a,b) bijective only for b in %s, a->Y(a,b) only for b in %s, X(a,b) = p-1-Y(p-1-a,p-1-b) %s" % (
        p, len(ims), two, unord, sums, xb, yb, refl))
G("N9b.1f", "1f.facts", fx, "computed facts of (X, Y) on every p of S6 hold as stated in the prereg")
FORCED["N9b.1f"] = "BLOCKED(definition of 'non-mutuality' and of the T13 claim not in this repo or the uploads)"
P("  STATUS BLOCKED: no source says which property of (X, Y) is asserted or what non-mutuality means; no reading is chosen (DAG N9b.D1)")


# =====================================================================================================================
# Part 2: blindness removal
# =====================================================================================================================
head("N9b.2a", "T30 single-lane model, brute force over 1,051,050 faults")
t2 = secs()
ADDR = {}
for x in range(M30):
    ADDR[tuple(x % p for p in S6)] = x
FX = []      # x of each fault
FR = []      # r' of each fault
FL = []      # lane of each fault
FV = []      # v < true residue flag
for x in range(M30):
    w = [x % p for p in S6]
    for li, p in enumerate(S6):
        for v in range(p):
            if v == w[li]:
                continue
            w2 = list(w)
            w2[li] = v
            FX.append(x)
            FR.append(ADDR[tuple(w2)])
            FL.append(p)
            FV.append(v < w[li])
NF = len(FX)
per_lane = {p: sum(1 for l in FL if l == p) for p in S6}
G("N9b.2a", "2a.1", NF == 1051050 and [per_lane[p] for p in S6] == [30030, 60060, 120120, 180180, 300300, 360360],
  "attempts per lane %s, total %s = 30,030 x 35 (stated 1,051,050)" % ([fmt(per_lane[p]) for p in S6], fmt(NF)))


def missed_bf(A, rule="diff"):
    if rule == "diff":
        return [sum(1 for i in range(NF) if FL[i] == p and (FR[i] - FX[i]) % A == 0) for p in S6]
    return [sum(1 for i in range(NF) if FL[i] == p and FR[i] % A == 0) for p in S6]


m11 = missed_bf(11)
G("N9b.2a", "2a.2", m11 == [30030, 60060, 120120, 180180, 0, 360360] and sum(m11) == 750750,
  "A = 11 misses per lane %s, total %s = 30,030 x 25 (stated 750,750 of 1,051,050)" % ([fmt(v) for v in m11], fmt(sum(m11))))
H = {}
for i in range(NF):
    d = FR[i] - FX[i]
    H[d] = H.get(d, 0) + 1
cls = {}
for p in S6:
    for c in range(1, p):
        for sg in (1, -1):
            cls[sg * (M30 // p) * c] = M30 - (M30 // p) * c
G("N9b.2a", "2a.3", len(H) == 70 and H == cls, "fault deltas d = r' - x form %d classes (70 = 2 x 35), each with M - (M/p)c faults: %s" % (len(H), H == cls))
vec = {A: missed_bf(A) for A in (4, 17, 121, 484)}
want = {4: [0, 20020, 48048, 77220, 136500, 166320], 17: [0] * 6, 121: [0, 0, 0, 0, 0, 9240], 484: [0] * 6}
G("N9b.2a", "2a.4", vec == want, "accepted vectors (repo receipt f05/receipts/exact-controls.log): A=4 %s, A=17 %s, A=121 %s, A=484 %s" % (vec[4], vec[17], vec[121], vec[484]))
mu1 = sum(missed_bf(11, "abs"))
mu2n = sum(1 for i in range(NF) if FV[i])
mu2m = sum(1 for i in range(NF) if FV[i] and (FR[i] - FX[i]) % 11 == 0)
G("N9b.2a", "2a.m", mu1 != 750750 and (mu2n, mu2m) != (1051050, 750750),
  "MUTANT acceptance 'A divides r'' gives %s misses for A = 11 (!= 750,750); MUTANT half set (v below the true residue) gives %s attempts and %s misses (!= stated)" % (fmt(mu1), fmt(mu2n), fmt(mu2m)))
P("  recorded: 750,750 = 30,030 x (1+2+4+6+12) = %s; 1,051,050 = 30,030 x (1+2+4+6+10+12) = %s" % (fmt(30030 * 25), fmt(30030 * 35)))
P("  (N9b.2a: %d s)" % (secs() - t2))

head("N9b.2b", "check moduli 17, 19, 23 and the sweep A in [1, 3000]")


def missed_h(A):
    return sum(v for d, v in H.items() if d % A == 0)


bf = {A: sum(missed_bf(A)) for A in (17, 19, 23)}
G("N9b.2b", "2b.1", bf == {17: 0, 19: 0, 23: 0}, "brute force: A = 17, 19, 23 miss %s of 1,051,050" % bf)
cop = [A for A in range(13, 3001) if gcd(A, M30) == 1]
G("N9b.2b", "2b.2", all(missed_h(A) == 0 for A in cop), "every A in [13,3000] coprime to M misses 0: %d moduli checked" % len(cop))
xs = list(range(1, 41)) + [121, 323, 484]
xc = [A for A in xs if sum(missed_bf(A)) != missed_h(A)]
G("N9b.2b", "2b.3", xc == [], "histogram misses = brute-force misses on %d cross-check moduli ([1,40], 121, 323, 484): mismatches %s" % (len(xs), xc))
zero = [A for A in range(2, 3001) if missed_h(A) == 0]
G("N9b.2b", "2b.4", zero[0] == 17, "smallest A >= 2 with 0 misses: %d (f05 receipt: 'First full-window clean detector A=17')" % zero[0])
G("N9b.2b", "2b.m", missed_h(13) == 690690 and missed_h(1) == 1051050, "MUTANT 'every A >= 13 suffices' refuted: A = 13 misses %s; MUTANT 'coprime alone suffices' refuted: A = 1 misses %s" % (fmt(missed_h(13)), fmt(missed_h(1))))
P("  recorded: zero-miss moduli in [2,3000] not coprime to M: %d, first %s" % (len([A for A in zero if gcd(A, M30) > 1]), [A for A in zero if gcd(A, M30) > 1][:15]))

head("N9b.2c", "T30b, 8-bit deltas")
inv8 = {A: sum(1 for d in range(1, 256) if d % A == 0) for A in (11, 17, 19, 23, 323)}
G("N9b.2c", "2c.1", inv8 == {11: 23, 17: 15, 19: 13, 23: 11, 323: 0}, "invisible deltas in [1,255]: %s (stated A = 17: 15; 323: 0)" % inv8)
bl17 = [d for d in range(1, 256) if d % 17 == 0]
pr = [q for q in range(256, 3001) if all(q % r for r in range(2, q) if r * r <= q)]
sees = all(d % A != 0 for A in pr + [323, 19] for d in bl17)
G("N9b.2c", "2c.2", sees and len(bl17) == 15, "the 15 blind deltas of 17 are all seen by every prime in (255,3000] (%d primes), by 323 and by 19: %s" % (len(pr), sees))
m0 = sum(1 for d in range(0, 256) if d % 17 == 0)
m1 = sum(1 for d in range(-127, 128) if d != 0 and d % 17 == 0)
m2 = sum(1 for d in range(1, 255) if d % 17 == 0)
G("N9b.2c", "2c.m", m0 != 15 and m1 != 15 and m2 != 15, "MUTANT windows give %d ([0,255]), %d (signed, no 0), %d ([1,254]): all != 15" % (m0, m1, m2))
P("  recorded: ordered pairs (x, x') in [0,255]^2, x != x', 17 | x' - x: %s" % fmt(sum(1 for a in range(256) for b in range(256) if a != b and (b - a) % 17 == 0)))

head("N9b.2d", "shared-factor blindness of a winding-based check")
XS = (0, 1, 12345, 29999, 30029, 30030, 30031, 60059, 90089)
idok = all(X % b == ((X % M30) % b + (M30 % b) * ((X // M30) % b)) % b for b in range(2, 401) for X in XS)
G("N9b.2d", "2d.1", idok, "transduction identity X mod b = ((X mod M) mod b + (M mod b)(K mod b)) mod b on 9 X x b in [2,400]")


def visible(X, b, e):
    K0 = X // M30
    return ((X % M30) % b + (M30 % b) * ((K0 + e) % b)) % b != X % b


inv = sum(1 for b in (3, 5, 11) for e in range(1, b) if all(not visible(X, b, e) for X in XS))
vis = sum(1 for b in (17, 19, 23) for e in range(1, b) if all(visible(X, b, e) for X in XS))
G("N9b.2d", "2d.2", inv == 16, "b in {3, 5, 11}: invisible corruptions %d of 16" % inv)
G("N9b.2d", "2d.3", vis == 56, "b in {17, 19, 23}: visible corruptions %d of 56" % vis)
law = all((not visible(X, b, e)) == (e % (b // gcd(M30, b)) == 0) for b in range(2, 401) for e in range(1, b) for X in XS)
G("N9b.2d", "2d.4", law, "for all b in [2,400], every e in [1,b) and the 9 X: invisible iff (b/gcd(M,b)) | e")
nowind = sum(1 for b in range(2, 401) if M30 % b for X in XS if (X % M30) % b != X % b)
G("N9b.2d", "2d.m", nowind > 0, "MUTANT formula without the winding term reproduces X mod b for b not dividing M: refuted at %d (b, X) points" % nowind)

head("N9b.2e", "dataset and ledger counts behind the blindness claims")


def fac(n):
    f, q = {}, 2
    while q * q <= n:
        while n % q == 0:
            f[q] = f.get(q, 0) + 1
            n //= q
        q += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


arith = (10510500 == 10 * 1051050 and fac(10510500) == {2: 2, 3: 1, 5: 3, 7: 2, 11: 1, 13: 1} and fac(6144) == {2: 11, 3: 1}
         and fac(5835) == {3: 1, 5: 1, 389: 1} and fac(5712) == {2: 4, 3: 1, 7: 1, 17: 1})
G("N9b.2e", "2e.arith", arith, "arithmetic only: 10,510,500 = 10 x 1,051,050 = %s; 6,144 = %s; 5,835 = %s; 5,712 = %s" % (fac(10510500), fac(6144), fac(5835), fac(5712)))
FORCED["N9b.2e"] = "BLOCKED(definitions not in this repo: the bell x2 dataset, the T46 fault set, the ten check moduli of T30)"
P("  STATUS BLOCKED: nothing fitted to the numbers (DAG N9b.D3, N9b.D4)")


# =====================================================================================================================
# Part 3: Ramanujan cascade (series code written independently of scripts/qseries.py)
# =====================================================================================================================
def smul(a, b, n):
    r = [0] * n
    for i, x in enumerate(a[:n]):
        if x:
            for j, y in enumerate(b[:n - i]):
                if y:
                    r[i + j] += x * y
    return r


def sinv(a, n):
    b = [0] * n
    b[0] = 1  # a[0] = 1 for every series inverted here
    assert a[0] == 1
    for k in range(1, n):
        b[k] = -sum(a[m] * b[k - m] for m in range(1, min(k, len(a) - 1) + 1))
    return b


def spow(a, e, n):
    if e < 0:
        a = sinv(a, n)
        e = -e
    r = [1] + [0] * (n - 1)
    base = (list(a) + [0] * n)[:n]
    while e:
        if e & 1:
            r = smul(r, base, n)
        e >>= 1
        if e:
            base = smul(base, base, n)
    return r


def theta3(n):
    r = [0] * n
    k = 0
    while k * k < n:
        r[k * k] += 1 if k == 0 else 2
        k += 1
    return r


def shift(a, k, n):
    return ([0] * k + list(a))[:n]


NS = 92
th3 = theta3(NS)
th4 = [c * (-1) ** i for i, c in enumerate(th3)]
A2 = smul(th3, th3, NS)


def tpowers(t, J, n):
    TP = [None, t]
    for _ in range(2, J + 1):
        TP.append(smul(TP[-1], t, n))
    return TP


def in_t(f, TP, J, n):
    """expand f (f[0] = 0) in powers of t = q + ...: f = sum_{j>=1} u_j t^j, returns u[0..J]"""
    rem = list(f[:n]) + [0] * max(0, n - len(f))
    u = [0] * (J + 1)
    for j in range(1, J + 1):
        u[j] = rem[j]
        if u[j]:
            tj = TP[j]
            for m in range(j, n):
                rem[m] -= u[j] * tj[m]
    return u


head("N9b.3a", "cascade objects, closed forms, Table 3")
t3 = secs()
r2 = [0] * NS
for x in range(-10, 11):
    for y in range(-10, 11):
        if x * x + y * y < NS:
            r2[x * x + y * y] += 1


def euler_prod(n, m, sg):
    r = [1] + [0] * (n - 1)
    k = 1
    while m * k < n:
        fct = [0] * n
        fct[0] = 1
        fct[m * k] -= sg ** (m * k)
        r = smul(r, fct, n)
        k += 1
    return r


fmq = euler_prod(NS, 1, -1)   # f(-q) = prod (1 - (-q)^k)
fq2 = euler_prod(NS, 2, 1)    # f(q^2)
Aeta = smul(spow(fmq, 4, NS), spow(fq2, -2, NS), NS)
Sh = [0] * NS
k = 0
while k * (k + 1) < NS:
    Sh[k * (k + 1)] += 1
    k += 1
tA = shift(smul(smul(spow(Sh, 4, NS), spow(th4, 4, NS), NS), spow(th3, -8, NS), NS), 1, NS)
tB = shift(smul(spow(fq2, 24, NS), spow(fmq, -24, NS), NS), 1, NS)
G("N9b.3a", "3a.1", A2 == r2 and A2 == Aeta and tA == tB, "to q^%d: A = theta^2 equals the brute-force r_2(n) %s and the eta form f(-q)^4/f(q^2)^2 %s; t from the eta product equals q S^4 theta_4^4/theta_3^8 %s" % (
    NS - 1, A2 == r2, A2 == Aeta, tA == tB))
T = tA
TP = tpowers(T, 60, NS)


def Lcol(s, j, n):
    """c_nj for n < len: [q^n] A^s t^j"""
    return smul(spow(A2, s, n), TP[j][:n], n)


def Linv_col(s, i, J, n):
    """(L_s^-1)_{n i} = [t^n] q^i A^-s, n = 0..J"""
    return in_t(shift(spow(A2, -s, n), i, n), TP, J, n)


ok32 = True
for s in range(-5, 40):
    As = spow(A2, s, 14)
    Ams = spow(A2, -s, 14)
    for i in range(1, 12):
        c = smul(As, TP[i][:14], 14)
        li = in_t(shift(Ams, i, 14), TP, i + 1, 14)
        ok32 &= (c[i + 1] == 4 * (s - 6 * i)) and (li[i + 1] == -4 * (s - 6 * i))
G("N9b.3a", "3a.2", ok32, "c_{j+1,j} = 4(s-6j) and (L_s^-1)_{i+1,i} = -4(s-6i) for s in [-5,40), i in [1,11]")
ok33 = True
for s in (-3, 0, 9, 11, 13, 15, 17, 30):
    d = 12
    Lm = [[Lcol(s, j, d + 1)[n] for j in range(1, d + 1)] for n in range(1, d + 1)]
    Minv = [[0] * d for _ in range(d)]
    for c in range(d):   # forward substitution, L unit lower triangular
        for r in range(d):
            Minv[r][c] = (1 if r == c else 0) - sum(Lm[r][k] * Minv[k][c] for k in range(r))
    for i in range(1, d + 1):
        col = Linv_col(s, i, d, d + 1)
        ok33 &= all(Minv[n - 1][i - 1] == col[n] for n in range(1, d + 1))
G("N9b.3a", "3a.3", ok33, "exact inverse of L_s by forward substitution = [t^n] q^i A^-s at d = 12 for s in {-3,0,9,11,13,15,17,30}")
cf = {2: lambda s: -4 * (s - 6), 3: lambda s: 4 * (2 * s * s - 47 * s + 213),
      4: lambda s: F(-16, 3) * (2 * s ** 3 - 105 * s ** 2 + 1657 * s - 6702),
      5: lambda s: F(2, 3) * (16 * s ** 4 - 1488 * s ** 3 + 49148 * s ** 2 - 649362 * s + 2468691),
      6: lambda s: F(-8, 15) * (16 * s ** 5 - 2320 * s ** 4 + 130220 * s ** 3 - 3456770 * s ** 2 + 41238699 * s - 150778530)}
UC = {s: Linv_col(s, 1, 9, 10) for s in range(-20, 61)}
ok34 = all(UC[s][j] == cf[j](s) for s in range(-20, 61) for j in (2, 3, 4, 5, 6))
G("N9b.3a", "3a.4", ok34 and 47 ** 2 - 8 * 213 == 505 == 5 * 101 and UC[9][2] == UC[11][2] + 8 == -12,
  "u_2 = -4(s-6), u_3 = 4(2s^2-47s+213) and the u_4, u_5, u_6 closed forms of scripts/check_core.py (sha256 %s) hold for every s in [-20,60]: %s; 47^2 - 8*213 = %d; u_2(9) = %d = u_2(11) + 8" % (
      sha(REPLAY + "/evidence/current/universal-cascade-2026-12-27/scripts/check_core.py")[:16], ok34, 47 ** 2 - 8 * 213, UC[9][2]))
T3 = {0: [24, 852, 35744, 1645794, 80415216, 4094489992, 214888573248],
      6: [0, 12, 576, 27450, 1357248, 69416728, 3648839040],
      9: [-12, -192, -6208, -249570, -11213352, -539261216, -27153163776],
      11: [-20, -248, -7904, -315770, -14138936, -678476272, -34111822528],
      13: [-28, -240, -7936, -319442, -14348232, -689687744, -34712141440],
      15: [-36, -168, -6816, -283626, -12917976, -625709456, -31645014336]}
t3c = {s: UC[s][2:9] for s in T3}
n42 = sum(1 for s in T3 for a, b in zip(T3[s], t3c[s]) if a == b)
u17 = Linv_col(17, 1, 6, 8)[1:7]
rows17 = [[Linv_col(17, i, 4, 6)[n] for i in range(1, n + 1)] for n in range(1, 5)]
G("N9b.3a", "3a.5", n42 == 42 and u17 == [1, -44, -32, -5056, -227266, -10662760] and rows17 == [[1], [-44, 1], [-32, -20, 1], [-5056, -236, 4, 1]],
  "Table 3: %d of 42 entries agree; u(17) = %s; rows of L_17^-1 = %s" % (n42, u17, rows17))
G("N9b.3a", "3a.m", t3c[11][6] != -34111822529 and t3c[11] != t3c[15],
  "MUTANT u_8(11) = -34,111,822,529 refused (computed %s); MUTANT s = 11 row against the computed s = 15 row refused" % fmt(t3c[11][6]))
P("  (N9b.3a: %d s)" % (secs() - t3))

head("N9b.3b", "Table VI lines and the cascade identity")


def euler_numbers(m):
    E = [1]
    for k in range(1, m + 1):
        E.append(-sum(comb(2 * k, 2 * i) * E[i] for i in range(k)))
    return E   # E[k] = E_{2k}


def chi4(n):
    return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def line(s, nmax, sign=True):
    """V(n) for n in [1,nmax], N_s, E_{s-1}"""
    E = euler_numbers((s - 1) // 2)[(s - 1) // 2]
    Ns = F(abs(E), 2)
    As = spow(A2, s, nmax + 1)
    V = {}
    for n in range(1, nmax + 1):
        sg = (-1) ** ((s - 1) // 2) if sign else 1
        a = sum(chi4(d) * d ** (s - 1) for d in divisors(n)) + sg * 2 ** (s - 1) * sum(chi4(n // d) * d ** (s - 1) for d in divisors(n))
        V[n] = Ns * As[n] - Ns * F(4, E) * a
    return V, Ns, E


EN = euler_numbers(7)
G("N9b.3b", "3b.1", EN[5] == -50521 and EN[7] == -199360981 and line(11, 1)[1] == F(50521, 2) and line(15, 1)[1] == F(199360981, 2),
  "Euler numbers E_10 = %s, E_14 = %s; N_11 = %s, N_15 = %s" % (fmt(EN[5]), fmt(EN[7]), line(11, 1)[1], line(15, 1)[1]))
LINES = {}
CN = {}
intok = True
for s in (7, 9, 11, 15):
    V, Ns, E = line(s, 60)
    LINES[s] = V
    intok &= all(V[n].denominator == 1 for n in V)
    d = (s - 1) // 4
    CN[s] = {j: Lcol(s, j, 61) for j in range(1, d + 1)}
G("N9b.3b", "3b.2", intok, "V(n) = N_s (r_2s(n) - [q^n] E_s) is an integer for n in [1,60], s in {7, 9, 11, 15}")
KV = {}
for s in (7, 9, 11, 15):
    d = (s - 1) // 4
    ks = []
    for n in range(1, d + 1):
        ks.append(LINES[s][n] - sum(CN[s][j][n] * ks[j - 1] for j in range(1, n)))
    KV[s] = [int(x) for x in ks]
want_k = {7: [728], 9: [24416, -256], 11: [1109416, -944768], 15: [5980796664, -42401497344, 1224439808]}
G("N9b.3b", "3b.3", KV == want_k, "triangular solve: k(7) = %s, k(9) = %s, k(11) = %s, k(15) = %s (paper's printed numbers)" % (KV[7], KV[9], KV[11], KV[15]))
idk = all(LINES[s][n] == sum(CN[s][j][n] * KV[s][j - 1] for j in range(1, (s - 1) // 4 + 1)) for s in KV for n in range(1, 61))
G("N9b.3b", "3b.4", idk, "cascade identity V(n) = sum_{j<=d} c_nj k_j for every n in [1,60] at s = 7, 9, 11, 15 (all residuals zero)")
br = 0
for s in (7, 9, 11, 15):
    kk = list(KV[s])
    kk[min(1, len(kk) - 1)] += 1
    br += any(LINES[s][n] != sum(CN[s][j][n] * kk[j - 1] for j in range(1, len(kk) + 1)) for n in range(1, 61))
nosg = sum(1 for s in (7, 11, 15) if line(s, 1, sign=False)[0][1] != KV[s][0])
G("N9b.3b", "3b.m", br == 4 and nosg == 3, "MUTANT k_2 + 1 (k_1 + 1 at s = 7, d = 1) breaks the identity at %d of 4 lines; dropping (-1)^((s-1)/2) breaks V(1) = k_1 at %d of 3 lines (s = 7, 11, 15; at s = 9 the sign is +1)" % (br, nosg))

head("N9b.3c", "defect series (Theorem 9), transduction, gcds")
t3c0 = secs()
PAIRS = [(11, 6144), (15, 7), (15, 6144), (11, 7), (9, 6144), (13, 6144)]
DATA = {}
for s in (9, 11, 13, 15):
    d = (s - 1) // 4
    V, _, _ = line(s, 39)
    C = {j: Lcol(s, j, 40) for j in range(1, 40)}
    ks = []
    for n in range(1, d + 1):
        ks.append(V[n] - sum(C[j][n] * ks[j - 1] for j in range(1, n)))
    u = Linv_col(s, 1, 39, 40)
    LI = {i: Linv_col(s, i, d, d + 1) for i in range(1, d + 1)}
    DATA[s] = (d, V, C, ks, u, LI)


def resid(s, kp, nmax=39):
    d, V, C, ks, u, LI = DATA[s]
    return {n: V[n] - sum(C[j][n] * kp[j - 1] for j in range(1, d + 1)) for n in range(1, nmax + 1)}


ok1 = True
for s, e in PAIRS:
    d, V, C, ks, u, LI = DATA[s]
    for i in range(1, d + 1):
        kp = list(ks)
        kp[i - 1] += e
        for n in range(i + 1, d + 1):
            kp[n - 1] = V[n] - sum(C[j][n] * kp[j - 1] for j in range(1, n))
            ok1 &= (kp[n - 1] - ks[n - 1] == LI[i][n] * e)
G("N9b.3c", "3c.1", ok1, "slip e_i at every i <= d, solving R_n = 0 for n in (i,d] gives k_n' - k_n = (L_s^-1)_ni e_i, for the six (s, e) pairs %s" % PAIRS)
ok2 = True
r1s = {}
KP = {}
for s, e in PAIRS:
    d, V, C, ks, u, LI = DATA[s]
    kp = [k + e * u[j] for j, k in enumerate(ks, start=1)]
    KP[(s, e)] = kp
    R = resid(s, kp)
    r1s[(s, e)] = R[1]
    pr_ = all(R[n] == 0 for n in range(2, d + 1)) and R[1] == -e
    pr_ &= all(R[n] == e * sum(C[j][n] * u[j] for j in range(d + 1, n + 1)) for n in range(d + 1, 40))
    ok2 &= pr_
G("N9b.3c", "3c.2", ok2, "R_1 = -e_1 (%s), R_2 = ... = R_d = 0, R_n = e_1 sum_{d<j<=n} c_nj u_j for d < n < 40 at all six pairs" % ", ".join("(%d,%d): %s" % (s, e, r1s[(s, e)]) for s, e in PAIRS))
R11 = resid(11, KP[(11, 6144)])
g38 = reduce(gcd, [abs(int(R11[n])) for n in range(3, 9)])
g39 = reduce(gcd, [abs(int(R11[n])) for n in range(3, 10)])
t9a = True
for s, e in PAIRS:
    d, V, C, ks, u, LI = DATA[s]
    R = resid(s, KP[(s, e)])
    for N_ in range(d + 1, 30):
        t9a &= reduce(gcd, [abs(int(R[n])) for n in range(d + 1, N_ + 1)]) == abs(e) * reduce(gcd, [abs(u[j]) for j in range(d + 1, N_ + 1)])
G("N9b.3c", "3c.3", g38 == 12288 and g39 == 6144 and t9a, "s = 11, e_1 = 6,144: gcd(R_3..R_8) = %s (stated 12,288 = 2 x 6,144), gcd(R_3..R_9) = %s = |e_1|; Theorem 9a for every N in (d,30) at the six pairs: %s" % (
    fmt(g38), fmt(g39), t9a))
rec = True
for s in (11, 15):
    d, V, C, ks, u, LI = DATA[s]
    for e in (6144, 7, -1, 1000003):
        kp = [k + e * u[j] for j, k in enumerate(ks, start=1)]
        rec &= (-resid(s, kp, 1)[1] == e)
G("N9b.3c", "3c.4", rec, "e_1 recovered as -R_1 exactly for e_1 in {6144, 7, -1, 1000003} at s = 11 and 15")
d, V, C, ks, u, LI = DATA[11]
kp2 = list(ks)
kp2[1] += 6144
R_k2 = resid(11, kp2, 1)[1]
u3w = list(u)
u3w[3] += 1
R = resid(11, KP[(11, 6144)])
bad_pred = any(R[n] != 6144 * sum(C[j][n] * u3w[j] for j in range(3, n + 1)) for n in range(3, 40))
G("N9b.3c", "3c.m", r1s[(11, 6144)] != 6144 and R_k2 == 0 and bad_pred,
  "MUTANT sign claim R_1 = +e_1 refuted (R_1 = %s); MUTANT slip in k_2: R_1 = %s (0, so the law reads k_1); MUTANT u_3 + 1 in the prediction breaks Theorem 9: %s" % (r1s[(11, 6144)], R_k2, bad_pred))
P("  (N9b.3c: %d s)" % (secs() - t3c0))

head("N9b.3d", "lane blindness and unblinded-lane selection")
t3d = secs()
LANES = (2, 3, 5, 7, 11, 13, 6, 10, 15, 30, 77, 143)
cnt = 0
lawok = True
for s in range(-40, 61):
    LI = {i: Linv_col(s, i, 9, 10) for i in range(1, 9)}
    for n in range(2, 10):
        for i in range(1, n):
            l = LI[i][n]
            for b in LANES:
                q = b // gcd(l, b)
                for e in range(0, 2 * b):
                    cnt += 1
                    lawok &= ((e % q != 0) == ((l * e) % b != 0))
G("N9b.3d", "3d.1", lawok, "lane b sees e_i iff e_i != 0 mod b/gcd((L_s^-1)_ni, b), equal to the direct test on %s checks (s in [-40,60], n in [2,9], i < n, 12 lanes, e in [0,2b))" % fmt(cnt))
oddp = [p for p in range(3, 200) if all(p % r for r in range(2, p) if r * r <= p)]
U2 = {s: Linv_col(s, 1, 2, 3)[2] for s in range(0, 200)}
st2 = all(((U2[s % p] % p) == 0) == (s % p == 6 % p) for p in oddp for s in range(p))
G("N9b.3d", "3d.2", st2 and U2[11] == -20 and U2[15] == -36 and U2[11] % 5 == 0 and U2[15] % 5 != 0,
  "step-2 law: odd p | u_2(s) iff s = 6 mod p for all %d odd primes below 200 (u_2 computed from the series for s in [0,200)); lane 5 blind at s = 11 (u_2 = %d), sees at s = 15 (u_2 = %d)" % (len(oddp), U2[11], U2[15]))
U3 = {s: Linv_col(s, 1, 3, 4)[3] for s in range(0, 104)}
blind3 = {p: [s for s in range(p) if U3[s] % p == 0] for p in (3, 5, 7, 11, 13, 19, 101)}
sq505 = {p: any((x * x - 505) % p == 0 for x in range(p)) for p in oddp if p < 104}
crit = {p: (any(U3[s] % p == 0 for s in range(p)) == sq505[p]) for p in sq505}
okc = all(crit.values())
G("N9b.3d", "3d.3", blind3[3] == [0, 1] and blind3[5] == [3] and blind3[7] == [1, 5] and blind3[11] == [] and blind3[13] == [] and blind3[19] == [4, 10] and blind3[101] == [37] and okc,
  "step-3 blind classes: %s; 'blind at step 3 for some s iff 505 is a square mod p (0 included)' holds for all %d odd primes below 104: %s (505 = 0 mod 5 and mod 101)" % (
      blind3, len(crit), okc))
P("  note: the criterion holds at p = 5 too (505 = 0 mod 5, blind class {3}); the paper says it holds for all 26 odd primes below 105; lane 2 divides 4 | u_3 always")
e1 = 6144
see = {}
for s in (11, 15):
    LI1 = Linv_col(s, 1, 9, 10)
    see[s] = {n: [b for b in S6 if (LI1[n] * e1) % b != 0] for n in range(2, 10)}
G("N9b.3d", "3d.4", U2[11] * e1 == -122880 and (-122880) % 5 == 0 and U2[15] * e1 == -221184 and (-221184) % 5 != 0
  and all(b in see[s][3] for s in (11, 15) for b in (11, 13)),
  "e_1 = 6,144: step-2 offsets u_2(11) e_1 = %s (lane 5 blind), u_2(15) e_1 = %s (lane 5 sees); lanes 11 and 13 see step 3 at s = 11 and 15" % (fmt(U2[11] * e1), fmt(U2[15] * e1)))
for s in (11, 15):
    P("  recorded: s = %d, e_1 = 6,144, lanes of S6 that see the step-n offset: %s" % (s, see[s]))
r1see = [b for b in S6 if 6144 % b != 0]
r1see1 = [b for b in S6 if 1 % b != 0]
G("N9b.3d", "3d.5", r1see == [5, 7, 11, 13] and r1see1 == list(S6), "R_1 = -6,144 is seen by lanes %s (lanes 2 and 3 divide it); a slip e_1 = 1 is seen by %s" % (r1see, r1see1))
P("  FRICTION (wording): 'reading R_1 directly restores full visibility' holds lane by lane only for slips coprime to the lane; for e_1 = 6,144 = 2^11 x 3 lanes 2 and 3 do not see R_1")
mu_a = blind3[3] != [0, 2]
mu_b = blind3[11] == []
mu_c = not all(((U2[s % p] % p) == 0) == (s % p == 5 % p) for p in oddp for s in range(p))
G("N9b.3d", "3d.m", mu_a and mu_b and mu_c, "MUTANT 'lane 3 blind iff s = 0, 2 mod 3' refuted; MUTANT 'lane 11 blind at step 3 for some s' refuted; MUTANT step-2 law with s = 5 mod p refuted")
P("  (N9b.3d: %d s)" % (secs() - t3d))

head("N9b.3e", "lane 2 parity steps")
t3e = secs()
odd_ok = True
mod4_ok = True
U0 = Linv_col(0, 1, 34, 40)
oddset0 = [n for n in range(2, 35) if U0[n] % 2]
for s in range(-16, 49):
    us = Linv_col(s, 1, 34, 40)
    odd_ok &= [n for n in range(2, 35) if us[n] % 2] == [9, 17, 33]
    mod4_ok &= all((us[n] - U0[n]) % 4 == 0 for n in range(1, 35))
G("N9b.3e", "3e.1", odd_ok, "u_n(s) odd exactly for n in {9, 17, 33} (n in [2,34]) for every s in [-16,48]; at s = 0: %s" % oddset0)
G("N9b.3e", "3e.2", mod4_ok, "u_n(s) = u_n(0) mod 4 for n in [1,34], s in [-16,48] (the paper's Theorem 10; the doc cites Theorem 14)")
U049 = Linv_col(0, 1, 49, 51)
P("  recorded: odd steps of u_n(0) for n in [1,49] (series to order 51): %s" % [n for n in range(1, 50) if U049[n] % 2])
G("N9b.3e", "3e.m", U049[49] % 2 == 0, "MUTANT exception set {9,17,33,49} refuted iff u_49(0) is even (series extended to order 51 for this control only, s = 0): u_49(0) mod 2 = %d" % (U049[49] % 2))
if U049[49] % 2:
    P("  FINDING: u_49(0) is odd, so the 'mutant' set {9,17,33,49} is not refuted at n = 49; the repository's own record (universal-cascade outputs/check_arith.json) lists the odd steps <= 200 as 1, 9, 17, 33, 49, 57, 89, ..., so n = 49 is a true odd step; the mutant was mis-specified in the prereg (the claim under test, {9, 17, 33} for n <= 34, holds)")
P("  (N9b.3e: %d s)" % (secs() - t3e))

head("N9b.3f", "wording check of the lane-2 sentence (5th_2 section 4.1)")
u11 = UC[11]
m4 = {n: u11[n] % 4 for n in range(2, 9)}
G("N9b.3f", "3f.1", all(v == 0 for v in m4.values()), "u_n(11) mod 4 for n in [2,8]: %s (EXPECTED to fail at n = 5: u_5(11) = %s)" % (m4, fmt(u11[5])))


def v2(x):
    x = abs(x)
    c = 0
    while x and x % 2 == 0:
        x //= 2
        c += 1
    return c


P("  what holds: u_n(11) even for n in [2,8]: %s (lane 2 blind, mod 2); 2-adic valuations %s" % (all(u11[n] % 2 == 0 for n in range(2, 9)), {n: v2(u11[n]) for n in range(2, 9)}))


# =====================================================================================================================
# Part 4: Holte carry chain
# =====================================================================================================================
def euler_row(n):
    Am = {(1, 0): 1}
    for m in range(2, n + 1):
        for j in range(m):
            Am[(m, j)] = (j + 1) * Am.get((m - 1, j), 0) + (m - j) * Am.get((m - 1, j - 1), 0)
    return [Am[(n, j)] for j in range(n)]


def counts(n, M, w=None):
    """C[i][j] = number of digit n-tuples (digit weights w, default 1) taking carry i to carry j"""
    w = w or [1] * M
    W = [1]
    for _ in range(n):
        Lw = len(W) + M - 1
        nw = [0] * Lw
        for a, va in enumerate(W):
            if va:
                for dgt in range(M):
                    if w[dgt]:
                        nw[a + dgt] += va * w[dgt]
        W = nw
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for s, ws in enumerate(W):
            C[i][(i + s) // M] += ws
    return C


def counts_fast(n, M):
    W = [1]
    for _ in range(n):
        pre = [0]
        for v in W:
            pre.append(pre[-1] + v)
        Lw = len(W) + M - 1
        W = [pre[min(s + 1, len(W))] - pre[max(0, s - M + 1)] for s in range(Lw)]
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        row = C[i]
        for s, ws in enumerate(W):
            row[(i + s) // M] += ws
    return C


def Pmat(n, M):
    C = counts_fast(n, M)
    tot = M ** n
    return [[F(C[i][j], tot) for j in range(n)] for i in range(n)]


def pi_vec(n):
    return [F(a, factorial(n)) for a in euler_row(n)]


head("N9b.4a", "chain definition, Eulerian numbers, oracles")
t4 = secs()


def descents(perm):
    return sum(1 for a, b in zip(perm, perm[1:]) if a > b)


from itertools import permutations
eu_ok = all([sum(1 for pm in permutations(range(n)) if descents(pm) == j) for j in range(n)] == euler_row(n) for n in range(1, 9))
eu2 = all(sum(euler_row(n)) == factorial(n) and euler_row(n) == euler_row(n)[::-1] for n in range(1, 13))
G("N9b.4a", "4a.1", eu_ok and eu2, "Eulerian recurrence = descent counts of permutations for n <= 8: %s; row sums n! and symmetry for n <= 12: %s" % (eu_ok, eu2))
WIN = [(2, M) for M in range(2, 31)] + [(3, M) for M in range(2, 28)] + [(4, M) for M in range(2, 12)] + [(5, M) for M in range(2, 8)] + [(6, M) for M in range(2, 6)] + \
      [(7, M) for M in range(2, 5)] + [(8, 2), (8, 3), (9, 2), (9, 3), (10, 2), (11, 2), (12, 2)]
dir_ok = True
for n, M in WIN:
    Cd = [[0] * n for _ in range(n)]
    for tup in product(range(M), repeat=n):
        sm = sum(tup)
        for i in range(n):
            Cd[i][(i + sm) // M] += 1
    dir_ok &= (Cd == counts_fast(n, M))
G("N9b.4a", "4a.2", dir_ok, "prefix-sum chain = direct enumeration of all M^n digit tuples on %d (n, M) pairs with M^n <= 20,000" % len(WIN))
P36 = Pmat(2, 36)
post = [0, 0]
for d1 in range(36):
    for d2 in range(36):
        sm = d1 + d2
        if sm % 36 == 0:
            post[sm // 36] += 1
mu = lambda s: sum(1 for d1 in range(36) for d2 in range(36) if d1 + d2 == s)
Td = [mu(36 * j + 0 - 0) for j in range(2)]
G("N9b.4a", "4a.3", P36 == [[F(37, 72), F(35, 72)], [F(35, 72), F(37, 72)]] and [F(x, sum(post)) for x in post] == [F(1, 36), F(35, 36)] == [F(x, sum(Td)) for x in Td] and P36[0][0] == F(37, 72),
  "(M, n) = (36, 2): P = %s; posterior after digit 0 at carry 0 = %s (direct over the 1,296 pairs) = %s (from T_d); P(0|0) = (M+1)/(2M) = %s" % (
      [[str(x) for x in r] for r in P36], [str(F(x, sum(post))) for x in post], [str(F(x, sum(Td))) for x in Td], P36[0][0]))
mbreak = True
for n in range(3, 6):
    for M in range(2, 6):
        pi = pi_vec(n)
        w = [2] + [1] * (M - 1)
        Cw = counts(n, M, w)
        tot = (M + 1) ** n
        Pw = [[F(Cw[i][j], tot) for j in range(n)] for i in range(n)]
        s1 = [sum(pi[i] * Pw[i][j] for i in range(n)) for j in range(n)] != pi
        # carry rule floor((c+S)/(M+1)) on the same digit law
        W = [1]
        for _ in range(n):
            nw = [0] * (len(W) + M - 1)
            for a, va in enumerate(W):
                for dgt in range(M):
                    nw[a + dgt] += va
            W = nw
        C2 = [[0] * n for _ in range(n)]
        for i in range(n):
            for s, ws in enumerate(W):
                j = (i + s) // (M + 1)
                C2[i][j] += ws
        P2_ = [[F(C2[i][j], M ** n) for j in range(n)] for i in range(n)]
        s2 = [sum(pi[i] * P2_[i][j] for i in range(n)) for j in range(n)] != pi
        mbreak &= s1 and s2
G("N9b.4a", "4a.m", mbreak, "MUTANT digit law with digit 0 doubled and MUTANT carry rule floor((c+S)/(M+1)) each break stationarity of the Eulerian vector for every (n, M) in [3,5] x [2,5]")

head("N9b.4b", "Eulerian stationary law and eigenvalues M^-r")


def charpoly(Am):
    n = len(Am)
    c = [F(0)] * (n + 1)
    c[n] = F(1)
    Mk = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AM = [[sum(Am[i][l] * Mk[l][j] for l in range(n)) for j in range(n)] for i in range(n)]
        Mk = [[AM[i][j] + (c[n - k + 1] if i == j else 0) for j in range(n)] for i in range(n)]
        AMk = [[sum(Am[i][l] * Mk[l][j] for l in range(n)) for j in range(n)] for i in range(n)]
        c[n - k] = -sum(AMk[i][i] for i in range(n)) / k
    return c   # c[k] coefficient of x^k


def prodpoly(roots):
    p = [F(1)]
    for r in roots:
        q = [F(0)] * (len(p) + 1)
        for i, a in enumerate(p):
            q[i + 1] += a
            q[i] -= a * r
        p = q
    return p


st_ok = ev_ok = True
mut_ev = mut_pi = 0
npairs = 0
for n in range(2, 10):
    pi = pi_vec(n)
    for M in range(2, 11):
        npairs += 1
        Pm = Pmat(n, M)
        st_ok &= [sum(pi[i] * Pm[i][j] for i in range(n)) for j in range(n)] == pi and sum(pi) == 1
        cp = charpoly(Pm)
        ev_ok &= cp == prodpoly([F(1, M ** r) for r in range(n)])
        mut_ev += cp != prodpoly([F(1, (M + 1) ** r) for r in range(n)])
        if n >= 3:
            pb = [F(comb(n - 1, j), 2 ** (n - 1)) for j in range(n)]
            mut_pi += [sum(pb[i] * Pm[i][j] for i in range(n)) for j in range(n)] != pb
st30 = all([sum(pi_vec(n)[i] * F(c, 30030 ** n) for i, c in enumerate(col)) for col in zip(*counts_fast(n, 30030))] == pi_vec(n) for n in range(2, 10))
G("N9b.4b", "4b.1", st_ok and st30, "pi_j = A(n,j)/n! is stationary and sums to 1 on all %d pairs (n in [2,9], M in [2,10]): %s; and at M = 30,030 by direct counting for n in [2,9]: %s" % (npairs, st_ok, st30))
G("N9b.4b", "4b.2", ev_ok, "characteristic polynomial of P = prod_{r<n} (x - M^-r) exactly (Faddeev-LeVerrier in Fractions) on all %d pairs" % npairs)
P313 = Pmat(3, 13)
P236 = Pmat(2, 36)
G("N9b.4b", "4b.3", charpoly(P313) == prodpoly([F(1), F(1, 13), F(1, 169)]) and pi_vec(3) == [F(1, 6), F(2, 3), F(1, 6)] and charpoly(P236) == prodpoly([F(1), F(1, 36)]) and pi_vec(2) == [F(1, 2), F(1, 2)],
  "(M, n) = (13, 3): eigenvalues {1, 1/13, 1/169}, pi = (1/6, 2/3, 1/6); (36, 2): {1, 1/36}, (1/2, 1/2)")
G("N9b.4b", "4b.4", st_ok and ev_ok, "the 49-pair T15 window n, M in [2,8] is a subset of the %d pairs above (49 of %d)" % (npairs, npairs))
G("N9b.4b", "4b.m", mut_ev == npairs and mut_pi == 7 * 9, "MUTANT eigenvalues (M+1)^-r refuted on %d of %d pairs; MUTANT pi = binom(n-1,j)/2^(n-1) not stationary on %d of %d pairs with n >= 3" % (mut_ev, npairs, mut_pi, 7 * 9))
P("  not reproducible: the '156 checks' of T15e (definition absent; DAG N9b.D5); this run checks %d pairs" % npairs)
P("  (N9b.4a-4b: %d s)" % (secs() - t4))

head("N9b.4c", "detailed balance n <= 3, directed flux at n = 4, circulation")
t4c = secs()


def Jmat(n, M):
    C = counts_fast(n, M)
    pi = pi_vec(n)
    tot = M ** n
    return [[pi[i] * F(C[i][j], tot) - pi[j] * F(C[j][i], tot) for j in range(n)] for i in range(n)]


MW = list(range(2, 41)) + [30030]
JJ = {(n, M): Jmat(n, M) for n in range(2, 10) for M in MW}
db = all(all(x == 0 for row in JJ[(n, M)] for x in row) for n in (2, 3) for M in MW)
G("N9b.4c", "4c.1", db, "n = 2, 3: J_ij = 0 for every pair at every M in [2,40] and 30,030")
f4 = True
for M in MW:
    J = JJ[(4, M)]
    v = F(M * M - 1, 144 * M ** 3)
    f4 &= (J[0][1] == -v and J[1][3] == -v and J[0][2] == v and J[2][3] == v and J[0][3] == 0 and J[1][2] == 0 and all(sum(J[i]) == 0 for i in range(4)))
    f4 &= J[0][2] > 0 and J[2][3] > 0 and J[3][1] > 0 and J[1][0] > 0
G("N9b.4c", "4c.2", f4, "n = 4: J_01 = J_13 = -(M^2-1)/(144M^3), J_02 = J_23 = +(M^2-1)/(144M^3), J_03 = J_12 = 0, net flow cycle 0->2->3->1->0, row sums 0, at every M of the window")
nz = all(any(x != 0 for row in JJ[(n, M)] for x in row) for n in range(5, 10) for M in MW)
G("N9b.4c", "4c.3", nz, "n in [5,9]: some J_ij != 0 at every M of the window")


def circ(J):
    n = len(J)
    return sum(abs(J[i][j]) for i in range(n) for j in range(i + 1, n))


c4 = all(circ(JJ[(4, M)]) == F(M * M - 1, 36 * M ** 3) for M in MW)
c10 = [circ(JJ[(n, 10)]) for n in range(2, 7)]
G("N9b.4c", "4c.4", c4 and c10 == [0, 0, F(11, 4000), F(231, 200000), F(119251, 60000000)], "C(M,4) = (M^2-1)/(36M^3) on the window: %s; C(10,n) n = 2..6: %s" % (c4, [str(x) for x in c10]))
J10 = JJ[(4, 10)]
half = sum(max(J10[i][j], 0) for i in range(4) for j in range(i + 1, 4))
G("N9b.4c", "4c.m", J10[0][1] != -F(99, 143 * 1000) and half == F(11, 8000) and half != c10[2] and not (J10[0][1] > 0 and J10[1][3] > 0),
  "MUTANT 143 in place of 144 refused; MUTANT positive currents over i<j only gives %s at M = 10, n = 4 (half of %s); MUTANT reversed cycle 0->1->3->2->0 refused" % (half, c10[2]))
j01 = JJ[(4, 30030)][0][1]
P("  recorded: J_01 at M = 30,030 = %s; 30,030^2 - 1 = %s = 30,029 x 30,031: %s; 30,031 = 59 x 509: %s" % (j01, fmt(30030 ** 2 - 1), 30030 ** 2 - 1 == 30029 * 30031, 59 * 509 == 30031))
P("  (N9b.4c: %d s)" % (secs() - t4c))

head("N9b.4d", "polynomial laws for n = 4..12 (exact interpolation)")
t4d = secs()


def interp(xs, ys):
    n = len(xs)
    dd = [F(y) for y in ys]
    coef = [dd[0]]
    for k in range(1, n):
        dd = [(dd[i + 1] - dd[i]) / (xs[i + k] - xs[i]) for i in range(len(dd) - 1)]
        coef.append(dd[0])
    poly = [F(0)]
    for k in range(n - 1, -1, -1):
        new = [F(0)] * (len(poly) + 1)
        for i, c in enumerate(poly):
            new[i + 1] += c
            new[i] -= c * xs[k]
        new[0] += coef[k]
        poly = new
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def pev(poly, x):
    r = F(0)
    for c in reversed(poly):
        r = r * x + c
    return r


def pdiv_x2m1(p):
    """p / (x^2 - 1): returns (quotient, remainder-is-zero)"""
    p = list(p)
    if len(p) < 3:
        return None, all(c == 0 for c in p)
    q = [F(0)] * (len(p) - 2)
    for k in range(len(p) - 1, 1, -1):
        q[k - 2] = p[k]
        p[k - 2] += p[k]
        p[k] = 0
    return q, p[0] == 0 and p[1] == 0


NIJ = {}
PIJ = {}
DEG4D = {}
g1 = g2 = g3 = g4 = g5 = True
mut_nodes = True
pairs = 0
for n in range(4, 13):
    pi = pi_vec(n)
    xs = list(range(2, n + 3))
    hold = list(range(n + 3, n + 9))
    Cs = {M: counts_fast(n, M) for M in xs + hold + [1, 30030]}
    Nf = lambda M, i, j: pi[i] * Cs[M][i][j] - pi[j] * Cs[M][j][i]
    anyfail = False
    surv_n = 0
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            Pp = interp(xs, [Nf(M, i, j) for M in xs])
            NIJ[(n, i, j)] = Pp
            if i < j:
                pairs += 1
                g1 &= all(pev(Pp, M) == Nf(M, i, j) for M in hold + [1, 30030])
                g2 &= Pp[0] == 0 and len(Pp) - 2 <= n
                p_ = Pp[1:] if len(Pp) > 1 else [F(0)]
                PIJ[(n, i, j)] = p_
                _q, okd = pdiv_x2m1(p_)
                g3 &= okd
                Pq = interp(xs[:-1], [Nf(M, i, j) for M in xs[:-1]])
                if any(pev(Pq, M) != Nf(M, i, j) for M in hold):
                    anyfail = True
                else:
                    surv_n += 1
    mut_nodes &= anyfail
    DEG4D[n] = (max(len(NIJ[(n, i, j)]) - 1 for i in range(n) for j in range(n) if i != j), anyfail, surv_n, n * (n - 1) // 2)
    for i in range(n):
        for j in range(n):
            if i != j:
                g4 &= NIJ[(n, n - 1 - i, n - 1 - j)] == NIJ[(n, i, j)]
                if j == n - 1 - i:
                    g5 &= all(c == 0 for c in NIJ[(n, i, j)])
    for i in range(n):
        for j in range(n):
            if i != j and i < j:
                PIJ[(n, j, i)] = [-c for c in PIJ[(n, i, j)]]
G("N9b.4d", "4d.1", g1, "%d unordered pairs over n = 4..12 interpolated from M = 2..n+2 agree at the 6 held-out M, at M = 1 and at M = 30,030 (direct counting)" % pairs)
G("N9b.4d", "4d.2", g2, "N_ij(0) = 0 for every pair, so p_ij = N_ij/x is a polynomial of degree <= n")
G("N9b.4d", "4d.3", g3, "(x^2 - 1) divides p_ij for every pair, n = 4..12")
G("N9b.4d", "4d.4", g4, "centrosymmetry N_{n-1-i,n-1-j} = N_ij as polynomials")
G("N9b.4d", "4d.5", g5, "anti-diagonal N_{i,n-1-i} = 0 identically")
slip = all(any(NIJ[(n, n - 1 - i, j)] != NIJ[(n, i, j)] for i in range(n) for j in range(n) if i != j and n - 1 - i != j) for n in range(4, 13))
G("N9b.4d", "4d.m", slip and mut_nodes, "MUTANT index-slip law J_{n-1-i,j} = J_ij fails at every n: %s; MUTANT fit with n nodes fails a held-out check for at least one pair at every n: %s" % (slip, mut_nodes))
P("  recorded per n: (max degree of N_ij, n-node fit fails a held-out check for some pair, pairs whose n-node fit passes every held-out check, pairs): %s" % DEG4D)
if not mut_nodes:
    P("  FINDING: deg N_ij <= n-1 at every n tested, so n nodes are not 'one too few' (n nodes determine N_ij exactly); the registered mutant cannot fail; deg p_ij <= n-2")
P("  not claimed: an all-n proof (Open Obligation O10, DAG N9b.D6); each statement is exact for the single n by interpolation plus the polynomial structure D9")
P("  (N9b.4d: %d s)" % (secs() - t4d))

head("N9b.4e", "reflection law, -M reading")


def neg_arg(p):
    return [c if i % 2 == 0 else -c for i, c in enumerate(p)]


def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


refl_neg = 0
tot35 = 0
refl_neg_x = 0
tot_x = 0
mut_sign = 0
refl_same = 0
for n in range(4, 13):
    for j in range(1, n - 1):
        a = trim(PIJ[(n, 0, j)])
        b = PIJ[(n, 0, n - 1 - j)]
        rn = trim([(-1) ** (n - 1) * c for c in neg_arg(b)])
        rs = trim([(-1) ** (n - 1) * c for c in b])
        rm = trim([(-1) ** n * c for c in neg_arg(b)])
        if n <= 10:
            tot35 += 1
            refl_neg += a == rn
            refl_same += a == rs
            mut_sign += a == rm
        else:
            tot_x += 1
            refl_neg_x += a == rn
G("N9b.4e", "4e.1", refl_neg == 35 and tot35 == 35, "p_0j(x) = (-1)^(n-1) p_0,n-1-j(-x): %d of %d equations for n = 4..10 (stated 35/35); n = 11, 12 (recorded): %d of %d" % (refl_neg, tot35, refl_neg_x, tot_x))
G("N9b.4e", "4e.m", mut_sign < 35, "MUTANT sign (-1)^n: holds for %d of 35 (refused)" % mut_sign)

head("N9b.4f", "resonance locus")
roots_ok = True
bounds = {}
rs_ = {}
for n in range(4, 13):
    q = trim(PIJ[(n, 0, n - 2)])
    den = 1
    for c in q:
        den = den * c.denominator // gcd(den, c.denominator)
    qi = [int(c * den) for c in q]
    lead = abs(qi[-1])
    B = 1 + max(-(-abs(c) // lead) for c in qi[:-1])
    bounds[n] = B
    roots = []
    for Mv in range(2, B + 1):
        r = 0
        for c in reversed(qi):
            r = r * Mv + c
        if r == 0:
            roots.append(Mv)
    rs_[n] = roots
    roots_ok &= roots == list(range(2, (n - 1) // 2 + 1))
G("N9b.4f", "4f.1", roots_ok and rs_[4] == [], "integer zeros M >= 2 of J_0,n-2 in [2, Cauchy bound]: %s (expected {2..floor((n-1)/2)}, empty at n = 4)" % rs_)
P("  recorded: Cauchy bounds used %s" % bounds)
b5 = pev(NIJ[(5, 0, 3)], 2) == 0 and pev(NIJ[(5, 1, 4)], 2) == 0 and pev(NIJ[(6, 0, 4)], 2) == 0 and pev(NIJ[(6, 1, 5)], 2) == 0
G("N9b.4f", "4f.2", b5, "binary resonances J_03^(5)(2) = J_14^(5)(2) = 0 and J_04^(6)(2) = J_15^(6)(2) = 0")
ma = [n for n in range(4, 13) if rs_[n] != list(range(2, n // 2 + 1))]
mb_ = [n for n in range(4, 13) if rs_[n] != list(range(2, (n - 2) // 2 + 1))]
G("N9b.4f", "4f.m", len(ma) > 0 and len(mb_) > 0, "MUTANT locus {2..floor(n/2)} refuted (fails at n = %s); MUTANT {2..floor((n-2)/2)} refuted (fails at n = %s)" % (ma, mb_))
P("  recorded: the prereg's parenthetical predicted the failing n as [6, 8, 10, 12] and [5, 7, 9, 11]; observed %s and %s%s" % (ma, mb_, "" if ma == [6, 8, 10, 12] else " (FRICTION, off by one in the prediction: at n = 4 floor(4/2) = 2 gives {2} while the locus is empty)"))
P("  not tested: n >= 13 (DAG N9b.D7)")

head("N9b.4g", "reflection law, literal reading with the same M")
G("N9b.4g", "4g.1", refl_same == 35, "p_0j(x) = (-1)^(n-1) p_0,n-1-j(x) literally: %d of 35 equations hold (EXPECTED to fail; the printed form needs -M on the right side, N9b.4e)" % refl_same)

head("N9b.4h", "Dobrushin coefficient closed forms and limits")


def dob(Pm):
    n = len(Pm)
    return max(sum(abs(Pm[i][j] - Pm[k][j]) for j in range(n)) for i in range(n) for k in range(n)) / 2


FORMS = {2: ([1], 1, 1), 3: ([1], 1, 1), 4: ([-1, 0, 2], 1, 3), 5: ([-5, 0, 11], 6, 3), 6: ([8, 0, -15, 0, 11], 4, 5)}   # (numerator coeffs, c, k): num(M) / (c M^k)
forms = {n: (lambda nm, c, k: lambda M: F(sum(a * M ** i for i, a in enumerate(nm)), c * M ** k))(*FORMS[n]) for n in FORMS}
dok = all(dob(Pmat(n, M)) == forms[n](M) for n in range(2, 7) for M in range(2, 10))
G("N9b.4h", "4h.1", dok, "delta(P) = 1/M (n = 2, 3), (2M^2-1)/M^3 (4), (11M^2-5)/(6M^3) (5), (11M^4-15M^2+8)/(4M^5) (6) on M in [2,9]")
lims = {n: F(FORMS[n][0][-1], FORMS[n][1]) for n in FORMS if len(FORMS[n][0]) - 1 == FORMS[n][2] - 1}
ae = {n: F(euler_row(n - 1)[(n - 2) // 2], factorial(n - 2)) for n in range(2, 7)}
G("N9b.4h", "4h.2", lims == ae, "lim M delta from the leading coefficients of the closed forms = %s = A(n-1, floor((n-2)/2))/(n-2)! = %s" % ({n: str(v) for n, v in lims.items()}, {n: str(v) for n, v in ae.items()}))
P("  recorded (outside the window, direct counting): delta(P) at M = 30,030 equals the closed form for n = 2..6: %s" % all(dob(Pmat(n, 30030)) == forms[n](30030) for n in range(2, 7)))
G("N9b.4h", "4h.m", any(dob(Pmat(5, M)) != F(11 * M * M - 4, 6 * M ** 3) for M in range(2, 10)), "MUTANT (11M^2-4)/(6M^3) at n = 5 refused")

head("N9b.4i", "ledger tallies and the all-n proof")
FORCED["N9b.4i"] = "BLOCKED(definition of the 156 checks of T15e and of the T16 to T20r tallies not in this repo; all-n symbolic proof is Open Obligation O10 in the source)"
P("  STATUS BLOCKED: nothing computed here is offered as a substitute")
G("N9b.4i", "4i.none", True, "no gate (status forced BLOCKED)")

# =====================================================================================================================
P("")
P("######## SUMMARY (26 criteria) ########")
ORDER = ["N9b.1a", "N9b.1b", "N9b.1c", "N9b.1d", "N9b.1e", "N9b.1f", "N9b.2a", "N9b.2b", "N9b.2c", "N9b.2d", "N9b.2e",
         "N9b.3a", "N9b.3b", "N9b.3c", "N9b.3d", "N9b.3e", "N9b.3f", "N9b.4a", "N9b.4b", "N9b.4c", "N9b.4d", "N9b.4e", "N9b.4f", "N9b.4g", "N9b.4h", "N9b.4i"]
cnt = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
for c in ORDER:
    gl = RESULTS.get(c, [])
    if c in FORCED:
        st = FORCED[c]
        cnt["BLOCKED"] += 1
    else:
        st = "PASS" if gl and all(ok for _g, ok in gl) else "FAIL"
        cnt[st] += 1
    bad = [g for g, ok in gl if not ok]
    P("CRITERION %s %s gates=%d failing=%s" % (c, st, len(gl), bad))
P("TOTAL criteria %d: PASS %d, FAIL %d, BLOCKED %d ; run time %d s" % (len(ORDER), cnt["PASS"], cnt["FAIL"], cnt["BLOCKED"], secs()))
sys.exit(1 if cnt["FAIL"] else 0)
