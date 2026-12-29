#!/usr/bin/env python3
"""Radial rate of the Watson series (node F5/D6): ball-arithmetic replay of the bound proved in FORPhiRate.lean.

Notation. For an order 2k, zeta is a primitive 2k-th root, c in {1, 2} with k + c odd (c = 2 is phi, c = 1 is psi),
T_n(q) = (-q)^(n^2) / prod_{j<n}(1 + q^(2j+c)), a_n = |T_n(zeta)|, m <= min_j |1 + zeta^(2j+c)| the endpoint gap,
W_r = 2 r^2 + 2 (2k+1) r + 2k (3k+1), and K = (2/m) * sum_{r<k} a_r W_r. At k = 17, c = 2 this is the
order-34 constant phiRateConstant with weights 2 r^2 + 70 r + 1768.

The Lean theorems (checked there; this script replays them numerically and proves nothing):
  term    |T_n(t zeta) - T_n(zeta)| <= (2 (1-t) / m) * n (n+1) * a_n            (norm_watsonTerm_radial_rate, every k, c)
  sum     sum_n n (n+1) a_n = sum_{r<k} a_r W_r                                  (tsum_weighted_norm_watsonTerm)
  series  |sum T_n(t zeta) - sum T_n(zeta)| <= K (1-t),  0 < t <= 1              (norm_watsonTerm_tsum_radial_rate)
  order 34  |phi(t zeta) - phi(zeta)| <= phiRateConstant(zeta) (1-t)             (watsonPhi_radial_rate)
with the endpoint relation T_{n+k}(zeta) = T_n(zeta)/2 (watsonTerm_add_halfOrder).

Exact factor norms (node F5b-1, FORPhiRateExact.lean). Let g_s = 1/|1 + zeta^(2s+c)| (period k), S_r = sum_{s<r} g_s,
W_r = sum_{s<r} (s+1) g_s and w_n = W_n for every n (the periodic extension). The same recursion with the norm of each
factor kept gives
  term    |T_n(t zeta) - T_n(zeta)| <= 4 (1-t) w_n a_n                           (norm_watsonTerm_radial_rate_exact)
  sum     sum_n w_n a_n = 2 sum_{r<k} a_r (W_r + k S_r + k S_k + W_k)            (tsum_gapW_mul_norm_watsonTerm)
  series  |sum T_n(t zeta) - sum T_n(zeta)| <= K_B (1-t), K_B = 8 sum_{r<k} a_r (W_r + k S_r + k S_k + W_k)
  order 34  |phi(t zeta) - phi(zeta)| <= phiRateConstantExact(zeta) (1-t), and phiRateConstantExact <= phiRateConstant.

Every checked quantity is an Arb ball (python-flint 0.8.0, the pin used by the other order-34 checks) or an
exact rational t; no Python float enters a comparison, and a comparison x <= y is accepted only when the upper
end of x lies below the lower end of y. Arb is a measured baseline library, not a formal proof; the formal
statements are the Lean ones above. The series replay sums k * blocks terms at the interior radius and bounds
the rest by the proved domination |T_n(t zeta)| <= |T_n(zeta)| (norm_watsonTerm_radial_le) and the endpoint
relation, so its tail is 2^(1 - blocks) * sum_(r<k) a_r.

Gates. G0 gap, endpoint relation and the closed form of the weighted sum. G1 term inequality. G2 series inequality
and a certified lower bound on the measured error, which shows the exponent 1 of (1-t) is attained. G3 mutation
controls, each of which must be refuted by a sampled point. G4 the same replay at every order 2k <= 2 * ORDERS
and every primitive root, which cross-checks the general-k statement and measures how the constant grows with k.
G6 the slack K / |Phi'| split into three measured factors (exact factor norms, no cancellation over n, cancellation).
G7 the compensated bound 2K(1-t) against the independent order-34 receipt.
G8 the exact-factor-norm statements above: the closed form of the weighted sum against a summed partial sum plus its
proved tail, the term and series inequalities with K_B, K_B <= K and K_B >= |Phi'| at every root, and 2 K_B (1-t)
against the same independent receipt as G7.
G9 a probe, not a Lean statement and not a certificate, for node F5b-2: the constant a mean-value argument would give,
C(t) = sum_n a_n sup_{t<=s<=1} |D_n(s)| / s with D_n(s) = n^2 - sum_{j<n} (2j+c) v_j s^(2j+c) / (1 + v_j s^(2j+c)), taken
as a maximum over a finite grid of s (so a lower estimate of the supremum). It cross-checks D_n(1) against the telescoped
D_n of G5, checks error / (1-t) <= C(t) and C(t) >= C(1) = sum_n a_n |D_n(1)|, and records C(t) / C(1) and C(t) / K_B.
G5 the measured error / (1-t) at t = 1 - 10^-6 equals |Phi'(zeta)| to 1%, where Phi'(zeta) = sum_n T_n(zeta) D_n and
D_n = sum_{j<n} (2j+c)/(1 + zeta^(2j+c)) - (c-1) n is the derivative of log T_n(t zeta) at t = 1. This identifies the
best constant the exponent allows, so the gap K / |Phi'| is the slack of the proved constant.
For the compensated sum radialF + radialB the order-34 bound is 2K, because radialF q + radialB q = 2 phi(q) in the
unit disc (watson_compensated_identity) and the endpoint value is 2 phi(zeta). That step is Lean-checked. G7 compares
the bound with the separately computed values that check_watson_radial34.py prints for f + b at four radii (an mpmath
series with its own tail bounds), and checks that 4 sum_{r<17} T_r(zeta) equals that receipt's finite boundary value.
"""
import argparse
import hashlib
import json
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

from flint import acb, arb, ctx

HEADLINE_K, HEADLINE_C = 17, 2
HEAD_RADII = [Fraction(1, 1000), Fraction(1, 10), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10),
              Fraction(99, 100), Fraction(999, 1000), Fraction(9999, 10000), Fraction(99999, 100000),
              Fraction(999999, 1000000)]
SCAN_RADII = [Fraction(1, 2), Fraction(9, 10), Fraction(99, 100), Fraction(9999, 10000), Fraction(999999, 1000000)]


def rat(x):
    return arb(x.numerator) / arb(x.denominator)


def tiny(k):
    return arb(10) ** (-k)


def le(x, y):
    """Certified x <= y for real balls."""
    return x.upper() <= y.lower()


def lt(x, y):
    return x.upper() < y.lower()


def s(x, digits=12):
    return x.str(digits, radius=False)


