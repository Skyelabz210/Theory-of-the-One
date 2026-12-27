"""The weight read on the shell 36 with the star anchor 37 (the frame of the thesis, Figure 2), exact integers only.

Ramanujan, paper 18, Table I: line 16 (weight 32) has the constant 7709321041217, the numerator of B_32/32, and lane 37
reads 0 on it.  On lane 37 the power map d -> d^k depends on k through k mod 36 only, so the weight w is an address on a
shell of 36 with the lane itself, 37 = 36 + 1, as the adjacent star anchor:
        w = r + 36 K,   r = w mod 36,   s = w mod 37,   K = (r - s) mod 37.
This file asks, with exact integers:
  (1) at which windings K does lane 37 read 0 on the numerator of B_w/w, w = 32 + 36 K, and how many base-37 digits deep;
  (2) the same one lift up: K = K_1 + 37 j, shell 36 x 37 = 1332.

Routes (two for the first digit):
  a. tangent numbers by Seidel's triangle: |B_w| / w = T_(w/2) / (2^w (2^w - 1)), and 37 does not divide 2^w - 1 when 36 does not divide w,
     so the depth of lane 37 on B_w/w is the number of trailing base-37 zero digits of the tangent number.
  b. power sums: S_w(37^2) = sum of j^w for j below 37^2 = 37^2 B_w + 37^6 (...), so the depth of B_w is the number of
     trailing base-37 zero digits of the sum, less 2 (good while the depth is below 4).  Terms with 37 | j end in w zeros
     and are left out of the digit read.
No modular arithmetic at a power of 37 is used: every integer is formed and its digits are read."""
import json, sys, time
from math import gcd, isqrt


def zeros37(x):
    """number of trailing zero digits of x in base 37"""
    x = abs(int(x))
    if x == 0:
        return None
    n = 0
    while True:
        q, r = divmod(x, 37)
        if r:
            return n
        x = q
        n += 1


def digits37(x, n):
    x = abs(int(x))
    out = []
    for _ in range(n):
        x, r = divmod(x, 37)
        out.append(r)
    return out


def zigzag_upto(n):
    """Seidel: A(0..n) = 1, 1, 1, 2, 5, 16, 61, 272, ...; tangent numbers are A(1), A(3), A(5), ..."""
    A, row = [1], [1]
    for _ in range(n):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
        A.append(row[-1])
    return A


def spf_upto(n):
    spf = list(range(n + 1))
    for p in range(2, isqrt(n) + 1):
        if spf[p] == p:
            for m in range(p * p, n + 1, p):
                if spf[m] == m:
                    spf[m] = p
    return spf


