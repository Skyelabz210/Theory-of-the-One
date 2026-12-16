"""Exact finite-ring controls for the C05 composition. Python standard library."""
from math import isqrt, prod


def unary(d):
    m = isqrt(24*d+1)
    if m*m != 24*d+1:
        return 0
    return m if m % 6 == 1 else -m


def sign(m):
    return 1 if m % 2 == 0 else -1


def run():
    cases = nonzero = unit_rings = 0
    for D in range(13):
        width = 2*D+2
        charges = range(-width,width+1)
        # Exponents from the independent bilateral sums, in the order J, K, residual.
        costs = [(m*(m-1)//2,m*m,3*m*m+m) for m in charges]
        for L in range(1,97):
            for q in range(L):
                if pow(q,D+1,L):
                    continue
                cases += 1
                nonzero += q != 0
                unit_rings += L == 1
                e = prod(1-pow(q,i,L) for i in range(1,D+2)) % L
                even = prod(1-pow(q,2*i,L) for i in range(1,D+2)) % L
                odd = prod(1-pow(q,2*i+1,L) for i in range(D+1)) % L
                j, dj, k, dk, residual = (0,)*5
                for m,(a,b,c) in zip(charges,costs):
                    sa, sb, sc = (sign(m)*pow(q,i,L) for i in (a,b,c))
                    j += sa
                    dj += m*sa
                    k += sb
                    dk += 2*m*sb
                    residual += sc
                u = sum(unary(d)*pow(q,d,L) for d in range(D+1)) % L
                assert j % L == 0
                assert dj % L == (-e**3) % L
                assert k % L == (even*odd**2) % L
                assert residual % L == even
                assert (dj*k+j*dk+residual*u) % L == 0
                assert (even**2*u-e**5) % L == 0
    assert cases and nonzero and unit_rings == 13
    print(f"PASS {cases} finite-ring evaluations, including {nonzero} nonzero q and {unit_rings} trivial-ring cases")
    # D=2, q=2 in Z/8. Reversing the unary sign at d=1 changes the result.
    assert (sum(unary(d)*2**d for d in range(3)) % 8) == 3
    assert (sum((abs(unary(d)) if d==1 else unary(d))*2**d for d in range(3)) % 8) == 7
    # Empty higher cutoff cannot excuse use of nonnilpotent q in the polynomial identity.
    D,L,q = 1,5,2
    assert pow(q,D+1,L) != 0
    e = prod(1-q**i for i in range(1,D+2))
    even = prod(1-q**(2*i) for i in range(1,D+2))
    assert (even**2*(1-5*q)-e**5) % L != 0
    print("CONTROLS wrong d=1 sign at (D,L,q)=(2,8,2) gives 7 in place of 3; dropping nilpotence fails at (1,5,2)")


if __name__ == "__main__":
    run()
