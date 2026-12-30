# Cell 46 of the session notebook (notebook.ipynb in this folder).
# Test the five resolutions of the pasted synthesis by exact arithmetic: the n = 4 carry current and its scaling, the 0.3123 distance, and the 682 packings counted by largest curvature
# Run run_4y67b4ghyc02yy5mc2nxxca4v3, admitted 2026-12-30 00:54:55 UTC, 75.7 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time
from math import gcd, factorial
from functools import reduce
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_intake_synthesis.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)

PRE = """PREREGISTERED (29 Dec 2026, 18:51). INTAKE of a pasted synthesis from another agent ("Finite Null-Geometry"), five resolutions and a verdict, no run of its own. Its checkable statements rerun by exact arithmetic. Predictions are mine.
Z1 (its arrow resolution). For n = 4 the current is J_02 = (M^2 - 1)/(144 M^3) on the single cycle 0 -> 2 -> 3 -> 1 -> 0 and every other current is zero; for n = 2, 3 every current is zero. Expected: all true, M = 2..200. Its next sentence, 'the leading term is exactly 1/(144 M^2); it scales strictly as 1/M^2', contradicts its own formula: predicted FALSE, the current times M tends to 1/144.
Z2 (its spectral resolution). 'The ring's low spectrum grows linearly with k': predicted FALSE; exact identity level(2k) = level(k) (4 - level(k)), so the second level is nearly four times the first. Checked through the Chebyshev identity on rationals.
Z5 (its distance resolution). The distribution of floor(n/7) - floor(n/11) over the 60 units of Z/77 is stated as {0: 8, 1: 15, 2: 14, 3: 15, 4: 8} with total variation distance from uniform 'exactly 1081/3461'. Predicted: the stated distribution, if right, gives 2/15, not 1081/3461. Computed from the definition.
Z3 (its packing resolution, measured, no kill). It gives two different definitions of the count 682 in consecutive sentences. The concrete one: primitive positive integer 9-tuples with (sum k)^2 = 7 sum k^2 and largest curvature at most 37. Counted here by largest curvature b = 1, 2, ..., as sorted tuples, so that any bound that gives 682 shows itself.
A claim that fails is listed; the run continues."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

def counts(n, Mm):
    cnt = [1]
    for _ in range(n):
        pre = [0]
        for v in cnt: pre.append(pre[-1] + v)
        cnt = [pre[min(t + 1, len(pre) - 1)] - pre[max(t + 1 - Mm, 0)] for t in range(len(cnt) + Mm - 1)]
    pre = [0]
    for v in cnt: pre.append(pre[-1] + v)
    def rs(a, b):
        a = max(a, 0); b = min(b, len(cnt)); return pre[b] - pre[a] if b > a else 0
    return [[rs(j*Mm - i, (j + 1)*Mm - i) for j in range(n)] for i in range(n)]
def eulerian(n):
    A = [1]
    for m in range(2, n + 1): A = [(k + 1)*(A[k] if k < len(A) else 0) + (m - k)*(A[k-1] if k >= 1 else 0) for k in range(m)]
    return A
P('== Z1 the n = 4 current ==')
A4 = eulerian(4); okf = okc = 0; tot = 0
for Mm in range(2, 201):
    N = counts(4, Mm); J = [[Fr(A4[i]*N[i][j] - A4[j]*N[j][i], 24*Mm**4) for j in range(4)] for i in range(4)]; tot += 1
    j02 = Fr(Mm*Mm - 1, 144*Mm**3); okf += (J[0][2] == j02)
    okc += (J[2][3] == j02 and J[3][1] == j02 and J[1][0] == j02 and J[0][3] == 0 and J[1][2] == 0)
P(f'M = 2..200: J_02 = (M^2 - 1)/(144 M^3) on {okf} of {tot}; the same current on 2->3, 3->1, 1->0 and zero on 0-3 and 1-2 (one cycle) on {okc} of {tot}')
want('Z1 formula', okf == tot and okc == tot)
z23 = all(eulerian(n)[i]*counts(n, Mm)[i][j] == eulerian(n)[j]*counts(n, Mm)[j][i] for n in (2, 3) for Mm in range(2, 61) for i in range(n) for j in range(n))
P(f'n = 2, 3, M = 2..60: every current zero: {want("Z1 n<=3", z23)}')
seq = [(Mm, str(Fr(Mm*Mm - 1, 144*Mm**3)*Mm), str(Fr(Mm*Mm - 1, 144*Mm**3)*Mm*Mm)) for Mm in (2, 10, 100, 30030)]
P(f'(M, M x J_02, M^2 x J_02): {seq}; M x J_02 tends to 1/144 = {Fr(1, 144)} and M^2 x J_02 grows without bound, so the current scales as 1/M, not 1/M^2: the sentence is off, the formula is right'); P()

P('== Z2 the ring\'s low levels ==')
ok = 0; n = 0
for V in (36, 73, 1001, 30030):
    for num, den in ((999, 1000), (9999, 10000), (1, 3)):
        y = Fr(num, den); lam = 2 - 2*y; lam2 = 2 - 2*(2*y*y - 1); n += 1; ok += (lam2 == lam*(4 - lam))
P(f'identity 2 - 2cos(2t) = (2 - 2cos t)(4 - (2 - 2cos t)) on rational cosines: {ok} of {n}; so level(2)/level(1) = 4 - level(1), close to 4 for a long ring: the low levels grow as k^2, and "linearly" is off. The lanes operator is the Laplacian of the product of the lane rings, which is what section 26 used'); P()

P('== Z5 the stated distance ==')
units = [x for x in range(1, 77) if gcd(x, 77) == 1]; dist = {}
for x in units: d = x//7 - x//11; dist[d] = dist.get(d, 0) + 1
tvd = sum(abs(Fr(c, len(units)) - Fr(1, len(dist))) for c in dist.values())/2
P(f'floor(n/7) - floor(n/11) over the {len(units)} units of Z/77: {dict(sorted(dist.items()))}; stated {{0: 8, 1: 15, 2: 14, 3: 15, 4: 8}}: {dict(sorted(dist.items())) == {0: 8, 1: 15, 2: 14, 3: 15, 4: 8}}')
P(f'total variation distance from uniform on its {len(dist)} values: {tvd}; the note\'s 1081/3461: equal {tvd == Fr(1081, 3461)}; 1081/3461 to four places is 0.{(1081*10000)//3461:04d}, and {tvd} is 0.{(tvd.numerator*10000)//tvd.denominator:04d}')
want('Z5 distribution as stated', dict(sorted(dist.items())) == {0: 8, 1: 15, 2: 14, 3: 15, 4: 8}); P()

P('== Z3 the 682 packings, counted by largest curvature ==')
def search(r, m, s, q, acc, lo):
    if r == 0:
        if s == 0 and q == 0: sols.append(tuple(acc))
        return
    if s < r*lo or s > r*m: return
    a, b = divmod(s, r)
    if q < (r - b)*a*a + b*(a + 1)*(a + 1): return
    if m > lo:
        x, rem = divmod(s - r*lo, m - lo)
        qmax = x*m*m + ((lo + rem)**2 if x < r else 0) + max(r - x - 1, 0)*lo*lo
        if x >= r: qmax = r*m*m
    else: qmax = r*lo*lo
    if q > qmax: return
    for v in range(min(m, s - (r - 1)*lo), lo - 1, -1):
        if v*v > q: continue
        acc.append(v); search(r - 1, v, s - v, q - v*v, acc, lo); acc.pop()
cum = 0; cum_all = 0; table = []; hit = None; done = 0
for b in range(1, 61):
    if time.time() - t0 > 70: break
    sols = []
    for t in range((b + 8 + 6)//7, (9*b)//7 + 1):
        S = 7*t; Q = 7*t*t
        if Q - b*b < 0: continue
        search(8, b, S - b, Q - b*b, [b], 1)
    prim = sum(1 for tup in sols if reduce(gcd, tup) == 1); cum += prim; cum_all += len(sols); table.append((b, prim, cum)); done = b
    if cum == 682 and hit is None: hit = b
P(f'sorted positive 9-tuples with (sum k)^2 = 7 sum k^2, by largest curvature b (b, primitive with that largest value, primitive total up to b): {table[:14]} ...')
c37 = next((c for b, p, c in table if b == 37), None)
P(f'completed to b = {done}; primitive total with largest curvature at most 37: {c37} (the note: 682); a bound b where the total is exactly 682: {hit}; totals around it: {[(b, c) for b, p, c in table if 500 <= c <= 900]}')
first = next((tup for tup in [None]), None)
sols = []; search(8, 4, 21 - 4, 63 - 16, [4], 1)
P(f'smallest example found by the search at b = 4, sum 21: {sols[:2]}; check {[(sum(x), sum(v*v for v in x), sum(x)**2 == 7*sum(v*v for v in x)) for x in sols[:2]]}')
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
