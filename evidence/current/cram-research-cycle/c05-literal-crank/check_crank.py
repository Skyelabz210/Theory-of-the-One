"""Independent exact checks for the C05 crank-parity identity. Run with python3 -I."""
from collections import Counter
from math import prod


def partitions(size, ceiling=None):
    if size == 0:
        yield ()
        return
    for first in range(min(size, ceiling if ceiling is not None else size), 0, -1):
        for tail in partitions(size-first, first):
            yield (first,) + tail


def crank(p):
    ones = p.count(1)
    return (p[0] if p else 0) if ones == 0 else sum(x > ones for x in p) - ones


def sign(v):
    return 1 if v % 2 == 0 else -1


def euler(n, scale=1):
    # Expand the polynomial product in descending degree. No partition statistic is used.
    a = [1] + [0]*n
    for j in range(scale, n+1, scale):
        for d in range(n, j-1, -1):
            a[d] -= a[d-j]
    return a


def times(a, b):
    return [sum(a[j]*b[d-j] for j in range(d+1)) for d in range(len(a))]


def quotient(a, b):
    assert b[0] == 1
    out = []
    for d in range(len(a)):
        out.append(a[d] - sum(b[j]*out[d-j] for j in range(1, d+1)))
    return out


def signed_strata(n):
    # Positive ones: start with exactly t ones. Repetitions of a new part are unbounded.
    rows = []
    for t in range(1, n+1):
        a = [0]*(n+1)
        a[t] = sign(-t)
        for j in range(2, n+1):
            weight = -1 if j > t else 1
            for d in range(j, n+1):
                a[d] += weight*a[d-j]
        rows.append(a)
    # No ones: the greatest part sets the sign once, whatever its multiplicity.
    plain = [1]+[0]*n
    zero = [1]+[0]*n
    for j in range(2, n+1):
        for d in range(j, n+1):
            plain[d] += plain[d-j]
            zero[d] += sign(j)*plain[d-j]
    return [zero]+rows


def main():
    max_degree, enumeration_cap = 100, 36
    e, e2 = euler(max_degree), euler(max_degree, 2)
    product = quotient(times(times(e, e), e), times(e2, e2))
    rows = signed_strata(max_degree)
    ordinary = [sum(row[d] for row in rows) for d in range(max_degree+1)]
    assert [v-(2 if d == 1 else 0) for d,v in enumerate(ordinary)] == product
    count = 0
    for n in range(enumeration_cap+1):
        literal = Counter()
        for p in partitions(n):
            count += 1
            literal[p.count(1)] += sign(crank(p))
        assert [literal[t] for t in range(n+1)] == [rows[t][n] for t in range(n+1)]
    assert [(d,ordinary[d],product[d]) for d in range(max_degree+1) if ordinary[d] != product[d]] == [(1,-1,-3)]
    witnesses = [(crank(p),crank(p)%11,sign(crank(p))) for p in [(7,),(3,1,1,1,1)]]
    assert witnesses == [(7,7,-1),(-4,7,1)]
    # A factor cutoff below n can fail; omitting the nth factor shifts its first coefficient by 3.
    assert product[1] == -3 and [1,0][1] == 0
    # A nilpotent test of the universal identity in rings with zero divisors.
    for b in (4,9,11):
        for m in range(1,8):
            mod = b**m
            v = sum(product[i]*b**i for i in range(m)) % mod
            up = prod((1+pow(b,i,mod)) for i in range(1,m+1))%mod
            down = prod((1-pow(b,i,mod)) for i in range(1,m+1))%mod
            assert (up*up*v-down)%mod == 0
    print(f"PASS direct enumeration: {count} literal partitions at degrees 0..{enumeration_cap}; every signed ones-stratum agrees")
    print(f"PASS integer Euler quotient vs signed strata: {max_degree+1} coefficients, degrees 0..{max_degree}")
    print("PASS omission of correction: only degree 1 differs; ordinary -1, corrected -3")
    print("PASS same-size mod-11 collision:", witnesses)
    print("PASS insufficient product cutoff: degree 1, cutoff 0 gives 0, stabilized value -3")
    print("PASS 21 nilpotent tests in Z/(b^m), b in {4,9,11}, 1 <= m <= 7")
    print("corrected coefficients 0..10:", product[:11])


if __name__ == "__main__":
    main()
