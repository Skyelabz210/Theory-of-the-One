#!/usr/bin/env python3
"""Squarefree lifting scan: test node T-LIFT of docs/reviews/2026-12-22-compendium-audit.md (review item C3).

Claim under test: compendium section 4.3 ("Composite CRT Partition Lifting Theorem"), direction "only if".
  For a squarefree M = l_1 ... l_k, a congruence p(M n + D) = 0 (mod M) for all n >= 0 exists only if every l_i is in {5, 7, 11}.
The compendium's proof of this direction reads "p(M n + D) = 0 (mod l_i) for all n" as "p(l_i m + d_i) = 0 (mod l_i) for all m".
M n + D runs over a sub-progression of l_i m + d_i, so that step does not follow.  Whether the statement holds is tested here on a finite range.
A finite scan is a witness, not a proof, in either direction.

Pure non-CRAM arithmetic: partition numbers modulo one composite integer by Euler's pentagonal recurrence, read modulo a prime afterwards.
No S6 tray is loaded, no sister is added, no carry is read and no K is derived, so the four instance-contract controls do not apply; this
scan has its own controls (G2 positive, G3 oracle, G4 mutation).  No Garner or CRT reconstruction is used: every class D is found by scanning.
A1: no float literal, no float(), no true division in this file (self-gate below).

Usage:  python3 -I tools/check_squarefree_lifting_scan.py [--receipt PATH] [--limit L]
Exit 0: the positive-control, oracle and mutation gates (G2, G3, G4) passed; G1, G1x and G5 report whatever they find.
Exit 1: one of G2, G3, G4 failed, so the scan result cannot be trusted.
"""
import argparse
import ast
import hashlib
import json
import sys
from fractions import Fraction

PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23)
P_TABLE = 1
for _p in PRIMES:
    P_TABLE *= _p                      # 223,092,870: one table serves every prime above
RAMANUJAN = {5: 4, 7: 5, 11: 6}        # prime -> residue d with p(l n + d) = 0 (mod l) for all n  (24 d = 1 mod l)
CRT_OFFSETS = {35: 19, 55: 39, 77: 61, 385: 369}   # the unique D mod M with D = d_l (mod l) for each prime l | M
BAD_PRIMES = (2, 3, 13, 17, 19, 23)    # primes of this scan outside {5, 7, 11}; 2, 3 and 13 are Safe Basis lanes
CORE_L = (13, 17, 19, 23)
CORE_C = (5, 7, 11)
EXT_C_BIG = (1, 35, 55, 77, 385)
EXT_C_SMALL = (1, 5, 7, 11, 35, 55, 77, 385)
RECALLED = {5: 7, 10: 42, 100: 190569292, 200: 3972999029388,
            1000: 24061467864032622473692149727991}   # recalled values of the partition function (informational, not gating)
DEFAULT_LIMIT = 300000
REF_LIMIT = 100000                     # range on which the independent implementation B is compared with A
EXACT_LIMIT = 2000                     # range on which exact big-integer values are compared with the table
ATKIN = (17303, 237, 13)               # recalled: p(17303 n + 237) = 0 (mod 13), 17303 = 11^3 * 13
WEAVER = (14375, 3474, 23)             # recalled: p(14375 n + 3474) = 0 (mod 23), 14375 = 5^4 * 23

