#!/usr/bin/env python3
"""Einstein's lambda in residue space under Ramanujan's third-order f, on the corrected lift. The mock theta element does the continuum read."""
import hashlib, random, sys, time
from fractions import Fraction as Fr
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). EINSTEIN'S LAMBDA UNDER THE MOCK THETA FUNCTION, IN RESIDUE SPACE.
Asked on 30 Dec: Einstein's lambda in residue space under the mock theta function, which does the converting to the continuum itself.
His record's route (17 Dec note, steps 8 to 11; 29 Dec record, 26.1 and 26.3): the continuous readings of the Safe Basis are its characters;
at a character of order d, f's radial limit is a finite value; one element of the Safe Basis ring carries all of them:
  F(U) = 2 sum_{m=1..12M} chi(m) (1/2 - m/(12M)) U^(-(m^2-1)/24),  U^M = 1,  chi(m) = +1, -1 for m = 1, 5 mod 6, else 0.
'Under the mock theta' (mine): the field is read through F, Psi = F * phi (convolution on the residue ring), so that at every character the
Einstein mode factor is multiplied by f's own continuum value there. Space: the six lanes (V = M = 30030) and the phase ring of the shell.
J0 the element (record 26.3 R5, my code): 3024 nonzero coefficients; 6M F_0 = 400400; F(1) = 4/3, which is f at q = 1, the sum of the laps 4^-n.
J1 F at a character of odd order d is f there, (4/3) W_d; at even order it is the compensated value -4 W_d. One root of each of the 64 orders.
   Mutant: the character 1/zeta in place of zeta fits nowhere.
J2 laps are windings on the corrected lift: T_X = T_g 4^(-(M/d)K) with g and K read through 5(cM-1) and 13(cM+1), c = 1 and 27, against T_X from the
   integer X, 4 orders, 20000 sources each; K laps plus a third of the last lap give (4/3) W_d for K = 1..5 (Archimedes). A stale tray is refused.
J3 the flanks carry f with their own sign: 2 W_h = e Theta_h at h = cM + e, c = 1, 2 (record 25.2, my code). Mutant sign -e fits nowhere.
L1 on the six lanes, in two fields: (L - lambda) Psi = F and L Gam = F - F(1)/V at all 30030 sites; mean Psi = -4/3. So under the mock theta the
   background is forced at (4/3)/V, not 1/V. Mutant: background 1/V fails at every site.
L2 mode by mode: Psi-hat = F-hat phi-hat on all 30030 characters, and Psi-hat/Gam-hat = mu/(mu + lambda) on the 30029 nonzero ones (Test 4 of the
   pass passes through the mock theta unchanged).
L3 the phase ring and the carry: (L1 - lambda) (F * phi1) = F; with h = t(M - t)/(2M), t = (g + 1) mod M, L1 h = carry - 1/M and
   L1 (F * h) = F * carry - F(1)/M, at all 30030 phases.
P1 pull: the flux of Gam out of any box = the mock theta charge inside it minus |B| F(1)/V (r = 0..6 and 150 random boxes). The charge inside the
   box of half-side r is reported.
P2 the long scale (sub-torus law, record 33.4): on the torus 4 x 5 x (the six lanes), with F placed on the lanes, the field summed over the 30030
   lane positions is F(1) = 4/3 times the 4 x 5 potential, at all 20 long sites. Mutant: 1 times it fails.
G1 lensing: so on the long directions the mock theta source acts as 4/3 of a carry. The cone-lift lens (rule c = c0 + q h, box 60 x 62 x 73)
   with q = 4/3 pushes light toward it by 4/3 of the one-carry push 12871.55 within 3 per cent, both axes, mirror exact, energy exact.
C0 the instance contract (AGENTS.md), before any data: for the shells 1 and 27 of J2, the standard sisters 260, 365, 584, 819, 242 beside the
   two seated flanks pass the coverage gate, and T05, T08b, O8 and T03f pass. Every source J2 reads is ingested and admitted first (SameSource
   and event binding, every lock, the defect check); the flank values spliced in from another source are refused at O8, every time.