def weight(r, k, mut=None):
    """W_r = 2 r^2 + 2 (2k+1) r + 2k (3k+1); `mut` replaces one coefficient to build a mutation control."""
    lin, con = 2 * (2 * k + 1), 2 * k * (3 * k + 1)
    if mut == "linear":
        lin = 2 * (2 * k)
    if mut == "constant":
        con = 2 * k * (3 * k)
    return 2 * r * r + lin * r + con


def roots_of(k):
    return [a for a in range(1, 2 * k) if gcd(a, 2 * k) == 1]


def zeta_ball(a, k):
    return acb(0, 2 * arb.pi() * a / (2 * k)).exp()


def terms(q, n_terms, c):
    """T_0..T_{n_terms-1} at q by the exact ratio T_{n+1} = T_n (-q)^(2n+1) / (1 + q^(2n+c))."""
    q2 = q * q
    t = acb(1)
    num = -q                      # (-q)^(2n+1)
    den = q ** c                  # q^(2n+c)
    out = [t]
    for _ in range(n_terms - 1):
        t = t * num / (1 + den)
        out.append(t)
        num = num * q2
        den = den * q2
    return out


def gap_data(z, k, c, shift=1):
    """g_s = 1/|1 + z^(2s+c)| for s < k and the prefix sums S_r = sum_{s<r} g_s, W_r = sum_{s<r} (s+shift) g_s, r = 0..k.
    shift = 1 is gapS / gapW of FORPhiRateExact.lean; shift = 0 builds a mutation control."""
    x, z2 = z ** c, z * z
    g = []
    for _ in range(k):
        g.append(1 / abs(1 + x))
        x = x * z2
    S, W = [arb(0)], [arb(0)]
    for i in range(k):
        S.append(S[-1] + g[i])
        W.append(W[-1] + (i + shift) * g[i])
    return g, S, W


def prefix_weights(g, k, n_terms, shift=1):
    """w_n = sum_{i<n} (i + shift) g_(i mod k) for n = 0..n_terms, the periodic extension of g (gapInv_add_period)."""
    w = [arb(0)]
    for n in range(n_terms):
        w.append(w[-1] + (n + shift) * g[n % k])
    return w


def exact_constant(a_n, g, S, W, k, mut=None):
    """K_B = 8 sum_{r<k} a_r (W_r + k S_r + k S_k + W_k). `mut` drops or doubles one piece to build a mutation control."""
    tot = arb(0)
    for r in range(k):
        piece = W[r]
        if mut != "no_kS":
            piece = piece + k * S[r]
        if mut != "no_block":
            piece = piece + k * S[k] + W[k]
        if mut == "double_block":
            piece = piece + k * S[k] + W[k]
        tot += a_n[r] * piece
    return 8 * tot


def root_data(k, c, a, n_terms):
    z = zeta_ball(a, k)
    if not (lt(abs(z ** (2 * k) - 1), tiny(30)) and lt(abs(z ** k + 1), tiny(30))):
        raise SystemExit(f"order {2 * k} root {a}: zeta^(2k) != 1 or zeta^k != -1 within the enclosure")
    gaps = [abs(1 + z ** (2 * j + c)) for j in range(k)]
    m_lo = min((g.lower() for g in gaps), key=lambda x: x.mid())
    m_hi = min((g.upper() for g in gaps), key=lambda x: x.mid())
    T = terms(z, n_terms, c)
    a_n = [abs(x) for x in T]
    sw = sum((a_n[r] * weight(r, k) for r in range(k)), arb(0))
    g, S, W = gap_data(z, k, c)
    KB = exact_constant(a_n, g, S, W, k)
    return {"a": a, "z": z, "T": T, "a_n": a_n, "m": (m_lo, m_hi),
            "K": ((2 * sw.lower() / m_hi).lower(), (2 * sw.upper() / m_lo).upper()),
            "A0": sum((a_n[r] for r in range(k)), arb(0)),
            "g": g, "S": S, "W": W, "w": prefix_weights(g, k, n_terms), "KB": (KB.lower(), KB.upper())}


def closed_form(root, k, Q, n_terms, mut=None):
    """(closed form - partial sum to kQ of n(n+1) a_n, proved upper bound of that tail)."""
    direct = sum((n * (n + 1) * root["a_n"][n] for n in range(n_terms)), arb(0))
    closed = sum((root["a_n"][r] * weight(r, k, mut) for r in range(k)), arb(0))
    # n = kq + r with r < k: n(n+1) <= k (k q^2 + (2k-1) q + k - 1); sum_(q>=Q) q^2 2^-q = 2^(1-Q) (Q^2+2Q+3),
    # sum_(q>=Q) q 2^-q = 2^(1-Q) (Q+1), sum_(q>=Q) 2^-q = 2^(1-Q)
    bound = k * (k * (Q * Q + 2 * Q + 3) + (2 * k - 1) * (Q + 1) + (k - 1)) * arb(2) ** (1 - Q) * root["A0"]
    return closed - direct, bound


def closed_form_ok(root, k, Q, n_terms, mut=None):
    diff, bound = closed_form(root, k, Q, n_terms, mut)
    # at k = 1 the bound is an equality, so allow the 10^-30 rounding allowance on both sides
    return bool(diff.lower() > -tiny(30).upper() and le(diff, bound + tiny(30))), diff, bound


def closed_form_exact(root, k, c, Q, n_terms, mut=None):
    """(closed form of sum_n a_n w_n, 2 sum_{r<k} a_r (W_r + k S_r + k S_k + W_k), minus its partial sum to n_terms; proved
    bound of the tail). The tail uses w_n <= n (n+1) / (2 m) (gapW_le), so beyond kQ it is at most tailW / (2 m)."""
    if mut == "weight_s":                       # mutation: (s) instead of (s+1) in W
        g, S, W = gap_data(root["z"], k, c, shift=0)
        KB = exact_constant(root["a_n"], g, S, W, k)
    else:
        KB = exact_constant(root["a_n"], root["g"], root["S"], root["W"], k, mut)
    direct = sum((root["a_n"][n] * root["w"][n] for n in range(n_terms)), arb(0))
    tailW = k * (k * (Q * Q + 2 * Q + 3) + (2 * k - 1) * (Q + 1) + (k - 1)) * arb(2) ** (1 - Q) * root["A0"]
    return KB / 4 - direct, tailW / (2 * root["m"][0])


