#!/usr/bin/env python3
"""T-CERT: a square-class certificate for the squarefree lifting statement (compendium section 4.3, direction =>).

Plain integer arithmetic, not a CRAM run (see node T-LIFT-CRAM).  Python 3, standard library only, no floats.

Question.  For squarefree M and a prime l dividing M, can p(M n + D) = 0 (mod l) hold for every n >= 0 for some D?  The T-LIFT scan
(tools/check_squarefree_lifting_scan.py) tested n < N(M).  This file adds an all-n certificate that rests on one published theorem,
named H1 below, and on an exact finite computation.

H1 (Radu, J. reine angew. Math. 672 (2012), Theorem 5.4, as it is quoted word for word in Ahlgren-Beckwith-Raum, Amer. J. Math. 145 (2023),
Theorem 3.1, and in Ahlgren-Beckwith, arXiv:2508.19512v2, Theorem 2.1; the primary text is NOT read here):
    if p(m n + b) = 0 (mod l) for all n, then p(m n + b') = 0 (mod l) for all n and every b' in
    S(m, b) = { b' mod m : 24 b' - 1 = a^2 (24 b - 1) (mod m) for some integer a with gcd(a, 6 m) = 1 }.
Everything below is conditional on H1.  The orbit definition is also tested on the published examples (G2).

Usage:  python3 -I tools/check_square_class_certificate.py [--receipt PATH] [--exact-limit LE] [--family-max F]
Exit status: 0 when G0 to G4 pass, 1 when one of them fails, 2 when the scan source or receipt differs from the hashes named here.
"""
import argparse
import ast
import hashlib
import importlib.util
import itertools
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_PATH = os.path.join(ROOT, "tools", "check_squarefree_lifting_scan.py")
SCAN_SHA = "65ca690dff7db18556ad7942b821a13010caf72b8de17cdc7bc3f493a6a225a2"
SCAN_RECEIPT = os.path.join(ROOT, "evidence", "current", "compendium-audit", "lifting-scan.json")
EXACT_LIMIT = 30000                    # largest N for which the exact partition number is used
FAMILY_MAX = 3000                      # G5b range
FREE_PRIMES = (5, 7, 11)               # the primes the compendium allows
# The thirty B with p(17303 n + B) = 0 (mod 13), listed on page 3 of M. Raum, Congruences on Square-Classes for the Partition Function,
# arXiv:1911.04925v1 (a list of Atkin-O'Brien).  Copied here as a short data list for the comparison in G2(b).
RAUM_17303 = (237, 358, 600, 1931, 2778, 4230, 4351, 4956, 5561, 5924, 6892, 8102, 8223, 8949, 9675, 10280, 11248, 11611, 12095,
              12216, 12942, 13426, 13668, 14757, 14999, 15241, 16088, 16330, 16572, 16935)
G2A_MODULI = (78, 143, 210, 221, 286, 385, 1155, 4199)