PREREGISTERED = """T-LIFT preregistered gates.  The pass and fail rule of the core row (G1) is the one written in node T-LIFT of
docs/reviews/2026-12-22-compendium-audit.md at commit 5c72a55; everything else below is fixed here before the run and hashed.
Statement scanned: for squarefree M, p(M n + D) = 0 (mod M) for every n >= 0 only if every prime factor of M is in {5, 7, 11}.
Necessary condition scanned: for a prime l dividing M with l not in {5, 7, 11}, no D in [0, M) has p(M n + D) = 0 (mod l) for every n < N(M),
with N(M) = min(1000, (L + 1) // M) for the table limit L.
G1   core row: M = l*c with l in {13,17,19,23}, c in {5,7,11} (12 moduli).
     PASS (the claim survives as a witness) iff no D survives.  FAIL iff some D survives.  A survivor is then tested modulo every prime factor
     of M: a survivor modulo all of them is a counterexample candidate to the statement; one that survives modulo l only breaks the
     compendium's proof step and not the statement.
G1x  extension, same rule, reported separately: l in {13,17,19,23} with c in {1,35,55,77,385}; l in {2,3} with c in {1,5,7,11,35,55,77,385}.
G2   positive controls.  For M in {5,7,11} the survivors are exactly the classes D = 4, 5, 6.  For M in {35,55,77,385} the survivors modulo
     each prime factor l are exactly the classes with D = d_l (mod l), their intersection is exactly one class (D = 19, 39, 61, 369), and that
     class shifted by +1 or -1 loses the congruence within 8 terms.
G3   oracle.  The table equals the exact partition numbers (pentagonal recurrence, and an independent coin-change DP up to 1000) for m <= 2000,
     equals an independent second implementation for m <= 100000, and Ramanujan's three congruences hold at every index of the table.
     The recalled values p(5), p(10), p(100), p(200), p(1000) are compared and reported, not gated.
G4   mutation sensitivity.  Each of three corrupted builders (no sign alternation, second pentagonal off by one, recurrence stopped at half range)
     differs from the exact values at some m <= 400.
G5   reported, not gated: (a) the thin-progression structure of the class D = 94 inside M = 143 (mod 13); (b) pairs of primes outside {5,7,11};
     (c) the squarefree boundary: moduli l*Q^k (Q prime <= 37, k = 1..4) and l^j for l in {13,17,19,23}, with the congruences recalled from
     the literature (17303 n + 237 mod 13; 14375 n + 3474 mod 23) marked observed or not observed.
Exit status: 0 when G2, G3 and G4 pass, 1 otherwise.  Nothing is concluded from absence beyond the ranges stated in each line."""


def self_gate():
    """A1 self-gate on this file: no float literal, no float(), no true division."""
    with open(__file__, "r", encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src)
    for nd in ast.walk(tree):
        if isinstance(nd, ast.Constant) and type(nd.value).__name__ == "float":
            raise SystemExit(f"A1 self-gate FAIL: float literal {nd.value!r}")
        if isinstance(nd, ast.Name) and nd.id == "float":
            raise SystemExit("A1 self-gate FAIL: float name")
        if isinstance(nd, ast.BinOp) and isinstance(nd.op, ast.Div):
            raise SystemExit("A1 self-gate FAIL: true division")
    return hashlib.sha256(src.encode("utf-8")).hexdigest()


def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def factor(n):
    out, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def fmt_factors(n):
    f = factor(n)
    return "*".join(str(p) if e == 1 else f"{p}^{e}" for p, e in sorted(f.items())) if f else "1"


def expect_str(M, ell, k):
    """M / ell^k as an exact decimal string with two places, '<0.01' below that (integer arithmetic only)."""
    v = (M * 100) // (ell ** k)
    if v == 0:
        return "<0.01"
    return f"{v // 100}.{v % 100:02d}"


# ---- partition numbers --------------------------------------------------------------------------------------------
def pentagonals(limit):
    """Generalized pentagonal numbers g <= limit, split by the sign of their term in Euler's recurrence.
    k odd gives g = k(3k-1)/2 and k(3k+1)/2 with sign +, k even with sign -."""
    plus, minus = [], []
    k = 1
    while k * (3 * k - 1) // 2 <= limit:
        g1 = k * (3 * k - 1) // 2
        g2 = g1 + k
        target = plus if k % 2 else minus
        target.append(g1)
        if g2 <= limit:
            target.append(g2)
        k += 1
    return plus, minus


def build_table_fast(L, P):
    """Implementation A: p(m) mod P for m = 0..L, the + and - families summed as separate lists."""
    plus, minus = pentagonals(L)
    lp, lm = len(plus), len(minus)
    p = [0] * (L + 1)
    p[0] = 1 % P
    k1 = k2 = 0
    for m in range(1, L + 1):
        while k1 < lp and plus[k1] <= m:
            k1 += 1
        while k2 < lm and minus[k2] <= m:
            k2 += 1
        s = sum([p[m - g] for g in plus[:k1]]) - sum([p[m - g] for g in minus[:k2]])
        p[m] = s % P
    return p


