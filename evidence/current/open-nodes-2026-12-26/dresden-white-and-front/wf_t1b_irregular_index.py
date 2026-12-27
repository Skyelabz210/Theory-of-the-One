"""wf_t1b_irregular_index.py -- WF-T1 addendum: tray 1,775,557 = 7 x 253,651 and 253,651 is in the list of irregular primes (OEIS A000928 b-file, data of B. Kellner).
Which even index k <= p - 3 has p | numerator of B_k, for p = 253,651?  Exact integers mod p, no floats: the even part of x / (e^x - 1) is
h(x) = cosh(x/2) / (sinh(x/2) / (x/2)) = sum_j B_(2j) x^(2j) / (2j)!, a series in y = x^2; the inverse of sinh(x/2)/(x/2) is built by Newton's iteration, every convolution
exact in int64 (entries < p < 2^18, at most 2^17 terms: sums stay below 2^53).  Controls first: the known irregular pairs (37, 32), (59, 44), (67, 58), (101, 68), (103, 24), (131, 22), (157, 62), (157, 110).
Usage: python3 -I wf_t1b_irregular_index.py out.json"""
import json, sys, time
import numpy as np

def bernoulli_even_mod_p(p, jmax):
    n = jmax + 1
    N = 2 * n - 1                      # the largest factorial index used is 2 (n - 1) + 1; slip fixed in my own copy: the first version used 2 n + 2, which is above p
    assert p > N
    fact = [1] * (N + 1)
    for i in range(1, N + 1):
        fact[i] = fact[i - 1] * i % p
    inv_fact = [1] * (N + 1)
    inv_fact[N] = pow(fact[N], -1, p)
    for i in range(N, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % p
    i4 = pow(4, -1, p)
    pw = [1] * n
    for j in range(1, n):
        pw[j] = pw[j - 1] * i4 % p
    C = np.array([pw[j] * inv_fact[2 * j] % p for j in range(n)], dtype=np.int64)
    S = np.array([pw[j] * inv_fact[2 * j + 1] % p for j in range(n)], dtype=np.int64)
    g, m = np.array([1], dtype=np.int64), 1
    while m < n:
        m2 = min(2 * m, n)
        t = np.convolve(S[:m2], g)[:m2] % p
        t = (-t) % p
        t[0] = (t[0] + 2) % p
        g = np.convolve(g, t)[:m2] % p
        m = m2
    H = np.convolve(C, g)[:n] % p
    return H, fact

def irregular_indices(p):
    jmax = (p - 3) // 2
    H, fact = bernoulli_even_mod_p(p, jmax)
    return [2 * j for j in range(1, jmax + 1) if int(H[j]) == 0]

if __name__ == '__main__':
    t0 = time.time()
    known = {37: [32], 59: [44], 67: [58], 101: [68], 103: [24], 131: [22], 157: [62, 110]}
    ok = []
    for p, want in known.items():
        got = irregular_indices(p)
        ok.append(got == want)
        print(f'control p = {p}: even k <= p - 3 with p dividing the numerator of B_k: {got} (known: {want}) -> {got == want}', flush=True)
    # a regular prime must give none: 31 and 43 (tray 1333), 89
    for p in (31, 43, 89, 97):
        got = irregular_indices(p)
        ok.append(got == [])
        print(f'control p = {p} (regular): {got}', flush=True)
    print('controls all pass:', all(ok), round(time.time() - t0, 1), 's', flush=True)
    assert all(ok)
    res = {}
    for p in (253651, 86197):
        t1 = time.time()
        got = irregular_indices(p)
        res[p] = got
        print(f'p = {p}: even k <= p - 3 with p dividing the numerator of B_k: {got} | {round(time.time() - t1, 1)} s', flush=True)
    json.dump(dict(controls=all(ok), result={str(k): v for k, v in res.items()}), open(sys.argv[1], 'w'))
    print('total', round(time.time() - t0, 1), 's')
