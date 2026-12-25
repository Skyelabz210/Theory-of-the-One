#!/usr/bin/env python3
"""Follow-up to tools/check_squarefree_lifting_scan.py (node T-LIFT): the structure behind its closest calls and boundary hits.

This file was written after the full run of the scan, so its four observations are post-hoc and not gated.  The expectations are stated here
before this file is run; each outcome, including a failed expectation, is reported as found.
  FU1  closest calls of the core row: the classes D with the largest first failure n*(D), with D mod l and the flag 24 D = 1 (mod l).
       Expectation: for M = 143, l = 13 the n* = 2 classes include D = 94 (zeros at n = 0 and n = 1, the first terms of Atkin's progression).
  FU2  the classes D mod 17303 found at l = 13, N = 17: whether 121 divides 24 D - 1 for every one of them, and the residues of
       q = (24 D - 1) / 121 modulo 11 and 13.
  FU3  the zeros of p(143 m + 94) modulo 13 for m < 1700 against the sub-progressions m = m0 (mod 121) given by the FU2 classes with D = 94 (mod 143):
       expectation S <= Z, and the zeros outside S compared with the 1/13 rate of independent residues.
  FU4  the four classes D = 3474, 6349, 9224, 12099 found at M = 14375, l = 23: their spacing, and p(2875 n + 3474) modulo 23 split by n mod 5.
Pure non-CRAM arithmetic, integer only; it reuses the table builder of the scan after checking the scan's source hash.
Usage:  python3 -I tools/check_squarefree_lifting_followup.py [--receipt PATH]
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "check_squarefree_lifting_scan.py")
MAIN_SHA256 = "65ca690dff7db18556ad7942b821a13010caf72b8de17cdc7bc3f493a6a225a2"
TABLE_SHA256 = "5ce298adca6cf64cfb971a24e60798dc10b8590f309c31b8bed332b58278a2a3"
LIMIT = 300000


def self_gate():
    with open(__file__, "r", encoding="utf-8") as fh:
        src = fh.read()
    for nd in ast.walk(ast.parse(src)):
        if isinstance(nd, ast.Constant) and type(nd.value).__name__ == "float":
            raise SystemExit(f"A1 self-gate FAIL: float literal {nd.value!r}")
        if isinstance(nd, ast.Name) and nd.id == "float":
            raise SystemExit("A1 self-gate FAIL: float name")
        if isinstance(nd, ast.BinOp) and isinstance(nd.op, ast.Div):
            raise SystemExit("A1 self-gate FAIL: true division")
    return hashlib.sha256(src.encode("utf-8")).hexdigest()


def two_places(num, den):
    """num/den as an exact fraction, and its value truncated (not rounded) to two decimal places, integers only."""
    v = (num * 100) // den
    return f"{num}/{den} (truncated to two places: {v // 100}.{v % 100:02d})"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--receipt")
    args = ap.parse_args()
    src_hash = self_gate()
    print("A1 self-gate on this file: PASS")
    print(f"source sha256: {src_hash}")
    print(f"python: {sys.version.split()[0]}")
    with open(MAIN, "rb") as fh:
        main_hash = hashlib.sha256(fh.read()).hexdigest()
    if main_hash != MAIN_SHA256:
        raise SystemExit(f"scan source hash differs: {main_hash}")
    print(f"scan source sha256 verified: {main_hash}")
    spec = importlib.util.spec_from_file_location("lift_scan_main", MAIN)
    lift = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lift)
    table = lift.build_table_fast(LIMIT, lift.P_TABLE)
    digest = hashlib.sha256(",".join(map(str, table)).encode("ascii")).hexdigest()
    print(f"table sha256: {digest}  equals the scan's table: {digest == TABLE_SHA256}")
    if digest != TABLE_SHA256:
        raise SystemExit("table differs from the scan's table")
    receipt = {"script": "tools/check_squarefree_lifting_followup.py", "source_sha256": src_hash, "scan_sha256": main_hash,
               "table_sha256": digest, "python": sys.version.split()[0]}

    print("== FU1 closest calls of the core row (classes with the largest first failure n*)")
    fu1 = []
    for ell in lift.CORE_L:
        for c in lift.CORE_C:
            M = ell * c
            N = lift.n_terms(LIMIT, M)
            stars = lift.first_failures(table, M, ell, N)
            top = max(stars)
            cls = [D for D, s in enumerate(stars) if s == top]
            flag = [D for D in cls if (24 * D - 1) % ell == 0]
            print(f"  M={M:>4} l={ell:>2} max n*={top} classes={cls[:8]}{' ...' if len(cls) > 8 else ''} (count {len(cls)}); D mod l={sorted({D % ell for D in cls})}; 24D=1 mod l for {flag}")
            fu1.append({"M": M, "l": ell, "max_first_failure": top, "classes": cls, "kiming_olsson_flag": flag})
    c143 = [r for r in fu1 if r["M"] == 143][0]
    print(f"  expectation: D = 94 among the n* = 2 classes at M = 143: {94 in c143['classes']}")
    receipt["FU1"] = fu1

    print("== FU2 classes mod 17303 found at l = 13 (N = 17)")
    M, N = 17303, lift.n_terms(LIMIT, 17303)
    stars = lift.first_failures(table, M, 13, N)
    H = [D for D, s in enumerate(stars) if s == N]
    div121 = [D for D in H if (24 * D - 1) % 121 == 0]
    allcls = [D for D in range(M) if (24 * D - 1) % 121 == 0]
    q = [(24 * D - 1) // 121 for D in H]
    print(f"  N={N}; classes found: {len(H)}; with 121 | 24 D - 1: {len(div121)} (of the {len(allcls)} classes mod {M} with 121 | 24 D - 1)")
    print(f"  q = (24 D - 1) / 121: residues mod 11 {sorted({x % 11 for x in q})}, mod 13 {sorted({x % 13 for x in q})}")
    print(f"  expectation: 121 | 24 D - 1 for every class found: {len(div121) == len(H)}")
    receipt["FU2"] = {"N": N, "classes": H, "all_divisible_by_121": len(div121) == len(H), "classes_with_121": len(allcls),
                      "q_mod_11": sorted({x % 11 for x in q}), "q_mod_13": sorted({x % 13 for x in q})}

    print("== FU3 zeros of p(143 m + 94) modulo 13, m < 1700, against the sub-progressions m = m0 (mod 121)")
    N5 = 1700
    Z = {m for m in range(N5) if table[143 * m + 94] % 13 == 0}
    m0s = sorted(((D - 94) // 143) for D in H if (D - 94) % 143 == 0)
    S = {m for m0 in m0s for m in range(m0, N5, 121)}
    rest = len(Z - S)
    print(f"  classes among the FU2 classes with D = 94 (mod 143): {len(m0s)}; m0 = {m0s}")
    print(f"  |Z| = {len(Z)}; |S| = {len(S)}; S contained in Z: {S <= Z}; |Z - S| = {rest}; expected by independent residues for the {N5 - len(S)} other m: {two_places(N5 - len(S), 13)}")
    receipt["FU3"] = {"N": N5, "zeros": len(Z), "m0": m0s, "S": len(S), "S_in_Z": S <= Z, "outside_S": rest}

    print("== FU4 the classes found at M = 14375, l = 23 (N = 20)")
    M2, N2 = 14375, lift.n_terms(LIMIT, 14375)
    stars2 = lift.first_failures(table, M2, 23, N2)
    H2 = [D for D, s in enumerate(stars2) if s == N2]
    gaps = [b - a for a, b in zip(H2, H2[1:])]
    print(f"  N={N2}; classes: {H2}; gaps: {gaps}; 14375 / 5 = {M2 // 5}")
    rows = []
    for j in range(5):
        ns = [n for n in range(0, (LIMIT - 3474) // 2875 + 1) if n % 5 == j]
        bad = next((n for n in ns if table[2875 * n + 3474] % 23 != 0), None)
        rows.append({"n_mod_5": j, "terms": len(ns), "first_nonzero_n": bad})
        print(f"  n = {j} (mod 5): {len(ns)} terms with 2875 n + 3474 <= {LIMIT}; first n with p(2875 n + 3474) != 0 (mod 23): {bad}")
    receipt["FU4"] = {"N": N2, "classes": H2, "gaps": gaps, "by_n_mod_5": rows}
    if args.receipt:
        with open(args.receipt, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=1, sort_keys=True)
            fh.write("\n")
        print(f"receipt written: {args.receipt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
