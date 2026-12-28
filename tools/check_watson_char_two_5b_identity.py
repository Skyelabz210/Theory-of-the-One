#!/usr/bin/env python3
"""Replay the proof of node 5b (and the node 5a symmetry lemma) in exact integer arithmetic.

Notation. q is the variable, z = q^2, P_m = prod_{j<m}(1+q^(2j+1)), u_n = prod_{i=1..n}(1+z^i),
U_k = sum_{n<k} u_n q^(n+1), V_k = sum_{m<k} P_m, c = 1+P_k. R_k = F_2[q]/(q^(2k)+1).

Proof of E_k = 0 in R_k, step by step (each step is checked below for every k <= --last):
  S1  exact in F_2[q][y]:  (1+y) H(y) = 1 + P_k y^k + q y H(z y),  H(y) = sum_{m<k} P_m y^m.
  S2  in R_k at y = z^j:  (1+z^j) h_j = c + q z^j h_(j+1),  h_j = H(z^j),  h_k = h_0 = V_k.
  S3  h_(j+1) = a_j h_j + b_j with a_j = q^-(2j+1)(1+z^j), b_j = q^-(2j+1) c, and a_0 = 0.
  S4  unrolled: V_k = h_k = sum_i b_i prod_(j>i) a_j.
  S5  reflection: b_i prod_(j>i) a_j = c q^(nn+1) u_nn with nn = k-1-i.
  S6  V_k = c U_k in R_k, and E_k = V_k + c U_k exactly, hence E_k = 0.
Together with the end-to-end check that the full difference Delta_k (cleared Watson numerator minus
(D-1)(1+U) at even k, the numerator alone at odd k) vanishes in R_k, and the symmetry lemma
q^(n^2) S_n = P_(k-n) for even k.

Also checks the characteristic-free integer form in Z[x]/(x^(2k)-1):
  sum_{m<k} P_m = (P_k - 1) sum_{n<k} x^(n+1) prod_(i=1..n)(x^(2i) - 1).

Exactness layer (node D8b). For the exact (unreduced) difference Delta_k over F_2 it checks, from the
definition, that the root q = 1 = -1 has multiplicity exactly 2^(v2(k)+1), and for even k that
  Delta_k = M C, N + W = M A, V + cU = M B  (M = q^(2k)+1, exact division), A(1) = 1, B(1) = 0, C(1) = 1,
  T_n + P_(k-n) = M a_n,  q^(2n+1) a_n + P_(k-n-1) = (1+q^(2n+1)) a_(n+1),  a_n(1) = [n = k-1],
and, over Z, that F = V_Z - (P_k - 1) U^- is exactly divisible by x^(2k)-1 with quotient value -2^k at 1
for k >= 2 (k = 1 gives -1, outside the range the proof uses). Wrong-formula controls must be rejected.

Mutation controls must fail. Integer arithmetic only; standard library only.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path


# ---------- F_2[q] as Python ints (bit i = coefficient of q^i) ----------

def pmul(a, b):
    r = 0
    while b:
        low = b & -b
        r ^= a << (low.bit_length() - 1)
        b ^= low
    return r


def red(a, n):
    """Reduce modulo q^n + 1: q^n = 1, so XOR the n-bit chunks."""
    mask = (1 << n) - 1
    r = 0
    while a:
        r ^= a & mask
        a >>= n
    return r


def rmul(a, b, n):
    return red(pmul(a, b), n)


def mono(e, n):
    return 1 << (e % n)


def exact_tables(last):
    """P_m and u_n as exact polynomials, m,n <= last (they do not depend on k)."""
    P = [1]
    for m in range(last):
        P.append(P[-1] ^ (P[-1] << (2 * m + 1)))
    u = [1]
    for i in range(1, last + 1):
        u.append(u[-1] ^ (u[-1] << (2 * i)))
    return P, u


# ---------- one value of k in R_k ----------

def check_k(k, P_ex, u_ex, mutant=None):
    """Return a dict of booleans for the proof steps at this k."""
    n = 2 * k
    P = [red(p, n) for p in P_ex[:k + 1]]
    u = [red(x, n) for x in u_ex[:k + 1]]
    c_true = red(1 ^ P[k], n)
    c = P[k] if mutant == "drop_one" else c_true     # the mutant uses P_k instead of 1 + P_k
    V = 0
    for m in range(k):
        V ^= P[m]
    U = 0
    for nn in range(k):
        U ^= red(u[nn] << (nn + 1), n)
    out = {}

    # S1: exact in F_2[q][y]; coefficients of y^m are exact polynomials in q
    lhs = [0] * (k + 1)
    for m in range(k):
        lhs[m] ^= P_ex[m]
        lhs[m + 1] ^= P_ex[m]
    rhs = [0] * (k + 1)
    rhs[0] ^= 1
    for m in range(1, k + 1):
        rhs[m] ^= P_ex[m - 1] << (2 * (m - 1) + 1)
    rhs[k] ^= P_ex[k]
    out["S1_relation_exact"] = (lhs == rhs)

    # S2: the relation at y = z^j, using z^k = 1 (q^(2k) = 1) and h_k = h_0
    h = []
    for j in range(k + 1):
        s = 0
        for m in range(k):
            s ^= rmul(P[m], mono(2 * j * m, n), n)
        h.append(s)
    ok = True
    for j in range(k):
        jj = j + 1 if mutant == "break_shift" else j       # wrong coefficient (1+z^(j+1))
        left = rmul(1 ^ mono(2 * jj, n), h[j], n)
        right = c_true ^ rmul(mono(2 * j + 1, n), h[j + 1], n)
        ok &= (left == right)
    out["S2_cyclic_relation"] = ok and h[k] == h[0] == V

    # S3: the recursion and a_0 = 0
    a = [rmul(mono(-(2 * j + 1), n), 1 ^ mono(2 * j, n), n) for j in range(k)]
    b = [rmul(mono(-(2 * j + 1), n), c_true, n) for j in range(k)]
    out["S3_recursion"] = all(h[j + 1] == (rmul(a[j], h[j], n) ^ b[j]) for j in range(k))
    out["S3_a0_zero"] = (a[0] == 0)

    # S4/S5: unrolled sum, one term at a time from the top, and the reflection
    tot = 0
    prod = 1                      # prod_{j>i} a_j, built downward
    tail = 1                      # prod_{j=i+1}^{k-1} (1+z^j), built downward
    terms_ok = True
    refl_ok = True
    for i in range(k - 1, -1, -1):
        term = rmul(b[i], prod, n)
        tot ^= term
        nn = k - 1 - i
        target_exp = nn if mutant == "exponent_off_by_one" else nn + 1
        terms_ok &= (term == rmul(c_true, rmul(mono(target_exp, n), u[nn], n), n))
        refl_ok &= (tail == rmul(mono(-(nn * (nn + 1)), n), u[nn], n))
        prod = rmul(prod, a[i], n)
        tail = rmul(tail, 1 ^ mono(2 * i, n), n)
    out["S4_unrolled_sum"] = (tot == h[k] == V)
    out["S5_terms"] = terms_ok
    out["S5_reflection"] = refl_ok

    # S6
    out["S6_V_equals_cU"] = (V == rmul(c, U, n))
    W = 0
    for m in range(1, k + 1):
        W ^= P[m]
    E = W ^ rmul(c_true, 1 ^ U, n)
    out["S6_E_zero"] = (E == 0)
    out["S6_E_equals_V_plus_cU"] = (E == (V ^ rmul(c_true, U, n)))
    return out


# ---------- end to end: the Watson difference itself, over F_2 ----------

def delta_reduced(k, P_ex, u_ex):
    """Delta_k mod (q^(2k)+1) from the definition: cleared numerator minus (D-1)(1+U) at even k
    (c = 1), the cleared numerator alone at odd k (c = 2, the term -2U vanishes mod 2)."""
    n = 2 * k
    c = 1 if k % 2 == 0 else 2
    # suffix products S_n = prod_{j=n}^{k-1} (1+q^(2j+c)), exact, built downward
    S = 1
    N = 0
    suffix = [0] * k
    for nn in range(k - 1, -1, -1):
        S = S ^ (S << (2 * nn + c))
        suffix[nn] = S
    for nn in range(k):
        N ^= suffix[nn] << (nn * nn)
    N = red(N, n)
    if k % 2:
        return N
    D = red(suffix[0], n)               # prod_{j<k}(1+q^(2j+1)) = P_k
    U = 0
    for nn in range(k):
        U ^= red(u_ex[nn] << (nn + 1), n)
    return N ^ rmul(D ^ 1, 1 ^ U, n)       # -(D-1) = D+1 in characteristic two


def symmetry_lemma(k, P_ex, mutant=None):
    """q^(n^2) S_n = P_(k-n) in R_k for all 0 <= n <= k (checked for even k)."""
    n2 = 2 * k
    S = 1
    ok = True
    for nn in range(k, -1, -1):
        if nn < k:
            S = red(S ^ (S << (2 * nn + 1)), n2)
        exp = nn if mutant == "linear_exponent" else nn * nn
        ok &= (rmul(mono(exp, n2), S, n2) == red(P_ex[k - nn], n2))
    return ok


# ---------- the characteristic-free integer form in Z[x]/(x^(2k)-1) ----------

def zmul(a, b, n):
    r = [0] * n
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    r[(i + j) % n] += ai * bj
    return r


def integer_identity(k, mutant=None):
    n = 2 * k
    one = [0] * n
    one[0] = 1

    def mon(e, coef=1):
        v = [0] * n
        v[e % n] = coef
        return v

    def add(a, b, s=1):
        return [x + s * y for x, y in zip(a, b)]

    P = [one]
    for m in range(k):
        P.append(zmul(P[-1], add(one, mon(2 * m + 1)), n))
    V = [0] * n
    for m in range(k):
        V = add(V, P[m])
    U = [0] * n
    prod = one
    sign = 1 if mutant == "plus" else -1       # the mutant uses (x^(2i)+1) instead of (x^(2i)-1)
    for nn in range(k):
        if nn > 0:
            prod = zmul(prod, add(mon(2 * nn), one, sign), n)
        U = add(U, zmul(mon(nn + 1), prod, n))
    return V == zmul(add(P[k], one, -1), U, n)


# ---------- exactness layer (node D8b) ----------

def parity(a):
    return bin(a).count("1") & 1


def div_q_plus_1(a):
    """Exact division of an F_2[q] polynomial by (q+1); None when (q+1) does not divide it.
    The quotient is the suffix XOR of the coefficients shifted down by one place."""
    if parity(a):
        return None
    x = a
    s = 1
    n = a.bit_length()
    while s < n:
        x ^= x >> s
        s <<= 1
    return x >> 1


def multiplicity_at_one(a):
    """Multiplicity of the root q = 1 (= -1 over F_2) of a nonzero polynomial over F_2."""
    assert a != 0
    m = 0
    while True:
        quotient = div_q_plus_1(a)
        if quotient is None:
            return m
        a, m = quotient, m + 1


def pdivmod(a, d):
    q = 0
    dl = d.bit_length()
    while a.bit_length() >= dl:
        sh = a.bit_length() - dl
        q ^= 1 << sh
        a ^= d << sh
    return q, a


def v2(k):
    return (k & -k).bit_length() - 1


def claimed_multiplicity(k, mutant=None):
    if mutant == "no_plus_one":
        return 2 ** v2(k)
    if mutant == "plus_two":
        return 2 ** (v2(k) + 2)
    return 2 ** (v2(k) + 1)


def delta_exact(k, u_ex):
    """Delta_k as an exact polynomial over F_2 (no reduction modulo q^(2k)+1)."""
    c = 1 if k % 2 == 0 else 2
    S = 1
    N = 0
    suffix = [0] * k
    for nn in range(k - 1, -1, -1):
        S = S ^ (S << (2 * nn + c))
        suffix[nn] = S
    for nn in range(k):
        N ^= suffix[nn] << (nn * nn)
    if k % 2:
        return N
    U = 0
    for nn in range(k):
        U ^= u_ex[nn] << (nn + 1)
    return N ^ pmul(suffix[0] ^ 1, 1 ^ U)


def even_parts(k, P_ex, u_ex):
    """Exact N, W, V, U, c and the suffix products S_n (over F_2) for even k."""
    S = [0] * (k + 1)
    S[k] = 1
    for nn in range(k - 1, -1, -1):
        S[nn] = S[nn + 1] ^ (S[nn + 1] << (2 * nn + 1))
    N = 0
    for nn in range(k):
        N ^= S[nn] << (nn * nn)
    U = 0
    for nn in range(k):
        U ^= u_ex[nn] << (nn + 1)
    V = 0
    for m in range(k):
        V ^= P_ex[m]
    W = V ^ P_ex[k] ^ 1                                  # sum_{m=1}^k P_m
    return N, W, V, U, 1 ^ P_ex[k], S


def exactness_checks(k, P_ex, u_ex, with_quotients, mutant=None):
    """Checks at one k; returns a dict of booleans. `with_quotients` adds the even-k quotient data."""
    out = {}
    Delta = delta_exact(k, u_ex)
    out["multiplicity_exact"] = (multiplicity_at_one(Delta) == claimed_multiplicity(k, mutant))
    if k % 2 or not with_quotients:
        return out
    M = (1 << (2 * k)) | 1
    N, W, V, U, c, S = even_parts(k, P_ex, u_ex)
    C, r = pdivmod(Delta, M)
    out["Delta_equals_M_C"] = (r == 0)
    out["C_value_one"] = (parity(C) == 1)
    A, rA = pdivmod(N ^ W, M)
    B, rB = pdivmod(V ^ pmul(c, U), M)
    out["A_exact_quotient"] = (rA == 0)
    out["B_exact_quotient"] = (rB == 0)
    out["A_value_one"] = (parity(A) == 1)
    out["B_value_zero"] = (parity(B) == 0)
    out["C_equals_A_plus_B"] = (C == A ^ B)
    # the quotients a_n of the symmetry defect T_n + P_(k-n), with T_n = q^(n^2) S_n
    a = []
    exact = True
    for nn in range(k + 1):
        q_, r_ = pdivmod((S[nn] << (nn * nn)) ^ P_ex[k - nn], M)
        exact &= (r_ == 0)
        a.append(q_)
    out["symmetry_quotients_exact"] = exact
    tail_index = (lambda nn: k - nn) if mutant == "recursion_index" else (lambda nn: k - nn - 1)
    out["a_recursion"] = all(
        (a[nn] << (2 * nn + 1)) ^ P_ex[tail_index(nn)] == pmul(1 ^ (1 << (2 * nn + 1)), a[nn + 1])
        for nn in range(k))
    out["a_values"] = all(parity(a[nn]) == (1 if nn == k - 1 else 0) for nn in range(k))
    total = 0
    for nn in range(k - 1 if mutant == "drop_last" else k):
        total ^= a[nn]
    out["A_equals_sum_a"] = (total == A) and parity(total) == 1
    return out


# ---------- integer lift: F = V_Z - (P_k - 1) U^-  is divisible by x^(2k) - 1 ----------

def zmul_exact(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    r[i + j] += ai * bj
    return r


def zadd(a, b, sign=1):
    n = max(len(a), len(b))
    r = [0] * n
    for i, v in enumerate(a):
        r[i] += v
    for i, v in enumerate(b):
        r[i] += sign * v
    return r


def zdiv_cyclic(f, m):
    """Exact division of an integer polynomial by x^m - 1 (monic). Returns (quotient, divisible)."""
    f = f[:]
    deg = len(f) - 1
    q = [0] * max(deg - m + 1, 1)
    for i in range(deg, m - 1, -1):
        cf = f[i]
        if cf:
            q[i - m] = cf
            f[i] = 0
            f[i - m] += cf
    return q, all(v == 0 for v in f[:m])


def integer_lift_quotient_value(k):
    """B_Z(1) for F = sum_{m<k} P_m - (P_k - 1) U^-, with F = (x^(2k) - 1) B_Z; None if not divisible."""
    P = [[1]]
    for m in range(k):
        P.append(zmul_exact(P[-1], [1] + [0] * (2 * m) + [1]))
    V = [0]
    for m in range(k):
        V = zadd(V, P[m])
    Q = [1]
    Um = [0]
    for nn in range(k):
        if nn > 0:
            Q = zmul_exact(Q, [-1] + [0] * (2 * nn - 1) + [1])
        Um = zadd(Um, [0] * (nn + 1) + Q)
    F = zadd(V, zmul_exact(zadd(P[k], [1], -1), Um), -1)
    quotient, ok = zdiv_cyclic(F, 2 * k)
    return sum(quotient) if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--last", type=int, default=200, help="largest k for the F_2 checks")
    ap.add_argument("--int-last", type=int, default=60, help="largest k for the integer identity")
    ap.add_argument("--quotient-last", type=int, default=80,
                    help="largest even k for the exact quotient data (the multiplicity runs to --last)")
    ap.add_argument("--lift-last", type=int, default=30, help="largest k for the integer lift quotient")
    ap.add_argument("--receipt")
    args = ap.parse_args()

    P_ex, u_ex = exact_tables(args.last)
    steps = {}
    for k in range(1, args.last + 1):
        res = check_k(k, P_ex, u_ex)
        for name, ok in res.items():
            steps.setdefault(name, 0)
            if not ok:
                sys.exit(f"FAIL {name} at k={k}")
            steps[name] += 1
    ends = 0
    even_sym = 0
    for k in range(1, args.last + 1):
        if delta_reduced(k, P_ex, u_ex) != 0:
            sys.exit(f"FAIL end-to-end Delta_k != 0 in R_k at k={k}")
        ends += 1
        if k % 2 == 0:
            if not symmetry_lemma(k, P_ex):
                sys.exit(f"FAIL symmetry lemma at even k={k}")
            even_sym += 1
    for k in range(1, args.int_last + 1):
        if not integer_identity(k):
            sys.exit(f"FAIL integer identity at k={k}")

    # mutation controls: each must be caught
    mut = {}
    caught = [k for k in range(1, 21) if not check_k(k, P_ex, u_ex, "drop_one")["S6_V_equals_cU"]]
    mut["c = P_k instead of 1 + P_k (S6 fails)"] = len(caught)
    caught = [k for k in range(2, 21) if not check_k(k, P_ex, u_ex, "break_shift")["S2_cyclic_relation"]]
    mut["wrong coefficient (1+z^(j+1)) in the cyclic relation (S2 fails)"] = len(caught)
    caught = [k for k in range(1, 21) if not check_k(k, P_ex, u_ex, "exponent_off_by_one")["S5_terms"]]
    mut["exponent q^nn instead of q^(nn+1) in the unrolled terms (S5 fails)"] = len(caught)
    caught = [k for k in range(2, 21) if not integer_identity(k, "plus")]
    mut["(x^(2i)+1) instead of (x^(2i)-1) in the integer form"] = len(caught)
    caught = [k for k in range(2, 21, 2) if not symmetry_lemma(k, P_ex, "linear_exponent")]
    mut["x^n instead of x^(n^2) in the symmetry lemma (even k)"] = len(caught)
    fails_odd = [k for k in range(3, 22, 2) if not symmetry_lemma(k, P_ex)]
    mut["symmetry lemma fails at odd k (evenness is needed), odd k in 3..21"] = len(fails_odd)
    for name, count in mut.items():
        if count == 0:
            sys.exit(f"FAIL: mutation not caught: {name}")
        print(f"control caught at {count} k values: {name}")

    for name in sorted(steps):
        print(f"step {name}: all {steps[name]} values of k in 1..{args.last}")
    print(f"Delta_k = 0 in R_k (from the definition): all {ends} values of k in 1..{args.last}")
    print(f"symmetry lemma q^(n^2) S_n = P_(k-n), all n: {even_sym} even k in 2..{args.last}")
    print(f"integer identity in Z[x]/(x^(2k)-1): all k in 1..{args.int_last}")
    # ---- exactness layer (node D8b) ----
    exact = {}
    for k in range(1, args.last + 1):
        res = exactness_checks(k, P_ex, u_ex, with_quotients=(k <= args.quotient_last))
        for name, ok in res.items():
            exact.setdefault(name, 0)
            if not ok:
                sys.exit(f"FAIL exactness {name} at k={k}")
            exact[name] += 1
    lift = {}
    for k in range(2, args.lift_last + 1):
        value = integer_lift_quotient_value(k)
        if value != -(2 ** k):
            sys.exit(f"FAIL integer lift at k={k}: B_Z(1) = {value}, expected {-(2 ** k)}")
        lift[k] = value
    k1 = integer_lift_quotient_value(1)
    if k1 != -1:
        sys.exit(f"FAIL: expected the k = 1 boundary value -1, got {k1}")
    exact_controls = {}
    for mutant, label in (("no_plus_one", "multiplicity 2^v2(k) instead of 2^(v2(k)+1)"),
                          ("plus_two", "multiplicity 2^(v2(k)+2) instead of 2^(v2(k)+1)")):
        rejected = [k for k in range(1, 21)
                    if not exactness_checks(k, P_ex, u_ex, False, mutant)["multiplicity_exact"]]
        exact_controls[label] = len(rejected)
    rejected = [k for k in range(2, 21, 2)
                if not exactness_checks(k, P_ex, u_ex, True, "recursion_index")["a_recursion"]]
    exact_controls["recursion with P_(k-n) instead of P_(k-n-1)"] = len(rejected)
    rejected = [k for k in range(2, 21, 2)
                if not exactness_checks(k, P_ex, u_ex, True, "drop_last")["A_equals_sum_a"]]
    exact_controls["sum of the quotients without the last term n = k-1 (A(1) would be 0)"] = len(rejected)
    exact_controls["claim B_Z(1) = -2^k + 1 instead of -2^k (k = 2..lift-last)"] = sum(
        1 for k, v in lift.items() if v != -(2 ** k) + 1)
    exact_controls["claim B_Z(1) = -2^k also at k = 1 (it is -1, not -2)"] = int(k1 != -(2 ** 1))
    for name, count in exact_controls.items():
        if count == 0:
            sys.exit(f"FAIL: exactness control not caught: {name}")
        print(f"control caught at {count} k values: {name}")
    for name in sorted(exact):
        print(f"exactness {name}: all {exact[name]} values of k")
    print(f"exact multiplicity of the root -1 of Delta_k = 2^(v2(k)+1): all k in 1..{args.last}")
    print(f"exact quotient data (A(1)=1, B(1)=0, C(1)=1, a_n recursion): even k in 2..{args.quotient_last}")
    print(f"integer lift: B_Z(1) = -2^k for k in 2..{args.lift_last}; k = 1 gives {k1} (outside the proof's range)")
    print(f"PASS: node 5b identity and node 5a symmetry lemma replayed for k in 1..{args.last}")
    print(f"PASS: node D8b exactness replayed (multiplicity k <= {args.last}, quotients even k <= {args.quotient_last}, lift k <= {args.lift_last})")
    if args.receipt:
        body = {"last": args.last, "integer_last": args.int_last, "steps_passed": steps,
                "delta_zero_in_R_k": ends, "symmetry_even_k": even_sym,
                "mutation_controls_caught": mut,
                "exactness": {"multiplicity_last": args.last, "quotient_last": args.quotient_last,
                              "lift_last": args.lift_last, "values_checked": exact,
                              "integer_lift_quotient_at_1": {str(k): v for k, v in lift.items()},
                              "integer_lift_k1_boundary": k1,
                              "controls_caught": exact_controls},
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        Path(args.receipt).write_text(json.dumps(body, indent=2) + "\n")


if __name__ == "__main__":
    main()
