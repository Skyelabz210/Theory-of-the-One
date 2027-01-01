"""N9b run.py -- offline exact-integer batch (not a CRAM run): operator atlas and subcriticality floor, check-lane blindness (T30, T30b),
Ramanujan cascade defect recovery, Holte carry-chain observer. Registered preregistration: tests/N9b/prereg.md (unchanged).
Exact integers and Fractions only. No random module, no logarithm. Every runtime inverse is extended Euclid (pow(a, -1, m)) or by inspection.
The polynomial x^(p-2) appears only as the named reduced polynomial whose degree is tested (D3), written with ** and a variable exponent.
The kernel cram_contract_v3_4.py is imported read-only from the replay clone, only for its 12-operator dispatcher and EmissionLedger."""
import ast
import hashlib
import importlib.util
import itertools
import subprocess
import sys
import time
from fractions import Fraction as Fr
from functools import reduce
from math import comb, factorial, gcd, prod

sys.dont_write_bytecode = True
REPO = "/tmp/claude-0/s/331309591101/scratchpad/replay/repo"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
KERNEL = "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_4.py"
S6 = (2, 3, 5, 7, 11, 13)
B5 = (3, 5, 7, 11, 13)
M = 30030

STATUS = {}
GATES = {}
CUR = [None]
T0 = [time.perf_counter_ns()]


def P(*a):
    print(*a, flush=True)


def node(nid, title):
    CUR[0] = nid
    GATES[nid] = []
    P()
    P("=" * 100)
    P("%s  %s" % (nid, title))
    P("=" * 100)
    T0[0] = time.perf_counter_ns()


def G(gid, ok, text):
    ok = bool(ok)
    GATES[CUR[0]].append((gid, ok, text))
    P("GATE %s %s %s" % (gid, "PASS" if ok else "FAIL", text))
    return ok


def REC(text):
    P("RECORD " + text)


def MUT(name, refused, text):
    """a mutant or wrong statement that must not be accepted: refused = True means the check did not accept it"""
    return G(CUR[0] + "/mutant " + name, refused, ("refused: " if refused else "NOT refused: ") + text)


def done(blocked=None):
    ms = (time.perf_counter_ns() - T0[0]) // 1000000
    g = GATES[CUR[0]]
    nf = sum(1 for _, ok, _ in g if not ok)
    if blocked:
        st = "BLOCKED(%s)" % blocked
    else:
        st = "PASS" if nf == 0 else "FAIL"
    first = next((gid for gid, ok, _ in g if not ok), None)
    STATUS[CUR[0]] = (st, "gates %d, failing %d%s" % (len(g), nf, (" (first %s)" % first) if first else ""))
    P("STATUS %s %s | %s | %d ms" % (CUR[0], st, STATUS[CUR[0]][1], ms))


