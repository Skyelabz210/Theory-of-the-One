# Cell 1 of the session notebook (notebook.ipynb in this folder).
# Where a distance law can live: exact lattice potentials on lane tori (3x5x7, 5x7x11, 7x11x13), Gauss law on S6 and on the 36x37x73 star trays
# Run run_8cmxzfh9xk6z9mxfb1c5x24nmj, admitted 2026-12-28 17:44:22 UTC, 1.1 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import itertools, math, os, time
from fractions import Fraction
import numpy as np
t0 = time.time()
LOG = []
def P(*a):
    s = " ".join(str(v) for v in a); print(s); LOG.append(s)
def dec(fr, k=12):
    sgn = "-" if fr < 0 else ""; fr = abs(fr); q = (fr.numerator * 10**k) // fr.denominator
    s = str(q).rjust(k + 1, "0"); return sgn + s[:-k] + "." + s[-k:]

def canon(xv, dims): return tuple(min(c % n, (-c) % n) for c, n in zip(xv, dims))

def solve_torus(dims):
    # lattice Poisson equation  L phi = delta_0 - 1/V  on the torus Z_n1 x ... x Z_nD, L = sum over lanes of (2 - S_p - S_p^-1)
    D = len(dims); V = math.prod(dims)
    sites = list(itertools.product(*[range(n) for n in dims]))
    size = {}
    for s in sites:
        c = canon(s, dims); size[c] = size.get(c, 0) + 1
    reps = sorted(size); idx = {r: i for i, r in enumerate(reps)}; n = len(reps)
    A = [[Fraction(0)] * (n + 1) for _ in range(n)]
    for r in reps:
        i = idx[r]; A[i][i] += 2 * D
        for ax in range(D):
            for sg in (1, -1):
                y = list(r); y[ax] = (y[ax] + sg) % dims[ax]
                A[i][idx[canon(y, dims)]] -= 1
        A[i][n] = Fraction(1 if not any(r) else 0) - Fraction(1, V)
    A[n - 1] = [Fraction(size[r]) for r in reps] + [Fraction(0)]          # gauge: sum of phi over all sites = 0
    for col in range(n):
        piv = next(i for i in range(col, n) if A[i][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        rc = A[col]; pv = rc[col]
        nz = [j for j in range(col, n + 1) if rc[j] != 0]
        for i in range(col + 1, n):
            f = A[i][col]
            if f != 0:
                f = f / pv; ri = A[i]
                for j in nz: ri[j] -= f * rc[j]
    xs = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        s = A[i][n] - sum(A[i][j] * xs[j] for j in range(i + 1, n) if A[i][j] != 0)
        xs[i] = s / A[i][i]
    phi = {s: xs[idx[canon(s, dims)]] for s in sites}
    bad = 0
    for s in sites:                                                        # check the equation at every site of the full torus
        lap = 2 * D * phi[s]
        for ax in range(D):
            for sg in (1, -1):
                y = list(s); y[ax] = (y[ax] + sg) % dims[ax]; lap -= phi[tuple(y)]
        bad += (lap != Fraction(1 if not any(s) else 0) - Fraction(1, V))
    return phi, bad, reps

def gauss_rows(dims, phi):
    V = math.prod(dims); rows = []
    for r in range(1, (max(dims) - 1) // 2 + 1):
        ivs = []; openax = []
        for ax, n in enumerate(dims):
            if 2 * r + 1 >= n: ivs.append(list(range(n)))
            else: ivs.append([t % n for t in range(-r, r + 1)]); openax.append(ax)
        C = list(itertools.product(*ivs)); flux = Fraction(0); edges = 0
        for s in C:
            for ax in openax:
                n = dims[ax]
                if s[ax] == r % n:
                    y = list(s); y[ax] = (s[ax] + 1) % n; flux += phi[s] - phi[tuple(y)]; edges += 1
                if s[ax] == (-r) % n:
                    y = list(s); y[ax] = (s[ax] - 1) % n; flux += phi[s] - phi[tuple(y)]; edges += 1
        rows.append((r, len(C), [dims[a] for a in openax], edges, flux, 1 - Fraction(len(C), V)))
    return rows

P("== G1. Exact potential of one unit source on a lane torus (lanewise step Laplacian), solved in rationals ==")
for dims in [(3, 5, 7), (5, 7, 11), (7, 11, 13)]:
    phi, bad, reps = solve_torus(dims)
    V = math.prod(dims); o = tuple(0 for _ in dims)
    P(f"-- lanes {dims}: {V} sites, {len(reps)} symmetry classes solved; sites where L phi != delta - 1/V: {bad}; phi(0) = {phi[o]} ; strict maximum at the source: {all(phi[o] > v for s, v in phi.items() if s != o)}")
    for (r, nC, openl, edges, flux, expect) in gauss_rows(dims, phi):
        mean = (flux / edges) if edges else None
        P(f"   box half-side {r}: {nC} sites inside, open lanes {openl} (count {len(openl)}), boundary edges {edges}, flux out = {flux}, 1 - |C|/V = {expect}, equal: {flux == expect}" + (f", mean field per edge = {mean} = {dec(mean)}" if edges else ""))
    if dims == (3, 5, 7):
        P("   full potential on 3 x 5 x 7 by lane distance (d3, d5, d7), lanes shared with the source, phi:")
        for rp in sorted(reps, key=lambda q: -phi[q]):
            P(f"      {rp}  shared lanes {sum(1 for c in rp if c == 0)}  phi = {phi[rp]} = {dec(phi[rp], 9)}")

P("")
P("== G2. One winding direction (the ring): closed form G(d) = ((N^2 - 1)/12 - d(N - d)/2)/N, checked as integers 12 N G ==")
for N in (36, 37, 73, 30030, 97236, 510510):
    d = np.arange(N, dtype=np.int64)
    g = N * N - 1 - 6 * d * (N - d)
    lap = 2 * g - np.roll(g, 1) - np.roll(g, -1)
    want = np.full(N, -12, dtype=np.int64); want[0] = 12 * N - 12
    P(f"N = {N}: 12N (L G) equals 12N (delta - 1/N) at every site: {bool(np.all(lap == want))}; sum of G over the ring = {int(g.sum())} (0 means the gauge holds)")
Nn = 30030
P("force between two unit sources at separation d on the ring, F(d) = G(d) - G(d+1) = (N - 2d - 1)/(2N); N = 30030:",
  ", ".join(f"F({dd}) = {Fraction(Nn - 2*dd - 1, 2*Nn)}" for dd in (0, 1, 10, 100, 1000, 15014)))

def gauss_identity(dims, r, phi):
    D = len(dims)
    Lphi = 2 * D * phi - sum(np.roll(phi, 1, ax) + np.roll(phi, -1, ax) for ax in range(D))
    C = np.ones(dims, dtype=bool)
    for ax, n in enumerate(dims):
        m = np.zeros(n, dtype=bool)
        if 2 * r + 1 >= n: m[:] = True
        else:
            for t in range(-r, r + 1): m[t % n] = True
        shape = [1] * D; shape[ax] = n; C = C & m.reshape(shape)
    lhs = int(Lphi[C].sum()); rhs = 0; edges = 0; openl = []
    for ax, n in enumerate(dims):
        if 2 * r + 1 >= n: continue
        openl.append(n)
        up = np.roll(phi, -1, ax); dn = np.roll(phi, 1, ax)
        shape = [1] * D; shape[ax] = n
        top = np.zeros(n, dtype=bool); top[r % n] = True
        bot = np.zeros(n, dtype=bool); bot[(-r) % n] = True
        Ct = C & top.reshape(shape); Cb = C & bot.reshape(shape)
        rhs += int((phi - up)[Ct].sum()) + int((phi - dn)[Cb].sum()); edges += int(Ct.sum()) + int(Cb.sum())
    return lhs, rhs, int(C.sum()), openl, edges

rng = np.random.default_rng(20261228)
P("")
P("== G3. Gauss law on the Safe Basis torus 2 x 3 x 5 x 7 x 11 x 13 (30030 sites): sum of L phi inside a box = flux through its boundary, random integer field ==")
dims = (2, 3, 5, 7, 11, 13); V = math.prod(dims)
phi = rng.integers(-10**6, 10**6, size=dims, dtype=np.int64)
for r in range(1, 7):
    lhs, rhs, nC, openl, edges = gauss_identity(dims, r, phi)
    mean = Fraction(V - nC, V * edges) if edges else None
    P(f"box half-side {r} (side {2*r+1}): {nC} sites, open lanes {openl} -> {len(openl)} open directions, boundary edges {edges}, identity holds: {lhs == rhs}" + (f"; unit source: mean field per edge = (1 - {nC}/{V})/{edges} = {mean} = {dec(mean)}" if edges else "; box is the whole torus"))

P("")
P("== G4. Gauss law on the star trays 36 x 37 x 73 (97236 sites, pairwise coprime: one ring Z_97236 seen as three lanes) ==")
dims = (36, 37, 73); V = math.prod(dims)
phi = rng.integers(-10**6, 10**6, size=dims, dtype=np.int64)
allok = True
for r in range(1, 19):
    lhs, rhs, nC, openl, edges = gauss_identity(dims, r, phi)
    allok &= (lhs == rhs)
    mean = Fraction(V - nC, V * edges)
    P(f"box half-side {r:2d}: {nC:6d} sites, open directions {len(openl)}, edges {edges:5d}, identity {lhs == rhs}; mean field = {mean} = {dec(mean)}; (edges) x (mean field) = 1 - {nC}/{V} = {dec(Fraction(V - nC, V), 9)}")
P("identity holds for every half-side 1..18:", allok)
P("inverse-square reading: for half-sides 1..17 all three lanes are open, edges = 6 (2r+1)^2, so mean field = (1 - (2r+1)^3/97236) / (6 (2r+1)^2)")

cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache"); os.makedirs(cache, exist_ok=True)
open(os.path.join(cache, "log_gravity.txt"), "w").write("\n".join(LOG))
print("elapsed s", int(time.time() - t0))
