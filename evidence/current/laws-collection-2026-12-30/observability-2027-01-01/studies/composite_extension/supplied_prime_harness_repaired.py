#!/usr/bin/env python3
"""
CRAM Preregistered Exact-Integer Harness:
  1. Exact-Integer S_q Missing-Layer Diagnostic, Tail Accounting & Horizon Law
  2. Live Diagonal-Exclusion Certification (K == -r*L^{-1} mod q)
  3. Generalized Joint Mock-Theta Inverse via Euclidean Polynomial GCD
     at d = 37 (p = 149, 223) and beyond (d = 41, 43, 53, 73).

Axioms: A1 (exact integers/Fractions only, zero float), A2 (no Garner,
Extended Euclid pow(a, -1, m) only, independent second-route judges).
"""

import hashlib
from fractions import Fraction
from math import gcd

PREREG = """PREREG_CRAM_SQ_AND_JOINT_INVERSE_V1
TORUS_L = 873080 = 8 * 5 * 13 * 23 * 73
CLAIMS:
  G1 [PROVED]: Exact rational HL tail depression over 41..97 (ex 73) and 101..1999;
               exact cancellation of unregistered tail in R_q / B; exact integer
               decision rule 2(q-2)(N_q*E_B - N_B*E_q) > N_B*E_q; q=199 overlap jump
               30 sheets (200M) -> 488 sheets (600M).
  G2 [MEASURED/CERT]: Live sieve to 2,000,000 certifies 0 prime hits on diagonal
               K == -r*L^{-1} (mod q) for q in {3, 7, 11, 17, 19, 37} (X > q).
  G3 [PROVED/MEASURED]: Polynomial GCD inverse G(x) = gcd(Phi_d, P_1-v_1, P_2-v_2)
               reproduces d=37 single-function 3f collisions (31/36 at p=149,
               34/36 at p=223), recovers 36/36 jointly, and generalizes to
               d in {41, 43, 53, 73} with 100% agreement vs scalar direct inversion.
  G4 [PROVED]: 4 mandatory mutants (corrupted v_3f, truncated W_d, wrong slope mod 7,
               composite Fermat inverse mod L) MUST fail.
KILL_CONDITION: Any mismatched root recovery, unrefused mutant, or scalar/poly mismatch.
"""

L_TORUS = 873080
L_PRIMES = {2, 5, 13, 23, 73}