def power_sum_digits(w, top=1369, keep=8):
    """trailing base-37 digits of sum_{j < top, 37 does not divide j} j^w, every power formed exactly"""
    spf = spf_upto(top)
    pw = {1: 1}
    tot = 1
    for j in range(2, top):
        if j % 37 == 0:
            continue
        p = spf[j]
        pw[j] = pow(j, w) if p == j else pw[p] * pw[j // p]
        tot += pw[j]
    return tot, digits37(tot, keep), zeros37(tot)


if __name__ == '__main__':
    out = sys.argv[1]
    t0 = time.time()
    KMAX = 46
    A = zigzag_upto(32 + 36 * KMAX)
    assert A[:9] == [1, 1, 1, 2, 5, 16, 61, 272, 1385]
    route_a = {}
    for K in range(KMAX + 1):
        w = 32 + 36 * K
        T = A[w - 1]
        assert pow(2, w) % 37 != 1                      # digit of a formed integer on lane 37, not a power of 37
        route_a[K] = zeros37(T)
    deep1 = [K for K, v in route_a.items() if v >= 2]
    print('route a (tangent numbers): depth of lane 37 on B_w/w at w = 32 + 36K, K = 0..%d:' % KMAX, route_a, flush=True)
    print('windings with depth >= 2:', deep1, '| weights', [32 + 36 * K for K in deep1], '|', round(time.time() - t0, 1), 's', flush=True)
    # control: a weight class where lane 37 does not read 0 (w = 30 + 36K) and the class w = 36K itself (37 in the denominator)
    ctrl = {K: zeros37(A[30 + 36 * K - 1]) for K in range(0, 8)}
    print('control, w = 30 + 36K:', ctrl, flush=True)
    res = dict(route_a=route_a, deep1=deep1, control_30=ctrl)
    json.dump(res, open(out, 'w'))
    # route b on the first digit: K = 0..36 by power sums (depth = zeros - 2)
    route_b = {}
    for K in range(0, 37):
        w = 32 + 36 * K
        _, dg, z = power_sum_digits(w)
        route_b[K] = z - 2 - zeros37(w)                 # the sum gives the depth on B_w; B_w/w is shallower by the depth of w itself (w = 1184 = 37 x 32 at K = 32)
    print('route b (power sums below 37^2): depth at K = 0..36:', route_b, '|', round(time.time() - t0, 1), 's', flush=True)
    res['route_b'] = route_b
    res['routes_agree'] = all(route_b[K] == min(route_a[K], 4) for K in route_b)
    print('the two routes agree at every K = 0..36:', res['routes_agree'], flush=True)
    # the reading one digit up, and the winding by one subtraction and one inverse on lane 37
    def inv37(a):
        a %= 37
        x0, x1, b = 1, 0, 37
        while b:
            q = a // b
            a, b = b, a - q * b
            x0, x1 = x1, x0 - q * x1
        assert a == 1
        return x0 % 37
    def digit1(K):
        w = 32 + 36 * K
        u = (pow(2, w) % 37) * ((pow(2, w) - 1) % 37) % 37
        return (-(A[w - 1] // 37) % 37) * inv37(u) % 37       # (B_w / w) / 37 on lane 37
    d1 = [digit1(K) for K in range(37)]
    step1 = (d1[1] - d1[0]) % 37
    K1_read = (-d1[0]) * inv37(step1) % 37
    print('level 1: (B_w/w)/37 on lane 37 at K = 0..36:', d1, flush=True)
    print(f'         every lap of 36 moves it by {step1}: {all((d1[K + 1] - d1[K]) % 37 == step1 for K in range(36))}; read from K = 0, 1 alone: K = -{d1[0]} x {step1}^-1 = {K1_read} (mod 37)', flush=True)
    res.update(digit1=d1, step1=step1, K1_read=K1_read)
    json.dump(res, open(out, 'w'))
    K1 = deep1[0]
    # one lift up: K = K1 + 37 j, weights w = 32 + 36 K1 + 1332 j
    lift = {}
    for j in range(37):
        w = 32 + 36 * (K1 + 37 * j)
        t1 = time.time()
        _, dg, z = power_sum_digits(w)
        lift[j] = dict(w=w, depth=z - 2, digits=dg)
        print(f'  j = {j:>2}  w = {w:>6}  depth {z - 2}  low digits of the sum {dg}  ({round(time.time() - t1, 1)} s)', flush=True)
        res['lift'] = lift
        json.dump(res, open(out, 'w'))
    deep2 = [j for j, v in lift.items() if v['depth'] >= 3]
    winv = inv37((32 + 36 * K1) % 37)
    d2 = [lift[j]['digits'][4] * winv % 37 for j in range(37)]     # (B_w / w) / 37^2 on lane 37
    step2 = (d2[1] - d2[0]) % 37
    K2_read = (-d2[0]) * inv37(step2) % 37
    print('level 2: (B_w/w)/37^2 on lane 37 at j = 0..36:', d2, flush=True)
    print(f'         every lap of 1332 moves it by {step2}: {all((d2[j + 1] - d2[j]) % 37 == step2 for j in range(36))}; read from j = 0, 1 alone: j = -{d2[0]} x {step2}^-1 = {K2_read} (mod 37)', flush=True)
    res.update(digit2=d2, step2=step2, K2_read=K2_read, weight2=32 + 36 * (K1 + 37 * K2_read))
    res['deep2'] = deep2
    json.dump(res, open(out, 'w'))
    print('second digit: j with depth >= 3:', deep2, '| weights', [lift[j]['w'] for j in deep2], '| total', round(time.time() - t0, 1), 's', flush=True)