PREREGISTERED = """T-CERT preregistered gates.  Fixed here before the first run and hashed; the defaults are LE = 30000 and F = 3000.
H1 (Radu 2012, Thm 5.4, quoted in ABR23 Thm 3.1 and AB25 Thm 2.1; primary text not read): a congruence p(m n + b) = 0 (mod l) for all n
implies the same congruence for every b' in S(m, b) = { b' mod m : 24 b' - 1 = a^2 (24 b - 1) (mod m), some a with gcd(a, 6 m) = 1 }.
Consequence C: if every S-orbit of residue classes mod m contains some N in [0, LE] with p(N) != 0 (mod l), no b gives a congruence mod l on
m n + b.  An orbit with no such N is called uncovered: it is a candidate and not a congruence.
Squarefree M, signature: for a prime r >= 5 dividing M let s_r(N) be 0 when r divides 24 N - 1 and the Legendre symbol (24 N - 1 | r)
otherwise.  The primes 2 and 3 impose nothing, because 24 N - 1 is -1 modulo 2 and modulo 3 for every N.  The S-orbits of residues modulo M
are the classes of equal signature, and every one of the 3^w signatures (w = number of primes >= 5 dividing M) occurs.
Statement certified for a squarefree M: if some prime l' dividing M with l' not in {5, 7, 11} has every signature class covered, then no D has
p(M n + D) = 0 (mod l') for all n, hence none has p(M n + D) = 0 (mod M).
G0   A1 self-gate on this file (no float literal, no float name, no true division); the scan source and receipt hashes match.
G1   oracle.  The exact table E(0..LE), built term by term (implementation B of the scan), equals (i) the coin-change DP for m <= 1000,
     (ii) the scan's table modulo 223092870 (implementation A) at every m <= LE, and satisfies Ramanujan's three congruences at every index.
     The recalled values p(100), p(200), p(1000) are compared and reported, not gated.
G2   orbit definition.  (a) For m in {78, 143, 210, 221, 286, 385, 1155, 4199} the partition of Z/m into S-orbits computed by brute force from
     the definition equals the signature partition.  (b) The orbit of 237 in Z/17303 has exactly 30 elements and equals both Raum's list and the
     survivors of the T-LIFT scan at M = 17303 (receipt checked by hash).  (c) The four survivors of the scan at M = 14375 form exactly two orbits
     of two classes each, and nothing else.
G3   positive controls (uncovered orbits must be found).  (a) For l in {5, 7, 11} and c in {1, 13, 17, 221, 437} with M = l c: the uncovered
     signature classes are exactly the classes with s_l = 0.  (b) At m = 17303 and l = 13 the orbit of 237 is uncovered.  (c) At m = 14375 and
     l = 23 the two orbits of G2(c) are uncovered.
G4   mutation sensitivity.  Each of three corrupted definitions (a in place of a^2; 24 b - 1 replaced by b; the zero signature merged with +1)
     makes at least one of G2(b), G3(a), G3(b) fail.
G5a  the 48 squarefree moduli of the T-LIFT scan (12 core, 36 extension): PASS iff every one is certified (some prime l' | M outside {5, 7, 11}
     with all signature classes covered at LE).  FAIL lists the uncovered classes: that is a statement about the range LE, not a counterexample.
G5b  reported, not gated: the same test for every squarefree M <= F that has a prime factor outside {5, 7, 11}.
Exit status 0 iff G0 to G4 pass.  Nothing is concluded from a failure of G5 beyond the range LE.  H1 is a hypothesis of every certificate."""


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