def closed_form_exact_ok(root, k, c, Q, n_terms, mut=None):
    diff, bound = closed_form_exact(root, k, c, Q, n_terms, mut)
    return bool(diff.lower() > -tiny(30).upper() and le(diff, bound + tiny(30))), diff, bound


def term_check(root, k, c, radii, nmax):
    """Pairs (n, t): |T_n(t zeta) - T_n(zeta)| <= (2 (1-t) / m) n (n+1) a_n (norm_watsonTerm_radial_rate) and, with the
    exact factor norms, <= 4 (1-t) w_n a_n (norm_watsonTerm_radial_rate_exact), where the second right side must not
    exceed the first. Returns counts and the largest lhs/rhs of each form."""
    z, m_lo = root["z"], root["m"][0]
    nmax = min(nmax, len(root["T"]) - 1)
    out = {"checked": 0, "viol": 0, "viol_exact": 0, "viol_order": 0}
    worst, worst_exact = (arb(0), None), (arb(0), None)
    for t in radii:
        tt = rat(t)
        Tt = terms(tt * z, nmax + 1, c)
        for n in range(nmax + 1):
            lhs = abs(Tt[n] - root["T"][n])
            rhs = (2 * (1 - tt) / m_lo) * (n * (n + 1)) * root["a_n"][n]
            rhs_exact = 4 * (1 - tt) * root["w"][n] * root["a_n"][n]
            out["checked"] += 1
            if not le(lhs, rhs):
                out["viol"] += 1
            elif rhs.lower() > 0:
                q = lhs.upper() / rhs.lower()
                if q.mid() > worst[0].mid():
                    worst = (q, (root["a"], str(t), n))
            if not le(lhs, rhs_exact):
                out["viol_exact"] += 1
            elif rhs_exact.lower() > 0:
                q = lhs.upper() / rhs_exact.lower()
                if q.mid() > worst_exact[0].mid():
                    worst_exact = (q, (root["a"], str(t), n))
            if not le(rhs_exact, rhs * (1 + tiny(30))):
                out["viol_order"] += 1
    out["worst"], out["worst_exact"] = worst, worst_exact
    return out


def series_check(root, k, c, Q, radii, const="K"):
    """Series inequality at every radius for the constant root[const] (K or KB), and the certified lower bound on the
    measured error / (1 - t)."""
    z = root["z"]
    phi_end = 2 * sum((root["T"][r] for r in range(k)), acb(0))
    tail = arb(2) ** (1 - Q) * root["A0"]
    K_lo = root[const][0]
    viol = 0
    top = arb(0)
    low_at, high_at = {}, {}
    for t in radii:
        tt = rat(t)
        S = sum(terms(tt * z, k * Q, c), acb(0))
        gap = abs(S - phi_end)
        if not le(gap + tail, K_lo * (1 - tt)):
            viol += 1
        q = (gap + tail).upper() / (1 - tt).lower()
        if q.mid() > top.mid():
            top = q
        low_at[str(t)] = ((gap - tail).lower() / (1 - tt).upper())
        high_at[str(t)] = q
    return viol, top, low_at, high_at


def dphi_abs(root, k, c, Q, mut=None):
    """Enclosure (lo, hi) of |Phi'(zeta)|, the radial derivative at the endpoint. From d/dt log T_n(t zeta) at t = 1:
    T_n' = T_n D_n with D_n = sum_{j<n} (2j+c)/(1 + zeta^(2j+c)) - (c-1) n. The tail beyond k*Q terms is at most
    (2/m) * sum_(n >= kQ) n(n+1) a_n, because |D_n| <= n(n+1)/m + n <= 2 n(n+1)/m for n >= 1 and m <= 2."""
    z = root["z"]
    x, z2 = z ** c, z * z
    D, tot = acb(0), acb(0)
    for n in range(k * Q):
        tot += root["T"][n] * D
        if mut == "no_square":            # mutation: forget the n^2 of d/dt (-t zeta)^(n^2)
            step = -(2 * n + c) * x / (1 + x)
        elif mut == "no_correction":      # mutation: forget the -(c-1) n of the telescoped form
            step = (2 * n + c) / (1 + x)
        else:
            step = (2 * n + c) / (1 + x) - (c - 1)
        D = D + step
        x = x * z2
    tailW = k * (k * (Q * Q + 2 * Q + 3) + (2 * k - 1) * (Q + 1) + (k - 1)) * arb(2) ** (1 - Q) * root["A0"]
    B = 2 / root["m"][0] * tailW
    a = abs(tot)
    return (a.lower() - B).lower(), (a.upper() + B).upper()


MV_RADII = [Fraction(1, 2), Fraction(4, 5), Fraction(981, 1000), Fraction(999, 1000), Fraction(9999, 10000),
            Fraction(999999, 1000000)]
MV_ROOTS = (1, 7)          # the principal root and the root with the smallest K_B / |Phi'|


def mv_dn(root, c, n_max, sv, mut=None):
    """D_n(s) for n = 0..n_max-1 at the real ball s: D_n(s) = n^2 - sum_{j<n} (2j+c) y_j / (1 + y_j), y_j = v_j s^(2j+c),
    the logarithmic derivative s d/ds log T_n(s zeta). At s = 1 it is the D_n of dphi_abs. mut='no_square' drops n^2."""
    z = root["z"]
    y, step = z ** c * sv ** c, z * z * sv * sv
    out, tot = [], acb(0)
    for n in range(n_max):
        out.append((0 if mut == "no_square" else n * n) - tot)
        tot += (2 * n + c) * y / (1 + y)
        y = y * step
    return out


def mv_dn_endpoint(root, c, n_max):
    """The telescoped D_n of G5 (valid at s = 1 only): sum_{j<n} (2j+c)/(1 + v_j) - (c-1) n."""
    z = root["z"]
    x, z2 = z ** c, z * z
    out, D = [], acb(0)
    for n in range(n_max):
        out.append(D)
        D = D + (2 * n + c) / (1 + x) - (c - 1)
        x = x * z2
    return out


def mv_grid(t, m=48, deep=24):
    """Radii s in [t, 1] (exact rationals): a linear grid and a geometric grid toward s = 1, where D_n varies on the scale 1/n."""
    d = 1 - t
    pts = {1 - d * Fraction(i, m) for i in range(m + 1)} | {1 - d / 2 ** j for j in range(1, deep + 1)}
    return sorted(pts)


