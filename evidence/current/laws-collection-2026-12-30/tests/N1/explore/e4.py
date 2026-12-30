import time, numpy as np
from math import gcd, lcm
M = 30030; S6 = (2,3,5,7,11,13)
def E(p):
    q = M // p
    return q * pow(q, -1, p)
sis = (260,365,584,819,242,1332)
t0 = time.time()
tot = {}
for A in sis:
    L = lcm(M, A); d = gcd(M, A)
    det = {p: [0]*(p-1) for p in S6}; detm = {p: [0]*(p-1) for p in S6}
    CH = 1 << 20
    for start in range(0, L, CH):
        X = np.arange(start, min(L, start+CH), dtype=np.int64)
        r = X % M; s = X % A
        for p in S6:
            dm = d // gcd(d, p)
            for f in range(1, p):
                rf = (r + f*E(p)) % M
                diff = s - rf
                det[p][f-1] += int(np.count_nonzero(diff % d))
                detm[p][f-1] += int(np.count_nonzero(diff % dm))
    tot[A] = (L, det, detm)
    print(A, "period", L, "d", d, "elapsed", round(time.time()-t0, 1))
for A in sis:
    L, det, detm = tot[A]
    row = []
    for p in S6:
        s_ = sum(det[p]); tt = L*(p-1)
        row.append("%d:%s" % (p, "all" if s_ == tt else ("none" if s_ == 0 else "PARTIAL %d/%d" % (s_, tt))))
    print(A, row, "mutant total", sum(sum(v) for v in tot[A][2].values()))
