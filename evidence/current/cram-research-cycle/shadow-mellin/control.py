"""Exact interval quadrature on the physical ray, plus independent Dirichlet controls at s=2."""
from fractions import Fraction as Q
from math import factorial, gcd, prod

BASIS = (2, 3, 5, 7, 11, 13)
GRID = 4096
PREC = 10**36
ROOT_LIMIT = 1100


def arctan_interval(b):
    terms = [Q((-1)**k, (2*k+1)*b**(2*k+1)) for k in range(12)]
    return sum(terms), sum(terms[:-1])


def pi_interval():
    a, b = arctan_interval(5)
    c, d = arctan_interval(239)
    lo, hi = 16*a - 4*d, 16*b - 4*c
    assert 3 < lo < hi < Q(22, 7)
    return lo, hi


def scaled_int(x, up=False):
    return -((-x.numerator)//x.denominator) if up else x.numerator//x.denominator


def exp_step(Clo, Chi):
    def partial(x, k):
        return sum((-x)**j / factorial(j) for j in range(k+1))
    assert 0 < Clo <= Chi < GRID
    return (scaled_int(PREC*partial(Chi/GRID, 7)),
            scaled_int(PREC*partial(Clo/GRID, 8), up=True))


def physical_kernel(decay_multiple):
    """Enclose (2π)^2 ∫_0^∞ v exp(-decay_multiple*π*v)dv, without using its value."""
    pi_lo, pi_hi = pi_interval()
    elo, ehi = exp_step(decay_multiple*pi_lo, decay_multiple*pi_hi)
    lo = hi = PREC
    lower_sum = upper_sum = 0
    for j in range(4*GRID):
        next_lo = lo*elo//PREC
        next_hi = (hi*ehi + PREC-1)//PREC
        # On this cell integrate v exactly and bound the decreasing exponential by endpoints.
        lower_sum += (2*j+1)*next_lo
        upper_sum += (2*j+1)*hi
        lo, hi = next_lo, next_hi
    scale = 2*PREC*GRID*GRID
    left, right = Q(lower_sum, scale), Q(upper_sum, scale)
    # On [4+k,5+k], v≤5+k and exp(-C*k)≤2^-k. The envelope sums to 12.
    right += Q(12*hi, PREC)
    return (2*pi_lo)**2*left, (2*pi_hi)**2*right


def mul_intervals(i, j):
    products = [a*b for a in i for b in j]
    return min(products), max(products)


def samples():
    sums = [Q(0), Q(0), Q(0)]
    assert prod(BASIS) == 30030
    for j in range((-ROOT_LIMIT-1)//6, ROOT_LIMIT//6+1):
        m = 6*j+1
        if abs(m) > ROOT_LIMIT:
            continue
        lanes = tuple(m % b for b in BASIS)
        # x=n²y in the physical-ray quadrature gives y dy = x dx / n⁴.
        contribution = Q(4*m,m**4)
        sums[0] += contribution
        sums[1 if lanes[4] == 0 else 2] += contribution
    return sums


def reference():
    # Independent odd character induced from mod 3, with the exact factor at 11.
    R = 1200
    total = 4*sum((Q(1 if n%3 == 1 else -1, n**3)
                   for n in range(1,R+1) if gcd(n,6)==1),Q(0))
    c = Q(2, R*R)
    whole = total-c, total+c
    return [whole, mul_intervals(whole, (Q(-1,1331),)*2),
            mul_intervals(whole, (Q(1332,1331),)*2)]


def overlap(i,j):
    return max(i[0],j[0]) <= min(i[1],j[1])


def outward(i, scale=10**7):
    return (scaled_int(i[0]*scale), scaled_int(i[1]*scale, up=True))


def main():
    k = physical_kernel(2)
    bad_k = physical_kernel(1)
    assert k[0] < 1 < k[1] and bad_k[0] < 4 < bad_k[1]
    assert not overlap(k, bad_k)
    ref = reference()
    vals = []
    for label,total,baseline in zip(('full','zero','complement'), samples(),ref):
        t = Q(2,ROOT_LIMIT**2)  # 4∑_{n>N} n^-3 ≤ 2/N²; valid on every subset.
        obs = mul_intervals((total-t,total+t),k)
        bad = mul_intervals((total-t,total+t),bad_k)
        assert overlap(obs,baseline)
        assert not overlap(bad,baseline)
        vals.append(obs)
        print(f'{label} physical / Dirichlet intervals, endpoints in 1e-7 units: {outward(obs)} / {outward(baseline)}')
    assert vals[1][1] < 0 and not overlap(vals[1],(-ref[1][1],-ref[1][0]))
    assert abs(vals[0][0]-vals[0][1]) < Q(1,100)
    a,b=1,1-prod(BASIS)
    assert a%6==b%6==1 and all(a%p==b%p for p in BASIS) and 4*a != 4*b
    print(f'4096 cells/unit, physical v in [0,4] plus infinite-tail enclosure, roots through {ROOT_LIMIT}.')
    print('Wrong π-only physical decay rejected for all three integrals; opposite selected sign rejected.')
    print('PASS')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main()