def mv_constant(root, k, c, Q, t, mut=None):
    """C(t) = sum_n a_n max over the grid of |D_n(s)| / s, the series partial sum to k Q terms."""
    n_max = k * Q
    best = [arb(0)] * n_max
    for sp in mv_grid(t):
        sv = rat(sp)
        Dn = mv_dn(root, c, n_max, sv, mut)
        for n in range(n_max):
            v = abs(Dn[n]) / sv
            if v.upper() > best[n].upper():
                best[n] = v
    return sum((root["a_n"][n] * best[n] for n in range(n_max)), arb(0))


def mv_probe(root, k, c, Q, radii, scale=1, mut=None):
    """Per radius: C(t), C(t) / C(1), C(t) / K_B, error / (1-t) (upper end, with the proved tail) and the validity checks.
    scale divides C(t) and mut alters D_n (both build mutation controls)."""
    n_max = k * Q
    Dg, Dt = mv_dn(root, c, n_max, arb(1), mut), mv_dn_endpoint(root, c, n_max)
    agree = max((abs(Dg[n] - Dt[n]).upper() for n in range(n_max)), key=lambda x: x.mid())
    C1 = sum((root["a_n"][n] * abs(Dt[n]) for n in range(n_max)), arb(0))
    phi_end = 2 * sum((root["T"][r] for r in range(k)), acb(0))
    tail = arb(2) ** (1 - Q) * root["A0"]
    rows, ok, prev, refuting = [], bool(lt(agree, tiny(30))), None, 0
    for t in radii:
        tt = rat(t)
        Ct = mv_constant(root, k, c, Q, t, mut) / scale
        err = abs(sum(terms(tt * root["z"], n_max, c), acb(0)) - phi_end)
        err_over = (err.upper() + tail.upper()) / (1 - tt)
        valid = bool(le(err_over, Ct) and le(C1 * (1 - tiny(30)), Ct))
        mono = prev is None or bool(le(Ct * (1 - tiny(6)), prev))
        ok, prev = ok and valid and mono, Ct
        refuting += 0 if valid else 1
        rows.append({"t": str(t), "C(t)": s(Ct, 10), "C(t) / C(1)": s(Ct / C1, 6), "C(t) / K_B": s(Ct / root["KB"][0], 6),
                     "error / (1-t)": s(err_over, 8), "2 C(t) (1-t)": s(2 * Ct * (1 - tt), 8),
                     "C(t) >= error / (1-t) and >= C(1)": valid, "C(t) not above the value at the previous radius": bool(mono)})
    near_one = bool(le(Ct / C1, arb(101) / 100))       # measured criterion: within 1% of C(1) at the radius nearest 1
    return {"ok": bool(ok and near_one), "refuting radii": refuting, "C(1)": s(C1, 10),
            "max |D_n(1) general form - telescoped form| upper end": s(agree, 4), "rows": rows}


def slack_decomposition(root, k, c, Q):
    """Where the slack of the proved constant lives, as four nested constants at one root (partial sums to kQ terms,
    each with its proved tail added to the upper end):
      A = K = (2/m) sum a_n n(n+1)                                   the Lean constant
      B = sum a_n sum_{i<n} 4(i+1)/|1+zeta^(2i+c)| = K_B             the same induction with the exact factor norms
      C = sum a_n |D_n|                                              an endpoint-derivative bound with no cancellation over n
      E = |sum T_n D_n| = |Phi'(zeta)|                               the best constant the exponent allows
    A >= B because |1+zeta^(2i+c)| >= m, and C >= E by the triangle inequality. B is reported as the closed form K_B
    (tsum_gapW_mul_norm_watsonTerm); the summed partial sum with its proved tail must enclose it."""
    z = root["z"]
    x, z2 = z ** c, z * z
    D, pf = acb(0), arb(0)
    B_sum, C_sum = arb(0), arb(0)
    for n in range(k * Q):
        B_sum += root["a_n"][n] * pf
        C_sum += root["a_n"][n] * abs(D)
        D = D + (2 * n + c) / (1 + x) - (c - 1)
        pf = pf + 4 * (n + 1) / abs(1 + x)
        x = x * z2
    tailW = k * (k * (Q * Q + 2 * Q + 3) + (2 * k - 1) * (Q + 1) + (k - 1)) * arb(2) ** (1 - Q) * root["A0"]
    tail = 2 / root["m"][0] * tailW
    A_lo, A_hi = root["K"]
    B_lo, B_hi = B_sum.lower(), (B_sum + tail).upper()
    KB_lo, KB_hi = root["KB"]
    C_lo, C_hi = C_sum.lower(), (C_sum + tail).upper()
    E_lo, E_hi = dphi_abs(root, k, c, Q)
    ok = bool(A_hi >= B_lo and C_hi >= E_lo and le(B_lo, KB_hi) and le(KB_lo, B_hi))
    return {"ok": ok, "A": A_lo, "B": KB_hi, "C": C_hi, "E": E_hi, "A/B": A_lo / KB_hi, "B/C": KB_lo / C_hi,
            "C/E": C_lo / E_hi, "A/E": A_lo / E_hi}


def slope_matches(root, k, c, Q, lo_at, hi_at, key, tol=arb(1) / 100, mut=None):
    """The measured error / (1-t) at the radius `key` lies within a relative `tol` of |Phi'(zeta)|."""
    dlo, dhi = dphi_abs(root, k, c, Q, mut)
    return bool(lo_at[key] >= (1 - tol) * dlo and hi_at[key] <= (1 + tol) * dhi), dlo, dhi


def decimal_ball(text, digits):
    """A ball holding a printed decimal, widened by 10^-digits (a receipt prints a fixed number of digits)."""
    return arb(text) + arb(0, 1) * tiny(digits)


