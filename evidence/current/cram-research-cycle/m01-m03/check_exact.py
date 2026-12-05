"""Convolution oracle using the literal paper indices and integer coefficients."""
from collections import defaultdict
from pathlib import Path
import sys


def mul(left, right, limit):
    out = [0] * (limit + 1)
    for i, a in enumerate(left):
        if a != 0:
            for j, b in enumerate(right[:limit - i + 1]):
                out[i + j] += a * b
    return out


def inverse_coefficients(poly, limit):
    assert poly[0] == 1
    factors = [(i, a) for i, a in enumerate(poly) if i and a]
    out = [1]
    for d in range(1, limit + 1):
        out.append(-sum(a * out[d-i] for i, a in factors if d >= i))
    return out


def shift_poly(stride, factor):
    return [factor[0]] + [a for coefficient in factor[1:]
                           for a in [0] * (stride - 1) + [coefficient]]


def polynomial(strides, factor):
    return [(stride, factor, False) for stride in strides]


def reciprocal(strides, factor):
    return [(stride, factor, True) for stride in strides]


def source_term(name, n):
    plus, minus = (1, 1), (1, -1)
    if name == "f":
        return n*n, reciprocal(range(1, n+1), (1, 2, 1))
    if name == "phi":
        return n*n, reciprocal(range(2, 2*n+1, 2), plus)
    if name == "psi":
        return n*n, reciprocal(range(1, 2*n, 2), minus)
    if name == "chi":
        return n*n, reciprocal(range(1, n+1), (1, -1, 1))
    if name == "calF0":
        return n*n, reciprocal(range(n+1, 2*n+1), minus)
    if name == "calF1":
        return n*n, reciprocal(range(n, 2*n), minus)
    if name == "calF2":
        return n*(n+1), reciprocal(range(n+1, 2*n+2), minus)

    label, group = name[:-1], int(name[-1])
    if label == "f":
        return n*(n+group), reciprocal(range(1, n+1), plus)
    if label == "phi":
        return (n+group)**2, polynomial(range(1, 2*n, 2), plus)
    if label == "psi":
        k = n + 1 - group
        return k*(k+1)//2, polynomial(range(1, n+1), plus)
    if label == "chi":
        return n, reciprocal(range(n+1, 2*n+1+group), minus)
    if label == "F":
        return 2*n*(n+group), reciprocal(range(1, 2*(n+group), 2), minus)
    raise AssertionError(name)


def series(name, limit):
    out = [0] * (limit + 1)
    for n in range(int(name in ("psi", "calF1")), limit + 1):
        degree, factors = source_term(name, n)
        if degree > limit:
            break
        rest = limit - degree
        product = [1]
        for stride, factor, inverse in factors:
            poly = shift_poly(stride, factor)
            if inverse:
                poly = inverse_coefficients(poly, rest)
            product = mul(product, poly, rest)
        for i, value in enumerate(product):
            out[degree + i] += value
    return out


def signed_argument(a):
    return [a_d * (-1)**d for d, a_d in enumerate(a)]


def euler_weight(a):
    result = a[:]
    for stride in range(1, len(a)):
        for d in range(len(a)-1, stride-1, -1):
            result[d] -= result[d-stride]
    return result


names = (
    "f", "phi", "psi", "chi", "f0", "phi0", "psi0", "chi0", "F0",
    "f1", "phi1", "psi1", "chi1", "F1", "calF0", "calF1", "calF2",
)
seen_coeff, seen_summand = defaultdict(set), defaultdict(set)
limit = 108
oracle = {name: series(name, limit) for name in names}
for line in Path(sys.argv[1]).read_text().splitlines():
    tag, name, index, *data = line.split(",")
    index = int(index)
    data = tuple(map(int, data))
    if tag == "C":
        assert index not in seen_coeff[name]
        assert data == (oracle[name][index],), (tag, name, index, data, oracle[name][index])
        seen_coeff[name].add(index)
    else:
        assert tag == "S" and index not in seen_summand[name]
        original_index = index + int(name == "calF1")
        degree, _ = source_term(name, original_index)
        assert data == (degree, 0, int(name != "psi" or index > 0)), (tag, name, index, data)
        seen_summand[name].add(index)
assert set(seen_coeff) == set(seen_summand) == set(names)
assert all(seen_coeff[n] == set(range(42)) for n in names)
assert all(seen_summand[n] == set(range(11)) for n in names)
print("M01: 714 actual Lean coefficients and 187 summand shift/edge controls match the independent oracle")

# Fifth-order identities. Sign substitution acts on the entire coefficient.
phi0_minus, phi1_minus = (signed_argument(oracle[name]) for name in ("phi0", "phi1"))
for d in range(41):
    assert oracle["chi0"][d] + phi0_minus[d] == 2 * oracle["F0"][d]
    assert oracle["chi1"][d] == 2 * oracle["F1"][d] + phi1_minus[d+1]
assert oracle["f0"][2] == -1 and oracle["chi0"][1] == 1
assert oracle["psi0"][0] == 0 and oracle["psi1"][0] == 1
assert source_term("f1", 3)[0] == 12
assert tuple(oracle[f"calF{j}"][40] for j in range(3)) == (16, 31, 39)
assert tuple(oracle[f"calF{j}"][0] for j in range(3)) == (1, 0, 1)
weighted = [euler_weight(oracle[f"calF{j}"]) for j in range(3)]
for n in range(5):
    assert weighted[0][25*n+8] == weighted[2][n]
    assert weighted[1][25*n+1] == weighted[0][n]
    if n:
        assert weighted[2][25*n-3] == -weighted[1][n]
print("M01: two fifth-order Watson comparisons through degree 40 and 14 seventh-order Garvan controls pass")

for m in (2, 4, 6, 8, 35, 143, 30030):
    for j in range(1, 7):
        upper = 36
        local = []
        for d in range(upper+1):
            at_j = local[d-j] if d >= j else 0
            at_2j = local[d-2*j] if d >= 2*j else 0
            local.append((int(d == 0) - 2*at_j - at_2j) % m)
        expected = [((-1)**(d//j)*(d//j+1) if d % j == 0 else 0) % m for d in range(upper+1)]
        assert local == expected
        product = mul(local, shift_poly(j, (1, 2, 1)), upper)
        assert [a % m for a in product] == [1] + [0]*upper
        if m == 2:
            assert local == [int(d % (2*j) == 0) for d in range(upper+1)]
        if m == 4 and j == 1:
            assert local[1] == 2  # The middle term survives in characteristic four.
        if m == 6 and j == 1:
            assert local[:8] == [1, 4, 3, 2, 5, 0, 1, 4]
print("M03: 42 stride/modulus cases through degree 36, including characteristic two and nonzero nonunits")
