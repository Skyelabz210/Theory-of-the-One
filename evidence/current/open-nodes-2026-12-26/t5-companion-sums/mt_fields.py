"""mt_fields.py -- exact arithmetic in the field of a root of unity (rational coefficients, no floating point).
Shared by n10. The same code as in n9_residue_through_mock_thetas.py."""
from fractions import Fraction as Fr


def cyclo(m, _c={}):
    if m in _c:
        return _c[m]
    p = [-1] + [0] * (m - 1) + [1]
    for d in range(1, m):
        if m % d == 0:
            b = cyclo(d)
            q = [0] * (len(p) - len(b) + 1)
            a = p[:]
            for i in range(len(q) - 1, -1, -1):
                q[i] = a[i + len(b) - 1] // b[-1]
                for j, bj in enumerate(b):
                    a[i + j] -= q[i] * bj
            p = q
    _c[m] = p
    return p


def strip(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


class Field:
    def __init__(s, m):
        s.m, s.phi = m, cyclo(m)
        s.d = len(s.phi) - 1
        s.zero, s.one = s.red([Fr(0)]), s.red([Fr(1)])
        s.minus_one = tuple(-x for x in s.one)

    def red(s, a):
        a = [Fr(x) for x in a] + [Fr(0)] * max(0, s.d - len(a))
        for i in range(len(a) - 1, s.d - 1, -1):
            c = a[i]
            if c:
                for j in range(s.d + 1):
                    a[i - s.d + j] -= c * s.phi[j]
        return tuple(a[:s.d])

    def mul(s, a, b):
        r = [Fr(0)] * (2 * s.d)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        r[i + j] += x * y
        return s.red(r)

    def add(s, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def sub(s, a, b):
        return tuple(x - y for x, y in zip(a, b))

    def z(s, e):
        e %= s.m
        a = [Fr(0)] * (e + 1)
        a[e] = Fr(1)
        return s.red(a)

    def inv(s, a):
        r0, r1, t0, t1 = [Fr(c) for c in s.phi], strip(a), [], [Fr(1)]
        while r1:
            q = [Fr(0)] * max(1, len(r0) - len(r1) + 1)
            r = r0[:]
            for i in range(len(r0) - len(r1), -1, -1):
                q[i] = r[i + len(r1) - 1] / r1[-1]
                for j, bj in enumerate(r1):
                    r[i + j] -= q[i] * bj
            r = strip(r)
            qt = [Fr(0)] * (len(q) + len(t1))
            for i, x in enumerate(q):
                for j, y in enumerate(t1):
                    qt[i + j] += x * y
            nt = [(t0[i] if i < len(t0) else Fr(0)) - (qt[i] if i < len(qt) else Fr(0)) for i in range(max(len(t0), len(qt)))]
            r0, r1, t0, t1 = r1, r, t1, strip(nt)
        return s.red([x / r0[0] for x in t0])

    def sigma(s, a, r):
        """The move x -> x^r."""
        out = s.zero
        for i, c in enumerate(a):
            if c:
                out = s.add(out, tuple(c * x for x in s.z(i * r)))
        return out

    def rational(s, a):
        return a[0] if all(x == 0 for x in a[1:]) else None


def show(a):
    return '[' + ', '.join(str(x) for x in a) + ']'


def at_root(K, gen, T):
    """What a series does when its terms are taken at a root: (code, exact sum or None, detail).
    C settles (each block of T terms is a fixed ratio of size < 1 times the block before, the sum is exact),
    T stops (every later term is 0), P turns (ratio of size 1), G grows, S breaks (a denominator is 0)."""
    terms = []
    for _ in range(3 * T):
        t = next(gen)
        if t is None:
            return 'S', None, f'denominator 0 at term {len(terms)}'
        terms.append(t)
    if all(v == K.zero for v in terms[T:]):
        tot = K.zero
        for v in terms:
            tot = K.add(tot, v)
        return 'T', tot, f'{sum(1 for v in terms if v != K.zero)} terms'
    i0 = next(i for i, v in enumerate(terms) if v != K.zero)
    c = K.mul(terms[i0 + T], K.inv(terms[i0]))
    if not all(terms[i + T] == K.mul(c, terms[i]) for i in range(2 * T)):
        return '?', None, 'no single block ratio'
    size = K.rational(K.mul(c, K.sigma(c, K.m - 1)))
    if size is None:
        return '?', None, 'block ratio of irrational size'
    block = K.zero
    for v in terms[:T]:
        block = K.add(block, v)
    if size < 1:
        return 'C', K.mul(block, K.inv(K.sub(K.one, c))), f'block of {T}, ratio size^2 {size}'
    return ('P' if size == 1 else 'G'), None, f'block of {T}, ratio size^2 {size}'
