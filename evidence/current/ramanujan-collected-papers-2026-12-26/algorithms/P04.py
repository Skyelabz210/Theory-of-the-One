"""P04  Irregular numbers (J. Indian Math. Soc. 5 (1913) 105-106; Collected Papers pp. 20-21)

Euler-product identities with a_2, a_3, a_5, ... (one per prime).  Exact core: the identities are identities of
Dirichlet coefficients (coefficient of 1/m^s for every m), checked exactly up to N by building the formal Euler
products.  The numerical examples (values in pi) are checked with certified enclosures: partial products/sums plus
rigorous rational tail bounds, and Machin's bracket for pi.  No floating point.
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403

NDIR = 20000
PR = primes_upto(NDIR)


def euler_product(local, N=NDIR):
    """Dirichlet coefficients (index 1..N) of prod_p sum_e local(p, e) p^{-es}"""
    c = [0] * (N + 1)
    c[1] = 1
    for p in PR:
        if p > N:
            break
        new = c[:]
        for m in range(1, N // p + 1):
            if c[m] == 0:
                continue
            pe = p
            e = 1
            while m * pe <= N:
                w = local(p, e)
                if w:
                    new[m * pe] += c[m] * w
                pe *= p
                e += 1
        c = new
    return c


def omega_big(n):
    return sum(factorize(n).values())


def omega_small(n):
    return len(factorize(n))


def liouville(n):
    return (-1) ** omega_big(n)


def mobius(n):
    f = factorize(n)
    if any(e > 1 for e in f.values()):
        return 0
    return (-1) ** len(f)


_cache = {}


def coeffs(name):
    if name not in _cache:
        if name == "1":
            _cache[name] = euler_product(lambda p, e: 1)
        elif name == "lambda":
            _cache[name] = euler_product(lambda p, e: (-1) ** e)
        elif name == "sqfree":
            _cache[name] = euler_product(lambda p, e: 1 if e == 1 else 0)
        elif name == "mu":
            _cache[name] = euler_product(lambda p, e: -1 if e == 1 else 0)
    return _cache[name]


def dconv(a, b, N=NDIR):
    c = [0] * (N + 1)
    for i in range(1, N + 1):
        if a[i]:
            for j in range(1, N // i + 1):
                if b[j]:
                    c[i * j] += a[i] * b[j]
    return c


def r01():
    c = coeffs("1")
    ok = all(c[m] == 1 for m in range(1, NDIR + 1))
    return result(ok, "Dirichlet coefficients m = 1..%d" % NDIR,
                  "1/((1-a_2)(1-a_3)(1-a_5)...) = 1 + a_2 + a_3 + a_2a_2 + a_5 + a_2a_3 + a_7 + ...: every natural number once")


def r02():
    c = coeffs("lambda")
    ok = all(c[m] == liouville(m) for m in range(1, NDIR + 1))
    return result(ok, "m = 1..%d" % NDIR, "1/((1+a_2)(1+a_3)...) = 1 - a_2 - a_3 + a_2a_2 - a_5 + ...: sign (-1)^(number of prime factors)")


def r03():
    # (3) with a_p = p^{-n}: same coefficients as (1); certified at n = 2: prod_{p<=P} (1-p^-2)^-1 < pi^2/6
    PI = pi_interval(40)
    P = 2000
    prod = F(1)
    for p in PR:
        if p > P:
            break
        prod *= F(p * p, p * p - 1)
    z2 = i_scale(F(1, 6), i_mul(PI, PI))
    # tail: prod_{p>P} 1/(1-p^-2) <= prod_{m>P} m^2/(m^2-1) = (P+1)/P
    ok = prod <= z2[1] and z2[0] <= prod * F(P + 1, P) and r01()["holds"]
    return result(ok, "coefficients (as R01) + certified n = 2 with primes <= 2000",
                  "prod 1/(1-p^-n) = S_n: S_2 = pi^2/6 lies in [partial product, partial product * 2001/2000]")


def r04():
    lam = coeffs("lambda")
    sq = [0] * (NDIR + 1)
    k = 1
    while k * k <= NDIR:
        sq[k * k] = 1
        k += 1
    mu = coeffs("mu")
    ok = dconv(sq, mu) == lam
    return result(ok, "m = 1..%d" % NDIR, "prod 1/(1+p^-n) = S_{2n}/S_n: Liouville = (squares) * Moebius as Dirichlet series")


def _prod_enclosure(power, P=3000):
    """prod_p (1 + p^-power): partial product over p <= P, tail factor in [1, (P+1)/P] (power >= 2)"""
    prod = F(1)
    for p in PR:
        if p > P:
            break
        prod *= 1 + F(1, p ** power)
    return (prod, prod * F(P + 1, P))


def r05():
    PI = pi_interval(40)
    enc = _prod_enclosure(2)
    val = i_div(i_pt(15), i_mul(PI, PI))
    ok = enc[0] <= val[1] and val[0] <= enc[1]
    exact = (F(1, 6) / F(1, 90)) == 15          # S_2/S_4 = (pi^2/6)/(pi^4/90) = 15/pi^2
    return result(ok and exact, "certified, primes <= 3000", {"(1+1/2^2)(1+1/3^2)(1+1/5^2)... = 15/pi^2": ok,
                                                              "product": interval_str(enc, 6), "15/pi^2": interval_str(val, 6)})


def r06():
    PI = pi_interval(40)
    enc = _prod_enclosure(4)
    val = i_div(i_pt(105), i_pow(PI, 4))
    ok = enc[0] <= val[1] and val[0] <= enc[1]
    exact = (F(1, 90) / F(1, 9450)) == 105
    return result(ok and exact, "certified", {"(1+1/2^4)(1+1/3^4)... = 105/pi^4 (S_8 = pi^8/9450)": ok,
                                               "product": interval_str(enc, 10), "105/pi^4": interval_str(val, 10)})


def _sum_enclosure(pred, s, N=4000):
    """sum over m in 1..N with pred(m) of m^-s, plus tail in [0, 1/((s-1) N^(s-1))]"""
    S = F(0)
    for m in range(1, N + 1):
        if pred(m):
            S += F(1, m ** s)
    return (S, S + F(1, (s - 1) * N ** (s - 1)))


def r07():
    lam = coeffs("lambda")
    odd = [0] + [1 if lam[m] == -1 else 0 for m in range(1, NDIR + 1)]
    one = coeffs("1")
    # (S_n^2 - S_2n)/(2 S_n) = (S_n - S_2n/S_n)/2  -> coefficients (1 - lambda)/2
    ok = all(2 * odd[m] == one[m] - lam[m] for m in range(1, NDIR + 1))
    return result(ok, "m = 1..%d" % NDIR, "sum over numbers with an odd number of prime divisors = (S_n^2 - S_2n)/(2 S_n)")


def _odd_omega_big(m):
    return omega_big(m) % 2 == 1


def r08():
    PI = pi_interval(40)
    a = _sum_enclosure(_odd_omega_big, 2, 3000)
    va = i_scale(F(1, 20), i_mul(PI, PI))
    b = _sum_enclosure(_odd_omega_big, 4, 1500)
    vb = i_scale(F(1, 1260), i_pow(PI, 4))
    oka = a[0] <= va[1] and va[0] <= a[1]
    okb = b[0] <= vb[1] and vb[0] <= b[1]
    return result(oka and okb, "certified partial sums + tail",
                  {"1/2^2 + 1/3^2 + 1/5^2 + 1/7^2 + 1/8^2 + ... = pi^2/20": oka, "sum": interval_str(a, 6), "pi^2/20": interval_str(va, 6),
                   "1/2^4 + 1/3^4 + ... = pi^4/1260": okb, "sum4": interval_str(b, 10), "pi^4/1260": interval_str(vb, 10)})


def r09():
    sq = coeffs("sqfree")
    mu = coeffs("mu")
    ok = all(sq[m] == abs(mobius(m)) for m in range(1, NDIR + 1)) and all(mu[m] == mobius(m) for m in range(1, NDIR + 1))
    return result(ok, "m = 1..%d" % NDIR, "(1+a_2)(1+a_3)... = sum over squarefree; (1-a_2)(1-a_3)... = sum with Moebius signs")


def r10():
    sq = coeffs("sqfree")
    sqs = [0] * (NDIR + 1)
    k = 1
    while k * k <= NDIR:
        sqs[k * k] = 1
        k += 1
    mu = coeffs("mu")
    mu_sq = [0] * (NDIR + 1)
    k = 1
    while k * k <= NDIR:
        mu_sq[k * k] = mobius(k)
        k += 1
    ok = dconv(coeffs("1"), mu_sq) == sq
    return result(ok, "m = 1..%d" % NDIR, "1 + 1/2^n + 1/3^n + 1/5^n + 1/6^n + 1/7^n + ... (squarefree) = S_n/S_2n")


def r11():
    sq = coeffs("sqfree")
    mu = coeffs("mu")
    oddsq = [0] + [1 if (sq[m] and omega_small(m) % 2 == 1) else 0 for m in range(1, NDIR + 1)]
    ok = all(2 * oddsq[m] == sq[m] - mu[m] for m in range(1, NDIR + 1))
    PI = pi_interval(40)
    pred = lambda m: abs(mobius(m)) == 1 and omega_small(m) % 2 == 1
    a = _sum_enclosure(pred, 2, 3000)
    va = i_div(i_pt(F(9, 2)), i_mul(PI, PI))
    b = _sum_enclosure(pred, 4, 1500)
    vb = i_div(i_pt(F(15, 2)), i_pow(PI, 4))
    oka = a[0] <= va[1] and va[0] <= a[1]
    okb = b[0] <= vb[1] and vb[0] <= b[1]
    return result(ok and oka and okb, "coefficients m <= %d; examples certified" % NDIR,
                  {"(12) 1/2^n + 1/3^n + 1/5^n + 1/7^n + ... + 1/30^n + ... = 1/2 (S_n/S_2n - 1/S_n)": ok,
                   "(13) = 9/(2 pi^2)": oka, "sum": interval_str(a, 6), "(14) = 15/(2 pi^4)": okb, "sum4": interval_str(b, 10)})


def r12():
    sq = coeffs("sqfree")
    ok = all((1 - sq[m]) == (0 if abs(mobius(m)) else 1) for m in range(1, NDIR + 1))
    PI = pi_interval(40)
    a = _sum_enclosure(lambda m: mobius(m) == 0, 2, 3000)
    va = i_sub(i_scale(F(1, 6), i_mul(PI, PI)), i_div(i_pt(15), i_mul(PI, PI)))
    oka = a[0] <= va[1] and va[0] <= a[1]
    return result(ok and oka, "coefficients m <= %d; n = 2 certified" % NDIR,
                  {"1/4^n + 1/8^n + 1/9^n + 1/12^n + ... = S_n - S_n/S_2n": ok, "n=2: pi^2/6 - 15/pi^2": oka,
                   "sum": interval_str(a, 6), "value": interval_str(va, 6)})


def seq_liouville(n):
    return liouville(n + 1)


def seq_mobius(n):
    return mobius(n + 1)


def seq_sqfree(n):
    return abs(mobius(n + 1))


def seq_odd_omega(n):
    return 1 if omega_big(n + 1) % 2 else 0


def seq_odd_sqfree(n):
    m = n + 1
    return 1 if (mobius(m) != 0 and omega_small(m) % 2 == 1) else 0


CHECKS = {"P04-R01": r01, "P04-R02": r02, "P04-R03": r03, "P04-R04": r04, "P04-R05": r05, "P04-R06": r06,
          "P04-R07": r07, "P04-R08": r08, "P04-R09": r09, "P04-R10": r10, "P04-R11": r11, "P04-R12": r12}

SEQUENCES = {"P04-R02_liouville_lambda(n+1)": (seq_liouville, 100),
             "P04-R09_mobius_mu(n+1)": (seq_mobius, 100),
             "P04-R10_squarefree_indicator(n+1)": (seq_sqfree, 100),
             "P04-R07_odd_number_of_prime_divisors_indicator(n+1)": (seq_odd_omega, 100),
             "P04-R11_squarefree_with_odd_number_of_primes_indicator(n+1)": (seq_odd_sqfree, 100)}


def run_all():
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:
            r = result(False, "exception", repr(ex))
        out.append({"id": rid, **r})
    return out


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r, default=str))
