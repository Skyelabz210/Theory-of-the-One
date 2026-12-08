"""Independent integer coefficient controls. Requires Python 3 only."""
from math import isqrt


def increasing_partitions(n, least=1):
    if n == 0:
        yield ()
        return
    for first in range(least, n + 1):
        for tail in increasing_partitions(n - first, first):
            yield (first,) + tail


def sign(n):
    return 1 if n % 2 == 0 else -1


def square_terms(cap):
    # Direct expansion of (1+t)^(-2), separately from the Lean recurrence.
    prod = [1] + [0] * cap
    result = [1] + [0] * cap
    slices = {0: tuple(result)}
    for d in range(1, isqrt(cap) + 1):
        next_prod = [0] * (cap + 1)
        for n in range(cap + 1):
            next_prod[n] = sum(sign(h) * (h + 1) * prod[n - d*h]
                               for h in range(n//d + 1))
        prod = next_prod
        term = [0] * (d*d) + prod[:cap + 1 - d*d]
        slices[d] = tuple(term)
        result = [x+y for x, y in zip(result, term)]
    return result, slices


def main(cap=42):
    coefficients, slices = square_terms(cap)
    product = [1] + [0] * cap
    for j in range(1, cap + 1):
        for n in range(j, cap + 1):
            product[n] += product[n-j]
    counts, values = [], []
    sector_tests = 0
    for n in range(cap + 1):
        count, weighted = 0, 0
        by_depth = [0] * len(slices)
        for p in increasing_partitions(n):
            count += 1
            rank = (p[-1] if p else 0) - len(p)
            weighted += sign(rank)
            depth = sum(row >= i for i, row in enumerate(reversed(p), 1))
            by_depth[depth] += sign(rank)
        assert (count, weighted) == (product[n], coefficients[n])
        for d, observed in enumerate(by_depth):
            assert observed == slices[d][n]
            sector_tests += 1
        counts.append(count)
        values.append(weighted)
    assert counts[:5] == [1,1,2,3,5] and values[:5] == [1,1,-2,3,-3]
    assert values[1] != sign(-1)  # ordinary singleton crank
    assert values[2] != counts[2]
    assert values[4] - slices[2][4] == -4  # omit the square [2,2]
    assert sign(12-1) == -1 and sign((12-1) % 11) == 1
    pairs = list(increasing_partitions(8))
    two_rows = [(8,), (1,1,1,1,2,2)]
    assert all(p in pairs for p in two_rows)
    rk = [p[-1]-len(p) for p in two_rows]
    assert rk == [7,-4] and rk[0] % 11 == rk[1] % 11 and sign(rk[0]) != sign(rk[1])
    print('fixed-degree alias: n=8, ranks 7 and -4, shared mod-11 bin 7, signs -1 and +1')
    print('degrees 0..%d; literal partitions %d; separate depth comparisons %d' %
          (cap, sum(counts), sector_tests))
    print('n      ', [0,1,2,3,4,12,24,cap])
    print('P      ', [counts[i] for i in (0,1,2,3,4,12,24,cap)])
    print('f      ', [values[i] for i in (0,1,2,3,4,12,24,cap)])
    print('controls passed: empty, singleton crank substitution, unsigned weight, '
          'missing 2x2, loss of rank parity upon reduction mod 11')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable Python assertions')
    main()
