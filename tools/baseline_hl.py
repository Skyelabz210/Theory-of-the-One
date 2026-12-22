"""BASELINE MODULE (measured baseline; NOT a CRAM path; arbitrary-precision, not IEEE-754).

Hardy-Littlewood prediction for prime pairs (p, p+g) up to N, and a ln(p) prime-gap growth model.  It exists only so that
`tools/check_compendium_claims.py` (nodes A09f and A21) can read the compendium's "1.20 correction
factor" and its "prime gap doubling" against the standard analytic predictions.  Every number this module returns is a
measured baseline, not a CRAM result.  Nothing else in the repository imports it.

Prediction (standard Hardy-Littlewood form):
    pi_g(N) ~ 2*C2 * prod_{q | g, q odd prime} (q-1)/(q-2) * Int_2^N dt / (ln t)^2
and the cruder textbook form that replaces the integral by N / (ln N)^2.
Int_2^N dt/(ln t)^2 = [li(t) - t/ln t] evaluated from 2 to N.
"""
from mpmath import mp, mpf, li, log

mp.dps = 40

# Twin-prime constant C2 = prod_{p>2} (1 - 1/(p-1)^2)
TWIN_C2 = mpf("0.66016181584686957392781211001455577843262336028473")


def odd_prime_divisors(g):
    out, q, m = [], 3, g
    while m % 2 == 0:
        m //= 2
    while q * q <= m:
        if m % q == 0:
            out.append(q)
            while m % q == 0:
                m //= q
        q += 2
    if m > 1:
        out.append(m)
    return out


def singular_series(g):
    s = 2 * TWIN_C2
    for q in odd_prime_divisors(g):
        s *= mpf(q - 1) / mpf(q - 2)
    return s


def integral_inv_ln_sq(N):
    return (li(N) - mpf(N) / log(N)) - (li(2) - mpf(2) / log(2))


def predict_integral(g, N):
    return singular_series(g) * integral_inv_ln_sq(N)


def predict_crude(g, N):
    return singular_series(g) * mpf(N) / (log(N) ** 2)


def ratio_strings(g, N, actual, digits=5):
    """Return (actual/integral_prediction, actual/crude_prediction) as decimal strings."""
    ri = mpf(actual) / predict_integral(g, N)
    rc = mpf(actual) / predict_crude(g, N)
    return mp.nstr(ri, digits), mp.nstr(rc, digits)


def ratio_mpf(g, N, actual, kind):
    """actual / prediction as an mpf.  kind = 'integral' (Int dt/ln^2 t) or 'crude' (N/ln^2 N)."""
    pred = predict_integral(g, N) if kind == "integral" else predict_crude(g, N)
    return mpf(actual) / pred


def in_band(x, lo="1.18", hi="1.22"):
    """True when lo <= x <= hi (decimal strings are read exactly by mpmath)."""
    return mpf(lo) <= x <= mpf(hi)


def ratio_range_strings(counts, N, kind, digits=5):
    """(min, max) of actual/prediction over the gaps in `counts` ({gap: pair count})."""
    vals = [ratio_mpf(g, N, c, kind) for g, c in counts.items()]
    return mp.nstr(min(vals), digits), mp.nstr(max(vals), digits)


def gap_growth_null(pr, k_lo, k_hi, before=5, after=20, digits=4):
    """Measured baseline for the 'prime gap doubling' statistic.

    For each boundary index k the statistic is  mean(next `after` gaps) / mean(previous `before` gaps).
    Model: the mean gap near p is ~ ln p, so the model ratio is ln(mean prime in the after-window) /
    ln(mean prime in the before-window).  Returns the per-boundary observed ratio, the model ratio and their
    quotient q = observed/model, plus the rank of q at the boundary prime 11 (1 = largest q).
    `pr` is the ascending list of primes; gap i = pr[i+1] - pr[i].
    """
    rows = []
    for k in range(k_lo, k_hi):
        bg = [pr[i + 1] - pr[i] for i in range(k - before, k)]
        ag = [pr[i + 1] - pr[i] for i in range(k, k + after)]
        obs = (mpf(sum(ag)) / after) / (mpf(sum(bg)) / before)
        mb = mpf(sum(pr[k - before:k])) / before
        ma = mpf(sum(pr[k:k + after])) / after
        model = log(ma) / log(mb)
        rows.append((pr[k - 1], obs, model, obs / model))
    order = sorted(range(len(rows)), key=lambda i: rows[i][3], reverse=True)
    idx11 = [i for i, r in enumerate(rows) if r[0] == 11][0]
    rank11 = order.index(idx11) + 1
    qs = [r[3] for r in rows]
    return {
        "boundary_at_11": {"observed": mp.nstr(rows[idx11][1], digits), "model": mp.nstr(rows[idx11][2], digits),
                           "observed_over_model": mp.nstr(rows[idx11][3], digits)},
        "rank_of_q_at_11 (1 = largest)": f"{rank11} of {len(rows)}",
        "q_min": mp.nstr(min(qs), digits), "q_max": mp.nstr(max(qs), digits),
        "q_median": mp.nstr(sorted(qs)[len(qs) // 2], digits),
        "first_rows (boundary prime: observed, model)": {r[0]: (mp.nstr(r[1], digits), mp.nstr(r[2], digits))
                                                         for r in rows[:6]},
    }
