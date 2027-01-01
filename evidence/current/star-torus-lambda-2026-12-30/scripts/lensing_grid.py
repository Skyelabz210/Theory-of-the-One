#!/usr/bin/env python3
"""Lensing part B: does the once-floored weight table matter, and does Einstein's lambda in the weight change the push?"""
import hashlib, pickle, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
import lensing_torus as T
PRE = """PREREGISTERED (30 Dec 2026). LENSING PART B, b = 7 on the 36 axis, a = 1, three weight tables: from -G floored at 1/2^14 (part B's run), from -G
floored at 1/2^20, and from -psi (Einstein's lambda = 1/V form) floored at 1/2^20.
W1. The two tables from -G give pushes within 1 per cent of each other. W2. The table from -psi gives a push toward the source that is smaller than
the table from -G at the same 1/2^20, since psi's pull is smaller at every r (B3a); the difference is below 1 per cent."""
def job(a):
    lg, which = a; T.LG = lg; T.D = 1 << lg
    if which == "psi":
        d = pickle.load(open("fields.pkl", "rb")); UN = d["V"] << d["S"]; d["G"] = d["phi"] + UN; T.pickle = type("P", (), {"load": staticmethod(lambda f: d)})
    r = T.job((1, 1, 0, 7)); return a, r[1], -r[2][-1]
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time()
    with ProcessPoolExecutor(3) as ex: R = {r[0]: r[1:] for r in ex.map(job, [(14, "G"), (20, "G"), (20, "psi")])}
    for k, v in R.items(): print(f"table from -{k[1]} at 1/2^{k[0]}: push {T.ppm(v[1], 6)} millionths of the forward momentum; energy exact {v[0]}")
    a, b, c = (R[k][1] for k in ((14, "G"), (20, "G"), (20, "psi"))); print("W1:", abs(a - b) < b / 100, f"; W2: {0 < c < b and b - c < b / 100}; (G - psi)/G in millionths: {T.ppm((b - c) / b, 3)}   ({int(time.time()-t0)} s)")
