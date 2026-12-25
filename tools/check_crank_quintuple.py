"""Independent coefficient replay of both sides of C05. Python standard library."""
from collections import Counter
from math import isqrt

D = 320


def multiply_laurent(rows, degree, charge):
    for d in range(D, degree - 1, -1):
        # A degree-zero factor reads the previous row before updating it.
        for c, value in list(rows[d - degree].items()):
            rows[d][c + charge] -= value
            if not rows[d][c + charge]:
                del rows[d][c + charge]


def jacobi_product(gap, first, charge):
    rows = [Counter() for _ in range(D + 1)]
    rows[0][0] = 1
    for degree in range(first, D + 1, gap):
        multiply_laurent(rows, degree, charge)
    for degree in range(gap - first, D + 1, gap):
        multiply_laurent(rows, degree, -charge)
    for degree in range(gap, D + 1, gap):
        multiply_laurent(rows, degree, 0)
    return rows


def jacobi_sum(gap, first, charge):
    rows = [Counter() for _ in range(D + 1)]
    for m in range(-D - 2, D + 3):
        d = gap * m * (m - 1) // 2 + first * m
        if d <= D:
            rows[d][charge * m] = (-1 if m % 2 else 1)
    return rows


def laurent_convolution(left, right):
    out = [Counter() for _ in range(D + 1)]
    for i, a in enumerate(left):
        if not a:
            continue
        for j, b in enumerate(right[:D + 1 - i]):
            for x, v in a.items():
                for y, w in b.items():
                    out[i + j][x + y] += v * w
    return out


def apply_binomial(values, stride, divide=False):
    order = range(stride, len(values)) if divide else range(len(values)-1, stride-1, -1)
    for i in order:
        values[i] += values[i-stride] if divide else -values[i-stride]


def ordinary_partitions(n, maximum):
    if n == 0:
        yield ()
    else:
        for p in range(min(n, maximum), 0, -1):
            for tail in ordinary_partitions(n-p, p):
                yield (p,) + tail


def crank(parts):
    ones = parts.count(1)
    if ones:
        return sum(x > ones for x in parts) - ones
    return max(parts, default=0)


def main():
    j = jacobi_product(1, 0, 1)
    k = jacobi_product(2, 1, 2)
    e = jacobi_product(6, 4, 1)
    for actual, params in [(j,(1,0,1)),(k,(2,1,2)),(e,(6,4,1))]:
        assert actual == jacobi_sum(*params)
    # Evaluate the third rectangle at t=1; (q⁴,q²,q⁶;q⁶) = E(q²).
    residual = [sum(row.values()) for row in e]
    even_euler = [1] + [0]*D
    for i in range(2,D+1,2):
        apply_binomial(even_euler,i)
    assert residual == even_euler
    left = laurent_convolution(j,k)
    right = [Counter() for _ in range(D+1)]
    for z in range(-D-2,D+3):
        p = z*(3*z+1)//2
        if p <= D:
            for d, v in enumerate(even_euler[:D+1-p]):
                if v:
                    right[d+p][-3*z] += v
                    right[d+p][3*z+1] -= v
    assert left == right
    unary = []
    for n in range(D+1):
        root = isqrt(24*n+1)
        if root*root != 24*n+1:
            unary.append(0)
        else:
            assert root%6 in (1,5)
            unary.append(root if root%6 == 1 else -root)
    jet = [sum(c*v for c,v in row.items()) for row in left]
    assert all(sum(row.values()) == 0 for row in left)
    assert jet == [-sum(even_euler[r]*unary[d-r] for r in range(d+1)) for d in range(D+1)]
    corrected = [1] + [0]*D
    for i in range(1,D+1):
        for _ in range(3):
            apply_binomial(corrected,i)
        for _ in range(2):
            apply_binomial(corrected,2*i,divide=True)
    partitions = 0
    for n in range(27):
        terms = [1 if crank(p)%2 == 0 else -1 for p in ordinary_partitions(n,n)]
        partitions += len(terms)
        assert sum(terms) - 2*(n==1) == corrected[n]
    weighted = corrected[:]
    for i in range(1,D+1):
        for _ in range(2):
            apply_binomial(weighted,i)
    assert weighted == unary
    assert crank((1,)) == -1 and corrected[1] == -3 and unary[1] == -5
    missing_euler = next(i for i in range(D+1) if jet[i] != -unary[i])
    assert missing_euler == 2 and jet[2] == -6 and unary[2] == 7
    # At d=1,c=2 the two representatives are (m,j)=(2,0),(0,1).
    assert j[1][2]*k[0][0] == 1 and j[0][0]*k[1][2] == -1 and not left[1][2]
    assert -3*(-1) - (3*(-1)+1) == 5 and unary[1] == -5
    print(f"PASS 3 independent Laurent products and sums, degrees 0..{D}")
    print("PASS JK charge-by-charge, residual E(q²), constant jet and linear jet")
    print(f"PASS {partitions} literal ordinary partitions at n=0..26; singleton -1 -> -3")
    print(f"PASS E(q)² corrected ordinary vs literal signed square at all {D+1} degrees")
    print("CONTROLS d=1,c=2 omitted partner leaves +1; omitting E(q²) first fails at d=2 (-6 vs -7); dropping sign gives +5 vs -5 at d=1")


if __name__ == "__main__":
    main()
