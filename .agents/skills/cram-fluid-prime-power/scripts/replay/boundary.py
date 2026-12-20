"""Checks at the unreduced integer boundary and an exact affine collision."""

from fractions import Fraction
from hashlib import sha256
from math import gcd, lcm, prod
from random import Random

from gmpy2 import mpq, mpz, remove
from supplied import cram_native_f as native
from supplied import fl


SAFE = (2, 3, 5, 7, 11, 13)
M = prod(SAFE)


def digest(n):
    n = int(n)
    data = abs(n).to_bytes(max(1, (abs(n).bit_length()+7)//8), "big")
    return sha256((b"-" if n < 0 else b"+") + data).hexdigest()


def preimages():
    first = (30_000,30_000,-60_000,-50_000,50_000,0,7)
    second = (-45_000,-45_000,90_000,25_000,-25_000,0,7)
    def output(z):
        d, j, D = z[:3], z[3:6], z[6]
        assert sum(d) == sum(j) == 0 and min(10_000*D+n for n in d) > 0
        assert gcd(*z) == 1
        ds, js, den = native.hstep(d, j, D, None)
        physical = fl.rstep([Fraction(n,D) for n in d], [Fraction(n,D) for n in j])
        assert all(Fraction(n,den) == y for n,y in zip(ds+js, physical[0]+physical[1]))
        return ds+js+[den]
    a, b = output(first), output(second)
    assert a == b and first != second
    u = Fraction(10001,10000)
    center = 30_000*(u+1/u)/(2*(u*u+1+1/(u*u)))
    rows = []
    for rho in (center*u, center/u):
        d, j = rho-10_000, center-rho
        rows.append((d,d,-2*d,j,-j,0))
    den = lcm(*(Fraction(x).denominator for row in rows for x in row))
    weak = [tuple(int(den*v) for v in row)+(den,) for row in rows]
    assert max(abs(x) for row in rows for x in row) < 3
    assert weak[0] != weak[1] and output(weak[0]) == output(weak[1])
    # Finite rational readings have a separate ambiguity even when both
    # candidate denominators are units in every supplied reading.
    period = M*M
    common = period*(period+1)+1
    full_read = [(x,-x,0,0,0,0,common) for x in (1,1+period)]
    assert all(gcd(*z) == 1 and min(10_000*common+n for n in z[:3]) > 0 for z in full_read)
    assert gcd(common,period) == 1 and Fraction(1,common) != Fraction(1+period,common)
    assert all((x-y) % period == 0 for x,y in zip(*full_read))
    return {"inputs": [first,second], "common_unreduced_output": a,
            "weak_pair_parameter":"10001/10000", "weak_pair_common_denominator":den,
            "finite_read_period": period, "finite_read_common_denominator": common}


def verify():
    d, j, den = [mpz(1),mpz(-1),mpz(0)], [mpz(0)]*3, mpz(1)
    rd, rj = [mpq(1),mpq(-1),mpq(0)], [mpq(0)]*3
    mods = [M, M*M] + [p*p for p in SAFE]
    lanes = {q: (d, j, den) for q in mods}
    b, prefix = 1, []
    # Keep the wide integer valuation audit outside all modular producers.
    common_orders = {p: 0 for p in SAFE}
    spent = {p: 0 for p in SAFE}
    for t in range(1, 11):
        d, j, den = native.hstep(d, j, den, None)
        rd, rj = fl.rstep(rd, rj)
        full = d+j+[den]
        assert all(n*v.denominator == den*v.numerator for n,v in zip(d+j,rd+rj))
        b = 4*b + native.BOUND_C
        assert max(abs(x).bit_length() for x in full) <= b
        for p in SAFE:
            physical_pole = max(0, *(int(remove(v.denominator,p)[1]) for v in rd+rj))
            content = int(remove(den,p)[1]) - physical_pole
            shift = content - 4*common_orders[p]
            assert shift >= 0
            common_orders[p] = content
            spent[p] += shift
        lanes = {q: native.hstep(*v, q) for q,v in lanes.items()}
        flat = {q: dv+jv+[D] for q,(dv,jv,D) in lanes.items()}
        upper = []
        for i, x in enumerate(full):
            r, z = flat[M][i], flat[M*M][i]
            gap = z-r
            for p in SAFE:
                assert gap % p == 0
                gap //= p
            assert 0 <= gap < M and gap == (x//M) % M
            upper.append(int(gap))
            for p in SAFE:
                y = flat[p*p][i]
                assert (y-y%p)//p == (x//p) % p
                assert (r+M*gap-y) % (p*p) == 0
        prefix.append({"step":t, "unreduced_D_bits":den.bit_length(),
                       "max_reduced_denominator_bits":max(x.denominator.bit_length() for x in rd+rj),
                       "base_30030_upper_digit":upper})

    # Standalone bounded two-lane recovery. Moduli depend only on the recurrence bound.
    primary, adjacent = native.fresh_star((b+1)//2+6, Random(20261206))
    assert primary*adjacent > 4*(mpz(1)<<b)
    left, right = native.run_lane(primary,10), native.run_lane(adjacent,10)
    reads = native.read_pair(left, right, primary, adjacent)
    assert all(row[3] == x for row,x in zip(reads,full))
    assert all(native.view_of(k,r,primary,M*M) == x % (M*M)
               for (k,r,_,_),x in zip(reads,full))
    assert all(x % M == (x+M) % M and (x//M) % M != ((x+M)//M) % M for x in full)
    return {"prefix":prefix, "step10_bound_bits":b, "step10_primary_bits":primary.bit_length(),
            "step10_pair_window_bits":(primary*adjacent).bit_length(),
            "seven_signed_digests_at_10":[digest(x) for x in full],
            "reduced_rational_checks":60, "base_30030_digit_checks":70,
            "local_second_digit_checks":420, "raw_common_orders_at_10":common_orders,
            "cumulative_shifts_at_10":spent, "preimage_collision":preimages()}