def load_scan():
    with open(SCAN_PATH, "rb") as fh:
        data = fh.read()
    got = hashlib.sha256(data).hexdigest()
    if got != SCAN_SHA:
        print(f"scan source hash differs: {got}", file=sys.stderr)
        raise SystemExit(2)
    spec = importlib.util.spec_from_file_location("lift_scan_main", SCAN_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


# ---- orbits from the definition -----------------------------------------------------------------------------------------------
def orbit_ids(m, variant=None):
    """Canonical orbit id of every b in [0, m), from the definition of S(m, b) by brute force.
    variant 'no_square' multiplies by a instead of a^2; variant 'beta_not_24b' uses v(b) = b instead of 24 b - 1 (mutants for G4)."""
    units = [a for a in range(6 * m) if gcd(a, 6 * m) == 1]
    if variant == "no_square":
        mult = sorted({a % m for a in units})
    else:
        mult = sorted({(a * a) % m for a in units})
    if variant == "beta_not_24b":
        v = [b % m for b in range(m)]
    else:
        v = [(24 * b - 1) % m for b in range(m)]
    canon = {}
    for x in sorted(set(v)):
        if x in canon:
            continue
        orb = {(s * x) % m for s in mult}
        c = min(orb)
        for y in orb:
            canon[y] = c
    return [canon[x] for x in v]


def members(oid, cid):
    return [b for b, c in enumerate(oid) if c == cid]


def uncovered_orbits(m, ell, E, LE, oid):
    """Canonical ids of the orbits mod m that contain no N in [0, LE] with p(N) != 0 (mod ell)."""
    allids = set(oid)
    seen = set()
    for N in range(LE + 1):
        if E[N] % ell:
            seen.add(oid[N % m])
            if len(seen) == len(allids):
                break
    return sorted(allids - seen)


# ---- signatures for squarefree M ----------------------------------------------------------------------------------------------
_CHI = {}


def chi_table(r, zero_to_plus=False):
    """chi[x] = Legendre symbol (24 x - 1 | r) for x in [0, r), with 0 when r divides 24 x - 1 (or +1 in the mutant)."""
    key = (r, zero_to_plus)
    t = _CHI.get(key)
    if t is None:
        sq = {(y * y) % r for y in range(1, r)}
        t = []
        for x in range(r):
            v = (24 * x - 1) % r
            if v == 0:
                t.append(1 if zero_to_plus else 0)
            else:
                t.append(1 if v in sq else -1)
        _CHI[key] = t
    return t


def signature_ids(M, lift):
    """The signature of every b in [0, M) for squarefree M (primes 2 and 3 impose nothing)."""
    P5 = [r for r in sorted(lift.factor(M)) if r >= 5]
    tabs = [chi_table(r) for r in P5]
    return [tuple([t[b % r] for t, r in zip(tabs, P5)]) for b in range(M)]


def partitions_equal(a, b):
    a2b, b2a = {}, {}
    for x, y in zip(a, b):
        if a2b.setdefault(x, y) != y or b2a.setdefault(y, x) != x:
            return False
    return True


def certify_sig(M, ell, E, LE, lift, zero_to_plus=False):
    """(certified, uncovered signature classes, N at which the last class was first covered, primes >= 5 of M)."""
    P5 = [r for r in sorted(lift.factor(M)) if r >= 5]
    tabs = [chi_table(r, zero_to_plus) for r in P5]
    vals = (1, -1) if zero_to_plus else (0, 1, -1)
    need = len(vals) ** len(P5)
    seen = set()
    last = -1
    for N in range(LE + 1):
        if E[N] % ell:
            s = tuple([t[N % r] for t, r in zip(tabs, P5)])
            if s not in seen:
                seen.add(s)
                last = N
                if len(seen) == need:
                    return True, [], last, P5
    unc = [c for c in itertools.product(vals, repeat=len(P5)) if c not in seen]
    return False, unc, last, P5


def certify_modulus(M, E, LE, lift):
    """Try the prime factors of M outside {5, 7, 11} in increasing order; stop at the first one that covers every class."""
    cands = [l for l in sorted(lift.factor(M)) if l not in FREE_PRIMES]
    tried = []
    for l in cands:
        ok, unc, last, P5 = certify_sig(M, l, E, LE, lift)
        tried.append({"l": l, "certified": ok, "uncovered": len(unc), "last_class_N": last})
        if ok:
            return {"M": M, "certified_at": l, "w": len(P5), "classes": 3 ** len(P5), "last_class_N": last, "tried": tried,
                    "uncovered": []}
    return {"M": M, "certified_at": None, "w": len(P5), "classes": 3 ** len(P5), "last_class_N": last, "tried": tried,
            "uncovered": [list(c) for c in unc[:12]]}


def squarefree(lift, M):
    return all(e == 1 for e in lift.factor(M).values())


# ---- controls (used for the gates and again for the mutants) -------------------------------------------------------------------
def control_g2b(oid17303, scan_surv_17303):
    cid = oid17303[237]
    S = members(oid17303, cid)
    return len(S) == 30 and set(S) == set(RAUM_17303) and set(S) == set(scan_surv_17303)


def control_g3a(E, LE, lift, zero_to_plus=False):
    """For l in {5, 7, 11} and c in the list: the uncovered signature classes of M = l c are exactly those with s_l = 0."""
    rows = []
    ok = True
    for l in FREE_PRIMES:
        for c in (1, 13, 17, 221, 437):
            M = l * c
            cert, unc, last, P5 = certify_sig(M, l, E, LE, lift, zero_to_plus)
            idx = P5.index(l)
            expected = sorted(x for x in itertools.product((0, 1, -1), repeat=len(P5)) if x[idx] == 0)
            good = (not cert) and sorted(unc) == expected
            rows.append((l, c, M, len(unc), len(expected), good))
            ok = ok and good
    return ok, rows


def control_g3b(E, LE, oid17303):
    unc = uncovered_orbits(17303, 13, E, LE, oid17303)
    return oid17303[237] in unc, unc


def run(LE, family_max, receipt_path):
    src_hash = self_gate()
    prereg_hash = hashlib.sha256(PREREGISTERED.encode("utf-8")).hexdigest()
    lift = load_scan()
    configured = (LE == EXACT_LIMIT and family_max == FAMILY_MAX)
    print("T-CERT square-class certificate for the squarefree lifting statement (plain integer arithmetic, not a CRAM run)")
    print(f"  python {sys.version.split()[0]}   source sha256 {src_hash}")
    print(f"  preregistered text sha256 {prereg_hash}")
    print(f"  scan source sha256 {SCAN_SHA} (verified)")
    print(f"  configuration: LE = {LE}, F = {family_max} -> " + ("as preregistered" if configured else "NOT the preregistered configuration (smoke run)"))
    print("  H1 (Radu 2012, Thm 5.4, as quoted in ABR23 Thm 3.1 and AB25 Thm 2.1) is a hypothesis of every certificate below; its primary text is not read")
    results = {}

    # ---- G0 ----------------------------------------------------------------------------------------------------------------
    with open(SCAN_RECEIPT, "rb") as fh:
        rec_bytes = fh.read()
    rec = json.loads(rec_bytes.decode("utf-8"))
    if rec.get("source_sha256") != SCAN_SHA:
        print("scan receipt source hash differs", file=sys.stderr)
        raise SystemExit(2)
    hits = {h["M"]: h for h in rec["G5c"]["hits"]}
    print(f"== G0 A1 self-gate PASS; scan receipt sha256 {hashlib.sha256(rec_bytes).hexdigest()}, its source_sha256 matches")
    results["G0"] = True

    # ---- G1 ----------------------------------------------------------------------------------------------------------------
    print(f"== G1 oracle: exact partition numbers to {LE} (implementation B), checked against the scan's modular table and a coin-change DP")
    E = lift.build_table_ref(LE, None)
    A = lift.build_table_fast(LE, lift.P_TABLE)
    dp = lift.partitions_dp(min(1000, LE))
    g1_dp = all(E[i] == dp[i] for i in range(len(dp)))
    g1_mod = all(E[i] % lift.P_TABLE == A[i] for i in range(LE + 1))
    g1_ram = all(E[5 * n + 4] % 5 == 0 for n in range((LE - 4) // 5 + 1)) and \
        all(E[7 * n + 5] % 7 == 0 for n in range((LE - 5) // 7 + 1)) and \
        all(E[11 * n + 6] % 11 == 0 for n in range((LE - 6) // 11 + 1))
    print(f"   coin-change DP agrees for m <= {len(dp) - 1}: {g1_dp}")
    print(f"   table modulo {lift.P_TABLE} agrees at every m <= {LE}: {g1_mod}")
    print(f"   Ramanujan's three congruences hold at every index: {g1_ram}")
    for k in (100, 200, 1000):
        if k <= LE:
            print(f"   recalled p({k}) = {lift.RECALLED[k]}: {'equal' if E[k] == lift.RECALLED[k] else 'DIFFERENT'} (reported, not gated)")
    results["G1"] = g1_dp and g1_mod and g1_ram
    print(f"   G1: {'PASS' if results['G1'] else 'FAIL'}")

    # ---- G2 ----------------------------------------------------------------------------------------------------------------
    print("== G2 orbit definition against the published examples")
    g2a = True
    for m in G2A_MODULI:
        same = partitions_equal(orbit_ids(m), signature_ids(m, lift))
        w = len([r for r in lift.factor(m) if r >= 5])
        print(f"   (a) m = {m:5d} = {lift.fmt_factors(m):>12}: brute-force orbits equal the signature classes ({3 ** w} classes): {same}")
        g2a = g2a and same
    oid17303 = orbit_ids(17303)
    S = members(oid17303, oid17303[237])
    surv17303 = sorted(hits[17303]["survivors"])
    g2b = control_g2b(oid17303, surv17303)
    print(f"   (b) orbit of 237 in Z/17303: {len(S)} elements; equals Raum's 30 B: {set(S) == set(RAUM_17303)}; equals the scan's survivors: "
          f"{set(S) == set(surv17303)}")
    sizes = {}
    for c in oid17303:
        sizes[c] = sizes.get(c, 0) + 1
    print(f"       all orbits of Z/17303: {len(sizes)} orbits, sizes (largest first) {sorted(sizes.values(), reverse=True)[:8]} ...")
    oid14375 = orbit_ids(14375)
    surv14375 = sorted(hits[14375]["survivors"])
    orbs = sorted({oid14375[b] for b in surv14375})
    orb_sets = [members(oid14375, c) for c in orbs]
    g2c = len(orbs) == 2 and all(len(o) == 2 for o in orb_sets) and sorted(sum(orb_sets, [])) == surv14375
    print(f"   (c) survivors of the scan at 14375: {surv14375}; orbits {orb_sets}: {g2c}")
    results["G2"] = g2a and g2b and g2c
    print(f"   G2: {'PASS' if results['G2'] else 'FAIL'}")

    # ---- G3 ----------------------------------------------------------------------------------------------------------------
    print("== G3 positive controls: the uncovered classes must be found where congruences are known")
    g3a, rows = control_g3a(E, LE, lift)
    for l, c, M, nu, ne, good in rows:
        print(f"   (a) M = {M:5d} = {l} * {c:3d}, l = {l:2d}: uncovered classes {nu}, classes with s_l = 0: {ne}, equal: {good}")
    g3b, unc17303 = control_g3b(E, LE, oid17303)
    print(f"   (b) m = 17303, l = 13: {len(unc17303)} uncovered orbits; the orbit of 237 is uncovered: {g3b}")
    unc14375 = uncovered_orbits(14375, 23, E, LE, oid14375)
    g3c = all(c in unc14375 for c in orbs)
    print(f"   (c) m = 14375, l = 23: {len(unc14375)} uncovered orbits; the two orbits of the scan's survivors are uncovered: {g3c}")
    results["G3"] = g3a and g3b and g3c
    print(f"   G3: {'PASS' if results['G3'] else 'FAIL'}")

    # ---- G4 ----------------------------------------------------------------------------------------------------------------
    print("== G4 mutation sensitivity: each corrupted definition must break at least one control")
    mut = {}
    for name in ("no_square", "beta_not_24b"):
        o = orbit_ids(17303, name)
        mut[name] = (not control_g2b(o, surv17303)) or (not control_g3b(E, LE, o)[0])
    ok_z, _ = control_g3a(E, LE, lift, zero_to_plus=True)
    mut["zero_merged"] = not ok_z
    for name in ("no_square", "beta_not_24b", "zero_merged"):
        print(f"   mutant {name:13s}: some control fails: {mut[name]}")
    results["G4"] = all(mut.values())
    print(f"   G4: {'PASS' if results['G4'] else 'FAIL'}")

    # ---- G5a ---------------------------------------------------------------------------------------------------------------
    print("== G5a the 48 squarefree moduli of the T-LIFT scan")
    moduli = [l * c for l in lift.CORE_L for c in lift.CORE_C]
    moduli += [l * c for l in lift.CORE_L for c in lift.EXT_C_BIG]
    moduli += [l * c for l in (2, 3) for c in lift.EXT_C_SMALL]
    assert len(set(moduli)) == 48 and all(squarefree(lift, M) for M in moduli)
    rows48 = []
    for M in sorted(moduli):
        r = certify_modulus(M, E, LE, lift)
        rows48.append(r)
        tag = f"certified at l = {r['certified_at']}" if r["certified_at"] else "NOT certified"
        print(f"   M = {M:5d} = {lift.fmt_factors(M):>14}  {r['classes']:3d} classes  {tag:22s} last class first covered at N = {r['last_class_N']}")
    n_ok = sum(1 for r in rows48 if r["certified_at"])
    results["G5a"] = n_ok == 48
    margin = max(r["last_class_N"] for r in rows48 if r["certified_at"]) if n_ok else -1
    print(f"   {n_ok} of 48 certified; the largest N needed to cover the last class is {margin} (range LE = {LE})")
    print(f"   G5a: {'PASS' if results['G5a'] else 'FAIL'}")

    # ---- G5b ---------------------------------------------------------------------------------------------------------------
    print(f"== G5b (reported) every squarefree M <= {family_max} with a prime factor outside {{5, 7, 11}}")
    fam = []
    for M in range(2, family_max + 1):
        if squarefree(lift, M) and any(l not in FREE_PRIMES for l in lift.factor(M)):
            fam.append(certify_modulus(M, E, LE, lift))
    ok_f = [r for r in fam if r["certified_at"]]
    bad_f = [r for r in fam if not r["certified_at"]]
    by_l = {}
    for r in ok_f:
        by_l[r["certified_at"]] = by_l.get(r["certified_at"], 0) + 1
    print(f"   {len(ok_f)} of {len(fam)} moduli certified; not certified: {len(bad_f)}")
    print(f"   certified at the smallest suitable prime l (count per l, first ten): {dict(sorted(by_l.items())[:10])}")
    print(f"   largest N needed over this family: {max(r['last_class_N'] for r in ok_f) if ok_f else -1}")
    for r in bad_f[:20]:
        print(f"   NOT certified M = {r['M']} = {lift.fmt_factors(r['M'])}: tried {r['tried']}, first uncovered classes {r['uncovered'][:4]}")
    only_free = [M for M in range(2, family_max + 1) if squarefree(lift, M) and all(l in FREE_PRIMES for l in lift.factor(M))]
    print(f"   squarefree M <= {family_max} with every prime in {{5, 7, 11}} (not part of this test): {only_free}")

    allpass = all(results[k] for k in ("G0", "G1", "G2", "G3", "G4"))
    print(f"SUMMARY: G0 to G4 {'PASS' if allpass else 'FAIL'}; {n_ok} of 48 scan moduli certified for all n (conditional on H1); "
          f"{len(ok_f)} of {len(fam)} squarefree M <= {family_max} certified, {len(bad_f)} not")
    if receipt_path:
        receipt = {"script": "tools/check_square_class_certificate.py", "source_sha256": src_hash, "preregistered_sha256": prereg_hash,
                   "python": sys.version.split()[0], "scan_sha256": SCAN_SHA, "scan_receipt_sha256": hashlib.sha256(rec_bytes).hexdigest(),
                   "exact_limit": LE, "family_max": family_max, "preregistered_configuration": configured, "hypothesis": "H1 (Radu 2012 Thm 5.4)",
                   "gates": results, "G4_mutants_detected": mut, "G5a_rows": rows48,
                   "G5b": {"moduli": len(fam), "certified": len(ok_f), "not_certified": [r["M"] for r in bad_f], "certified_at_counts": by_l,
                           "largest_N_needed": max(r["last_class_N"] for r in ok_f) if ok_f else -1}}
        with open(receipt_path, "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=1, sort_keys=True)
            fh.write("\n")
        print(f"receipt written: {os.path.relpath(receipt_path, ROOT)}")
    return 0 if allpass else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--receipt", default="")
    ap.add_argument("--exact-limit", type=int, default=EXACT_LIMIT)
    ap.add_argument("--family-max", type=int, default=FAMILY_MAX)
    a = ap.parse_args()
    return run(a.exact_limit, a.family_max, a.receipt)


if __name__ == "__main__":
    raise SystemExit(main())