def build_table_ref(L, P=None, variant=None):
    """Implementation B (independent code path, term by term in k): p(m) for m = 0..L, exact when P is None.
    `variant` injects one of three faults for the mutation-sensitivity gate G4."""
    p = [0] * (L + 1)
    p[0] = 1
    for m in range(1, L + 1):
        s = 0
        k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            if g1 > m or (variant == "stops_at_half" and g1 > m // 2):
                break
            sg = 1 if k % 2 else -1
            if variant == "no_alternation":
                sg = 1
            s += sg * p[m - g1]
            g2 = g1 + k + (1 if variant == "pentagonal_off_by_one" else 0)
            if g2 <= m:
                s += sg * p[m - g2]
            k += 1
        p[m] = s if P is None else s % P
    return p


def partitions_dp(n):
    """Coin-change count of partitions, exact: a third, structurally different algorithm."""
    p = [1] + [0] * n
    for part in range(1, n + 1):
        for m in range(part, n + 1):
            p[m] += p[m - part]
    return p


# ---- scanning -------------------------------------------------------------------------------------------------------
def n_terms(L, M):
    return min(1000, (L + 1) // M)


def first_failures(pm, M, ell, N):
    """n*(D) for every D in [0, M): the smallest n < N with p(M n + D) != 0 (mod ell), or N if there is none."""
    stars = []
    for D in range(M):
        n, idx = 0, D
        while n < N and pm[idx] % ell == 0:
            n += 1
            idx += M
        stars.append(n)
    return stars


def full_modulus_holds(pm, M, D, N):
    """True iff p(M n + D) = 0 (mod l) for every prime l | M and every n < N."""
    primes = sorted(factor(M))
    return all(pm[M * n + D] % l == 0 for n in range(N) for l in primes)


def row_for(pm, M, ell, N):
    stars = first_failures(pm, M, ell, N)
    top = max(stars)
    cells, funnel = [], []
    for k in range(1, min(top, 6) + 2):
        obs = sum(1 for s in stars if s >= k)
        cells.append(f"n*>={k}: {obs}/{expect_str(M, ell, k)}")
        funnel.append([k, obs])
    surv = [D for D, s in enumerate(stars) if s == N]
    text = (f"M={M:>6} = {fmt_factors(M):<10} l={ell:>2} N={N:>4} | {'  '.join(cells)} | max n*={top} | survivors={len(surv)}")
    close = []
    for D, s in enumerate(stars):
        if s == top:
            close.append({"D": D, "D_mod_l": D % ell, "24D-1_is_0_mod_l": (24 * D - 1) % ell == 0})
            if len(close) == 3:
                break
    row = {"M": M, "l": ell, "N": N, "max_first_failure": top, "survivors": surv, "funnel": funnel, "closest_calls": close,
           "survivors_full_modulus": [D for D in surv if full_modulus_holds(pm, M, D, N)]}
    return text, row


def run(L, receipt_path):
    src_hash = self_gate()
    print("A1 self-gate on this file: PASS (no float literal, no float(), no true division)")
    print(f"source sha256: {src_hash}")
    print(f"python: {sys.version.split()[0]}")
    prereg_hash = hashlib.sha256(PREREGISTERED.encode("utf-8")).hexdigest()
    print(f"preregistered gates sha256: {prereg_hash}")
    print(PREREGISTERED)
    receipt = {"script": "tools/check_squarefree_lifting_scan.py", "source_sha256": src_hash, "python": sys.version.split()[0],
               "preregistered_sha256": prereg_hash, "table_limit": L, "table_modulus": P_TABLE, "primes": list(PRIMES)}
    ok = True

    # ---- G3 oracle -------------------------------------------------------------------------------------------------
    print(f"== G3 oracle and table (L = {L}, table modulus {P_TABLE} = {'*'.join(map(str, PRIMES))})")
    exact = build_table_ref(EXACT_LIMIT)
    dp = partitions_dp(1000)
    dp_ok = all(exact[m] == dp[m] for m in range(1001))
    print(f"exact pentagonal recurrence == coin-change DP for m <= 1000: {dp_ok}")
    rec = {m: (exact[m] == v) for m, v in RECALLED.items()}
    print("recalled values (informational): " + ", ".join(f"p({m}) = {exact[m]} {'matches' if rec[m] else 'DIFFERS from the recalled ' + str(RECALLED[m])}" for m in RECALLED))
    table = build_table_fast(L, P_TABLE)
    tab_ok = all(table[m] == exact[m] % P_TABLE for m in range(min(L, EXACT_LIMIT) + 1))
    print(f"table A == exact partition numbers mod {P_TABLE} for m <= {min(L, EXACT_LIMIT)}: {tab_ok}")
    LR = min(L, REF_LIMIT)
    ref = build_table_ref(LR, P_TABLE)
    ref_ok = ref == table[:LR + 1]
    print(f"table A == independent implementation B for m <= {LR}: {ref_ok}")
    ram = {}
    for ell, d in RAMANUJAN.items():
        idxs = range(d, L + 1, ell)
        ram[ell] = (len(idxs), all(table[i] % ell == 0 for i in idxs))
    ram_ok = all(v[1] for v in ram.values())
    print("Ramanujan congruences at every index of the table: " + ", ".join(
        f"p({ell}n+{RAMANUJAN[ell]}) = 0 mod {ell}: {ram[ell][1]} ({ram[ell][0]} indices)" for ell in RAMANUJAN))
    table_digest = hashlib.sha256(",".join(map(str, table)).encode("ascii")).hexdigest()
    print(f"table sha256 (decimal entries joined by commas): {table_digest}")
    g3 = dp_ok and tab_ok and ref_ok and ram_ok
    print(f"G3: {'PASS' if g3 else 'FAIL'}")
    receipt["G3"] = {"pass": g3, "dp_equal_exact": dp_ok, "recalled_values_match": {str(k): v for k, v in rec.items()},
                     "table_equals_exact_to": min(L, EXACT_LIMIT), "table_equals_independent_to": LR,
                     "ramanujan_indices": {str(k): v[0] for k, v in ram.items()}, "table_sha256": table_digest}
    ok = ok and g3

    # ---- G4 mutation sensitivity -----------------------------------------------------------------------------------
    print("== G4 mutation sensitivity of the builder (each mutant must differ from the exact values for some m <= 400)")
    mut = {}
    for variant in ("no_alternation", "pentagonal_off_by_one", "stops_at_half"):
        bad = build_table_ref(400, None, variant)
        first = next((m for m in range(401) if bad[m] != exact[m]), None)
        mut[variant] = first
        print(f"  {variant:<24} first wrong index: {first}")
    g4 = all(v is not None for v in mut.values())
    print(f"G4: {'PASS' if g4 else 'FAIL'}")
    receipt["G4"] = {"pass": g4, "first_wrong_index": mut}
    ok = ok and g4

    # ---- G2 positive controls (Ramanujan) --------------------------------------------------------------------------
    print("== G2 positive controls: the scan must find Ramanujan's classes, and the shifted classes must lose within 8 terms")
    g2, g2rows = True, []
    for M in (5, 7, 11, 35, 55, 77, 385):
        N = n_terms(L, M)
        primes_of_M = sorted(factor(M))
        sets, extras, missing = {}, {}, {}
        for ell in primes_of_M:
            stars = first_failures(table, M, ell, N)
            sets[ell] = {D for D, s in enumerate(stars) if s == N}
            want_l = {D for D in range(M) if D % ell == RAMANUJAN[ell]}
            extras[ell] = sorted(sets[ell] - want_l)
            missing[ell] = sorted(want_l - sets[ell])
        meet = set.intersection(*sets.values())
        want = {RAMANUJAN[M]} if M in RAMANUJAN else {CRT_OFFSETS[M]}
        shift_lost = True
        for D in meet:
            for dd in (D - 1, D + 1):
                lost = any(table[M * n + dd % M] % ell != 0 for ell in primes_of_M for n in range(8))
                shift_lost = shift_lost and lost
        row_ok = meet == want and shift_lost and not any(extras.values()) and not any(missing.values())
        g2 = g2 and row_ok
        g2rows.append({"M": M, "N": N, "found": sorted(meet), "expected": sorted(want), "shift_lost": shift_lost,
                       "extra_classes": {str(k): v for k, v in extras.items()}, "missing_classes": {str(k): v for k, v in missing.items()}})
        print(f"  M={M:>4} = {fmt_factors(M):<8} N={N:>4}  survivors per prime: "
              + ", ".join(f"{ell}: {len(sets[ell])} classes" for ell in primes_of_M)
              + f" | common D = {sorted(meet)} | expected {sorted(want)} | D+-1 lost: {shift_lost}"
              + f" | extra {dict((k, v) for k, v in extras.items() if v)} missing {dict((k, v) for k, v in missing.items() if v)}"
              + f" | {'ok' if row_ok else 'MISMATCH'}")
    print(f"G2: {'PASS' if g2 else 'FAIL'}")
    receipt["G2"] = {"pass": g2, "rows": g2rows}
    ok = ok and g2

    # ---- G1 core and extension -------------------------------------------------------------------------------------
    print("== G1 core row: M = l*c, l in {13,17,19,23}, c in {5,7,11}; test p(M n + D) = 0 (mod l) for every n < N")
    print("   n*(D) = first n with p(M n + D) != 0 (mod l).  Each cell is 'observed / expected', the expected count M / l^k being what")
    print("   independent uniform residues would give; it is a yardstick, not a model of the partition function.")
    core_rows, core_cands = [], []
    for ell in CORE_L:
        for c in CORE_C:
            M = ell * c
            text, row = row_for(table, M, ell, n_terms(L, M))
            print(text)
            core_rows.append(row)
            if row["survivors"]:
                core_cands.append(row)
    print(f"G1: {'PASS (no survivor at any of %d moduli)' % len(core_rows) if not core_cands else 'FAIL (candidates at %d moduli, details in the receipt)' % len(core_cands)}")
    receipt["G1"] = {"pass": not core_cands, "moduli": len(core_rows), "rows": core_rows}

    print("== G1x extension, same rule: l in {13,17,19,23} with c in {1,35,55,77,385}; l in {2,3} with c in {1,5,7,11,35,55,77,385}")
    ext_rows, ext_cands = [], []
    for ell, cs in [(l, EXT_C_BIG) for l in CORE_L] + [(l, EXT_C_SMALL) for l in (2, 3)]:
        for c in cs:
            M = ell * c
            text, row = row_for(table, M, ell, n_terms(L, M))
            print(text)
            ext_rows.append(row)
            if row["survivors"]:
                ext_cands.append(row)
    print(f"G1x: {'PASS (no survivor at any of %d moduli)' % len(ext_rows) if not ext_cands else 'candidates at %d moduli, details in the receipt' % len(ext_cands)}")
    receipt["G1x"] = {"pass": not ext_cands, "moduli": len(ext_rows), "rows": ext_rows}
    all_cands = core_cands + ext_cands
    for r in all_cands:
        print(f"  CANDIDATE M={r['M']} l={r['l']} N={r['N']}: classes {r['survivors']}; modulo every prime factor of M: {r['survivors_full_modulus']}")

    # ---- G5a thin progression inside the 143 class -----------------------------------------------------------------
    print("== G5a thin-progression structure: M = 143 = 11*13, D = 94 (94 = 6 mod 11, Ramanujan's class; 94 = 3 mod 13)")
    N5 = min(1700, (L - 94) // 143 + 1)
    zeros13 = [n for n in range(N5) if table[143 * n + 94] % 13 == 0]
    zeros11_all = all(table[143 * n + 94] % 11 == 0 for n in range(N5))
    atkin_n = [1 + 121 * j for j in range(N5) if 1 + 121 * j < N5]
    inside = all(n in set(zeros13) for n in atkin_n)
    print(f"  n < {N5}: p(143 n + 94) = 0 (mod 11) for every n: {zeros11_all}")
    print(f"  n < {N5}: n with p(143 n + 94) = 0 (mod 13): {len(zeros13)} of {N5}; the first {min(12, len(zeros13))}: {zeros13[:12]}")
    print(f"  17303 n + 237 = 143 (121 n + 1) + 94: the n = 1 (mod 121) below {N5} are {atkin_n}; all of them are zeros mod 13: {inside}")
    print(f"  so p(143 m + 94) = 0 (mod 143) holds at {len(zeros13)} of {N5} values of m, all of m = 1 (mod 121) among them, and not at all m")
    receipt["G5a"] = {"N": N5, "zeros_mod_13": len(zeros13), "first_zeros": zeros13[:12], "mod11_all_zero": zeros11_all,
                      "atkin_subprogression_n": atkin_n, "atkin_inside_zeros": inside}

    # ---- G5b pairs of bad primes -----------------------------------------------------------------------------------
    print("== G5b squarefree M with two primes outside {5,7,11} (each prime tested on its own)")
    two_rows = []
    for i, a in enumerate(BAD_PRIMES):
        for b in BAD_PRIMES[i + 1:]:
            M = a * b
            N = n_terms(L, M)
            for ell in (a, b):
                stars = first_failures(table, M, ell, N)
                two_rows.append({"M": M, "l": ell, "N": N, "max_first_failure": max(stars),
                                 "survivors": [D for D, s in enumerate(stars) if s == N]})
    worst = max(two_rows, key=lambda r: r["max_first_failure"])
    print(f"  {len(two_rows)} (M, l) pairs over {len(two_rows) // 2} moduli; survivors in total: {sum(len(r['survivors']) for r in two_rows)}; "
          f"largest first failure: {worst['max_first_failure']} at M={worst['M']}, l={worst['l']}, N={worst['N']}")
    receipt["G5b"] = {"pairs": len(two_rows), "survivors": sum(len(r["survivors"]) for r in two_rows), "rows": two_rows}

    # ---- G5c the squarefree boundary -------------------------------------------------------------------------------
    print("== G5c the squarefree boundary: M = l*Q^k (Q prime <= 37, Q != l, k = 1..4) and M = l^j (j = 1..4), l in {13,17,19,23}")
    print("   scanned when N(M) >= 8; a survivor is a full congruence modulo l along M n + D for n < N")
    qs = [q for q in range(2, 38) if is_prime(q)]
    bound_rows, chance_total = [], Fraction(0)
    for ell in CORE_L:
        mods = {}
        for q in qs:
            if q != ell:
                for k in range(1, 5):
                    mods[(q, k)] = ell * q ** k
        for j in range(1, 5):
            mods[(ell, j)] = ell ** j
        for (q, k), M in sorted(mods.items(), key=lambda kv: kv[1]):
            N = n_terms(L, M)
            if N < 8:
                continue
            stars = first_failures(table, M, ell, N)
            surv = [D for D, s in enumerate(stars) if s == N]
            chance_total += Fraction(M, ell ** N)
            bound_rows.append({"l": ell, "Q": q, "k": k, "M": M, "N": N, "max_first_failure": max(stars), "survivors": surv,
                               "squarefree": all(e == 1 for e in factor(M).values())})
    hits = [r for r in bound_rows if r["survivors"]]
    one_in = chance_total.denominator // max(chance_total.numerator, 1)
    print(f"  moduli scanned: {len(bound_rows)}, of which squarefree: {sum(1 for r in bound_rows if r['squarefree'])}; "
          f"survivors expected by chance over all of them (sum of M / l^N): about 1 in {one_in}")
    print(f"  moduli with a full congruence: {len(hits)}, of which squarefree: {sum(1 for r in hits if r['squarefree'])}")
    for r in hits:
        print(f"  HIT  M = {r['M']} = {fmt_factors(r['M'])}  l = {r['l']}  N = {r['N']}  D in {r['survivors']}")
    atkin = [r for r in hits if (r["M"], r["l"]) == (ATKIN[0], ATKIN[2])]
    weaver = [r for r in hits if (r["M"], r["l"]) == (WEAVER[0], WEAVER[2])]
    a_obs = bool(atkin) and ATKIN[1] in atkin[0]["survivors"]
    w_obs = bool(weaver) and WEAVER[1] in weaver[0]["survivors"]
    print(f"  recalled p(17303 n + 237) = 0 (mod 13), 17303 = 11^3*13: {'observed' if a_obs else 'not observed'}"
          + (f" for n < {atkin[0]['N']}" if atkin else ""))
    print(f"  recalled p(14375 n + 3474) = 0 (mod 23), 14375 = 5^4*23: {'observed' if w_obs else 'not observed'}"
          + (f" for n < {weaver[0]['N']}" if weaver else ""))
    receipt["G5c"] = {"moduli": len(bound_rows), "chance_one_in": one_in, "hits": hits,
                      "atkin_17303_237_observed": a_obs, "weaver_14375_3474_observed": w_obs}

    # ---- summary ---------------------------------------------------------------------------------------------------
    print("== summary")
    print(f"G3 oracle {'PASS' if g3 else 'FAIL'}; G4 mutation {'PASS' if g4 else 'FAIL'}; G2 positive controls {'PASS' if g2 else 'FAIL'}; "
          f"G1 core {'PASS: no survivor' if not core_cands else 'FAIL'}; G1x {'no survivor' if not ext_cands else 'candidates'}")
    print(f"SUMMARY: {len(core_rows)} core and {len(ext_rows)} extension squarefree moduli scanned (N up to 1000), "
          f"{len(all_cands)} with a survivor; {len(bound_rows)} boundary moduli scanned, {len(hits)} with a full congruence")
    receipt["ok"] = ok
    if receipt_path:
        with open(receipt_path, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=1, sort_keys=True)
            fh.write("\n")
        print(f"receipt written: {receipt_path}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--receipt", help="write a JSON receipt to this path")
    ap.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="table limit L (default 300000)")
    args = ap.parse_args()
    if args.limit < 20000:
        ap.error("--limit must be at least 20000")
    sys.exit(run(args.limit, args.receipt))


if __name__ == "__main__":
    main()
