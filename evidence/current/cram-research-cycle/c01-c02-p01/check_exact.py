from collections import Counter
from itertools import combinations_with_replacement


def partitions(size):
    for length in range(size + 1):
        for parts in combinations_with_replacement(range(1, size + 1), length):
            if sum(parts) == size:
                yield parts[::-1]


def rank(parts):
    return (parts[0] if parts else 0) - len(parts)


def crank(parts):
    ones = parts.count(1)
    if ones:
        return sum(part > ones for part in parts) - ones
    return parts[0] if parts else 0


rows = sorted(partitions(6), reverse=True)
by_crank = [
    (5, 1), (3, 2, 1), (2, 2, 2), (3, 3), (4, 2), (1,)*6,
    (6,), (2, 1, 1, 1, 1), (3, 1, 1, 1), (2, 2, 1, 1), (4, 1, 1),
]
assert len(rows) == len(set(rows)) == 11
assert sorted(rows, key=lambda parts: crank(parts) % 11) == by_crank
rank_bins = Counter(rank(parts) % 11 for parts in rows)
assert [rank_bins[r] for r in range(11)] == [1, 2, 1, 1, 0, 1, 1, 0, 1, 1, 2]
assert [r for r in range(11) if not rank_bins[r]] == [4, 7]
for parts in rows:
    conjugate = tuple(sum(part > i for part in parts) for i in range(parts[0]))
    assert conjugate in rows and rank(conjugate) == -rank(parts)
    print(f"{str(parts):20} rank={rank(parts):2} crank={crank(parts):2}")
nearby = Counter(crank(parts) % 11 for parts in partitions(5))
assert nearby[5] == 1 and nearby[2] == 0
assert list(partitions(1)) == [(1,)]
assert (rank((1,)), crank((1,)), crank((1,)) % 11) == (0, -1, 10)
assert -1 + (-1) - 1 == -3
print("C01/C02: exact fibers, rank holes, conjugation, size-five and singleton controls passed")

limit = 120
euler_product = [1] + [0] * limit
coin_change = [1] + [0] * limit
for part in range(1, limit + 1):
    for degree in range(limit, part - 1, -1):
        euler_product[degree] -= euler_product[degree - part]
    for degree in range(part, limit + 1):
        coin_change[degree] += coin_change[degree - part]

offsets = [(k * (3*k - 1) // 2, k * (3*k + 1) // 2, (-1)**k)
           for k in range(1, limit + 1)]
assert offsets[:3] == [(1, 2, -1), (5, 7, 1), (12, 15, -1)]
signed_euler = [1] + [0] * limit
for k, (low, high, sign) in enumerate(offsets, start=1):
    assert (24*low + 1, 24*high + 1) == ((6*k- 1)**2, (6*k+ 1)**2)
    for shift in (low, high):
        if shift <= limit:
            signed_euler[shift] += sign
assert signed_euler == euler_product

def coefficient(values, index):
    return values[index] if index >= 0 else 0

recurrence = [1]
for n in range(1, limit + 1):
    recurrence.append(sum(-sign * (coefficient(recurrence, n-low)
                                   + coefficient(recurrence, n-high))
                          for low, high, sign in offsets))
assert recurrence == coin_change
assert [sum(signed_euler[k]*coin_change[n-k] for k in range(n+1))
        for n in range(limit+1)] == [1] + [0]*limit
assert coefficient(coin_change, -1) == 0
assert recurrence[:11] == [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42]
print(f"P01 finite controls: independent product, recurrence, coin change and convolution agree through degree {limit}")
