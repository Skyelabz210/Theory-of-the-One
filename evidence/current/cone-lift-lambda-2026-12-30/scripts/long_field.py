#!/usr/bin/env python3
"""The unit source's potential where the cone lift's three open directions are long: cubes of side 73 and 97, whole numbers, background taken off."""
import hashlib, pickle, time
from fractions import Fraction as Fr
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). THE FIELD ON THE CONE LIFT'S LONG DIRECTIONS.
With both flanks seated at shells 1, 8, 27 the record counts exactly three open directions for half-sides 254..1519; the longest components are
810809 (lower flank of 27M), 30029 (lower flank of M), 3041 (in the lower flank of 8M). Their box is about 7.4 x 10^13 sites, so near the source
the background 1/V and the tide are below one part in 10^10. The field there is found from two cubes, sides 73 and 97: take off the background's
own field -|x|^2/(6 N^3) (L of it is -1/N^3; the first call had this sign the wrong way round), and fix the constant by its exact scaling 1/N from the two sizes.
F1 judge: the depth at the source meets Watson's constant, 0.252731009858663 (a number from outside this record), to 1 part in 10^5.
F2 the two cubes agree on every pull along an axis for r = 0..10 to 1 part in 10^3.
F3 against the control's field: the control's pulls on the axes of 36, 37, 73 differ from each other; here one number serves all three, and at
   r = 7 it is larger than the control's on 36 by the control's own background and tide, 5 to 12 per cent.
KILL: F1 fails."""
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; S = 90; one = 1 << S
    def cube(n):
        h = n // 2 + 1; w = np.array([1] + [2] * (h - 1), dtype=object); W = w[:, None, None] * w[None, :, None] * w[None, None, :]; V = n**3
        up = list(range(1, h)) + [h - 1]; dn = [1] + list(range(h - 1))                          # odd side
        nb = lambda f: sum(f.take(up, a) + f.take(dn, a) for a in range(3)); dot = lambda a, b: int((W * a * b).sum())
        rhs = np.full((h,) * 3, one, dtype=object); rhs[0, 0, 0] -= V * one; x = rhs * 0; r = rhs.copy(); p = r.copy(); rr = dot(r, r)   # -L (V 2^S G) = 2^S - V 2^S delta
        for it in range(1, 900):
            Ap = 6 * p - nb(p); d = dot(p, Ap); x = x + p * rr // d; r = r - Ap * rr // d; r2 = dot(r, r)
            if max(abs(int(r.max())), abs(int(r.min()))) < 1 << 36: break
            p = r + p * r2 // rr; rr = r2
        x = x - int((W * x).sum()) // V; res = nb(x) - 6 * x - (V * one * (np.indices((h,) * 3).sum(0) == 0).astype(int).astype(object) - one); m = max(abs(int(res.max())), abs(int(res.min())))
        c = Fr((n * n - 1) * m * n * n, 12 * V * one); print(f"cube {n}: {it} rounds, certified error below 1 part in 10^{len(str(c.denominator // c.numerator)) - 1}   ({int(time.time()-t0)} s)", flush=True); return x, V
    g73, V1 = cube(73); g97, V2 = cube(97)
    G1 = lambda x, y, z: Fr(int(g73[x, y, z]), V1 * one) + Fr(x*x + y*y + z*z, 6 * V1); G2 = lambda x, y, z: Fr(int(g97[x, y, z]), V2 * one) + Fr(x*x + y*y + z*z, 6 * V2)
    k = (G2(0, 0, 0) - G1(0, 0, 0)) / (Fr(1, 97) - Fr(1, 73)); K0 = k / 97; depth = -(G2(0, 0, 0) - K0)
    show = lambda f, p=9: (lambda q: ("-" if q < 0 else "") + f"{abs(q) // 10**p}.{abs(q) % 10**p:0{p}d}")(round(Fr(f) * 10**p))
    print("constant x N:", show(k), "; depth at the source:", show(depth, 12)); f1 = abs(depth / Fr(252731009858663, 10**15) - 1) < Fr(1, 10**5); print("F1:", f1)
    pu = lambda G, r: G(r + 1, 0, 0) - G(r, 0, 0); f2 = all(abs(pu(G1, r) / pu(G2, r) - 1) < Fr(1, 1000) for r in range(11)); print("F2:", f2, "; greatest difference", show(max(abs(pu(G1, r) / pu(G2, r) - 1) for r in range(11)) * 10**6, 2), "parts per million")
    d = pickle.load(open("fields.pkl", "rb")); UN = d["V"] << d["S"]; C = d["G"]; cp = lambda a, r: Fr(int(C[tuple((r + 1) * (i == a) for i in range(3))]) - int(C[tuple(r * (i == a) for i in range(3))]), UN)
    print("  r | long directions | control on 36 | 37 | 73 | long over control on 36"); 
    for r in range(17): print(f" {r:2d} | {show(pu(G2, r))} | " + " | ".join(show(cp(a, r)) for a in range(3)) + f" | {show(pu(G2, r) / cp(0, r), 5)}")
    q = pu(G2, 7) / cp(0, 7); f3 = Fr(105, 100) <= q <= Fr(112, 100); print("F3:", f3); LG = 40
    H = np.empty((19, 19, 37), dtype=object)
    for i in np.ndindex(H.shape): v = -(G2(*i) - K0) * (1 << LG); H[i] = v.numerator // v.denominator
    pickle.dump({"h": H, "LG": LG}, open("long.pkl", "wb"))
    print(f"\nclaims failed as written: {[n for n, o in (('F1', f1), ('F2', f2), ('F3', f3)) if not o] or 'none'}   ({int(time.time()-t0)} s)")
    raise SystemExit(0 if f1 else 1)