def crosscheck_watson34(path, principal, k, Q, c, mut=1, const="K", tag="K"):
    """The compensated bound 2 K (1 - t) against the independent order-34 receipt (check_watson_radial34.py, mpmath).
    That receipt prints f + b at four radii and the finite boundary value; the Lean statement is
    |f(tz) + b(tz) - B17(z)| <= 2 K (1 - t) with B17(z) = 2 phi(z) = 4 sum_{r<17} T_r(z). mut divides the bound (control).
    const names the constant (K, or KB for the exact factor norms) and tag its printed name."""
    rec = json.loads(Path(path).read_text())
    bnd = rec["finite_boundary"]
    B_rec = acb(decimal_ball(bnd["real"], 85), decimal_ball(bnd["imag"], 85))
    B_mine = 4 * sum((principal["T"][i] for i in range(k)), acb(0))
    agree = lt(abs(B_mine - B_rec), tiny(80))
    _, dphi_hi = dphi_abs(principal, k, c, Q)
    rows, ok, refuting = [], bool(rec["root"] == "exp(2*pi*i/34)" and agree), 0
    for smp in rec["samples"]:
        t = Fraction(smp["radius"])
        fb = smp["f_plus_b"]
        val = acb(decimal_ball(fb["real"], 85), decimal_ball(fb["imag"], 85))
        dist = abs(val - B_rec)
        printed = decimal_ball(smp["distance_to_finite_boundary"], 34)
        matches = lt(abs(dist - printed), tiny(30))
        bound = 2 * principal[const][0] * (1 - rat(t)) / mut
        within = le(dist, bound)
        refuting += 0 if within else 1
        ok = ok and matches and (within or mut != 1)
        rows.append({"radius": smp["radius"], "1-t": s(1 - rat(t), 4), "measured |f+b-B17|": s(dist, 12),
                     "recorded distance agrees to 30 digits": bool(matches), f"Lean bound 2{tag}(1-t)": s(bound, 12),
                     "bound / measured": s(bound.lower() / dist.upper(), 6),
                     "measured / (2(1-t)) / |Phi'|": s(dist.upper() / (2 * (1 - rat(t))) / dphi_hi, 6),
                     "within bound": bool(within)})
    return {"ok": bool(ok), "endpoint agrees": bool(agree), "rows": rows, "refuting samples": refuting,
            "difference |4 sum T_r - finite boundary| upper end": s(abs(B_mine - B_rec).upper(), 4),
            "|B17(zeta)| lower end": s(abs(B_mine).lower(), 8)}