def git_blob(path):
    r = subprocess.run(["git", "-C", REPO, "cat-file", "blob", "%s:%s" % (COMMIT, path)], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def factorize(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def fstr(fs):
    c = {}
    for p in fs:
        c[p] = c.get(p, 0) + 1
    return " ".join("%d^%d" % (p, e) if e > 1 else str(p) for p, e in sorted(c.items()))


# ================================================================================================ search record
SEARCH = [KERNEL, "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_1.py",
          "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_2.py",
          "evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_3.py",
          "evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/REPORT.md",
          "evidence/current/cram-research-cycle/f05/README.md", "evidence/current/cram-research-cycle/f05/PROOF.md",
          "evidence/current/cram-research-cycle/f05/check_exact.py", "evidence/current/cram-research-cycle/f05/receipts/exact-controls.log",
          "evidence/current/universal-cascade-2026-12-27/REPORT.md", "evidence/current/universal-cascade-2026-12-27/paper/universal_cascade_corrected.md",
          "evidence/current/universal-cascade-2026-12-27/scripts/check_core.py", "evidence/current/universal-cascade-2026-12-27/scripts/check_arith.py",
          "tools/check_compendium_claims.py", "docs/reviews/2026-12-22-compendium-audit.md", "evidence/current/compendium-audit/claims.json",
          "evidence/current/compendium-audit/groupA.txt", "docs/ARCHITECTURE.md"]


def search_record():
    P("N9b run kind: offline exact-integer batch (not a CRAM run): no Config or State is built, so no contract preflight and no T05/T08b/O8/T03f lines.")
    P("Repository (read only, replay clone): %s @ %s" % (REPO, COMMIT))
    P("-- search record: repository files (existence and sha256 of the blob at the pinned commit)")
    miss = 0
    for p in SEARCH:
        b = git_blob(p)
        if b is None:
            miss += 1
        P("   %-96s %s" % (p, hashlib.sha256(b).hexdigest() if b is not None else "MISSING"))
    P("   files missing: %d of %d" % (miss, len(SEARCH)))
    P("-- the upload texts (2b252e83, 8471fae9, d55a71ce, 4c4150a3, a058e47c, e64003ed) are not in this environment; their statements are tested as the prereg quotes them (FRICTION).")


def load_kernel():
    import os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")
    os.makedirs(d, exist_ok=True)
    blob = git_blob(KERNEL)
    fp = os.path.join(d, "kernel_v3_4.py")
    with open(fp, "wb") as f:
        f.write(blob)
    spec = importlib.util.spec_from_file_location("kernel_v3_4", fp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    P("kernel imported read-only: %s sha256 %s" % (KERNEL, hashlib.sha256(blob).hexdigest()))
    return mod


# ================================================================================================ PART 1: operator atlas
def my_sqrt(a, p, bb):
    a %= p
    if a == 0:
        return 0
    if p == 2:
        return a
    roots = sorted(x for x in range(1, p) if x * x % p == a)
    return roots[bb % len(roots)] if roots else None


def my_op(op, p, a, b, bb):
    """independent table of D1: returns (status, value)"""
    a, b = a % p, b % p
    U = "Undefined(passthrough)"
    if op == "A":
        return "Ok", (a + b) % p
    if op == "S":
        return "Ok", (a - b) % p
    if op == "M":
        return "Ok", a * b % p
    if op == "Q":
        return "Ok", a * a % p
    if op == "N":
        return "Ok", (-a) % p
    if op == "_":
        return "Ok", a
    if op == "D":
        return (U, a) if b == 0 else ("Ok", a * pow(b, -1, p) % p)
    if op == "I":
        return (U, 0) if a == 0 else ("Ok", pow(a, -1, p))
    if op == "R":
        r = my_sqrt(a, p, bb)
        return (U, a) if r is None else ("Ok", r)
    if op == "X":
        return "Ok", max(a, b)
    if op == "Y":
        return "Ok", min(a, b)
    if op == "C":
        return "Ok", 1 if 2 * a >= p else 0
    raise ValueError(op)


UNARY = ("Q", "N", "I", "_", "R", "C")
BINARY = ("A", "S", "M", "D", "X", "Y")


def red1_A(tab, p):
    c = [tab[0] % p]
    for i in range(1, p):
        e = p - 1 - i
        c.append((-sum(tab[a] * (1 if e == 0 else a ** e) for a in range(p))) % p)
    return c


def delta_poly(a, p):
    """coefficients of 1 - (x - a)^(p-1) mod p, by the binomial expansion"""
    c = [0] * p
    for k in range(p):
        c[k] = (-comb(p - 1, k) * ((-a) ** (p - 1 - k))) % p
    c[0] = (c[0] + 1) % p
    return c


def red1_B(tab, p):
    c = [0] * p
    for a in range(p):
        da = delta_poly(a, p)
        for k in range(p):
            c[k] = (c[k] + tab[a] * da[k]) % p
    return c


def red2_A(tab, p):
    def w(i, a):
        if i == 0:
            return 1 if a == 0 else 0
        e = p - 1 - i
        return (-(1 if e == 0 else a ** e)) % p
    c = {}
    for i in range(p):
        for j in range(p):
            c[(i, j)] = sum(tab[(a, b)] * w(i, a) * w(j, b) for a in range(p) for b in range(p)) % p
    return c


def red2_B(tab, p):
    D = [delta_poly(a, p) for a in range(p)]
    c = {(i, j): 0 for i in range(p) for j in range(p)}
    for a in range(p):
        for b in range(p):
            v = tab[(a, b)]
            if v == 0:
                continue
            for i in range(p):
                if D[a][i]:
                    for j in range(p):
                        if D[b][j]:
                            c[(i, j)] = (c[(i, j)] + v * D[a][i] * D[b][j]) % p
    return c


def ev1(c, x, p):
    return sum(ci * (1 if k == 0 else x ** k) for k, ci in enumerate(c)) % p


def ev2(c, x, y, p):
    return sum(v * (1 if i == 0 else x ** i) * (1 if j == 0 else y ** j) for (i, j), v in c.items() if v) % p


def deg1(c):
    d = [k for k, v in enumerate(c) if v]
    return max(d) if d else -1


def deg2(c):
    d = [i + j for (i, j), v in c.items() if v]
    return max(d) if d else -1


def mdeg2(c):
    di = [i for (i, j), v in c.items() if v]
    dj = [j for (i, j), v in c.items() if v]
    return (max(di) if di else -1, max(dj) if dj else -1)


def kval(K, op, p, a, b=0, bb=0):
    return K.dispatch_lane(op, p, a, b, branch_bit=bb).val


def part1(K):
    # ---------------------------------------------------------------- 1a
    node("N9b.1a", "Schema counts (T14): 12^5 = 248,832 and 12^6 = 2,985,984")
    v5 = reduce(lambda x, y: x * y, [12] * 5)
    v6 = reduce(lambda x, y: x * y, [12] * 6)
    n5 = sum(1 for _ in itertools.product(K.ALPHABET_12, repeat=5))
    n6 = sum(1 for _ in itertools.product(K.ALPHABET_12, repeat=6))
    G("1a.1", v5 == 248832 == n5, "12^5 by repeated multiplication %d; streamed length-5 words over the kernel alphabet %d; stated 248832" % (v5, n5))
    G("1a.2", v6 == 2985984 == n6, "12^6 = %d; streamed length-6 words %d; stated 2985984" % (v6, n6))
    k5 = [k for k in range(2, 201) if k ** 5 == 248832]
    k6 = [k for k in range(2, 201) if k ** 6 == 2985984]
    G("1a.3", k5 == [12] and k6 == [12] and fstr(factorize(248832)) == "2^10 3^5" and fstr(factorize(2985984)) == "2^12 3^6",
      "k in [2,200] with k^5 = 248832: %s, with k^6 = 2985984: %s; factorizations %s and %s" % (k5, k6, fstr(factorize(248832)), fstr(factorize(2985984))))
    al = K.ALPHABET_12
    G("1a.4", len(set(al)) == 12 and (len(K.RING_CORE_OPS), len(K.UNIT_INV_OPS), len(K.BRANCH_OPS), len(K.REPRESENTATIVE_OPS)) == (6, 2, 1, 3)
      and set(K.RING_CORE_OPS + K.UNIT_INV_OPS + K.BRANCH_OPS + K.REPRESENTATIVE_OPS) == set(al),
      "kernel alphabet %s: %d distinct; ring-core %s, unit-inverse %s, branch %s, representative %s" % ("".join(al), len(set(al)), K.RING_CORE_OPS, K.UNIT_INV_OPS, K.BRANCH_OPS, K.REPRESENTATIVE_OPS))
    MUT("11 letters", 11 ** 5 != 248832, "an 11-letter alphabet gives %d for 5 lanes" % 11 ** 5)
    MUT("13 letters", 13 ** 5 != 248832, "a 13-letter alphabet gives %d for 5 lanes" % 13 ** 5)
    REC("what is counted (my reading, HYPOTHESIS): operator-assignment words with one letter per lane of B5 (5 lanes) and of S6 (6 lanes)")
    done()

    # ---------------------------------------------------------------- 1b
    node("N9b.1b", "Reduced polynomial degrees of the 12 operators (D2, D3)")
    deg = {}
    agree_routes = 0
    total_routes = 0
    for p in S6:
        for op in UNARY + BINARY:
            for bb in ((0, 1) if op == "R" else (0,)):
                key = op + ("b%d" % bb if op == "R" else "")
                if op in UNARY:
                    tab = [kval(K, op, p, a, 0, bb) for a in range(p)]
                    cA, cB = red1_A(tab, p), red1_B(tab, p)
                    ok = cA == cB and all(ev1(cA, a, p) == tab[a] for a in range(p))
                    deg[(key, p)] = (deg1(cA), None)
                else:
                    tab = {(a, b): kval(K, op, p, a, b, bb) for a in range(p) for b in range(p)}
                    cA, cB = red2_A(tab, p), red2_B(tab, p)
                    ok = cA == cB and all(ev2(cA, a, b, p) == tab[(a, b)] for a in range(p) for b in range(p))
                    deg[(key, p)] = (deg2(cA), mdeg2(cA))
                total_routes += 1
                agree_routes += 1 if ok else 0
        # the named polynomials D_poly = a*b^(p-2) and I_poly = x^(p-2), as functions on F_p (0^0 = 1 only for exponent 0)
        e = p - 2
        dtab = {(a, b): (a * (1 if e == 0 else b ** e)) % p for a in range(p) for b in range(p)}
        itab = [(1 if e == 0 else x ** e) % p for x in range(p)]
        cD = red2_A(dtab, p)
        cI = red1_A(itab, p)
        ok = cD == red2_B(dtab, p) and cI == red1_B(itab, p)
        total_routes += 1
        agree_routes += 1 if ok else 0
        deg[("D_poly", p)] = (deg2(cD), mdeg2(cD))
        deg[("I_poly", p)] = (deg1(cI), None)
        deg[("I_poly_coeffs", p)] = cI
        deg[("Ikernel_coeffs", p)] = red1_A([kval(K, "I", p, a) for a in range(p)], p)
        deg[("D_poly_vs_kernel", p)] = (sum(1 for a in range(p) for b in range(1, p) if dtab[(a, b)] != kval(K, "D", p, a, b)),
                                         sum(1 for a in range(p) if dtab[(a, 0)] != kval(K, "D", p, a, 0)))
    G("1b.0", agree_routes == total_routes, "route A = route B and the polynomial reproduces the table at every point: %d of %d (operator, prime) objects" % (agree_routes, total_routes))
    P("   degree table (total degree; per-variable max degrees for binary operators):")
    for p in S6:
        P("   p=%-2d p-1=%-2d p-2=%-2d p+1=%-2d | %s" % (p, p - 1, p - 2, p + 1, " ".join("%s:%d%s" % (k, deg[(k, p)][0], "" if deg[(k, p)][1] is None else str(deg[(k, p)][1]))
                                                                        for k in ("A", "S", "M", "Q", "N", "_", "D", "D_poly", "I", "I_poly", "Rb0", "Rb1", "X", "Y", "C"))))
    G("1b.1", all(deg[(k, p)][0] == 1 for k in ("A", "S", "N", "_") for p in B5) and all(deg[(k, p)][0] == 2 for k in ("M", "Q") for p in B5),
      "on B5: A, S, N, _ degree %s; M, Q degree %s" % (sorted({deg[(k, p)][0] for k in ("A", "S", "N", "_") for p in B5}), sorted({deg[(k, p)][0] for k in ("M", "Q") for p in B5})))
    G("1b.2", deg[("Q", 2)][0] == 1, "Q on F_2 has degree %d" % deg[("Q", 2)][0])
    G("1b.3", all(deg[("D_poly", p)][0] == p - 1 and deg[("D_poly_vs_kernel", p)][0] == 0 for p in B5),
      "D_poly degree on B5 %s (p-1 = %s); disagreements with the kernel D at b != 0: %s; at b = 0 (recorded): %s" % (
          [deg[("D_poly", p)][0] for p in B5], [p - 1 for p in B5], [deg[("D_poly_vs_kernel", p)][0] for p in B5], [deg[("D_poly_vs_kernel", p)][1] for p in B5]))
    G("1b.4", all(deg[("Ikernel_coeffs", p)] == deg[("I_poly_coeffs", p)] and deg[("I", p)][0] == p - 2 for p in B5),
      "the kernel I (value 0 at 0) has the coefficients of x^(p-2) on every p of B5; degrees %s" % [deg[("I", p)][0] for p in B5])
    G("1b.5", all(deg[(k, p)][0] == p + 1 for k in ("X", "Y") for p in B5), "X degrees %s, Y degrees %s (p+1 = %s)" % (
        [deg[("X", p)][0] for p in B5], [deg[("Y", p)][0] for p in B5], [p + 1 for p in B5]))
    G("1b.6", [deg[("C", p)][0] for p in B5] == [2, 4, 6, 10, 12], "C degrees %s (stated 2,4,6,10,12)" % [deg[("C", p)][0] for p in B5])
    wrong = [("X degree p", "X", lambda p: p), ("Y degree p", "Y", lambda p: p), ("C degree p-2", "C", lambda p: p - 2), ("I degree p-1", "I", lambda p: p - 1),
             ("D_poly degree p", "D_poly", lambda p: p), ("M degree 1", "M", lambda p: 1), ("Q degree 1", "Q", lambda p: 1)]
    nref = sum(1 for _, k, f in wrong for p in B5 if deg[(k, p)][0] != f(p))
    MUT("seven wrong degree statements x B5", nref == 35, "%d of 35 (statement, prime) pairs disagree with the computed degree" % nref)
    raised = []
    for p in (5, 7, 11, 13):
        tab = [a * a % p for a in range(p)]
        tab[1] = (tab[1] + 1) % p
        raised.append(deg1(red1_A(tab, p)))
    MUT("Q table with one value changed", all(d > 2 for d in raised), "degrees after changing Q(1) by +1 at p = 5, 7, 11, 13: %s" % raised)
    REC("kernel D with passthrough value a at b = 0: total degrees %s at p = %s (my expectation p; the stated p-1 is for D_poly: FRICTION recorded)" % (
        [deg[("D", p)][0] for p in S6], list(S6)))
    REC("R (not in the source's list) degrees: branch 0 %s, branch 1 %s at p = %s" % ([deg[("Rb0", p)][0] for p in S6], [deg[("Rb1", p)][0] for p in S6], list(S6)))
    REC("p = 2 row: %s" % {k: deg[(k, 2)][0] for k in ("A", "S", "M", "Q", "N", "_", "D", "D_poly", "I", "I_poly", "X", "Y", "C")})
    done()
    S1 = dict(deg=deg)

    # ---------------------------------------------------------------- 1c
    node("N9b.1c", "Undefined(passthrough) ledger entries on D(a,0) and I(0)")
    calls = dis = 0
    for op in K.ALPHABET_12:
        for p in S6:
            for a in range(p):
                for b in range(p):
                    for bb in (0, 1):
                        r = K.dispatch_lane(op, p, a, b, branch_bit=bb)
                        calls += 1
                        if (r.status, r.val) != my_op(op, p, a, b, bb):
                            dis += 1
    G("1c.1", calls == 9048 and dis == 0, "my table versus the kernel dispatch_lane: %d calls, %d disagreements (status and value)" % (calls, dis))
    dU = [(p, a) for p in S6 for a in range(p) if K.dispatch_lane("D", p, a, 0).status == "Undefined(passthrough)" and K.dispatch_lane("D", p, a, 0).val == a]
    dOk = all(K.dispatch_lane("D", p, a, b).status == "Ok" for p in S6 for a in range(p) for b in range(1, p))
    iU = [p for p in S6 if K.dispatch_lane("I", p, 0).status == "Undefined(passthrough)" and K.dispatch_lane("I", p, 0).val == 0]
    iOk = all(K.dispatch_lane("I", p, a).status == "Ok" for p in S6 for a in range(1, p))
    G("1c.2", len(dU) == 41 and dOk and len(iU) == 6 and iOk, "D(a,0) Undefined(passthrough) with value a: %d entries (41 expected), Ok for every b != 0: %s; I(0) Undefined(passthrough) value 0: %d entries, Ok for a != 0: %s" % (
        len(dU), dOk, len(iU), iOk))
    led = K.EmissionLedger()
    exp = {"Undefined(passthrough)": 0, "RepresentativeLoss": 0, "LaneLocal": 0}
    for p in S6:
        for op in K.ALPHABET_12:
            grid = ([(a, b, 0) for a in range(p) for b in range(p)] if op in BINARY else
                    ([(a, 0, bb) for a in range(p) for bb in (0, 1)] if op == "R" else [(a, 0, 0) for a in range(p)]))
            for a, b, bb in grid:
                K.dispatch_lane(op, p, a, b, branch_bit=bb, ledger=led)
                st, _ = my_op(op, p, a, b, bb)
                exp["Undefined(passthrough)" if st != "Ok" else ("RepresentativeLoss" if op in ("X", "Y", "C") else "LaneLocal")] += 1
    got = {k: sum(1 for kk, _ in led.entries if kk == k) for k in exp}
    G("1c.3", got == exp and len(led.entries) == sum(exp.values()), "kernel EmissionLedger tallies over the distinct-input grid %s; derived from D1 %s" % (got, exp))
    REC("R non-residue entries (Undefined(passthrough), not in the source's list): %s" % {p: sum(1 for a in range(p) if my_sqrt(a, p, 0) is None) for p in S6})

    def detect(mut):
        n = 0
        for op in K.ALPHABET_12:
            for p in S6:
                for a in range(p):
                    for b in range(p):
                        for bb in (0, 1):
                            if mut(op, p, a, b, bb) != my_op(op, p, a, b, bb):
                                n += 1
        return n

    def base(op, p, a, b, bb):
        r = K.dispatch_lane(op, p, a, b, branch_bit=bb)
        return r.status, r.val
    m1 = detect(lambda op, p, a, b, bb: ("Ok", 0) if (op == "D" and b % p == 0) else base(op, p, a, b, bb))
    m2 = detect(lambda op, p, a, b, bb: ("Ok", 0) if (op == "I" and a % p == 0) else base(op, p, a, b, bb))
    m3 = detect(lambda op, p, a, b, bb: base(op, p, a, b, 1 - bb) if op == "R" else base(op, p, a, b, bb))
    MUT("kernel copy with D(a,0) -> Ok(0)", m1 > 0, "disagreements found %d" % m1)
    MUT("kernel copy with I(0) -> Ok(0)", m2 > 0, "disagreements found %d" % m2)
    MUT("kernel copy with the R branch swapped", m3 > 0, "disagreements found %d" % m3)
    done()

    # ---------------------------------------------------------------- 1d
    node("N9b.1d", "Subcriticality floor, arithmetic only (T33, D4): deg <= 2 < rho(B5) = 3")
    mx = max(deg[(k, p)][0] for k in ("A", "S", "M", "Q", "N", "_") for p in B5)
    att = all(deg[("M", p)][0] == 2 and deg[("Q", p)][0] == 2 for p in B5)
    G("1d.1", mx == 2 and att, "max degree over {A,S,M,Q,N,_} x B5 = %d, attained by M and Q on every p of B5: %s" % (mx, att))
    G("1d.2", all(2 < p for p in B5) and 2 < min(B5) == 3, "2 < p for every p in B5; rho(B5) = min(B5) = %d" % min(B5))
    drops = {q: min(x for x in B5 if x != q) for q in B5}
    G("1d.3", drops[3] == 5 and all(drops[q] == 3 for q in (5, 7, 11, 13)), "negative control, drop one lane of B5: min becomes %s (lane 3 alone carries the floor 3)" % drops)
    G("1d.4", deg[("M", 2)][0] == 2 and not (2 < 2), "negative control, lane 2 inside: M has degree %d on F_2 and 2 < 2 is false" % deg[("M", 2)][0])
    REC("not tested here: the DKAM subcriticality theorem itself (DAG N9b.D2)")
    done()

    # ---------------------------------------------------------------- 1e
    node("N9b.1e", "Squaring is 2-to-1 (T12)")
    img = {}
    fib_ok = True
    for p in S6 + (37,):
        im = {}
        for r in range(p):
            im.setdefault(r * r % p, []).append(r)
        img[p] = len(im)
        if p > 2:
            fib_ok = fib_ok and all(len(v) == (1 if k == 0 else 2) for k, v in im.items())
    G("1e.1", [img[p] for p in B5] == [2, 3, 4, 6, 7] and fib_ok, "image sizes on p = 3,5,7,11,13: %s; every nonzero image value has 2 preimages and 0 has 1 (odd p, and p = 37): %s" % ([img[p] for p in B5], fib_ok))
    G("1e.2", Fr(img[13], 13) == Fr(7, 13) and Fr(img[37], 37) == Fr(19, 37), "%d/13 and %d/37 values hit" % (img[13], img[37]))
    G("1e.3", all(r * r % 2 == r for r in range(2)), "p = 2: squaring is the identity")
    bij = lambda f, p: len({f(a) for a in range(p)}) == p
    ok4 = all(bij(lambda a: kval(K, "A", p, a, b), p) and bij(lambda a: kval(K, "S", p, a, b), p) for p in S6 for b in range(p))
    ok4 = ok4 and all(bij(lambda a: kval(K, op, p, a), p) for op in ("N", "_", "I") for p in S6)
    okm = all(bij(lambda a: kval(K, "M", p, a, b), p) == (b != 0) for p in S6 for b in range(p))
    okq = all(not bij(lambda a: kval(K, "Q", p, a), p) for p in B5)
    G("1e.4", ok4 and okm and okq, "A(.,b), S(.,b), N, _, I bijective on every p of S6: %s; M(.,b) bijective iff b != 0: %s; Q not injective for odd p: %s" % (ok4, okm, okq))
    MUT("Q is bijective", not all(bij(lambda a: a * a % p, p) for p in B5), "Q bijective on B5 primes: %s" % [bij(lambda a: a * a % p, p) for p in B5])
    MUT("image size (p-1)/2", all(img[p] != (p - 1) // 2 for p in B5), "image sizes %s versus (p-1)/2 = %s" % ([img[p] for p in B5], [(p - 1) // 2 for p in B5]))
    done()

    # ---------------------------------------------------------------- 1f
    node("N9b.1f", "The pair (X, Y): injectivity facts, and the word 'non-mutuality' (T12, T13)")
    facts = []
    for p in S6:
        im = {}
        for a in range(p):
            for b in range(p):
                im.setdefault((max(a, b), min(a, b)), []).append((a, b))
        two = sum(1 for v in im.values() if len(v) == 2)
        unord = len({frozenset([(a, b), (b, a)]) for a in range(p) for b in range(p)})
        sums = all(max(a, b) + min(a, b) == a + b and max(a, b) * min(a, b) == a * b for a in range(p) for b in range(p))
        bx = [b for b in range(p) if len({max(a, b) for a in range(p)}) == p]
        by = [b for b in range(p) if len({min(a, b) for a in range(p)}) == p]
        refl = all(max(a, b) == p - 1 - min(p - 1 - a, p - 1 - b) for a in range(p) for b in range(p))
        facts.append((p, len(im) == p * (p + 1) // 2, two == p * (p - 1) // 2, len(im) == unord, sums, bx == [0], by == [p - 1], refl))
        REC("p=%d image %d (p(p+1)/2 = %d), two-element fibers %d (p(p-1)/2 = %d), injective on unordered pairs %s, X+Y=a+b and XY=ab %s, a->X bijective only at b in %s, a->Y only at b in %s, X(a,b) = p-1-Y(p-1-a,p-1-b) %s" % (
            p, len(im), p * (p + 1) // 2, two, p * (p - 1) // 2, len(im) == unord, sums, bx, by, refl))
    REC("all computed facts hold on every p of S6: %s" % all(all(f[1:]) for f in facts))
    done(blocked="definition of non-mutuality and of the T13 claim not in this repo or the uploads")
    return S1


# ================================================================================================ PART 2: T30, T30b
def part2():
    node("N9b.2a", "T30 single-lane model: 1,051,050 attempts, A = 11 misses 750,750")
    addr = {}
    for x in range(M):
        addr[tuple(x % p for p in S6)] = x
    faults = []          # (lane, x, r')
    for x in range(M):
        w = [x % p for p in S6]
        for li, p in enumerate(S6):
            for v in range(p):
                if v == w[li]:
                    continue
                w2 = list(w)
                w2[li] = v
                faults.append((p, x, addr[tuple(w2)]))
    per_lane = {p: sum(1 for f in faults if f[0] == p) for p in S6}

    def miss_vec(A, rule=None):
        rule = rule or (lambda x, r: r % A == x % A)
        return tuple(sum(1 for (q, x, r) in faults if q == p and rule(x, r)) for p in S6)
    G("2a.1", tuple(per_lane.values()) == (30030, 60060, 120120, 180180, 300300, 360360) and len(faults) == 1051050 == M * 35,
      "attempts per lane %s, total %d = 30030 x %d" % (tuple(per_lane.values()), len(faults), len(faults) // M))
    m11 = miss_vec(11)
    G("2a.2", m11 == (30030, 60060, 120120, 180180, 0, 360360) and sum(m11) == 750750 == M * 25, "A = 11 misses per lane %s, total %d" % (m11, sum(m11)))
    H = {}
    for (q, x, r) in faults:
        H.setdefault((q, r - x), 0)
        H[(q, r - x)] += 1
    want = {}
    for p in S6:
        for c in range(1, p):
            for sg in (1, -1):
                want[(p, sg * (M // p) * c)] = M - (M // p) * c
    G("2a.3", H == want and len(H) == 70, "fault deltas d = r' - x form %d classes; equal to d = +-(M/p)c with M - (M/p)c faults each: %s" % (len(H), H == want))
    rec = {4: (0, 20020, 48048, 77220, 136500, 166320), 17: (0, 0, 0, 0, 0, 0), 121: (0, 0, 0, 0, 0, 9240), 484: (0, 0, 0, 0, 0, 0)}
    got = {A: miss_vec(A) for A in rec}
    G("2a.4", got == rec, "f05 receipt vectors reproduced: %s" % got)
    mA = sum(1 for (q, x, r) in faults if r % 11 == 0)
    MUT("acceptance 'A divides r''", mA != 750750, "that rule gives %d at A = 11" % mA)
    half = sum(1 for (q, x, r) in faults if (r % q) < (x % q) and r % 11 == x % 11)
    MUT("only faults with v below the true residue", half != 750750, "that set gives %d at A = 11" % half)
    REC("closed forms: 750750 = 30030 x (1+2+4+6+12) = %d; 1051050 = 30030 x (1+2+4+6+10+12) = %d" % (M * (1 + 2 + 4 + 6 + 12), M * (1 + 2 + 4 + 6 + 10 + 12)))
    done()

    node("N9b.2b", "Check moduli A = 17, 19, 23 miss 0; sweep A in [1,3000]")
    br = {A: sum(miss_vec(A)) for A in (17, 19, 23)}
    G("2b.1", all(v == 0 for v in br.values()), "brute force misses %s of 1051050" % br)
    hist = lambda A: sum(c for (q, d), c in H.items() if d % A == 0)
    cop = [A for A in range(13, 3001) if gcd(A, M) == 1]
    nz = [A for A in cop if hist(A) != 0]
    G("2b.2", not nz, "every A in [13,3000] coprime to M (%d moduli) misses 0; exceptions %s" % (len(cop), nz[:5]))
    cross = list(range(1, 41)) + [121, 323, 484]
    bad = [A for A in cross if hist(A) != sum(miss_vec(A))]
    G("2b.3", not bad, "histogram misses equal brute-force misses on %d cross-check moduli; disagreements %s" % (len(cross), bad))
    first = next(A for A in range(2, 3001) if hist(A) == 0)
    G("2b.4", first == 17, "smallest A >= 2 with 0 misses: %d (f05 receipt: 'First full-window clean detector A=17')" % first)
    MUT("every A >= 13 suffices", hist(13) != 0, "A = 13 misses %d" % hist(13))
    MUT("coprime alone suffices", hist(1) != 0, "A = 1 misses %d" % hist(1))
    zn = [A for A in range(2, 3001) if gcd(A, M) > 1 and hist(A) == 0]
    REC("zero-miss non-coprime moduli in [2,3000]: %d, the first %s" % (len(zn), zn[:12]))
    done()

    node("N9b.2c", "T30b, 8-bit deltas")
    inv = lambda A, lo=1, hi=255: sum(1 for d in range(lo, hi + 1) if d % A == 0)
    got = {A: inv(A) for A in (11, 17, 19, 23, 323)}
    G("2c.1", got == {11: 23, 17: 15, 19: 13, 23: 11, 323: 0}, "invisible deltas in [1,255]: %s" % got)
    pr = [A for A in range(256, 3001) if all(A % q for q in range(2, A)) and A > 1]
    b17 = [17 * k for k in range(1, 16)]
    ok = all(all(d % A for d in b17) for A in pr + [323, 19])
    G("2c.2", ok, "all %d primes in (255,3000], A = 323 and A = 19 see all 15 blind deltas of 17: %s" % (len(pr), ok))
    MUT("window [0,255]", inv(17, 0, 255) != 15, "gives %d" % inv(17, 0, 255))
    sg = sum(1 for d in range(-127, 128) if d != 0 and d % 17 == 0)
    MUT("signed [-127,127] without 0", sg != 15, "gives %d" % sg)
    MUT("window [1,254]", inv(17, 1, 254) != 15, "gives %d" % inv(17, 1, 254))
    REC("ordered pairs (x,x') in [0,255]^2, x != x', 17 | x'-x: %d" % sum(1 for x in range(256) for y in range(256) if x != y and (y - x) % 17 == 0))
    done()

    node("N9b.2d", "Shared-factor blindness of a winding-based check (the bell x2 sentence, arithmetic form)")
    XS = (0, 1, 12345, 29999, 30029, 30030, 30031, 60059, 90089)
    tid = all(X % b == ((X % M) % b + (M % b) * ((X // M) % b)) % b for X in XS for b in range(2, 401))
    G("2d.1", tid, "transduction identity X mod b = ((X mod M) mod b + (M mod b)(K mod b)) mod b on 9 X values x b in [2,400]: %s" % tid)
    proj = lambda X, b, e: ((X % M) % b + (M % b) * (((X // M) + e) % b)) % b
    invis = lambda b: sum(1 for e in range(1, b) if all(proj(X, b, e) == proj(X, b, 0) for X in XS))
    G("2d.2", [invis(b) for b in (3, 5, 11)] == [2, 4, 10], "b in {3,5,11}: invisible nonzero corruptions %s (of 2, 4, 10)" % [invis(b) for b in (3, 5, 11)])
    vis = [b - 1 - invis(b) for b in (17, 19, 23)]
    G("2d.3", vis == [16, 18, 22], "b in {17,19,23}: visible corruptions %s (of 16, 18, 22)" % vis)
    law = all((all(proj(X, b, e) == proj(X, b, 0) for X in XS)) == ((e % (b // gcd(M, b))) == 0) for b in range(2, 401) for e in range(1, b))
    G("2d.4", law, "for all b in [2,400], e in [1,b): invisible iff (b / gcd(M,b)) | e: %s" % law)
    wit = next(((X, b) for b in range(2, 401) if M % b for X in XS if (X % M) % b != X % b), None)
    MUT("projection without the winding term", wit is not None, "first witness (X, b) where (X mod M) mod b != X mod b: %s" % (wit,))
    done()

    node("N9b.2e", "Dataset and ledger counts behind the blindness claims")
    for n in (10510500, 6144, 5835, 5712):
        REC("%d = %s" % (n, fstr(factorize(n))))
    REC("10510500 = 10 x 1051050: %s" % (10510500 == 10 * 1051050))
    done(blocked="the bell x2 dataset, the T46 fault set and the ten check moduli of T30 are not defined in this repo")


# ================================================================================================ PART 3: cascade
class Ser:
    def __init__(self, N):
        self.N = N

    def mul(self, a, b):
        N = self.N
        r = [0] * N
        for i, x in enumerate(a[:N]):
            if x:
                for j, y in enumerate(b[:N - i]):
                    if y:
                        r[i + j] += x * y
        return r

    def inv(self, a):
        assert a[0] in (1, -1)
        N = self.N
        b = [0] * N
        b[0] = a[0]
        for k in range(1, N):
            s = sum(a[m] * b[k - m] for m in range(1, min(k, len(a) - 1) + 1))
            b[k] = -s * a[0]
        return b

    def pw(self, a, e):
        if e < 0:
            a, e = self.inv(a), -e
        r = [1] + [0] * (self.N - 1)
        base = (list(a) + [0] * self.N)[:self.N]
        while e:
            if e & 1:
                r = self.mul(r, base)
            e >>= 1
            if e:
                base = self.mul(base, base)
        return r


def build_series(N):
    Sr = Ser(N)
    th3 = [0] * N
    th4 = [0] * N
    k = 0
    while k * k < N:
        th3[k * k] += 1 if k == 0 else 2
        th4[k * k] += 1 if k == 0 else 2 * (-1) ** k
        k += 1
    A = Sr.mul(th3, th3)

    def eprod(m, sg):
        r = [1] + [0] * (N - 1)
        k = 1
        while m * k < N:
            f = [0] * N
            f[0] = 1
            f[m * k] -= sg ** (m * k)
            r = Sr.mul(r, f)
            k += 1
        return r
    fmq, fq2 = eprod(1, -1), eprod(2, 1)
    Sq = [0] * N
    k = 0
    while k * (k + 1) < N:
        Sq[k * (k + 1)] += 1
        k += 1
    tA = [0] + Sr.mul(Sr.mul(Sr.pw(Sq, 4), Sr.pw(th4, 4)), Sr.pw(th3, -8))[:N - 1]
    tB = [0] + Sr.mul(Sr.pw(fq2, 24), Sr.pw(fmq, -24))[:N - 1]
    TP = [None, tA]
    for j in range(2, N):
        TP.append(Sr.mul(TP[-1], tA))
    return dict(Sr=Sr, A=A, th3=th3, th4=th4, fmq=fmq, fq2=fq2, tA=tA, tB=tB, TP=TP, Ainv=Sr.inv(A), N=N)


def in_t(Z, F, J):
    rem = list(F)
    u = [0] * (J + 1)
    for j in range(1, J + 1):
        u[j] = rem[j]
        if u[j]:
            tp = Z["TP"][j]
            for m in range(j, Z["N"]):
                rem[m] -= u[j] * tp[m]
    return u


def A_pow(Z, s):
    return Z["Sr"].pw(Z["A"], s)


def shift(F, i, N):
    return ([0] * i + list(F))[:N]


def u_vec(Z, s, J):
    return in_t(Z, shift(A_pow(Z, -s), 1, Z["N"]), J)


def Linv(Z, s, d):
    Am = A_pow(Z, -s)
    cols = [in_t(Z, shift(Am, i, Z["N"]), d) for i in range(1, d + 1)]
    return [[cols[i - 1][n] for i in range(1, d + 1)] for n in range(1, d + 1)]


def Lmat(Z, s, d):
    As = A_pow(Z, s)
    rows = {j: Z["Sr"].mul(As, Z["TP"][j]) for j in range(1, d + 1)}
    return [[rows[j][n] for j in range(1, d + 1)] for n in range(1, d + 1)]


def tri_inv(L):
    d = len(L)
    X = [[Fr(0)] * d for _ in range(d)]
    for c in range(d):
        for r in range(d):
            s = Fr(1 if r == c else 0) - sum(L[r][k] * X[k][c] for k in range(r))
            X[r][c] = s / L[r][r]
    return X


def euler_numbers(m):
    E = [1]
    for k in range(1, m + 1):
        E.append(-sum(comb(2 * k, 2 * i) * E[i] for i in range(k)))
    return E


def chi4(n):
    return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)


def V_series(Z, s, nmax, sign_mut=False):
    E = euler_numbers((s - 1) // 2)[(s - 1) // 2]
    Ns = Fr(abs(E), 2)
    As = A_pow(Z, s)
    sg = 1 if sign_mut else (-1) ** ((s - 1) // 2)
    V = {}
    for n in range(1, nmax + 1):
        dv = [d for d in range(1, n + 1) if n % d == 0]
        a = sum(chi4(d) * d ** (s - 1) for d in dv) + sg * 2 ** (s - 1) * sum(chi4(n // d) * d ** (s - 1) for d in dv)
        V[n] = Ns * As[n] - Ns * Fr(4, E) * a
    return V, Ns, E


def u_closed(j, s):
    return {2: lambda s: -4 * (s - 6), 3: lambda s: 4 * (2 * s * s - 47 * s + 213),
            4: lambda s: Fr(-16, 3) * (2 * s ** 3 - 105 * s ** 2 + 1657 * s - 6702),
            5: lambda s: Fr(2, 3) * (16 * s ** 4 - 1488 * s ** 3 + 49148 * s ** 2 - 649362 * s + 2468691),
            6: lambda s: Fr(-8, 15) * (16 * s ** 5 - 2320 * s ** 4 + 130220 * s ** 3 - 3456770 * s ** 2 + 41238699 * s - 150778530)}[j](s)


CF_LINES = ["cf = {2: lambda s: -4*(s-6), 3: lambda s: 4*(2*s*s-47*s+213),",
            "4: lambda s: Fraction(-16, 3)*(2*s**3-105*s**2+1657*s-6702),",
            "5: lambda s: Fraction(2, 3)*(16*s**4-1488*s**3+49148*s**2-649362*s+2468691),",
            "6: lambda s: Fraction(-8, 15)*(16*s**5-2320*s**4+130220*s**3-3456770*s**2+41238699*s-150778530)}"]


def part3():
    t0 = time.perf_counter_ns()
    Z = build_series(90)
    P("series built to order 90 in %d ms" % ((time.perf_counter_ns() - t0) // 1000000))
    cc = git_blob("evidence/current/universal-cascade-2026-12-27/scripts/check_core.py").decode("utf-8")
    tree = ast.parse(cc)
    T3 = None
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "T3":
            T3 = ast.literal_eval(n.value)

    node("N9b.3a", "Cascade objects, closed forms and Table 3")
    N = Z["N"]
    r2 = [0] * N
    for x in range(-10, 11):
        for y in range(-10, 11):
            if x * x + y * y < N:
                r2[x * x + y * y] += 1
    Aeta = Z["Sr"].mul(Z["Sr"].pw(Z["fmq"], 4), Z["Sr"].pw(Z["fq2"], -2))
    G("3a.1", Z["A"] == r2 == Aeta and Z["tA"] == Z["tB"], "A = theta^2 equals r_2(n) by brute force and the eta quotient to order 90: %s; t from the theta formula equals t from the eta product: %s; t = %s..." % (
        Z["A"] == r2 == Aeta, Z["tA"] == Z["tB"], Z["tA"][:6]))
    Z14 = dict(Z)
    ok2 = True
    for s in range(-5, 40):
        L = Lmat(Z, s, 13)
        Li = Linv(Z, s, 13)
        for i in range(1, 13):
            ok2 = ok2 and L[i][i - 1] == 4 * (s - 6 * i) and Li[i][i - 1] == -4 * (s - 6 * i)
    G("3a.2", ok2, "c_(j+1,j) = 4(s-6j) and (L_s^-1)_(i+1,i) = -4(s-6i) for s in [-5,40), i < 12 (here i = 1..12): %s" % ok2)
    ok3 = all(tri_inv(Lmat(Z, s, 12)) == [[Fr(v) for v in row] for row in Linv(Z, s, 12)] for s in (-3, 0, 9, 11, 13, 15, 17, 30))
    G("3a.3", ok3, "forward-substitution inverse of L_s equals [t^n] q^i A^-s at d = 12 for s in {-3,0,9,11,13,15,17,30}: %s" % ok3)
    okc = True
    for s in range(-20, 61):
        u = u_vec(Z, s, 6)
        okc = okc and all(u[j] == u_closed(j, s) for j in range(2, 7))
    printed = all(l.replace(" ", "") in cc.replace(" ", "") for l in CF_LINES)
    disc = 47 * 47 - 8 * 213
    u9, u11 = u_vec(Z, 9, 2)[2], u_vec(Z, 11, 2)[2]
    G("3a.4", okc and printed and disc == 505 and factorize(505) == [5, 101] and u9 == u11 + 8 == -12,
      "u_2..u_6 equal the closed forms on s in [-20,60]: %s (the forms are the lines printed in check_core.py: %s); 47^2 - 8*213 = %d = %s; u_2(9) = %d = u_2(11) + 8" % (okc, printed, disc, fstr(factorize(disc)), u9))
    t3ok = sum(1 for s, v in T3.items() for j, x in enumerate(v) if u_vec(Z, s, 8)[2 + j] == x)
    u17 = u_vec(Z, 17, 6)[1:7]
    L17 = Linv(Z, 17, 4)
    rows = [L17[k][:k + 1] for k in range(4)]
    G("3a.5", t3ok == 42 and u17 == [1, -44, -32, -5056, -227266, -10662760] and rows == [[1], [-44, 1], [-32, -20, 1], [-5056, -236, 4, 1]],
      "Table 3: %d of 42 entries agree; u(17) = %s; rows of L_17^-1 = %s" % (t3ok, u17, rows))
    MUT("u_8(11) = -34,111,822,529", u_vec(Z, 11, 8)[8] != -34111822529, "computed u_8(11) = %d" % u_vec(Z, 11, 8)[8])
    MUT("the s = 11 row compared with the computed s = 15 row", T3[11] != u_vec(Z, 15, 8)[2:9], "rows differ: %s" % (T3[11] != u_vec(Z, 15, 8)[2:9]))
    done()

    node("N9b.3b", "Table VI lines and the cascade identity")
    E = euler_numbers(7)
    G("3b.1", E[5] == -50521 and E[7] == -199360981 and Fr(abs(E[5]), 2) == Fr(50521, 2) and Fr(abs(E[7]), 2) == Fr(199360981, 2),
      "E_10 = %d, E_14 = %d; N_11 = 50521/2, N_15 = 199360981/2" % (E[5], E[7]))
    stated = {7: [728], 9: [24416, -256], 11: [1109416, -944768], 15: [5980796664, -42401497344, 1224439808]}
    allint = True
    ks_ok = True
    ident = True
    KV = {}
    for s in (7, 9, 11, 15):
        V, Ns, Ee = V_series(Z, s, 60)
        allint = allint and all(v.denominator == 1 for v in V.values())
        d = (s - 1) // 4
        As = A_pow(Z, s)
        C = {j: Z["Sr"].mul(As, Z["TP"][j]) for j in range(1, d + 1)}
        ks = []
        for n in range(1, d + 1):
            ks.append(V[n] - sum(C[j][n] * ks[j - 1] for j in range(1, n)))
        ks = [int(k) for k in ks]
        ks_ok = ks_ok and ks == stated[s]
        idn = all(V[n] == sum(C[j][n] * ks[j - 1] for j in range(1, d + 1)) for n in range(1, 61))
        ident = ident and idn
        KV[s] = (V, C, ks, d)
        P("   s=%d d=%d k solved %s (paper %s) identity n<=60 %s" % (s, d, ks, stated[s], idn))
    G("3b.2", allint, "V(n) is an integer for n in [1,60] at s = 7, 9, 11, 15: %s" % allint)
    G("3b.3", ks_ok, "triangular solve reproduces the printed k vectors: %s" % ks_ok)
    G("3b.4", ident, "V(n) = sum_(j<=d) c_nj k_j for every n in [1,60] (all residuals zero): %s" % ident)
    V, C, ks, d = KV[11]
    MUT("k_2 + 1", not all(V[n] == C[1][n] * ks[0] + C[2][n] * (ks[1] + 1) for n in range(1, 61)), "identity with k_2 + 1 at s = 11 fails")
    br = {}
    for s in (7, 9, 11, 15):
        Vm, _, _ = V_series(Z, s, 1, sign_mut=True)
        br[s] = Vm[1] != KV[s][2][0]
    MUT("Eisenstein part without (-1)^((s-1)/2)", br[7] and br[11] and br[15], "V(1) = k_1 broken at s = 7, 11, 15 (factor -1): %s; s = 9 has factor +1, so the mutation does not change it: broken %s" % (
        [br[7], br[11], br[15]], br[9]))
    done()

    node("N9b.3c", "Defect series (Theorem 9), transduction and the gcds")
    pairs = [(11, 6144), (15, 7), (15, 6144), (11, 7), (9, 6144), (13, 6144)]
    ok1 = ok2 = True
    R11 = None
    for s, e1 in pairs:
        if s not in KV:
            V, Ns, Ee = V_series(Z, s, 40)
            dd = (s - 1) // 4
            As = A_pow(Z, s)
            Cm = {j: Z["Sr"].mul(As, Z["TP"][j]) for j in range(1, 41)}
            kk = []
            for n in range(1, dd + 1):
                kk.append(V[n] - sum(Cm[j][n] * kk[j - 1] for j in range(1, n)))
            KV[s] = (V, Cm, [int(x) for x in kk], dd)
        V, Cm, ks, d = KV[s]
        As = A_pow(Z, s)
        Cfull = {j: Z["Sr"].mul(As, Z["TP"][j]) for j in range(1, 41)}
        Li = Linv(Z, s, d)
        for i in range(1, d + 1):
            kp = list(ks)
            kp[i - 1] += e1
            for n in range(i + 1, d + 1):
                kp[n - 1] = V[n] - sum(Cfull[j][n] * kp[j - 1] for j in range(1, n))
            ok1 = ok1 and all(kp[n - 1] - ks[n - 1] == Li[n - 1][i - 1] * e1 for n in range(i, d + 1))
        u = u_vec(Z, s, 40)
        kp = [ks[j - 1] + e1 * u[j] for j in range(1, d + 1)]
        R = {n: V[n] - sum(Cfull[j][n] * kp[j - 1] for j in range(1, d + 1)) for n in range(1, 40)}
        pred = {n: (-e1 if n == 1 else (0 if n <= d else e1 * sum(Cfull[j][n] * u[j] for j in range(d + 1, n + 1)))) for n in range(1, 40)}
        good = R == pred
        if (s, e1) in ((11, 6144), (15, 7)):
            ok2 = ok2 and good
        P("   (s, e_1) = (%d, %d): d = %d, R_1 = %s, Theorem 9 on n < 40: %s%s" % (s, e1, d, R[1], good, "" if (s, e1) in ((11, 6144), (15, 7)) else " (recorded pair)"))
        if (s, e1) == (11, 6144):
            R11 = (R, u, d)
    G("3c.1", ok1, "for every slip e_i at i <= d and n in (i,d], solving R_n = 0 gives k_n' - k_n = (L_s^-1)_ni e_i: %s" % ok1)
    G("3c.2", ok2, "R_1 = -e_1, R_2..R_d = 0 and R_n = e_1 sum_(d<j<=n) c_nj u_j for d < n < 40 at (11,6144) and (15,7): %s" % ok2)
    R, u, d = R11
    g8 = reduce(gcd, [abs(int(R[n])) for n in range(3, 9)])
    g9 = reduce(gcd, [abs(int(R[n])) for n in range(3, 10)])
    t9a = all(reduce(gcd, [abs(int(R[n])) for n in range(d + 1, Nn + 1)]) == 6144 * reduce(gcd, [abs(u[j]) for j in range(d + 1, Nn + 1)]) for Nn in range(d + 1, 30))
    G("3c.3", g8 == 12288 and g9 == 6144 and t9a, "s = 11, e_1 = 6144: gcd(R_3..R_8) = %d, gcd(R_3..R_9) = %d; Theorem 9a for every N in (d,30): %s" % (g8, g9, t9a))
    rec = True
    for s in (11, 15):
        V, Cm, ks, d = KV[s]
        u = u_vec(Z, s, d)
        for e1 in (6144, 7, -1, 1000003):
            kp = [ks[j - 1] + e1 * u[j] for j in range(1, d + 1)]
            rec = rec and -(V[1] - kp[0]) == e1
    G("3c.4", rec, "e_1 recovered as -R_1 for e_1 in {6144, 7, -1, 1000003} at s = 11 and 15: %s" % rec)
    MUT("R_1 = +e_1", R[1] != 6144, "R_1 = %s at (11, 6144)" % R[1])
    V, Cm, ks, d = KV[11]
    kp = [ks[0], ks[1] + 6144]
    MUT("slip in k_2 instead of k_1", V[1] - kp[0] == 0, "R_1 = %s with the slip on k_2 (the law is about k_1)" % (V[1] - kp[0]))
    R, u, d = R11
    As = A_pow(Z, 11)
    c3 = Z["Sr"].mul(As, Z["TP"][3])
    MUT("u_3 + 1 in the Theorem 9 prediction", R[3] != 6144 * c3[3] * (u[3] + 1), "R_3 = %s, prediction with u_3 + 1 = %s" % (R[3], 6144 * c3[3] * (u[3] + 1)))
    done()

    node("N9b.3d", "Lane blindness and unblinded-lane selection")
    Z10 = build_series(12)
    lanes = (2, 3, 5, 7, 11, 13, 6, 10, 15, 30, 77, 143)
    agree = tot = 0
    for s in range(-40, 61):
        Li = Linv(Z10, s, 9)
        for n in range(2, 10):
            for i in range(1, n):
                L = Li[n - 1][i - 1]
                for b in lanes:
                    h = b // gcd(L, b)
                    for e in range(0, 2 * b):
                        tot += 1
                        agree += 1 if ((e % h != 0) == ((L * e) % b != 0)) else 0
    G("3d.1", agree == tot, "'lane b sees e_i iff e_i != 0 mod b/gcd((L_s^-1)_ni, b)' equals the direct test on %d of %d cases" % (agree, tot))
    odd_pr = [p for p in range(3, 200) if all(p % q for q in range(2, p))]
    law2 = all(((u_closed(2, s)) % p == 0) == (s % p == 6 % p) for p in odd_pr for s in range(p))
    G("3d.2", law2 and u_closed(2, 11) == -20 and u_closed(2, 11) % 5 == 0 and u_closed(2, 15) == -36 and u_closed(2, 15) % 5 != 0,
      "step-2 law (odd p | u_2(s) iff s = 6 mod p) for %d odd primes below 200: %s; lane 5 blind at s = 11 (u_2 = %d), sees at s = 15 (u_2 = %d)" % (len(odd_pr), law2, u_closed(2, 11), u_closed(2, 15)))
    bc = lambda p: sorted(s for s in range(p) if u_closed(3, s) % p == 0)
    blind = {p: bc(p) for p in (3, 5, 7, 11, 13, 19, 101)}
    sq = lambda a, p: (a % p) in {x * x % p for x in range(p)}
    pr104 = [p for p in range(2, 104) if all(p % q for q in range(2, p)) and p != 5]
    law3 = all((len(bc(p)) > 0) == sq(505, p) for p in pr104)
    G("3d.3", blind[3] == [0, 1] and blind[5] == [3] and blind[7] == [1, 5] and blind[11] == [] and blind[13] == [] and law3 and blind[19] == [4, 10] and blind[101] == [37],
      "blind classes of u_3: %s; 'blind for some s iff 505 is a square mod p' on the %d primes below 104 except 5: %s" % (blind, len(pr104), law3))
    e1 = 6144
    see = lambda v: [b for b in S6 if v % b != 0]
    o2_11, o2_15 = u_closed(2, 11) * e1, u_closed(2, 15) * e1
    o3_11, o3_15 = u_closed(3, 11) * e1, u_closed(3, 15) * e1
    G("3d.4", o2_11 == -122880 and o2_11 % 5 == 0 and o2_15 == -221184 and o2_15 % 5 != 0 and all(o % b != 0 for o in (o3_11, o3_15) for b in (11, 13)),
      "step-2 offsets %d (s=11) and %d (s=15); step-3 offsets %d and %d; seeing lanes: step 2 s=11 %s, s=15 %s; step 3 s=11 %s, s=15 %s" % (
          o2_11, o2_15, o3_11, o3_15, see(o2_11), see(o2_15), see(o3_11), see(o3_15)))
    G("3d.5", see(-6144) == [5, 7, 11, 13] and see(-1) == list(S6), "R_1 = -6144 is seen by lanes %s (2 and 3 divide it); a slip e_1 = 1 is seen by %s (FRICTION wording recorded)" % (see(-6144), see(-1)))
    MUT("lane 3 blind iff s = 0, 2 mod 3", blind[3] != [0, 2], "computed classes %s" % blind[3])
    MUT("lane 11 blind at step 3 for some s", blind[11] == [], "classes mod 11 %s" % blind[11])
    w2 = next(((p, s) for p in odd_pr for s in range(p) if (u_closed(2, s) % p == 0) != (s % p == 5 % p)), None)
    MUT("step-2 law with s = 5 mod p", w2 is not None, "first witness (p, s) %s" % (w2,))
    done()

    node("N9b.3e", "Lane 2 parity steps")
    Z40 = build_series(40)
    odd_sets = set()
    m4 = True
    u0 = u_vec(Z40, 0, 34)
    for s in range(-16, 49):
        u = u_vec(Z40, s, 34)
        odd_sets.add(tuple(n for n in range(2, 35) if u[n] % 2))
        m4 = m4 and all((u[n] - u0[n]) % 4 == 0 for n in range(2, 35))
    G("3e.1", odd_sets == {(9, 17, 33)}, "u_n(s) odd exactly for n in %s (n in [2,34], every s in [-16,48])" % sorted(odd_sets))
    G("3e.2", m4, "u_n(s) = u_n(0) mod 4 for n in [2,34], s in [-16,48]: %s" % m4)
    Z50 = build_series(50)
    u49 = [u_vec(Z50, s, 49)[49] % 2 for s in range(-16, 49)]
    MUT("exception set {9,17,33,49}", all(x == 0 for x in u49), "u_49(s) is even for every s of the window: %s (u_49(s) odd for %d of %d s)" % (all(x == 0 for x in u49), sum(u49), len(u49)))
    u0 = u_vec(Z50, 0, 49)
    REC("odd steps n in [2,49] at s = 0: %s" % [n for n in range(2, 50) if u0[n] % 2])
    done()

    node("N9b.3f", "Wording check of the lane-2 sentence in 5th_2 section 4.1")
    u = u_vec(Z, 11, 8)
    m = {n: u[n] % 4 for n in range(2, 9)}
    first = next((n for n in range(2, 9) if m[n] != 0), None)
    G("3f.1", first is None, "u_n(11) mod 4 for n = 2..8: %s; first n with u_n(11) != 0 mod 4: %s (u_%s(11) = %s)" % (m, first, first, u[first] if first else None))
    v2 = {}
    for n in range(2, 9):
        x, k = abs(u[n]), 0
        while x and x % 2 == 0:
            x //= 2
            k += 1
        v2[n] = k
    REC("what holds: u_n(11) is even for n in [2,8]: %s; 2-adic valuations %s" % (all(u[n] % 2 == 0 for n in range(2, 9)), v2))
    done()


# ================================================================================================ PART 4: Holte chain
def euler_row(n):
    A = {(1, 0): 1}
    for m in range(2, n + 1):
        for j in range(m):
            A[(m, j)] = (j + 1) * A.get((m - 1, j), 0) + (m - j) * A.get((m - 1, j - 1), 0)
    return [A[(n, j)] for j in range(n)]


def sums_W(n, Mm, w0=1):
    W = [1]
    for _ in range(n):
        if w0 == 1:
            pre = [0]
            for v in W:
                pre.append(pre[-1] + v)
            L = len(W) + Mm - 1
            W = [pre[min(s + 1, len(W))] - pre[max(0, s - Mm + 1)] for s in range(L)]
        else:
            new = [0] * (len(W) + Mm - 1)
            for s, v in enumerate(W):
                for dgt in range(Mm):
                    new[s + dgt] += v * (w0 if dgt == 0 else 1)
            W = new
    return W


def counts(n, Mm, W=None, div=None):
    W = W or sums_W(n, Mm)
    div = div or Mm
    pre = [0]
    for v in W:
        pre.append(pre[-1] + v)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            lo, hi = div * j - i, div * j + div - 1 - i
            lo, hi = max(lo, 0), min(hi, len(W) - 1)
            if lo <= hi:
                C[i][j] = pre[hi + 1] - pre[lo]
    return C


def Pmat(n, Mm):
    C = counts(n, Mm)
    tot = Mm ** n
    return [[Fr(C[i][j], tot) for j in range(n)] for i in range(n)]


def stationary_ok(Pm, pi):
    n = len(pi)
    return all(sum(pi[i] * Pm[i][j] for i in range(n)) == pi[j] for j in range(n)) and sum(pi) == 1


def charpoly(Am):
    n = len(Am)
    I = [[Fr(int(i == j)) for j in range(n)] for i in range(n)]
    c = [Fr(0)] * (n + 1)
    c[n] = Fr(1)
    Mk = [[Fr(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AM = [[sum(Am[i][t] * Mk[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        Mk = [[AM[i][j] + c[n - k + 1] * I[i][j] for j in range(n)] for i in range(n)]
        AMk = [[sum(Am[i][t] * Mk[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        c[n - k] = -sum(AMk[i][i] for i in range(n)) / k
    return c


def poly_from_roots(rs):
    c = [Fr(1)]
    for r in rs:
        new = [Fr(0)] * (len(c) + 1)
        for i, x in enumerate(c):
            new[i + 1] += x
            new[i] -= r * x
        c = new
    return c


def interp(xs, ys):
    n = len(xs)
    dd = [Fr(y) for y in ys]
    coef = [dd[0]]
    for k in range(1, n):
        dd = [(dd[i + 1] - dd[i]) / (xs[i + k] - xs[i]) for i in range(len(dd) - 1)]
        coef.append(dd[0])
    poly = [Fr(0)]
    for k in range(n - 1, -1, -1):
        new = [Fr(0)] * (len(poly) + 1)
        for i, c in enumerate(poly):
            new[i + 1] += c
            new[i] -= c * xs[k]
        new[0] += coef[k]
        poly = new
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def pev(poly, x):
    r = Fr(0)
    for c in reversed(poly):
        r = r * x + c
    return r


def negx(p):
    return [c if i % 2 == 0 else -c for i, c in enumerate(p)]


def part4():
    node("N9b.4a", "Chain definition, Eulerian numbers, oracles")
    ok1 = True
    for n in range(1, 9):
        cnt = [0] * n
        for perm in itertools.permutations(range(n)):
            cnt[sum(1 for i in range(n - 1) if perm[i] > perm[i + 1])] += 1
        ok1 = ok1 and cnt == euler_row(n)
    ok1b = all(sum(euler_row(n)) == factorial(n) and euler_row(n) == euler_row(n)[::-1] for n in range(1, 13))
    G("4a.1", ok1 and ok1b, "recurrence equals descent counts for n <= 8: %s; sum = n! and symmetry for n <= 12: %s" % (ok1, ok1b))
    win = {2: range(2, 31), 3: range(2, 28), 4: range(2, 12), 5: range(2, 8), 6: range(2, 6), 7: range(2, 5), 8: range(2, 4), 9: range(2, 4), 10: [2], 11: [2], 12: [2]}
    ok2 = True
    npairs = 0
    for n, Ms in win.items():
        for Mm in Ms:
            D = [[0] * n for _ in range(n)]
            for tup in itertools.product(range(Mm), repeat=n):
                S = sum(tup)
                for i in range(n):
                    D[i][(i + S) // Mm] += 1
            ok2 = ok2 and D == counts(n, Mm)
            npairs += 1
    G("4a.2", ok2, "prefix-sum chain equals direct enumeration of all M^n digit tuples on %d (n, M) pairs: %s" % (npairs, ok2))
    P36 = Pmat(2, 36)
    W = sums_W(2, 36)
    mu = lambda s: Fr(W[s], 36 ** 2) if 0 <= s < len(W) else Fr(0)
    T = [mu(36 * j + 0 - 0) for j in range(2)]
    post = [x / sum(T) for x in T]
    D = [0, 0]
    for a in range(36):
        for b in range(36):
            if (a + b) % 36 == 0:
                D[(a + b) // 36] += 1
    postD = [Fr(x, sum(D)) for x in D]
    G("4a.3", P36 == [[Fr(37, 72), Fr(35, 72)], [Fr(35, 72), Fr(37, 72)]] and post == postD == [Fr(1, 36), Fr(35, 36)] and P36[0][0] == Fr(37, 72),
      "(36,2): P = %s; posterior after digit 0 at carry 0: %s by T_d and %s by enumeration of 1296 pairs; P(c'=0|c=0) = %s = (M+1)/(2M)" % (
          [[str(x) for x in r] for r in P36], [str(x) for x in post], [str(x) for x in postD], P36[0][0]))
    br1 = br2 = True
    for n in range(3, 6):
        pi = [Fr(a, factorial(n)) for a in euler_row(n)]
        for Mm in range(2, 6):
            Wm = sums_W(n, Mm, w0=2)
            Cm = counts(n, Mm, W=Wm)
            Pm = [[Fr(Cm[i][j], (Mm + 1) ** n) for j in range(n)] for i in range(n)]
            br1 = br1 and not stationary_ok(Pm, pi)
            Cc = counts(n, Mm, div=Mm + 1)
            Pc = [[Fr(Cc[i][j], Mm ** n) for j in range(n)] for i in range(n)]
            br2 = br2 and not stationary_ok(Pc, pi)
    MUT("digit law with digit 0 doubled", br1, "Eulerian vector not stationary for every (n,M) in [3,5] x [2,5]: %s" % br1)
    MUT("carry rule floor((c+S)/(M+1))", br2, "Eulerian vector not stationary for every (n,M) in [3,5] x [2,5]: %s" % br2)
    done()

    node("N9b.4b", "Eulerian stationary law and eigenvalues M^-r (T15)")
    ok1 = ok2 = True
    n49 = 0
    bad_e = bad_b = 0
    pairs = [(n, Mm) for n in range(2, 10) for Mm in range(2, 11)] + [(n, M) for n in range(2, 10)]
    for n, Mm in pairs:
        pi = [Fr(a, factorial(n)) for a in euler_row(n)]
        Pm = Pmat(n, Mm)
        st = stationary_ok(Pm, pi)
        cp = charpoly(Pm)
        cpo = cp == poly_from_roots([Fr(1, Mm ** r) for r in range(n)])
        ok1, ok2 = ok1 and st, ok2 and cpo
        if 2 <= n <= 8 and 2 <= Mm <= 8 and st and cpo:
            n49 += 1
        if cp == poly_from_roots([Fr(1, (Mm + 1) ** r) for r in range(n)]):
            bad_e += 1
        if n >= 3 and stationary_ok(Pm, [Fr(comb(n - 1, j), 2 ** (n - 1)) for j in range(n)]):
            bad_b += 1
    G("4b.1", ok1, "pi_j = A(n,j)/n! is stationary and sums to 1 on all %d pairs (72 + n in [2,9] at M = 30030): %s" % (len(pairs), ok1))
    G("4b.2", ok2, "characteristic polynomial equals prod_(r<n) (x - M^-r) exactly (Faddeev-LeVerrier in Fractions) on all %d pairs: %s" % (len(pairs), ok2))
    c13 = charpoly(Pmat(3, 13))
    c36 = charpoly(Pmat(2, 36))
    G("4b.3", c13 == poly_from_roots([Fr(1), Fr(1, 13), Fr(1, 169)]) and [Fr(a, 6) for a in euler_row(3)] == [Fr(1, 6), Fr(2, 3), Fr(1, 6)] and stationary_ok(Pmat(3, 13), [Fr(1, 6), Fr(2, 3), Fr(1, 6)])
      and c36 == poly_from_roots([Fr(1), Fr(1, 36)]) and stationary_ok(Pmat(2, 36), [Fr(1, 2), Fr(1, 2)]),
      "(13,3): eigenvalues {1, 1/13, 1/169}, pi = (1/6, 2/3, 1/6); (36,2): {1, 1/36}, (1/2, 1/2)")
    G("4b.4", n49 == 49, "the T15 window n, M in [2,8]: %d of 49 pairs pass" % n49)
    MUT("eigenvalue set {(M+1)^-r}", bad_e == 0, "accepted on %d pairs" % bad_e)
    MUT("pi = binomial(n-1,j)/2^(n-1) for n >= 3", bad_b == 0, "accepted on %d pairs" % bad_b)
    REC("checks run here: %d pairs x 2 checks = %d (T15e's '156 checks' is not defined here; DAG N9b.D5)" % (len(pairs), 2 * len(pairs)))
    done()

    def Jmat(n, Mm):
        pi = [Fr(a, factorial(n)) for a in euler_row(n)]
        Pm = Pmat(n, Mm)
        return [[pi[i] * Pm[i][j] - pi[j] * Pm[j][i] for j in range(n)] for i in range(n)]

    node("N9b.4c", "Detailed balance for n <= 3, directed flux at n = 4, circulation (T16, T17c)")
    Ms = list(range(2, 41)) + [M]
    Jc = {(n, Mm): Jmat(n, Mm) for n in range(2, 10) for Mm in Ms}
    db = all(all(x == 0 for r in Jc[(n, Mm)] for x in r) for n in (2, 3) for Mm in Ms)
    G("4c.1", db, "n = 2, 3: J_ij = 0 for every pair at every M in [2,40] and 30030: %s" % db)
    ok4 = True
    for Mm in Ms:
        J = Jc[(4, Mm)]
        q = Fr(Mm * Mm - 1, 144 * Mm ** 3)
        ok4 = ok4 and J[0][1] == J[1][3] == -q and J[0][2] == J[2][3] == q and J[0][3] == J[1][2] == 0 and all(sum(r) == 0 for r in J)
    G("4c.2", ok4, "n = 4: J_01 = J_13 = -(M^2-1)/(144M^3), J_02 = J_23 = +(M^2-1)/(144M^3), J_03 = J_12 = 0, row sums 0 (net cycle 0 -> 2 -> 3 -> 1 -> 0): %s" % ok4)
    nz = all(any(x != 0 for r in Jc[(n, Mm)] for x in r) for n in range(5, 10) for Mm in Ms)
    G("4c.3", nz, "n in [5,9]: some J_ij != 0 at every M of the window: %s" % nz)
    circ = lambda n, Mm: sum(abs(Jc[(n, Mm)][i][j]) for i in range(n) for j in range(i + 1, n))
    c4 = all(circ(4, Mm) == Fr(Mm * Mm - 1, 36 * Mm ** 3) for Mm in Ms)
    c10 = [circ(n, 10) for n in range(2, 7)]
    G("4c.4", c4 and c10 == [0, 0, Fr(11, 4000), Fr(231, 200000), Fr(119251, 60000000)], "C(M,4) = (M^2-1)/(36M^3) on the window: %s; C(10,n), n = 2..6: %s" % (c4, [str(x) for x in c10]))
    MUT("J_01 with 143", Jc[(4, 10)][0][1] != -Fr(99, 143 * 1000), "J_01(10) = %s" % Jc[(4, 10)][0][1])
    half = sum(Jc[(4, 10)][i][j] for i in range(4) for j in range(i + 1, 4) if Jc[(4, 10)][i][j] > 0)
    MUT("positive currents over i<j only", half != Fr(11, 4000), "that sum gives %s at M = 10, n = 4" % half)
    J = Jc[(4, 10)]
    MUT("reversed cycle 0 -> 1 -> 3 -> 2 -> 0", not (J[0][1] > 0 and J[1][3] > 0 and J[3][2] > 0 and J[2][0] > 0), "J_01 %s, J_13 %s, J_32 %s, J_20 %s" % (J[0][1], J[1][3], J[3][2], J[2][0]))
    REC("J_01 at M = 30030: %s; 30030^2 - 1 = 30029 x 30031: %s; 30031 = %s" % (Jc[(4, M)][0][1], M * M - 1 == 30029 * 30031, fstr(factorize(30031))))
    done()

    node("N9b.4d", "Polynomial laws for n = 4..12 (T16 to T20)")
    POLY = {}
    ok1 = ok2 = ok3 = ok4 = ok5 = True
    mut_slip = mut_few = True
    npairs = 0
    for n in range(4, 13):
        pi = [Fr(a, factorial(n)) for a in euler_row(n)]
        xs = list(range(2, n + 3))
        hold = list(range(n + 3, n + 9))
        Cs = {Mm: counts(n, Mm) for Mm in xs + hold + [1, M]}
        Nij = {}
        few_fail = False
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                val = lambda Mm: pi[i] * Cs[Mm][i][j] - pi[j] * Cs[Mm][j][i]
                Pq = interp(xs, [val(Mm) for Mm in xs])
                ok1 = ok1 and all(pev(Pq, Mm) == val(Mm) for Mm in hold + [1, M])
                Pf = interp(xs[:-1], [val(Mm) for Mm in xs[:-1]])
                if not all(pev(Pf, Mm) == val(Mm) for Mm in hold):
                    few_fail = True
                Nij[(i, j)] = Pq
        mut_few = mut_few and few_fail
        npairs += n * (n - 1) // 2
        for k, v in Nij.items():
            ok2 = ok2 and v[0] == 0 and len(v) - 2 <= n
        pij = {k: (v[1:] if len(v) > 1 else [Fr(0)]) for k, v in Nij.items()}
        ok3 = ok3 and all(pev(v, 1) == 0 and pev(v, -1) == 0 for v in pij.values())
        ok4 = ok4 and all(Nij[(n - 1 - i, n - 1 - j)] == Nij[(i, j)] for (i, j) in Nij)
        ok5 = ok5 and all(all(c == 0 for c in Nij[(i, n - 1 - i)]) for i in range(n) if i != n - 1 - i)
        mut_slip = mut_slip and any(Nij.get((n - 1 - i, j)) != Nij[(i, j)] for (i, j) in Nij if (n - 1 - i) != j)
        POLY[n] = pij
    G("4d.1", ok1 and npairs == 282, "all held-out (M = n+3..n+8), M = 1 and M = 30030 checks equal on the %d unordered pairs (both orders checked): %s" % (npairs, ok1))
    G("4d.2", ok2, "N_ij(0) = 0 and deg p_ij <= n for every pair: %s" % ok2)
    G("4d.3", ok3, "(x^2 - 1) divides p_ij for every pair, n = 4..12: %s" % ok3)
    G("4d.4", ok4, "centrosymmetry N_(n-1-i,n-1-j) = N_ij as polynomials: %s" % ok4)
    G("4d.5", ok5, "anti-diagonal N_(i,n-1-i) = 0 identically: %s" % ok5)
    MUT("index slip J_(n-1-i,j) = J_ij", mut_slip, "the slipped law fails for some pair at every n: %s" % mut_slip)
    MUT("fit with n nodes", mut_few, "a fit with one node too few fails a held-out check for some pair at every n: %s" % mut_few)
    REC("maximum degree of N_ij per n: %s (D9's bound is n)" % {n: max(len(v) for v in POLY[n].values()) for n in POLY})
    REC("not claimed: an all-n proof (Open Obligation O10, DAG N9b.D6); each statement is proved here for the single n by exact interpolation plus D9")
    done()

    node("N9b.4e", "Reflection law (T20r), reading with -M")
    cnt = ext = 0
    mut_ok = True
    for n in range(4, 13):
        pij = POLY[n]
        sg = (-1) ** (n - 1)
        fails_mut = False
        for j in range(1, n - 1):
            a, b = pij[(0, j)], pij[(0, n - 1 - j)]
            holds = a == [sg * c for c in negx(b)] or (all(c == 0 for c in a) and all(c == 0 for c in b))
            if n <= 10:
                cnt += 1 if holds else 0
            else:
                ext += 1 if holds else 0
            if a != [-sg * c for c in negx(b)]:
                fails_mut = True
        if n <= 10:
            mut_ok = mut_ok and fails_mut
    G("4e.1", cnt == 35, "p_0j(x) = (-1)^(n-1) p_(0,n-1-j)(-x): %d of 35 equations (n = 4..10) hold as polynomial identities" % cnt)
    REC("n = 11, 12: %d of 19 extra equations hold" % ext)
    MUT("sign (-1)^n", mut_ok, "fails at least one equation at every n in [4,10]: %s" % mut_ok)
    done()

    node("N9b.4f", "Resonance locus (T20)")
    ok = True
    rows = []
    for n in range(4, 13):
        q = POLY[n][(0, n - 2)]
        while len(q) > 1 and q[-1] == 0:
            q.pop()
        lead = q[-1]
        Bf = 1 + max(abs(c / lead) for c in q[:-1])
        B = Bf.numerator // Bf.denominator + 1
        den = reduce(lambda a, b: a * b // gcd(a, b), [c.denominator for c in q])
        qi = [int(c * den) for c in q]

        def ev(x):
            r = 0
            for c in reversed(qi):
                r = r * x + c
            return r
        roots = [m for m in range(2, B + 1) if ev(m) == 0]
        want = list(range(2, (n - 1) // 2 + 1))
        ok = ok and roots == want
        rows.append((n, roots, B))
    for n, r, B in rows:
        P("   n=%d integer roots M >= 2: %s (Cauchy bound %d)" % (n, r, B))
    G("4f.1", ok, "root sets empty for n = 4 and exactly {2..floor((n-1)/2)} for n in [5,12]: %s" % ok)
    J5, J6 = Jmat(5, 2), Jmat(6, 2)
    G("4f.2", J5[0][3] == J5[1][4] == 0 and J6[0][4] == J6[1][5] == 0, "J_03^(5)(2) = %s, J_14^(5)(2) = %s, J_04^(6)(2) = %s, J_15^(6)(2) = %s" % (J5[0][3], J5[1][4], J6[0][4], J6[1][5]))
    f1 = [n for n, r, B in rows if r != list(range(2, n // 2 + 1))]
    f2 = [n for n, r, B in rows if r != list(range(2, (n - 2) // 2 + 1))]
    MUT("locus {2..floor(n/2)}", bool(f1), "fails at n = %s (the prereg's parenthetical lists 6, 8, 10, 12)" % f1)
    MUT("locus {2..floor((n-2)/2)}", bool(f2), "fails at n = %s (the prereg's parenthetical lists 5, 7, 9, 11)" % f2)
    done()

    node("N9b.4g", "Reflection law, literal reading with the same M on both sides")
    cnt = 0
    for n in range(4, 11):
        pij = POLY[n]
        sg = (-1) ** (n - 1)
        for j in range(1, n - 1):
            if pij[(0, j)] == [sg * c for c in pij[(0, n - 1 - j)]]:
                cnt += 1
    G("4g.1", cnt == 35, "p_0j(x) = (-1)^(n-1) p_(0,n-1-j)(x) with the same x: %d of 35 equations hold (what holds: the -M reading, N9b.4e)" % cnt)
    done()

    node("N9b.4h", "Dobrushin coefficient closed forms and limits")
    cf = {2: lambda m: Fr(1, m), 3: lambda m: Fr(1, m), 4: lambda m: Fr(2 * m * m - 1, m ** 3), 5: lambda m: Fr(11 * m * m - 5, 6 * m ** 3),
          6: lambda m: Fr(11 * m ** 4 - 15 * m * m + 8, 4 * m ** 5)}
    lead = {2: Fr(1), 3: Fr(1), 4: Fr(2), 5: Fr(11, 6), 6: Fr(11, 4)}

    def dob(Pm):
        n = len(Pm)
        return max(sum(abs(Pm[i][j] - Pm[k][j]) for j in range(n)) for i in range(n) for k in range(n)) / 2
    okh = all(dob(Pmat(n, Mm)) == cf[n](Mm) for n in range(2, 7) for Mm in range(2, 10))
    G("4h.1", okh, "delta(P) equals the closed forms for n in [2,6], M in [2,9]: %s" % okh)
    lim = all(lead[n] == Fr(euler_row(n - 1)[(n - 2) // 2], factorial(n - 2)) for n in range(2, 7))
    G("4h.2", lim, "lim M*delta (leading coefficients of the closed forms) = 1, 1, 2, 11/6, 11/4 = A(n-1, floor((n-2)/2))/(n-2)!: %s" % lim)
    MUT("(11M^2-4)/(6M^3) at n = 5", any(dob(Pmat(5, Mm)) != Fr(11 * Mm * Mm - 4, 6 * Mm ** 3) for Mm in range(2, 10)), "disagrees with the computed delta")
    done()

    node("N9b.4i", "Ledger tallies and the all-n proof")
    REC("T15e '156 checks', the T16 to T20r tallies and the all-n symbolic proof (Open Obligation O10) are not computed; nothing here is offered as a substitute")
    done(blocked="definition of the 156 checks of T15e and of the T16 to T20r tallies not in this repo; the all-n symbolic proof is Open Obligation O10 in the source itself")


ORDER = ["N9b.1a", "N9b.1b", "N9b.1c", "N9b.1d", "N9b.1e", "N9b.1f", "N9b.2a", "N9b.2b", "N9b.2c", "N9b.2d", "N9b.2e",
         "N9b.3a", "N9b.3b", "N9b.3c", "N9b.3d", "N9b.3e", "N9b.3f", "N9b.4a", "N9b.4b", "N9b.4c", "N9b.4d", "N9b.4e", "N9b.4f", "N9b.4g", "N9b.4h", "N9b.4i"]


def main():
    search_record()
    K = load_kernel()
    part1(K)
    part2()
    part3()
    part4()
    P()
    P("SUMMARY (status words are not verdicts; every result stays active)")
    for nid in ORDER:
        st, txt = STATUS.get(nid, ("NOT_RUN(no status)", ""))
        P("NODE %s %s | %s" % (nid, st, txt))
    nf = sum(1 for nid in ORDER if STATUS.get(nid, ("",))[0] == "FAIL")
    P("RESULT N9b %s | criteria %d, PASS %d, FAIL %d, BLOCKED %d" % ("PASS" if nf == 0 else "FAIL", len(ORDER), sum(1 for n in ORDER if STATUS[n][0] == "PASS"), nf,
                                                                    sum(1 for n in ORDER if STATUS[n][0].startswith("BLOCKED"))))
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main())
