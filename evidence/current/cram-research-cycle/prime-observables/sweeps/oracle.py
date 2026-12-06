"""Independent p-adic oracle for the three-plane pulse map.

Shares NO code with chart.py or controls/. Shares only the map's definition (README / prior_modular law).
Exact integers only (A1). State lives in Z/p^W with W far above the chart capacity; no certificate bookkeeping.
Known digits are measured empirically by running two rings (W1 < W2) and finding the first differing digit.
"""


def val(x, W, p):
    if x == 0:
        return W
    n = 0
    while x % p == 0:
        x //= p
        n += 1
    return n


def run(p, seed, W, steps, base=10000, want=None):
    """Return list of (e, [d0,d1,d2,j0,j1,j2]) mod p^W for t=0..steps (or until the map cannot be evaluated)."""
    M = p ** W
    h2, h6 = pow(2, -1, M), pow(6, -1, M)
    d = [seed[0] % M, seed[1] % M, (-seed[0] - seed[1]) % M]
    j = [seed[2] % M, seed[3] % M, (-seed[2] - seed[3]) % M]
    e = 0
    pe = 1                       # p**e, kept exact while e < W
    out = [(e, d[:] + j[:])]
    for t in range(steps):
        bg = (base * pe) % M if e < W else 0
        rho = [(bg + x) % M for x in d]
        v = [val(x, W, p) for x in rho]
        u = [val(x, W, p) for x in j]
        if max(v) >= W:
            out.append(None)
            break
        beta = max([0] + [a - 2 * b for a, b in zip(v, u)])
        g = []
        for ri, ji, vi, ui in zip(rho, j, v, u):
            if ui >= W:
                g.append(0)
                continue
            sh = beta + 2 * ui - vi
            if sh >= W:
                g.append(0)
                continue
            du = ri // p ** vi
            ju = ji // p ** ui
            g.append(p ** sh * (ju * ju) * pow(2 * du, -1, M) % M)
        bump = p ** beta
        nd, nj = [], []
        for i in range(3):
            l, r = (i - 1) % 3, (i + 1) % 3
            nd.append((bump * (d[i] + j[l] - j[r]) * h2 + g[l] + g[r] - 2 * g[i]) % M)
            nj.append((bump * ((d[l] - d[r]) * h6 - j[i] * h2) + g[l] - g[r]) % M)
        d, j = nd, nj
        e += beta
        if e < W:
            pe *= bump
        out.append((e, d[:] + j[:]))
    return out


def agree(a, b, p, W1):
    """Low base-p digits (capped at W1) on which every field of a (mod p^W1) and b (mod p^W2>=W1) agree."""
    M = p ** W1
    k = W1
    for x, y in zip(a, b):
        z = (x - y) % M
        if z == 0:
            continue
        n = 0
        while z % p == 0:
            z //= p
            n += 1
        k = min(k, n)
    return k
