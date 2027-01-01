#!/usr/bin/env python3
"""Einstein's lambda on the star torus 36 x 37 x 73: the identities, at every site, read through the CRAM trays.
Exact integers only. The judge field is Z/q for two primes q = 1 mod 97236; inverses by extended Euclid."""
import sys, hashlib, random, time
from fractions import Fraction as Fr
from math import gcd
import numpy as np

PRE = """PREREGISTERED (30 Dec 2026). EINSTEIN'S LAMBDA ON THE STAR TORUS 36 x 37 x 73, PART A: THE IDENTITIES.
Setting. V = 97236 sites. L = (sum of the six neighbours) - 6 (the sign with no positive level). lambda = 1/V.
phi solves (L - lambda) phi = delta_0. G solves L G = delta_0 - 1/V with sum G = 0. psi = phi - mean phi.
Both are solved axis by axis in Z/q for two primes q = 1 mod V, where every root of unity the three axes need exists.
A statement that holds in Z/q at every site for both q is recorded as an identity. No size is read here (part B does sizes).
CRAM path. Every site is a written source X = site + V t with its own random t, loaded once on the Safe Basis (six lanes,
address g), both flanks 30029 and 30031, the star trays 36, 37, 73 and the standard seven sisters. K is read by one subtraction
on each flank at the read; the addresses on 36, 37 and 73 come from (g, K) by transduction; the equation is evaluated at those.
A1. (L - lambda) phi = delta_0 and L G = delta_0 - 1/V at every one of the V sites, sources read through the trays.
A2. mean phi = -1 (from -1/(V lambda)); L(phi - G) = lambda psi at every site, and phi - G is not constant.
A3 (sub-torus law, could fail for phi). Summed over two axes, G is the ring's t(N-t)/(2N) - (N^2-1)/(12N), and phi is the ring's own
    solution at the same lambda = 1/V (V of the torus, not 1/N), solved separately in rationals. All 36 + 37 + 73 values each.
    Mutant: the ring solved at lambda = 1/N.
A4. Flux out of any box: [0 in B] - |B|/V for G and [0 in B] + lambda sum_B phi for phi. Centred cubes of half-side 1..17 and 400
    random boxes with unequal sides, wrapping allowed. Mutant: background 1/(V+1).
A5 (the tide is source-free, mine). Read G on integer coordinates. T(x,y,z) = G(x,y,z) - G(y,x,z), axes 36 and 73 exchanged, and the
    same for 36 with 37 and 37 with 73. Then L T = 0 at every integer site, the source included, except at the image sources:
    points on the lattice of one ordering and not of the other. Computed as a set over 0..80 in both exchanged coordinates.
    Proof: both terms carry the same delta at 0 and the same background; they differ only in where the images sit.
A6. L + c I (that is lambda = -c) on this torus: singular exactly at c = 1, 2, 3, 4 with 2, 2, 2, 1 null modes, and invertible for
    c = 5..13. Proof: a level is a sum of three real cyclotomic numbers from fields of coprime conductors 36, 37, 73, so it is a whole
    number only if each part is; on 37 and 73 only the zero mode is, and on 36 the whole levels are 0, 1, 2, 3, 4.
A7. (L - lambda) mode by mode: the ratio of the k-th mode of psi to that of G is mu/(mu + lambda), and the gap is
    lambda/(V mu (mu + lambda)), for all V - 1 nonzero modes.
MUTANTS that must fail: lambda = 0 (no solution); the residual of phi at lambda = 1/(V+1); the lane step of tray 36 off by one.
CONTROLS before the run (instance contract): T05 incompatible pair refused; T08b one tray stepped alone refused; O8 foreign source
refused; T03f off-by-one defect refused.
KILL: any site, box, value or mode where a stated equality fails; any passing mutant; any control that admits."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest())
SEED = random.SystemRandom().getrandbits(32); rng = random.Random(SEED); print("seed:", SEED, "\n")
kill = []
def want(name, ok):
    if not ok: kill.append(name)
    return bool(ok)
t0 = time.time()
N = (36, 37, 73); V = 97236; M = 30030; S6 = (2, 3, 5, 7, 11, 13); LO, UP = M - 1, M + 1
STAR = N; SEVEN = (34, 57, 115, 203, 341, 481, 584)

# ---------------- the machine ----------------
class Refused(Exception): pass
def load(X, event):
    """One written source, read once on every tray."""
    return {"ev": event, "g": X % M, "lanes": tuple(X % p for p in S6), "lo": (X % LO, event), "up": (X % UP, event),
            **{A: (X % A, event) for A in STAR + SEVEN}}
def admit(s):
    g = s["g"]
    if tuple(g % p for p in S6) != s["lanes"]: raise Refused("lanes")
    for k, A in [("lo", LO), ("up", UP)] + [(A, A) for A in STAR + SEVEN]:
        if s[k][1] != s["ev"]: raise Refused("O8 source binding")
        if (s[k][0] - g) % gcd(M, A): raise Refused("T05 lock")
    kap = (g - s["up"][0]) % M                       # defect check of every tray against the pair (M, M+1)
    for A in STAR + SEVEN + (LO,):
        r = s["lo"][0] if A == LO else s[A][0]
        if (r - s["up"][0] - UP * kap) % A: raise Refused("T03f defect")
def read_address(s):
    """K by one subtraction on each flank; then transduction to 36, 37, 73."""
    g = s["g"]; Kup = (g - s["up"][0]) % UP; Klo = (s["lo"][0] - g) % LO
    if Kup != Klo: raise Refused("flanks disagree")
    return tuple((g % b + (M % b) * (Kup % (b // gcd(M, b)))) % b for b in N)
print("setup: primary {2,3,5,7,11,13}, address 30030; flanks 30029, 30031; star trays 36 (shares 6), 37, 73; standard seven", SEVEN)
cov = set(p for A in STAR + SEVEN for p in S6 if gcd(M, A) % p == 0); print("lanes hooked by the overlapping sisters:", sorted(cov)); want("coverage", cov == set(S6))
def refused(s):
    try: admit(s); return False
    except Refused as e: return str(e)
X0 = rng.randrange(M * LO)
ok = load(X0, 1); c_ok = refused(ok) is False
a = load(X0, 1); a[36] = ((a[36][0] + 1) % 36, 1)
b = load(X0, 1); b["up"] = ((b["up"][0] + 1) % UP, 1)
c = load(X0, 1); c[37] = load(X0 + 37 * 6 * 5005 + 1, 2)[37]
d = load(X0, 1); d[73] = ((d[73][0] + 1) % 73, 1)
ctl = [refused(z) for z in (a, b, c, d)]
print("controls: clean source admitted", c_ok, "| T05:", ctl[0], "| T08b:", ctl[1], "| O8:", ctl[2], "| T03f:", ctl[3]); want("controls", c_ok and all(ctl))
e = {}                                              # lane steps: move one star tray by one, the other two by none
for b_ in N:
    r = V // b_; e[b_] = r * pow(r, -1, b_)
print("lane steps on V:", e, "; each moves its own tray by one:", all(tuple(e[b_] % n for n in N) == tuple(int(n == b_) for n in N) for b_ in N), "\n")

# ---------------- the judge field ----------------
def is_prime(n):
    if n % 2 == 0: return n == 2
    k = 3
    while k * k <= n:
        if n % k == 0: return False
        k += 2
    return True
qs = []; k = rng.randrange(1500, 2700)
while len(qs) < 2:
    q = k * V + 1
    if q < 2**28 and is_prime(q): qs.append(q)
    k += 1
print("judge primes q = 1 mod V:", qs)
def dft(F, w, q, inverse=False):
    for ax, n in enumerate(N):
        z = pow(w, V // n, q); z = pow(z, -1, q) if inverse else z
        pw = [1]
        for _ in range(n - 1): pw.append(pw[-1] * z % q)
        T = np.array([[pw[i * j % n] for j in range(n)] for i in range(n)], dtype=np.int64)
        F = np.moveaxis(np.tensordot(T, F, axes=(1, ax)) % q, 0, ax)
    return F
def lap(F, q): return (sum(np.roll(F, s, ax) for ax in range(3) for s in (1, -1)) - 6 * F) % q
sources = []
for site in range(V):
    sources.append(site + V * rng.randrange((M * LO) // V))
R_ring = {}
def ring_solve(n, lam):                             # (L_ring - lam) p = delta, exact rationals, from the reflection-symmetric recurrence
    # p(t) for t from the antipode inward satisfies p(t-1) = (2 + lam) p(t) - p(t+1); fix the scale at the source
    h = n // 2; a = Fr(1); prev = a if n % 2 else None
    vals = {h: a}
    vals[h - 1] = ((1 + lam) * a) if n % 2 else (2 + lam) * a / 2
    for t in range(h - 1, 0, -1): vals[t - 1] = (2 + lam) * vals[t] - vals[t + 1]
    s = 2 * vals[1] - (2 + lam) * vals[0]
    return [vals[min(t, n - t)] / s for t in range(n)]
for n in N: R_ring[n] = (ring_solve(n, Fr(1, V)), ring_solve(n, Fr(1, n)))
boxes = [tuple((-r, 2 * r + 1) for _ in range(3)) for r in range(1, 18)]
for _ in range(400): boxes.append(tuple((rng.randrange(n), rng.randrange(1, n)) for n in N))

for q in qs:
    print(f"\n==== q = {q} ====")
    w = next(z for z in (pow(x, (q - 1) // V, q) for x in range(2, 200)) if all(pow(z, V // p, q) != 1 for p in (2, 3, 37, 73)))
    lam = pow(V, -1, q)
    half = []
    for n in N:
        z = pow(w, V // n, q); zi = pow(z, -1, q); half.append(np.array([(2 - pow(z, a, q) - pow(zi, a, q)) % q for a in range(n)], dtype=np.int64))
    mu = (half[0][:, None, None] + half[1][None, :, None] + half[2][None, None, :]) % q
    flat = mu.ravel()
    zero = int((flat == 0).sum()); zl = int(((flat + lam) % q == 0).sum())
    print("modes with mu = 0:", zero, "(the constant mode only) ; modes with mu + lambda = 0:", zl, "; so lambda = 0 has no solution:", want("mutant lambda=0", zero == 1 and zl == 0))
    inv = lambda arr: np.array([pow(int(x), -1, q) if x else 0 for x in arr.ravel()], dtype=np.int64).reshape(arr.shape)
    imu, iml = inv(mu), inv((mu + lam) % q)
    ph, gh = (-iml) % q, (-imu) % q
    phi = dft(ph, w, q, True) * lam % q; G = dft(gh, w, q, True) * lam % q
    delta = np.zeros(N, dtype=np.int64); delta[0, 0, 0] = 1
    # A1 through the machine: every site a written source; neighbours are sources X +- step, each loaded on its own
    ok1 = okG = okaddr = mut = 0
    for site, X in enumerate(sources):
        s = load(X, site); admit(s); ad = read_address(s)
        okaddr += ad == tuple(s[b_][0] for b_ in N) == (site % 36, site % 37, site % 73)
        nb = 0; nbG = 0; nbm = 0
        for ax, b_ in enumerate(N):
            for sg in (1, -1):
                y = list(ad); y[ax] = (y[ax] + sg) % b_
                nb += int(phi[tuple(y)]); nbG += int(G[tuple(y)])
                if ax == 0: y[0] = (y[0] + 1) % b_
                nbm += int(phi[tuple(y)])
        rhs = 1 if ad == (0, 0, 0) else 0; f = int(phi[ad])
        ok1 += (nb - 6 * f - lam * f - rhs) % q == 0; okG += (nbG - 6 * int(G[ad]) - rhs + lam) % q == 0
        mut += (nbm - 6 * f - lam * f - rhs) % q == 0
    print(f"addresses by transduction = the star trays' own readings on {okaddr} of {V} sources")
    print(f"A1 (L - lambda) phi = delta_0 at {ok1} of {V} sites; L G = delta_0 - 1/V at {okG} of {V}; mutant step on tray 36: {mut}")
    want("A1", ok1 == okG == okaddr == V and mut < V // 50)
    if q == qs[0]:                                  # the steps themselves on the trays: neighbour sources loaded and read
        chk = 0
        for _ in range(20000):
            X = rng.randrange(V, M * LO - V); ad = read_address(load(X, 0)); b_ = rng.choice(N); sg = rng.choice((1, -1))
            s = load(X + sg * e[b_] if 0 <= X + sg * e[b_] < M * LO else X - sg * e[b_], 0); admit(s); ad2 = read_address(s)
            df = [(ad2[i] - ad[i]) % N[i] for i in range(3)]; chk += sum(x != 0 for x in df) == 1 and df[N.index(b_)] in (1, b_ - 1)
        print("lane steps through the trays (a step is a new source, read on its own): one tray moves by one, the others rest, on", chk, "of 20000"); want("steps", chk == 20000)
    m2 = pow(V + 1, -1, q); wrong = int((((lap(phi, q) - m2 * phi - delta) % q) == 0).sum()); print("mutant lambda = 1/(V+1): residual zero at", wrong, "sites"); want("mutant lambda", wrong < 100)
    # A2
    mean = int(phi.sum()) % q * lam % q; psi = (phi - mean) % q; D = (phi - G) % q
    print("A2 mean phi = -1:", want("A2 mean", mean == q - 1), "; sum G = 0:", want("A2 sum", int(G.sum()) % q == 0), "; L(phi - G) = lambda psi at", int((lap(D, q) == lam * psi % q).sum()), "of", V, "; phi - G constant:", bool((D == D[0, 0, 0]).all()))
    want("A2", (lap(D, q) == lam * psi % q).all() and not (D == D[0, 0, 0]).all())
    # A3
    red = lambda f: f.numerator % q * pow(f.denominator % q, -1, q) % q
    cg = cp = cm = 0
    for ax, n in enumerate(N):
        oth = tuple(i for i in range(3) if i != ax); mg = G.sum(axis=oth) % q; mp = phi.sum(axis=oth) % q
        cg += sum(int(mg[t]) == red(Fr(t * (n - t), 2 * n) - Fr(n * n - 1, 12 * n)) for t in range(n)); cp += sum(int(mp[t]) == red(R_ring[n][0][t]) for t in range(n)); cm += sum(int(mp[t]) == red(R_ring[n][1][t]) for t in range(n))
    print(f"A3 marginals: G on {cg} of 146; phi at lambda = 1/V on {cp} of 146; mutant (ring at 1/N) on {cm}"); want("A3", cg == cp == 146 and cm < 4)
    # A4
    okb = okf = okm = 0
    for bx in boxes:
        idx = [np.array([(s0 + i) % n for i in range(l)]) for (s0, l), n in zip(bx, N)]
        vol = 1; inside = True; fG = fP = 0
        for (s0, l), n in zip(bx, N): vol *= l; inside &= (0 - s0) % n < l
        for ax, ((s0, l), n) in enumerate(zip(bx, N)):
            if l == n: continue
            for edge, sg in ((s0, -1), (s0 + l - 1, 1)):
                i1 = list(idx); i1[ax] = np.array([edge % n]); i2 = list(idx); i2[ax] = np.array([(edge + sg) % n])
                fG += int(G[np.ix_(*i2)].sum()) - int(G[np.ix_(*i1)].sum()); fP += int(phi[np.ix_(*i2)].sum()) - int(phi[np.ix_(*i1)].sum())
        okb += (fG - inside + vol * lam) % q == 0; okf += (fP - inside - lam * int(phi[np.ix_(*idx)].sum())) % q == 0; okm += (fG - inside + vol * m2) % q == 0
    print(f"A4 box flux: G on {okb} of {len(boxes)}; phi on {okf} of {len(boxes)}; mutant background 1/(V+1): {okm}"); want("A4", okb == okf == len(boxes) and okm < 5)
    # A5
    for (i, j) in ((0, 2), (0, 1), (1, 2)):
        o = 3 - i - j; bad = set(); pred = set(); R = 81; Z = [0, 1, 5]; big = 0
        c = np.arange(-1, R + 1)
        def field(zz):
            ix = [None] * 3; ix[i] = (c % N[i])[:, None]; ix[j] = (c % N[j])[None, :]; ix[o] = zz % N[o]
            A_ = G[tuple(np.broadcast_arrays(*ix))]; ix[i] = (c % N[i])[None, :]; ix[j] = (c % N[j])[:, None]
            return (A_ - G[tuple(np.broadcast_arrays(*ix))]) % q
        for z in Z:
            T = field(z); LT = (T[2:, 1:-1] + T[:-2, 1:-1] + T[1:-1, 2:] + T[1:-1, :-2] + field(z + 1)[1:-1, 1:-1] + field(z - 1)[1:-1, 1:-1] - 6 * T[1:-1, 1:-1]) % q
            for x, y in zip(*np.nonzero(LT)): bad.add((int(x), int(y), z))
            for x in range(R):
                for y in range(R):
                    a1 = x % N[i] == 0 and y % N[j] == 0; a2 = y % N[i] == 0 and x % N[j] == 0
                    if z == 0 and a1 != a2: pred.add((x, y, z))
            big += R * R
        print(f"A5 tide of axes {N[i]} and {N[j]}: L T = 0 at {big - len(bad)} of {big} integer sites, the source included: {(0, 0, 0) not in bad}; exceptions = the image sources: {bad == pred}; nearest {sorted(bad, key=lambda p: sum(v * v for v in p))[:2]}")
        want("A5", bad == pred and (0, 0, 0) not in bad)
    # A6, A7
    nul = [int(((flat - c) % q == 0).sum()) for c in range(1, 14)]; print("A6 null modes of L + c, c = 1..13:", nul); want("A6", nul == [2, 2, 2, 1] + [0] * 9)
    fpsi, fG = dft(psi, w, q), dft(G, w, q); nz = mu != 0
    r1 = (fpsi * ((mu + lam) % q) % q == fG * mu % q)[nz]; r2 = (((fpsi - fG) % q) == (lam * imu % q * iml % q))[nz]
    print("A7 mode ratio mu/(mu+lambda) on", int(r1.sum()), "; gap lambda/(mu(mu+lambda)) times the source weight on", int(r2.sum()), "of", V - 1, f"   ({int(time.time() - t0)} s)"); want("A7", r1.all() and r2.all())
print("\nKILL conditions hit:", len(kill), kill)
sys.exit(1 if kill else 0)