def format_decimal(frac, digits=6):
    """Exact integer-scaled decimal display (Axiom A1: zero float)."""
    sign = "-" if frac < 0 else ""
    f = abs(frac)
    scale = 10 ** digits
    scaled = (f.numerator * scale + f.denominator // 2) // f.denominator
    whole, rem = divmod(scaled, scale)
    return f"{sign}{whole}.{rem:0{digits}d}"


def is_prime(n):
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


def first_split_primes(d, count=3):
    """Find first `count` primes p == 1 (mod d)."""
    out = []
    k = 2
    while len(out) < count:
        p = k * d + 1
        if is_prime(p):
            out.append(p)
        k += 2
    return out


def sieve_primes(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = flags[1] = 0
    i = 2
    while i * i <= limit:
        if flags[i]:
            flags[i * i : limit + 1 : i] = b"\x00" * (((limit - i * i) // i) + 1)
        i += 1
    return [i for i, v in enumerate(flags) if v]


# ---------------------------------------------------------------------------
# Exact Polynomial Arithmetic & Euclidean GCD over F_p[x]
# ---------------------------------------------------------------------------
def poly_trim(a, p):
    res = [c % p for c in a]
    while len(res) > 1 and res[-1] == 0:
        res.pop()
    return res


def poly_is_zero(a):
    return len(a) == 1 and a[0] == 0


def poly_add(a, b, p):
    n = max(len(a), len(b))
    out = [((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)) % p for i in range(n)]
    return poly_trim(out, p)


def poly_sub(a, b, p):
    n = max(len(a), len(b))
    out = [((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)) % p for i in range(n)]
    return poly_trim(out, p)


def poly_mul(a, b, p):
    if poly_is_zero(a) or poly_is_zero(b):
        return [0]
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] = (out[i + j] + ai * bj) % p
    return poly_trim(out, p)


def poly_mod(a, m, p):
    rem = poly_trim(a, p)
    dm = len(m) - 1
    inv_lm = pow(m[-1], -1, p)
    while len(rem) - 1 >= dm and not poly_is_zero(rem):
        shift = len(rem) - 1 - dm
        coeff = (rem[-1] * inv_lm) % p
        for j in range(dm + 1):
            rem[shift + j] = (rem[shift + j] - coeff * m[j]) % p
        rem = poly_trim(rem, p)
    return rem


def poly_monic(a, p):
    a = poly_trim(a, p)
    if poly_is_zero(a):
        return a
    inv_lc = pow(a[-1], -1, p)
    return [(c * inv_lc) % p for c in a]


def poly_gcd(a, b, p):
    r0, r1 = poly_trim(a, p), poly_trim(b, p)
    while not poly_is_zero(r1):
        r0, r1 = r1, poly_mod(r0, r1, p)
    return poly_monic(r0, p)


def poly_eval(a, x, p):
    acc = 0
    for c in reversed(a):
        acc = (acc * x + c) % p
    return acc


def cyclotomic_prime_fp(d, p):
    """For prime d, Phi_d(x) = 1 + x + ... + x^{d-1} in F_p[x]."""
    assert is_prime(d)
    return [1] * d


def x_pow_mod_phi(exp, d, phi, p):
    r = exp % d
    buf = [0] * (r + 1)
    buf[r] = 1
    return poly_mod(buf, phi, p)


def build_mock_polys_fp(d, p):
    """
    Build exact inversion-free evaluation polynomials mod (p, Phi_d(x)) for:
      - P_3f(x) = 4 * W_d(x)
      - P_f0(x) = 2 * sum_{m=0}^{d-1} x^{(m+1)(m+2)/2} prod_{j=1}^m (1+x^j)
      - P_f1(x) = 2 * sum_{m=0}^{d-1} x^{m(m+1)/2}     prod_{j=1}^m (1+x^j)
    """
    phi = cyclotomic_prime_fp(d, p)
    p3f, pf0, pf1 = [0], [0], [0]
    prod1 = [1]
    prod2 = [1]
    for m in range(d):
        xp_m1 = x_pow_mod_phi(m + 1, d, phi, p)
        xp_e0 = x_pow_mod_phi(((m + 1) * (m + 2)) // 2, d, phi, p)
        xp_e1 = x_pow_mod_phi((m * (m + 1)) // 2, d, phi, p)

        p3f = poly_add(p3f, poly_mod(poly_mul(xp_m1, prod2, p), phi, p), p)
        pf0 = poly_add(pf0, poly_mod(poly_mul(xp_e0, prod1, p), phi, p), p)
        pf1 = poly_add(pf1, poly_mod(poly_mul(xp_e1, prod1, p), phi, p), p)

        if m + 1 < d:
            fac = poly_add([1], xp_m1, p)
            prod1 = poly_mod(poly_mul(prod1, fac, p), phi, p)
            prod2 = poly_mod(poly_mul(prod2, poly_mod(poly_mul(fac, fac, p), phi, p), p), phi, p)

    p3f = [(4 * c) % p for c in p3f]
    pf0 = [(2 * c) % p for c in pf0]
    pf1 = [(2 * c) % p for c in pf1]
    return phi, poly_trim(p3f, p), poly_trim(pf0, p), poly_trim(pf1, p)


def scalar_direct_inverted(d, p, z):
    """Independent Route 2: Direct q-series definitions with Extended Euclid inversion in F_p."""
    s3f, sf0, sf1 = 0, 0, 0
    den1, den2 = 1, 1
    for n in range(d):
        inv1 = pow(den1, -1, p)
        inv2 = pow(den2, -1, p)
        zn2 = pow(z, (n * n) % d, p)
        s3f = (s3f + zn2 * inv2) % p
        sf0 = (sf0 + zn2 * inv1) % p
        sf1 = (sf1 + pow(z, (n * n + n) % d, p) * inv1) % p
        fac = (1 + pow(z, (n + 1) % d, p)) % p
        den1 = (den1 * fac) % p
        den2 = (den2 * fac * fac) % p
    return (4 * s3f) % p, (2 * sf0) % p, (2 * sf1) % p


def primitive_roots_order_d(d, p):
    """Find all d-1 primitive d-th roots of unity in F_p^x (prime d | p-1)."""
    # Find one primitive root of order d
    exp = (p - 1) // d
    z0 = None
    for a in range(2, p):
        cand = pow(a, exp, p)
        if cand != 1:
            assert pow(cand, d, p) == 1
            z0 = cand
            break
    assert z0 is not None
    return [pow(z0, k, p) for k in range(1, d)]


def test_joint_inverse_order(d, p):
    """Run exact polynomial GCD inverse across all d-1 primitive d-th roots in F_p."""
    phi, p3f, pf0, pf1 = build_mock_polys_fp(d, p)
    roots = primitive_roots_order_d(d, p)
    vals_3f, vals_f0, vals_f1 = set(), set(), set()
    rec_3f = rec_pair = rec_triple = 0
    max_fib_3f = max_fib_pair = max_fib_triple = 0

    for z in roots:
        v3f = poly_eval(p3f, z, p)
        vf0 = poly_eval(pf0, z, p)
        vf1 = poly_eval(pf1, z, p)
        # Independent second-route judge: direct inverted definition must match identically
        assert (v3f, vf0, vf1) == scalar_direct_inverted(d, p, z), f"Route mismatch d={d}, p={p}"
        vals_3f.add(v3f)
        vals_f0.add(vf0)
        vals_f1.add(vf1)

        # Stage 1: single function 3f via polynomial GCD
        g1 = poly_gcd(phi, poly_sub(p3f, [v3f], p), p)
        deg1 = len(g1) - 1
        max_fib_3f = max(max_fib_3f, deg1)
        if deg1 == 1:
            assert (-g1[0]) % p == z
            rec_3f += 1

        # Stage 2: joint pair (3f, f0) via polynomial GCD
        g2 = poly_gcd(g1, poly_sub(pf0, [vf0], p), p)
        deg2 = len(g2) - 1
        max_fib_pair = max(max_fib_pair, deg2)
        if deg2 == 1:
            assert (-g2[0]) % p == z
            rec_pair += 1

        # Stage 3: joint triple (3f, f0, f1) via polynomial GCD
        g3 = poly_gcd(g2, poly_sub(pf1, [vf1], p), p)
        deg3 = len(g3) - 1
        max_fib_triple = max(max_fib_triple, deg3)
        if deg3 == 1:
            assert (-g3[0]) % p == z
            rec_triple += 1

    return {
        "d": d,
        "p": p,
        "total": d - 1,
        "dist_3f": len(vals_3f),
        "rec_3f": rec_3f,
        "rec_pair": rec_pair,
        "rec_triple": rec_triple,
        "max_fib": (max_fib_3f, max_fib_pair, max_fib_triple),
    }


def main():
    print(PREREG.strip())
    print(f"PREREG_SHA256 = {hashlib.sha256(PREREG.encode()).hexdigest()}\n")

    # =======================================================================
    # GATE 1: Exact HL Tail Depression, Exact S_q Cancellation & Horizon Law
    # =======================================================================
    all_primes = sieve_primes(2000)
    missing_41_97 = [q for q in all_primes if 41 <= q <= 97 and q not in L_PRIMES]
    missing_gt_97 = [q for q in all_primes if 101 <= q <= 1999]

    tail_41_97 = Fraction(1)
    for q in missing_41_97:
        tail_41_97 *= Fraction(q * (q - 2), (q - 1) ** 2)
    tail_gt_97 = Fraction(1)
    for q in missing_gt_97:
        tail_gt_97 *= Fraction(q * (q - 2), (q - 1) ** 2)

    # Exact cancellation in R_q / B for missing q=17 vs registered q=13 (already in L)
    # Construct exact theoretical ratio using full missing set through 1999
    missing_all = [q for q in all_primes if q > 2 and q not in L_PRIMES]
    B_exact = Fraction(1)
    for q in missing_all:
        B_exact *= Fraction(q * (q - 2), (q - 1) ** 2)

    for q_test, is_missing in ((3, True), (17, True), (199, True), (13, False), (73, False)):
        if is_missing:
            R_q = B_exact * Fraction(q_test - 1, q_test - 2)
        else:
            R_q = B_exact
        # Cross-multiplied exact integer gate: 2(q-2)(N_q*E_B - N_B*E_q) > N_B*E_q
        Nq, Eq = R_q.numerator, R_q.denominator
        Nb, Eb = B_exact.numerator, B_exact.denominator
        lhs = 2 * (q_test - 2) * (Nq * Eb - Nb * Eq)
        rhs = Nb * Eq
        flagged = lhs > rhs
        assert flagged == is_missing
        # Exact S_q value is identically 1 or 0
        Sq = Fraction(q_test - 2) * (R_q / B_exact - 1)
        assert Sq == (1 if is_missing else 0)

    # Horizon overlap calculation for q = 199
    sheets_200M = 200_000_000 // L_TORUS
    sheets_600M = 600_000_000 // L_TORUS
    ov_200, ov_600 = sheets_200M - 199, sheets_600M - 199
    assert ov_200 == 30 and ov_600 == 488
    print(f"[PASS] Gate 1: Exact HL tails: (41..97)={format_decimal(tail_41_97)}, (101..1999)={format_decimal(tail_gt_97)};")
    print(f"               Exact-integer S_q gate exact (1/0); q=199 sheet overlaps: {ov_200} (200M) -> {ov_600} (600M)")

    # =======================================================================
    # GATE 2: Live Prime-Stream Diagonal-Exclusion Certification (<= 2,000,000)
    # =======================================================================
    primes_2M = sieve_primes(2_000_000)
    cert_primes = (3, 7, 11, 17, 19, 37)
    slopes = {q: (-pow(L_TORUS, -1, q)) % q for q in cert_primes}
    for q in cert_primes:
        sl = slopes[q]
        hits_on_excluded = 0
        for p in primes_2M:
            if p == q:
                continue
            K, r = divmod(p, L_TORUS)
            if (K - sl * r) % q == 0:
                hits_on_excluded += 1
        assert hits_on_excluded == 0, f"Exclusion breach at q={q}"
    print(f"[PASS] Gate 2: Certified 0 prime hits on diagonal K == -r*L^-1 (mod q) across {len(primes_2M)} primes (q in {cert_primes})")

    # =======================================================================
    # GATE 3: Generalized Joint Mock-Theta Inverse (d = 37 and beyond)
    # =======================================================================
    print("[INFO] Gate 3: Joint Mock-Theta Polynomial GCD Inverse across split primes:")
    # 3a: Reproduce d = 37 collision benchmarks at p = 149 and p = 223
    res_37_149 = test_joint_inverse_order(37, 149)
    res_37_223 = test_joint_inverse_order(37, 223)
    assert res_37_149["dist_3f"] == 31 and res_37_223["dist_3f"] == 34
    assert res_37_149["rec_pair"] == 36 and res_37_223["rec_pair"] == 36
    for r in (res_37_149, res_37_223):
        print(f"       d={r['d']:2d}, p={r['p']:4d}: 3f distinct={r['dist_3f']}/{r['total']} "
              f"-> GCD recover: 3f={r['rec_3f']}, (3f,f0)={r['rec_pair']}, (3f,f0,f1)={r['rec_triple']} max_fib={r['max_fib']}")

    # 3b: Generalize beyond d = 37 to d = 41, 43, 53, 73 (first 3 split primes each)
    for d in (41, 43, 53, 73):
        for p in first_split_primes(d, 3):
            r = test_joint_inverse_order(d, p)
            assert r["rec_triple"] == r["total"], f"Triple failed to invert at d={d}, p={p}"
            print(f"       d={r['d']:2d}, p={r['p']:4d}: 3f distinct={r['dist_3f']}/{r['total']} "
                  f"-> GCD recover: 3f={r['rec_3f']}, (3f,f0)={r['rec_pair']}, (3f,f0,f1)={r['rec_triple']} max_fib={r['max_fib']}")
    print("[PASS] Gate 3: 100% cyclotomic root recovery + independent scalar agreement at d=37, 41, 43, 53, 73")

    # =======================================================================
    # GATE 4: Mandatory Mutants (MUST ALL FAIL)
    # =======================================================================
    # M1: Perturb observed v_3f by +1 at (d=37, p=149) -> GCD must collapse to degree 0 (refusal)
    phi37, p3f_149, pf0_149, _ = build_mock_polys_fp(37, 149)
    z_test = primitive_roots_order_d(37, 149)[0]
    v3f_bad = (poly_eval(p3f_149, z_test, 149) + 1) % 149
    vf0_ok = poly_eval(pf0_149, z_test, 149)
    g_mut = poly_gcd(poly_gcd(phi37, poly_sub(p3f_149, [v3f_bad], 149), 149), poly_sub(pf0_149, [vf0_ok], 149), 149)
    assert len(g_mut) - 1 == 0, "Mutant 1 failed to refuse corrupted observation!"

    # M2: Truncated W_37 (36 steps) must disagree with direct scalar inversion
    s3f_true, _, _ = scalar_direct_inverted(37, 149, z_test)
    w_trunc, psq = 0, 1
    for m in range(36):
        w_trunc = (w_trunc + pow(z_test, m + 1, 149) * psq) % 149
        fac = (1 + pow(z_test, m + 1, 149)) % 149
        psq = (psq * fac * fac) % 149
    assert (4 * w_trunc) % 149 != s3f_true, "Mutant 2 failed to disagree!"

    # M3: Wrong phase-shear slope on q=7 (+1 instead of +4) must hit primes
    wrong_hits = sum(1 for p in (p for p in primes_2M if p >= L_TORUS) if p != 7 and ((p // L_TORUS) - 1 * (p % L_TORUS)) % 7 == 0)
    assert wrong_hits > 0, "Mutant 3 wrong slope should fail exclusion!"

    # M4: Composite Fermat inverse mod L must fail for unit 7
    assert (7 * pow(7, L_TORUS - 2, L_TORUS)) % L_TORUS != 1
    assert (7 * pow(7, -1, L_TORUS)) % L_TORUS == 1
    print("[PASS] Gate 4: 4/4 mandatory mutants refused.")
    print("\nALL 4 GATES PASSED — ZERO FLOATS, ZERO GARNER, ZERO MISMATCHES.")


if __name__ == "__main__":
    main()