def replay(k, c, Q, radii, nmax, detail):
    n_geo = k * Q
    roots = [root_data(k, c, a, n_geo) for a in roots_of(k)]
    out = {"k": k, "c": c, "order": 2 * k, "roots": len(roots)}
    doubling = max((abs(r["T"][n + k] - r["T"][n] / 2).upper() for r in roots for n in range(n_geo - k)),
                   key=lambda x: x.mid())
    out["doubling_ok"] = bool(lt(doubling, tiny(30)))
    out["doubling_max"] = doubling
    cf_ok, worst_frac, worst_diff = True, arb(0), arb(0)
    for r in roots:
        ok, diff, bound = closed_form_ok(r, k, Q, n_geo)
        cf_ok = cf_ok and ok
        frac = diff.upper() / bound.lower()
        if frac.mid() > worst_frac.mid():
            worst_frac = frac
        if diff.upper().mid() > worst_diff.mid():
            worst_diff = diff.upper()
    out["closed_form_ok"], out["closed_form_worst_fraction"], out["closed_form_diff_max"] = cf_ok, worst_frac, worst_diff
    ex_cf_ok, ex_cf_diff = True, arb(0)
    for r in roots:
        ok, diff, bound = closed_form_exact_ok(r, k, c, Q, n_geo)
        ex_cf_ok = ex_cf_ok and ok
        if diff.upper().mid() > ex_cf_diff.mid():
            ex_cf_diff = diff.upper()
    period = max((abs(r["w"][n + 1] - r["w"][n] - (n + 1) / abs(1 + r["z"] ** (2 * n + c))).upper()
                  for r in roots for n in range(0, n_geo, max(1, n_geo // 200))), key=lambda x: x.mid())
    out["exact_closed_ok"], out["exact_closed_diff_max"] = ex_cf_ok, ex_cf_diff
    out["period_ok"], out["period_max"] = bool(lt(period, tiny(30))), period
    chk = viol1 = 0
    worst = (arb(0), None)
    ex_chk = ex_viol = ex_order = ex_ser = ex_below_K = ex_below_slope = 0
    ex_worst, KB_max, K_over_KB = (arb(0), None), arb(0), []
    KB_over_dphi_min = None
    viol2 = 0
    top_all = arb(0)
    slack_min = None
    per_root = []
    low_min = {}
    last = str(radii[-1])
    decomp_ok = True
    slope_bad, dphi_max, kd_min = 0, arb(0), None
    for r in roots:
        tc = term_check(r, k, c, radii, nmax)
        chk, viol1 = chk + tc["checked"], viol1 + tc["viol"]
        ex_viol, ex_order = ex_viol + tc["viol_exact"], ex_order + tc["viol_order"]
        ex_chk += tc["checked"]
        if tc["worst"][0].mid() > worst[0].mid():
            worst = tc["worst"]
        if tc["worst_exact"][0].mid() > ex_worst[0].mid():
            ex_worst = tc["worst_exact"]
        v2, top, low_at, high_at = series_check(r, k, c, Q, radii)
        viol2 += v2
        ex_ser += series_check(r, k, c, Q, radii, const="KB")[0]
        if r["KB"][1].mid() > KB_max.mid():
            KB_max = r["KB"][1]
        ex_below_K += 0 if le(r["KB"][1], r["K"][0] * (1 + tiny(30))) else 1
        K_over_KB.append(r["K"][0] / r["KB"][1])
        if top.mid() > top_all.mid():
            top_all = top
        slack = r["K"][0] / top
        if slack_min is None or slack.mid() < slack_min.mid():
            slack_min = slack
        for key, val in low_at.items():
            if key not in low_min or val.mid() < low_min[key].mid():
                low_min[key] = val
        ok, dlo, dhi = slope_matches(r, k, c, Q, low_at, high_at, last)
        slope_bad += 0 if ok else 1
        if dhi.mid() > dphi_max.mid():
            dphi_max = dhi
        kd = r["K"][0] / dhi
        if kd_min is None or kd.mid() < kd_min.mid():
            kd_min = kd
        kbd = r["KB"][0] / dhi
        if KB_over_dphi_min is None or kbd.mid() < KB_over_dphi_min.mid():
            KB_over_dphi_min = kbd
        ex_below_slope += 0 if le(dhi, r["KB"][0]) else 1
        entry = {"a": r["a"], "gap m": s(r["m"][0], 15), "K lower": s(r["K"][0], 15), "K upper": s(r["K"][1], 15),
                 "max error/(1-t) over the sampled radii": s(top, 10), "K / that": s(slack, 6),
                 "|Phi'(zeta)| lower": s(dlo, 10), "|Phi'(zeta)| upper": s(dhi, 10), "K / |Phi'|": s(kd, 6),
                 "K_B lower": s(r["KB"][0], 15), "K_B upper": s(r["KB"][1], 15), "K / K_B": s(r["K"][0] / r["KB"][1], 6),
                 "K_B / |Phi'|": s(kbd, 6)}
        if detail:
            dec = slack_decomposition(r, k, c, Q)
            decomp_ok = decomp_ok and dec["ok"]
            entry["slack decomposition"] = {"A = K": s(dec["A"], 8), "B (exact factor norms)": s(dec["B"], 8),
                                            "C (|D_n| without cancellation over n)": s(dec["C"], 8),
                                            "E = |Phi'|": s(dec["E"], 8), "A/B": s(dec["A/B"], 5), "B/C": s(dec["B/C"], 5),
                                            "C/E": s(dec["C/E"], 5), "A/E": s(dec["A/E"], 5)}
        per_root.append(entry)
    out.update({"exact_term_checked": ex_chk, "exact_term_violations": ex_viol, "exact_vs_uniform_violations": ex_order,
                "exact_term_worst": ex_worst, "exact_series_violations": ex_ser, "KB_above_K": ex_below_K,
                "KB_below_slope": ex_below_slope, "KB_max": KB_max,
                "K_over_KB_min": min(K_over_KB, key=lambda x: x.mid()), "K_over_KB_max": max(K_over_KB, key=lambda x: x.mid()),
                "KB_over_dphi_min": KB_over_dphi_min,
                "term_checked": chk, "term_violations": viol1, "term_worst": worst,
                "series_pairs": len(roots) * len(radii), "series_violations": viol2,
                "slope_mismatch": slope_bad, "dphi_max": dphi_max, "K_over_dphi_min": kd_min, "decomp_ok": decomp_ok,
                "largest_error_over_1mt": top_all, "smallest_slack": slack_min, "lower_bounds_min": low_min,
                "gap_min": min((r["m"][0] for r in roots), key=lambda x: x.mid()),
                "K_max": max((r["K"][1] for r in roots), key=lambda x: x.mid()),
                "per_root": per_root if detail else None, "_roots": roots if detail else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prec", type=int, default=2048, help="Arb working precision in bits")
    ap.add_argument("--blocks", type=int, default=30, help="number of k-term blocks in the series (tail 2^(1-blocks))")
    ap.add_argument("--nmax", type=int, default=150, help="largest term index in the term inequality at the headline order")
    ap.add_argument("--orders", type=int, default=24, help="largest k in the order scan (G4)")
    ap.add_argument("--receipt")
    ap.add_argument("--watson34", default=str(Path(__file__).resolve().parent.parent / "evidence" / "current"
                                              / "quantum-radial" / "watson34.json"),
                    help="the independent order-34 receipt that G7 compares with (default: the one in this repository)")
    args = ap.parse_args()
    ctx.prec = args.prec
    Q = args.blocks
    k, c = HEADLINE_K, HEADLINE_C
    gates = {}

    h = replay(k, c, Q, HEAD_RADII, args.nmax, True)
    roots = h["_roots"]
    two_sin = 2 * arb.sin_pi(arb(1) / 34)
    g0_gap = all(lt(abs(r["m"][0] - two_sin), tiny(30)) and lt(abs(r["m"][1] - two_sin), tiny(30)) for r in roots)
    gates["G0 gap, endpoint relation, weighted-sum closed form"] = {
        "pass": bool(g0_gap and h["doubling_ok"] and h["closed_form_ok"]),
        "order": 2 * k, "primitive roots": h["roots"],
        "gap equals 2 sin(pi/34) to 30 digits at every root": bool(g0_gap),
        "max |T_(n+17) - T_n/2| upper end": s(h["doubling_max"], 4),
        "largest (closed form - partial sum to 17Q) upper end": s(h["closed_form_diff_max"], 6),
        "worst fraction of its proved upper bound": s(h["closed_form_worst_fraction"], 6),
        "blocks (Q)": Q}
    gates["G1 term inequality"] = {
        "pass": h["term_violations"] == 0, "pairs checked": h["term_checked"], "violations": h["term_violations"],
        "largest lhs/rhs": s(h["term_worst"][0], 8), "at (root a, t, n)": h["term_worst"][1]}
    low = h["lower_bounds_min"]
    gates["G5 the measured slope is the endpoint derivative"] = {
        "pass": h["slope_mismatch"] == 0,
        "statement": "error/(1-t) at t = 1 - 10^-6 lies within 1% of |Phi'(zeta)|, with Phi' = sum_n T_n D_n",
        "roots mismatching": h["slope_mismatch"], "largest |Phi'(zeta)|": s(h["dphi_max"], 10),
        "smallest K / |Phi'(zeta)| over the 16 roots": s(h["K_over_dphi_min"], 6)}
    gates["G6 where the slack of the constant lives (measured)"] = {
        "pass": bool(h["decomp_ok"]),
        "statement": "A = K, B = the same induction with exact factor norms, C = endpoint derivative without cancellation over n, "
                     "E = |Phi'(zeta)|; checked: A >= B and C >= E at every root; the ratios are measured, not proved",
        "order": 2 * k,
        "by root": [{"a": e["a"], **e["slack decomposition"]} for e in h["per_root"] if e["a"] <= 17]}
    principal = next(r for r in roots if r["a"] == 1)
    x34 = crosscheck_watson34(args.watson34, principal, k, Q, c)
    gates["G7 compensated bound against the independent order-34 receipt"] = {
        "pass": x34["ok"],
        "statement": "|f(t z) + b(t z) - B17(z)| <= 2 K (1 - t) at z = exp(2 pi i/34) and the four radii printed by "
                     "check_watson_radial34.py, and 4 sum_{r<17} T_r(z) equals that receipt's finite boundary value",
        "receipt": "evidence/current/quantum-radial/watson34.json", **{kk: vv for kk, vv in x34.items() if kk != "ok"}}
    x34b = crosscheck_watson34(args.watson34, principal, k, Q, c, const="KB", tag="K_B")
    g8_ok = bool(h["exact_closed_ok"] and h["period_ok"] and h["exact_term_violations"] == 0
                 and h["exact_vs_uniform_violations"] == 0 and h["exact_series_violations"] == 0
                 and h["KB_above_K"] == 0 and h["KB_below_slope"] == 0 and x34b["ok"])
    gates["G8 exact factor norms (FORPhiRateExact)"] = {
        "pass": g8_ok,
        "statement": "with g_s = 1/|1+z^(2s+2)|, S_r = sum_{s<r} g_s, W_r = sum_{s<r} (s+1) g_s: sum_n W_n a_n = 2 sum_{r<17} a_r "
                     "(W_r + 17 S_r + 17 S_17 + W_17); |T_n(tz) - T_n(z)| <= 4(1-t) W_n a_n; |phi(tz) - phi(z)| <= K_B (1-t) with "
                     "K_B = 8 sum_{r<17} a_r (W_r + 17 S_r + 17 S_17 + W_17); K_B <= K; K_B >= |Phi'(z)|; |f + b - B17| <= 2 K_B (1-t)",
        "order": 2 * k,
        "closed form of sum_n W_n a_n encloses the summed partial sum to 17Q plus its proved tail": bool(h["exact_closed_ok"]),
        "largest (closed form - partial sum to 17Q) upper end": s(h["exact_closed_diff_max"], 6),
        "g periodic: largest |W_(n+1) - W_n - (n+1) g_n| upper end": s(h["period_max"], 4),
        "term pairs checked": h["exact_term_checked"], "term violations": h["exact_term_violations"],
        "pairs where the exact right side exceeds the uniform one": h["exact_vs_uniform_violations"],
        "largest lhs/rhs of the exact term bound": s(h["exact_term_worst"][0], 8), "at (root a, t, n)": h["exact_term_worst"][1],
        "series violations": h["exact_series_violations"],
        "roots with K_B above K": h["KB_above_K"], "roots with K_B below |Phi'(zeta)|": h["KB_below_slope"],
        "K / K_B over the 16 roots, least and greatest": [s(h["K_over_KB_min"], 6), s(h["K_over_KB_max"], 6)],
        "smallest K_B / |Phi'(zeta)| over the 16 roots": s(h["KB_over_dphi_min"], 6),
        "largest K_B": s(h["KB_max"], 10),
        "by root": [{"a": e["a"], "K": e["K lower"], "K_B": e["K_B lower"], "K / K_B": e["K / K_B"],
                     "|Phi'|": e["|Phi'(zeta)| upper"], "K_B / |Phi'|": e["K_B / |Phi'|"]}
                    for e in h["per_root"] if e["a"] <= 17],
        "compensated bound 2 K_B (1-t) against the independent receipt": {kk: vv for kk, vv in x34b.items() if kk != "ok"},
        "1-t below which 2 K_B (1-t) < |B17(zeta)| at the principal root": s(
            abs(4 * sum((principal["T"][i] for i in range(k)), acb(0))).lower() / (2 * principal["KB"][1]), 6)}
    mv = {r["a"]: mv_probe(r, k, c, Q, MV_RADII) for r in roots if r["a"] in MV_ROOTS}
    gates["G9 mean-value route probe for node F5b-2 (sampled, not a certificate)"] = {
        "pass": bool(all(v["ok"] for v in mv.values())),
        "kind": "PROBE. C(t) = sum_n a_n max_s |D_n(s)| / s over a finite grid of s in [t, 1] is a lower estimate of the supremum "
                "that a mean-value proof of the radial rate would need. No Lean statement and no upper bound of the supremum "
                "is claimed; this measures what the route could give",
        "order": 2 * k, "grid": "49 linear points and 24 geometric points toward s = 1 in [t, 1], exact rationals",
        "criteria": "D_n(1) of the general form equals the telescoped D_n of G5; error / (1-t) <= C(t); C(t) >= C(1); C(t) "
                    "does not rise with t; C(t) <= 1.01 C(1) at the radius nearest 1",
        "by root a": {str(a): v for a, v in mv.items()}}
    gates["G2 series inequality and sharpness of the exponent"] = {
        "pass": bool(h["series_violations"] == 0 and all(v.lower() > 0 for v in low.values())),
        "pairs checked": h["series_pairs"], "violations": h["series_violations"], "series terms": k * Q,
        "tail": f"2^(1-{Q}) * sum_(r<17) a_r, from the proved domination and the endpoint relation",
        "largest error/(1-t) over all roots and radii": s(h["largest_error_over_1mt"], 10),
        "smallest K / (largest error/(1-t)) over the roots": s(h["smallest_slack"], 6),
        "certified lower bound on error/(1-t), smallest over the 16 roots": {key: s(v, 8) for key, v in low.items()
                                                                           if key in ("9999/10000", "999999/1000000")}}

    def refuted(label, scale=arb(1), expo=1, use_weight=True, use_m=None):
        hits = 0
        for r in roots[:4]:
            z = r["z"]
            m_lo = r["m"][0] if use_m is None else arb(use_m)
            for t in HEAD_RADII[1:8]:
                tt = rat(t)
                Tt = terms(tt * z, 61, c)
                for n in range(1, 61):
                    lhs = abs(Tt[n] - r["T"][n])
                    w = (n * (n + 1)) if use_weight else 1
                    rhs = scale * (2 * (1 - tt) ** expo / m_lo) * w * r["a_n"][n]
                    if lhs.lower() > rhs.upper():
                        hits += 1
        return {"label": label, "refuting points": hits, "caught": hits > 0}

    ctl = [refuted("constant divided by 1000", scale=arb(1) / 1000),
           refuted("(1-t)^2 instead of (1-t)", expo=2),
           refuted("weight n(n+1) dropped", use_weight=False),
           refuted("gap m replaced by 2 (the largest endpoint factor)", use_m=2)]
    ser_hits = 0
    for r in roots:
        phi_end = 2 * sum((r["T"][i] for i in range(k)), acb(0))
        for t in HEAD_RADII[-3:]:
            tt = rat(t)
            err = abs(sum(terms(tt * r["z"], k * Q, c), acb(0)) - phi_end)
            if err.lower() > (r["K"][1] / 1000) * (1 - tt).upper():
                ser_hits += 1
    ctl.append({"label": "series constant K divided by 1000", "refuting points": ser_hits, "caught": ser_hits > 0})
    cut = crosscheck_watson34(args.watson34, principal, k, Q, c, mut=1000)
    ctl.append({"label": "compensated constant 2K divided by 1000, against the independent receipt",
                "refuting points": cut["refuting samples"], "caught": cut["refuting samples"] > 0})
    n_geo = k * Q
    for mut, label in (("linear", "weight coefficient 2(2k+1) replaced by 4k in the closed form"),
                       ("constant", "weight constant 2k(3k+1) replaced by 6k^2 in the closed form")):
        bad = sum(1 for r in roots if not closed_form_ok(r, k, Q, n_geo, mut)[0])
        ctl.append({"label": label, "refuting roots": bad, "caught": bad > 0})
    def exact_term_hits(scale=arb(1), shift=1):
        hits = 0
        for r in roots[:4]:
            w = r["w"] if shift == 1 else prefix_weights(r["g"], k, 61, shift=0)
            for t in HEAD_RADII[1:8]:
                tt = rat(t)
                Tt = terms(tt * r["z"], 61, c)
                for n in range(1, 61):
                    lhs = abs(Tt[n] - r["T"][n])
                    rhs = scale * 4 * (1 - tt) * w[n] * r["a_n"][n]
                    if lhs.lower() > rhs.upper():
                        hits += 1
        return hits

    hits = exact_term_hits(scale=arb(1) / 1000)
    ctl.append({"label": "exact term constant 4(1-t) divided by 1000", "refuting points": hits, "caught": hits > 0})
    hits = exact_term_hits(shift=0)
    ctl.append({"label": "exact term budget (i+1) replaced by i", "refuting points": hits, "caught": hits > 0})
    ser_hits = 0
    for r in roots:
        phi_end = 2 * sum((r["T"][i] for i in range(k)), acb(0))
        for t in HEAD_RADII[-3:]:
            tt = rat(t)
            err = abs(sum(terms(tt * r["z"], k * Q, c), acb(0)) - phi_end)
            if err.lower() > (r["KB"][1] / 1000) * (1 - tt).upper():
                ser_hits += 1
    ctl.append({"label": "exact series constant K_B divided by 1000", "refuting points": ser_hits, "caught": ser_hits > 0})
    cutb = crosscheck_watson34(args.watson34, principal, k, Q, c, mut=1000, const="KB", tag="K_B")
    ctl.append({"label": "compensated constant 2K_B divided by 1000, against the independent receipt",
                "refuting points": cutb["refuting samples"], "caught": cutb["refuting samples"] > 0})
    for mut, label in (("no_kS", "closed form of the exact weighted sum without the k S_r term"),
                       ("no_block", "closed form of the exact weighted sum without the block term k S_k + W_k"),
                       ("weight_s", "closed form of the exact weighted sum with the weight s instead of s+1"),
                       ("double_block", "closed form of the exact weighted sum with the block term counted twice")):
        bad = sum(1 for r in roots if not closed_form_exact_ok(r, k, c, Q, n_geo, mut)[0])
        ctl.append({"label": label, "refuting roots": bad, "caught": bad > 0})
    mvc = mv_probe(principal, k, c, Q, MV_RADII, scale=100)
    ctl.append({"label": "probe constant C(t) divided by 100 against the measured error", "refuting radii": mvc["refuting radii"],
                "caught": mvc["refuting radii"] > 0})
    mvm = mv_probe(principal, k, c, Q, MV_RADII[-1:], mut="no_square")
    ctl.append({"label": "probe D_n(s) without the n^2 term", "refuting radii": 0 if mvm["ok"] else 1, "caught": not mvm["ok"]})
    for mut, label in (("no_square", "derivative formula without the n^2 term"),
                       ("no_correction", "derivative formula without the -(c-1) n term")):
        bad = 0
        for r in roots:
            _, _, low_at, high_at = series_check(r, k, c, Q, [HEAD_RADII[-1]])
            bad += 0 if slope_matches(r, k, c, Q, low_at, high_at, str(HEAD_RADII[-1]), mut=mut)[0] else 1
        ctl.append({"label": label, "refuting roots": bad, "caught": bad > 0})
    gates["G3 mutation controls"] = {"pass": all(x["caught"] for x in ctl), "controls": ctl}

    scan, scan_ok = [], True
    for kk in range(1, args.orders + 1):
        cc = 2 if kk % 2 else 1
        r = replay(kk, cc, Q, SCAN_RADII, 60, False)
        ok = (r["doubling_ok"] and r["closed_form_ok"] and r["term_violations"] == 0 and r["series_violations"] == 0
              and r["slope_mismatch"] == 0 and all(v.lower() > 0 for v in r["lower_bounds_min"].values())
              and r["exact_closed_ok"] and r["period_ok"] and r["exact_term_violations"] == 0
              and r["exact_vs_uniform_violations"] == 0 and r["exact_series_violations"] == 0
              and r["KB_above_K"] == 0 and r["KB_below_slope"] == 0)
        scan_ok = scan_ok and ok
        scan.append({"k": kk, "c": cc, "order": 2 * kk, "roots": r["roots"], "pass": bool(ok),
                     "least gap m": s(r["gap_min"], 8), "largest K": s(r["K_max"], 8),
                     "largest error/(1-t)": s(r["largest_error_over_1mt"], 8),
                     "smallest K / error": s(r["smallest_slack"], 6),
                     "largest |Phi'|": s(r["dphi_max"], 8), "smallest K / |Phi'|": s(r["K_over_dphi_min"], 6),
                     "roots whose slope differs from |Phi'| by more than 1%": r["slope_mismatch"],
                     "term pairs": r["term_checked"], "term violations": r["term_violations"],
                     "series violations": r["series_violations"],
                     "largest K_B": s(r["KB_max"], 8), "smallest K / K_B": s(r["K_over_KB_min"], 6),
                     "greatest K / K_B": s(r["K_over_KB_max"], 6), "smallest K_B / |Phi'|": s(r["KB_over_dphi_min"], 6),
                     "exact term violations": r["exact_term_violations"],
                     "exact series violations": r["exact_series_violations"]})
    gates["G4 order scan"] = {"pass": bool(scan_ok), "orders": f"2k = 2 .. {2 * args.orders}",
                              "k, c": "c = 2 for odd k (phi), c = 1 for even k (psi)",
                              "radii": [str(t) for t in SCAN_RADII], "rows": scan}

    gates = dict(sorted(gates.items()))
    res = {"gates": gates, "per_root_order_34": h["per_root"],
           "all_pass": all(g["pass"] for g in gates.values())}
    print(json.dumps(res, indent=2, default=str))
    if args.receipt:
        import flint
        body = {"python": sys.version.split()[0], "python_flint": flint.__version__,
                "prec_bits": args.prec, "blocks": args.blocks, "nmax": args.nmax, "orders": args.orders,
                "headline_radii": [str(t) for t in HEAD_RADII],
                "headline_roots": [f"exp(2 pi i {a}/34)" for a in roots_of(17)],
                "result": res,
                "watson34_receipt_sha256": hashlib.sha256(Path(args.watson34).read_bytes()).hexdigest(),
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        Path(args.receipt).write_text(json.dumps(body, indent=2, default=str) + "\n")
    sys.exit(0 if res["all_pass"] else 1)


if __name__ == "__main__":
    main()