KILL: C0, J0, J1, J2, J3, L1, L2, L3, P1 or P2 fails; an exact control of G1 fails. A failed prediction is listed as failed."""
from concurrent.futures import ProcessPoolExecutor
from math import comb
S6 = (2, 3, 5, 7, 11, 13); M = V = 30030
def eu(a, m):
    r0, r1, s0, s1 = m, a % m, 0, 1
    while r1: q = r0 // r1; r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    assert r0 == 1; return s0 % m
e = {p: M // p * eu(M // p, p) for p in S6}
def isp(n):
    if n < 2 or n % 2 == 0: return n == 2
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def divs(n): return [d for d in range(1, n + 1) if n % d == 0]
def fac(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0: out.append(d); n //= d
        d += 1
    return out + ([n] if n > 1 else [])
def field(order, rng, lo=2**29, hi=2**30):
    while True:
        q = rng.randrange(lo // order, hi // order) * order + 1
        if isp(q): break
    fs = set(fac(order))
    while True:
        z = pow(rng.randrange(2, q), (q - 1) // order, q)
        if all(pow(z, order // p, q) != 1 for p in fs): return q, z
def Wd(z, d, q):                                      # W_d = sum_{m<d} z^(m+1) ((1+z)...(1+z^m))^2
    s, P, zm = 0, 1, 1
    for m in range(d):
        if m: zm = zm * z % q; P = P * (1 + zm) % q
        s = (s + pow(z, m + 1, q) * P * P) % q
    return s
def job_lens(a):
    sys.path.insert(0, "."); import pickle
    num, den, ax, b = a; N = (60, 62, 73); LG = 40; D = 1 << 14
    h = pickle.load(open("wide.pkl", "rb"))[np.ix_(*[[min(i, n - i) for i in range(n)] for n in N])]; UN = 1 << LG; c = den * UN + num * h
    W = [(D // 4 * (den * UN) ** 2) // (c * np.roll(c, -1, i)) for i in range(3)]
    def env(n, m): v = [0] * n; [v.__setitem__((m + j - 8) % n, comb(16, j)) for j in range(17)]; return np.array(v, dtype=object)
    car = [7, 5, 0, -5, -7, -5, 0, 5]; lx = [env(n, 0) for n in N]; lx[ax] = env(N[ax], b)
    A = np.array([comb(16, j) * car[(j - 8) % 8] if 0 <= j <= 16 else 0 for j in range(N[2])], dtype=object); A = np.roll(A, -24); B_ = A + np.roll(A, 1)
    xy = lx[0][:, None] * lx[1][None, :]; s0 = 2 * xy[:, :, None] * A[None, None, :]; s1 = D * (xy[:, :, None] * B_[None, None, :]); E = []; pz = None
    for K in range(67):
        if K % 33 == 0:
            dl = s1 - D * s0; E.append(Fr(int((dl * dl).sum()) + sum(int((W[i] * (np.roll(s1, -1, i) - s1) * (np.roll(s0, -1, i) - s0)).sum()) for i in range(3)), D**(2 * K + 2)))
            p = [Fr(int((s0 * np.roll(s1, -1, i) - s1 * np.roll(s0, -1, i)).sum()), D**(2 * K + 1)) for i in (ax, 2)]; pz = pz or p[1]
        if K == 66: break
        f = 0
        for i in range(3): g = W[i] * (np.roll(s1, -1, i) - s1); f = f + g - np.roll(g, 1, i)
        s0, s1 = s1, 2 * D * s1 - D * D * s0 + f
    return a, all(x == E[0] for x in E), (-1 if b >= 0 else 1) * p[0] / pz
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; kill = []
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32); rng = random.Random(seed); print("seed:", seed)
    from contract_preflight import Contract
    CT = Contract("Einstein's lambda under the mock theta function", (1, 27))
    def say(n, o, k=True): print(f"{n}: {bool(o)}"); (kill if k else failed).extend([] if o else [n])
    lens = ProcessPoolExecutor(4).map(job_lens, [(1, 1, 0, 7), (4, 3, 0, 7), (4, 3, 1, 7), (4, 3, 0, -7), (0, 3, 0, 7)])
    # ---- J0 the element ----
    chi = lambda m: 1 if m % 6 == 1 else (-1 if m % 6 == 5 else 0); N6 = {}                     # 6M F_X, whole numbers
    for m in range(1, 12 * M + 1):
        c = chi(m)
        if c: X = (-((m * m - 1) // 24)) % M; N6[X] = N6.get(X, 0) + c * (6 * M - m)
    N6 = {X: v for X, v in N6.items() if v}; F1 = Fr(sum(N6.values()), 6 * M)
    print(f"\n== J0 ==\nnonzero coefficients {len(N6)}; 6M F_0 = {N6.get(0, 0)}; 6M F_(M-1) = {N6.get(M - 1, 0)}; F(1) = {F1}")
    say("J0", len(N6) == 3024 and N6.get(0) == 400400 and F1 == Fr(4, 3))
    # ---- J1 ----
    q, z = field(M, rng); inv6M = eu(6 * M, q); bad = mut = 0
    for d in divs(M):
        w = pow(z, M // d, q); Fv = sum(v % q * pow(w, X, q) for X, v in N6.items()) * inv6M % q; Fi = sum(v % q * pow(w, (-X) % M, q) for X, v in N6.items()) * inv6M % q
        want = Wd(w, d, q) * 4 * eu(3, q) % q if d % 2 else (-4 * Wd(w, d, q)) % q; bad += Fv != want; mut += d > 2 and Fi == want
    print(f"\n== J1 ==\nfield {q}: F at one root of each of {len(divs(M))} orders against f (odd) and the compensated value (even): failures {bad}; mutant 1/zeta fits {mut}")
    say("J1", bad == 0 and mut == 0)
    # ---- J2 laps are windings on the corrected lift ----
    print("\n== J2 ==")
    def trays(X, c): return CT.trays(X, c)                                   # read only through an admitted state (AGENTS.md gate 4)
    def read(t, c):
        g, a, b = t; lo, up = c * M - 1, c * M + 1
        if (a - g) % 5 or (b - g) % 13: return None
        k = c * (a - g) % lo; return (g, k) if k == c * (g - b) % up else None
    i4 = eu(4, q); ok = tot = ref = o8 = 0
    for d in (15015, 1001, 455, 39):
        w = pow(z, M // d, q); P = [1]
        for j in range(1, d + 1): P.append(P[-1] * (1 + pow(w, j, q)) % q)
        assert P[d] == 2
        T = lambda n: pow(w, n * n % d, q) * pow(eu(P[n % d], q), 2, q) * pow(i4, n // d, q) % q
        for c in (1, 27):
            for _ in range(5000):
                X = rng.randrange(M) + M * rng.randrange(c * M - 2); r = read(trays(X, c), c); g, K = r
                ok += T(g) * pow(i4, (M // d) * K, q) % q == T(X); tot += 1; o8 += CT.splice_refused(X, c)
                t = trays(X, c); ref += read((t[0], (t[1] - 5 * M) % (5 * (c * M - 1)), t[2]), c) is None
        lap = [sum(T(n) for n in range(d * k, d * (k + 1))) % q for k in range(6)]; Wv = Wd(w, d, q)
        arch = all((sum(lap[:k]) + lap[k - 1] * eu(3, q)) % q == Wv * 4 * eu(3, q) % q for k in range(1, 6)) and lap[0] == Wv and all(lap[k + 1] == lap[k] * i4 % q for k in range(5))
        print(f"  order {d}: first lap = W, each lap a quarter of the last, K laps + a third of the last = (4/3) W for K = 1..5: {arch}"); ok += 0 if arch else -10**9
    print(f"T_X = T_g 4^(-(M/d)K), g and K read through both composite flanks, c = 1 and 27: {ok} of {tot}; stale lower tray refused {ref} of {tot}")
    print(f"the seated flank values from another source, refused at the binding gate: {o8} of {tot}"); say("C0 foreign splice", o8 == tot)
    say("J2", ok == tot and ref == tot)
    # ---- J3 flank sign ----
    print("\n== J3 =="); b3 = m3 = 0
    for c in (1, 2):
        for ee in (-1, 1):
            h = c * M + ee; qh, zh = field(h, rng); i24 = eu(24, h)
            Th = (3 * sum(pow(zh, (-(36 * mu * mu - 1) * i24) % h, qh) for mu in range(-((h - 1) // 6), (h - 1) // 6 + 1)) - sum(pow(zh, (-(4 * nu * nu - 1) * i24) % h, qh) for nu in range(-((h - 1) // 2), (h - 1) // 2 + 1))) % qh
            w2 = 2 * Wd(zh, h, qh) % qh; b3 += w2 != ee * Th % qh; m3 += w2 == -ee * Th % qh; print(f"  h = {h} (e = {ee:+d}): 2 W_h = e Theta_h: {w2 == ee * Th % qh}")
    say("J3", b3 == 0 and m3 == 0)
    # ---- six lanes: phi, G, Psi, Gam in two fields ----
    print("\n== L1, L2, L3, P1 ==")
    idx = np.ravel_multi_index([np.arange(M) % p for p in S6], S6); Xs = np.arange(M)
    for rep in range(2):
        q, z = field(M, rng); lam = eu(V, q); inv6M = eu(6 * M, q)
        Fm = {}
        for p in S6:
            zp = pow(z, V // p, q); Fm[p] = (np.array([[pow(zp, j * k % p, q) for j in range(p)] for k in range(p)], dtype=np.int64), np.array([[pow(zp, (-j * k) % p, q) for j in range(p)] for k in range(p)], dtype=np.int64))
        def tr(a, which):
            for i, p in enumerate(S6):
                a = np.moveaxis(a, i, 0); o = np.zeros_like(a)
                for j in range(p): o = (o + Fm[p][which][:, j].reshape((p,) + (1,) * 5) * a[j][None]) % q
                a = np.moveaxis(o, 0, i)
            return a
        to6 = lambda f: f[np.argsort(idx)].reshape(S6) if False else np.zeros(S6, dtype=np.int64)
        def to6(f): a = np.zeros(M, dtype=np.int64); a[idx] = f; return a.reshape(S6)
        to1 = lambda a: a.reshape(-1)[idx]
        mu = np.zeros(S6, dtype=np.int64); ph = np.ones(S6, dtype=np.int64)
        for i, p in enumerate(S6):
            zp = pow(z, V // p, q); m = np.array([(2 - pow(zp, k, q) - pow(zp, (p - k) % p, q)) % q for k in range(p)], dtype=np.int64); sh = [1] * 6; sh[i] = p; mu = (mu + m.reshape(sh)) % q
            ph = ph * np.array([pow(zp, k, q) for k in range(p)], dtype=np.int64).reshape(sh) % q
        inv = np.vectorize(lambda x: eu(int(x), q) if x else 0, otypes=[np.int64])
        phi = to1(tr(inv((-(mu + lam)) % q), 0) * lam % q); G = to1(tr(inv((-mu) % q), 0) * lam % q)
        Fv = np.zeros(M, dtype=np.int64)
        for X, v in N6.items(): Fv[X] = v % q * inv6M % q
        conv = lambda f: sum((np.roll(f, X) * int(Fv[X])) % q for X in N6) % q            # (F * f)(x) = sum_X F_X f(x - X)
        Psi, Gam = conv(phi), conv(G)
        L = lambda f: (sum(np.roll(f, -e[p]) + np.roll(f, e[p]) for p in S6) - 12 * f) % q
        f1 = int(sum(N6.values()) % q) * inv6M % q
        a = int(((L(Psi) - lam * Psi - Fv) % q == 0).sum()); b = int(((L(Gam) - Fv + f1 * lam) % q == 0).sum()); bm = int(((L(Gam) - Fv + lam) % q == 0).sum())
        mean = int(Psi.sum() % q) * lam % q; fq = 4 * eu(3, q) % q
        print(f"field {q}: (L - lambda) Psi = F at {a} of {V}; L Gam = F - (4/3)/V at {b}; mutant background 1/V at {bm}; mean Psi = -4/3: {mean == (-fq) % q}")
        say("L1", a == b == V and bm == 0 and mean == (-fq) % q)
        hP, hp, hG, hF = tr(to6(Psi), 1), tr(to6(phi), 1), tr(to6(Gam), 1), tr(to6(Fv), 1)   # second call: the first compared Psi with G, not with Gam
        c1 = int((hP == hF * hp % q).sum()); nz = mu != 0; c2 = int(((hP * (mu + lam) - hG * mu) % q == 0)[nz].sum())
        print(f"   Psi-hat = F-hat phi-hat on {c1} of {V} characters; Psi-hat/Gam-hat = mu/(mu + lambda) on {c2} of {V - 1}")
        say("L2", c1 == V and c2 == V - 1)
        mu1 = (2 - ph - inv(ph)) % q; phi1 = to1(tr(inv((-(mu1 + lam)) % q), 0) * lam % q)
        L1 = lambda f: (np.roll(f, -1) + np.roll(f, 1) - 2 * f) % q
        t = (Xs + 1) % M; i2M = eu(2 * M, q); hh = (t * ((M - t) % q) % q) * i2M % q; car = (Xs == M - 1).astype(np.int64)
        H = conv(hh); r1 = int(((L1(conv(phi1)) - lam * conv(phi1) - Fv) % q == 0).sum()); r2 = int(((L1(hh) - car + lam) % q == 0).sum()); r3 = int(((L1(H) - conv(car) + f1 * lam) % q == 0).sum())
        print(f"   phase ring: (L1 - lambda)(F * phi1) = F at {r1}; L1 h = carry - 1/M at {r2}; L1 (F * h) = F * carry - (4/3)/M at {r3}, of {M}")
        say("L3", r1 == r2 == r3 == M)
        if rep == 0:
            G6, F6 = to6(Gam), to6(Fv); boxes = [((0,) * 6, (r,) * 6) for r in range(7)] + [(tuple(rng.randrange(p) for p in S6), tuple(rng.randrange(0, p // 2 + 1) for p in S6)) for _ in range(150)]; good = 0; rows = []
            for cc, rr in boxes:
                ins = np.ones(S6, dtype=bool)
                for i, p in enumerate(S6): ins &= np.array([min((x - cc[i]) % p, (cc[i] - x) % p) <= rr[i] for x in range(p)]).reshape([p if j == i else 1 for j in range(6)])
                fl = 0
                for i in range(6):
                    for s in (1, -1): cr = ins & ~np.roll(ins, -s, i); fl += int(((np.roll(G6, -s, i) - G6) % q)[cr].sum())
                ch = int(F6[ins].sum()); n = int(ins.sum()); good += (fl - ch + n * f1 * lam) % q == 0
                if len(rows) < 7: rows.append((n, Fr(sum(v for X, v in N6.items() if ins.reshape(-1)[idx[X]]), 6 * M)))
            print("   charge of the mock theta inside the box of half-side r = 0..6:", [str(c) for _, c in rows], "\n   flux = charge inside - |B|(4/3)/V on", good, "of", len(boxes), "boxes")
            say("P1", good == len(boxes))
    # ---- P2 the long scale ----
    print("\n== P2 ==")
    S8 = (4, 5) + S6; V8 = 20 * M; q, z = field(60060, rng); lam8 = eu(V8, q); inv6M = eu(6 * M, q)
    def tr8(a):
        for i, p in enumerate(S8):
            zp = pow(z, 60060 // p, q); Fp = np.array([[pow(zp, j * k % p, q) for j in range(p)] for k in range(p)], dtype=np.int64)
            a = np.moveaxis(a, i, 0); o = np.zeros_like(a)
            for j in range(p): o = (o + Fp[:, j].reshape((p,) + (1,) * 7) * a[j][None]) % q
            a = np.moveaxis(o, 0, i)
        return a
    def trinv8(a):
        for i, p in enumerate(S8):
            zp = pow(z, 60060 // p, q); Fp = np.array([[pow(zp, (-j * k) % p, q) for j in range(p)] for k in range(p)], dtype=np.int64)
            a = np.moveaxis(a, i, 0); o = np.zeros_like(a)
            for j in range(p): o = (o + Fp[:, j].reshape((p,) + (1,) * 7) * a[j][None]) % q
            a = np.moveaxis(o, 0, i)
        return a
    mu8 = np.zeros(S8, dtype=np.int64); inv = np.vectorize(lambda x: eu(int(x), q) if x else 0, otypes=[np.int64])
    for i, p in enumerate(S8):
        zp = pow(z, 60060 // p, q); m = np.array([(2 - pow(zp, k, q) - pow(zp, (p - k) % p, q)) % q for k in range(p)], dtype=np.int64); sh = [1] * 8; sh[i] = p; mu8 = (mu8 + m.reshape(sh)) % q
    F8 = np.zeros(S8, dtype=np.int64)
    for X, v in N6.items(): F8[(0, 0) + tuple(X % p for p in S6)] = v % q * inv6M % q
    Gh = inv((-mu8) % q); Gam8 = tr8(trinv8(F8) * Gh % q) * lam8 % q; sumL = Gam8.reshape(4, 5, -1).sum(axis=2) % q
    q2, z2 = q, z; mul = np.zeros((4, 5), dtype=np.int64)
    for i, p in enumerate((4, 5)):
        zp = pow(z, 60060 // p, q); m = np.array([(2 - pow(zp, k, q) - pow(zp, (p - k) % p, q)) % q for k in range(p)], dtype=np.int64); sh = [1, 1]; sh[i] = p; mul = (mul + m.reshape(sh)) % q
    gl = np.zeros((4, 5), dtype=np.int64)
    for x in range(4):
        for y in range(5): gl[x, y] = sum(int(eu(int((-mul[k1, k2]) % q), q)) * pow(z, (60060 // 4) * k1 * x + (60060 // 5) * k2 * y, q) for k1 in range(4) for k2 in range(5) if mul[k1, k2]) % q * eu(20, q) % q
    fq = 4 * eu(3, q) % q; okP = int((sumL == gl * fq % q).sum()); mP = int((sumL == gl).sum())
    print(f"field {q}: summed over the lane positions, the field of F on 4 x 5 x lanes = (4/3) x the 4 x 5 potential at {okP} of 20; mutant 1 x at {mP}")
    say("P2", okP == 20 and mP == 0)
    # ---- G1 ----
    print("\n== G1 lensing ==")
    R = {r[0]: r[1:] for r in lens}; one = R[(1, 1, 0, 7)][1]; P43 = R[(4, 3, 0, 7)][1]
    show = lambda f, p=2: (lambda v: ("-" if v < 0 else "+") + f"{abs(v) // 10**p}.{abs(v) % 10**p:0{p}d}")(round(Fr(f) * 10**(6 + p)))
    for a, (en, pu) in R.items(): print(f"  strength {Fr(a[0], a[1])}, axis {a[2] + 1}, offset {a[3]:3d}: push {show(pu)} millionths; energy exact {en}")
    x = P43 / one; print("  4/3 strength over one carry:", show(x / 10**6, 5)); say("G1 one carry reproduces", show(one) == "+12871.55"); say("G1 controls", all(r[0] for r in R.values()) and R[(0, 3, 0, 7)][1] == 0 and R[(4, 3, 0, -7)][1] == P43)
    say("G1 4/3 of a carry within 3 per cent", abs(x - Fr(4, 3)) <= Fr(4, 100), False); y = R[(4, 3, 1, 7)][1] / P43; say(f"G1 axes agree {show(y / 10**6, 6)}", abs(y - 1) <= Fr(1, 1000), False)
    print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)")
    raise SystemExit(1 if kill else 0)
