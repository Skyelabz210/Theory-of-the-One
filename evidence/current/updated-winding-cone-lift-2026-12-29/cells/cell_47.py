# Cell 47 of the session notebook (notebook.ipynb in this folder).
# First thermodynamic rung for the substrate statement: the carry chain's cycle affinity, exact entropy production bracket, the constant for n summands, one-way steps at lane-size shells, and which …
# Run run_p6khk91y8pw7che7qaxtbt2w0v, admitted 2026-12-30 01:05:02 UTC, 1.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time, random
from math import comb, factorial
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_arrow_entropy.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)
SEED = int.from_bytes(os.urandom(4), 'big'); rng = random.Random(SEED)

PRE = """PREREGISTERED (29 Dec 2026, evening). FIRST THERMODYNAMIC RUNG for his statement of 18:51 ('our work is the substrate of reality, time, gravity and thermodynamics'). Object: the carry chain of his record (n numbers added in base M, carry 0..n-1; stationary weights the Eulerian numbers A(n,i)/n!). Counts by convolution, exact integers and rationals, no floating point. Framing, predictions and proofs are mine.
E0 (one polynomial). N[i][j](M) = F(j+1) - F(j), F(a) = sum over k <= a of (-1)^k C(n,k) C((a-k) M + n-1-i, n), for every M >= 1 (inclusion and exclusion; the terms with k > a are absent for every M, and a term with k <= a whose top is below n is 0 either way). So every count is one polynomial in M of degree at most n, and an identity between counts that holds at more values of M than its degree holds for every M. Checked against the convolution, n = 2..8, M = 1..60 and 30030.
E1 (the arrow's affinity, n = 4). On the cycle 0 -> 2 -> 3 -> 1 -> 0 the product of forward step probabilities over the product of backward ones is R = rho^2, rho = (11 M^2 + 4 M - 36)/(11 M^2 - 4 M - 36), for every M >= 3; at M = 2 the step 2 -> 0 cannot happen and 0 -> 2 can. Proof: the digit complement d -> M-1-d sends carry i to 3-i, so N[i][j] = N[3-i][3-j] and R = (N02 N23/(N20 N32))^2; N20 = C(M+1,4), N23 = N10 = C(M+2,4), N32 = N01 = M(M+1)(M-1)(11M+18)/24, N02 = 11 N20 + C(M+1,3). Mutant: 35 in place of 36 must fail.
E2 (entropy production, n = 4). sigma = J ln R per digit step, J = (M^2-1)/(144 M^3). With 2(R-1)/(R+1) < ln R < (R^2-1)/(2R), both ends of 99 M^2 sigma lie within 3/M^2 of 1 for M = 10..400 and 30030: the entropy production is 1/(99 M^2) to leading order while the current is 1/(144 M). Mutant: 98 in place of 99 must fail.
E3 (n summands, measured). c_n = lim M^2 sigma_n = sum over pairs of d_ij^2/(A_i A_j), d_ij the coefficient of M^(n-1) in A_i N_ij - A_j N_ji (the M^n coefficient is 0). c_4 = 1/99 predicted; c_5..c_8 measured; at M = 30030 both ends of the exact bracket of M^2 sigma_n lie within one part in 1000 of c_n.
E4 (one-way steps). A step i -> j can happen exactly when j M - i <= n (M-1) and (j+1) M - 1 - i >= 0. Predicted: computed support equals this set, n = 2..16, shells M = 2, 3, 5, 7, 11, 13; a shell M has a step that can happen one way and not back exactly when n >= M + 2 (M = 2 at n = 4, the n where the current first exists).
E5 (which mirror reverses the arrow). The digit complement (X -> M^L - 1 - X) leaves every current unchanged: J[n-1-i][n-1-j] = J[i][j], n = 2..8, M = 2..40. Reading the digit positions from the high end reverses every current by definition. So the current's direction lies along the positions (carries go up), not along the successor.
A claim that fails is listed; the run continues."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P(f'seed {SEED}'); P()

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
def Nformula(n, Mm, i, j):
    def F(a): return sum((-1)**k*comb(n, k)*comb((a - k)*Mm + n - 1 - i, n) for k in range(0, min(a, n) + 1))
    return F(j + 1) - F(j)
def polymul(a, b):
    r = [Fr(0)]*(len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i + j] += x*y
    return r
def interp(xs, ys):
    n = len(xs); res = [Fr(0)]*n
    for k in range(n):
        num = [Fr(1)]; den = Fr(1)
        for m in range(n):
            if m != k: num = polymul(num, [Fr(-xs[m]), Fr(1)]); den *= (xs[k] - xs[m])
        for t in range(n): res[t] += ys[k]*num[t]/den
    return res
def dec(fr, places=12):
    fr = Fr(fr); s = '-' if fr < 0 else ''; fr = abs(fr); q = fr.numerator*10**places // fr.denominator
    return s + str(q // 10**places) + '.' + str(q % 10**places).zfill(places)

P('== E0 every count is one polynomial in M ==')
N30030 = {}; bad = 0; tested = 0
for n in range(2, 9):
    for Mm in list(range(1, 61)) + [30030]:
        N = counts(n, Mm)
        if Mm == 30030: N30030[n] = N
        for i in range(n):
            for j in range(n): tested += 1; bad += (Nformula(n, Mm, i, j) != N[i][j])
P(f'closed form against the convolution, n = 2..8, M = 1..60 and 30030: {tested} entries, mismatches {bad}'); want('E0 closed form', bad == 0)
ok4 = ok23 = 0; tot = 0
for Mm in range(1, 401):
    N = counts(4, Mm); d = Mm*(Mm*Mm - 1); tot += 1
    ok4 += (6*(N[0][2] - 11*N[2][0]) == d and 6*(11*N[2][3] - N[3][2]) == d and 6*(N[3][1] - 11*N[1][3]) == d and 6*(11*N[1][0] - N[0][1]) == d and N[0][3] == N[3][0] and N[1][2] == N[2][1])
    z = True
    for n in (2, 3):
        A = eulerian(n); Nn = counts(n, Mm); z &= all(A[i]*Nn[i][j] == A[j]*Nn[j][i] for i in range(n) for j in range(n))
    ok23 += z
P(f'M = 1..400 ({tot} values, degree at most 4): n = 4 current (M^2 - 1)/(144 M^3) on 0->2, 2->3, 3->1, 1->0 and zero on the two other pairs: {ok4} of {tot}; n = 2 and 3 every current zero: {ok23} of {tot}')
P('with E0 these are identities between polynomials of degree at most 4 checked at 400 values, so they hold for every M: the current is zero for 2 and 3 summands and (M^2 - 1)/(144 M^3) on one cycle for 4, at every base')
want('E0 n = 4 for every M', ok4 == tot and ok23 == tot); P()

P('== E1 the affinity of the cycle, n = 4 ==')
def rho(Mm, c=36): return Fr(11*Mm*Mm + 4*Mm - c, 11*Mm*Mm - 4*Mm - c)
ok = mut = tot = 0
for Mm in list(range(3, 401)) + [30030]:
    N = counts(4, Mm) if Mm != 30030 else N30030[4]; tot += 1
    R = Fr(N[0][2]*N[2][3]*N[3][1]*N[1][0], N[2][0]*N[3][2]*N[1][3]*N[0][1])
    ok += (R == rho(Mm)**2 and N[2][0] == comb(Mm + 1, 4) and N[2][3] == N[1][0] == comb(Mm + 2, 4) and 24*N[0][1] == Mm*(Mm + 1)*(Mm - 1)*(11*Mm + 18) and N[3][2] == N[0][1] and N[0][2] == 11*N[2][0] + comb(Mm + 1, 3))
    mut += (R == rho(Mm, 35)**2)
P(f'M = 3..400 and 30030: R = rho^2 with rho = (11 M^2 + 4 M - 36)/(11 M^2 - 4 M - 36), and the four closed forms: {ok} of {tot}; mutant with 35: {mut} of {tot}')
want('E1 affinity', ok == tot and mut == 0)
N2 = counts(4, 2)
P(f'M = 2: N[0][2] = {N2[0][2]}, N[2][0] = {N2[2][0]}, N[3][1] = {N2[3][1]}, N[1][3] = {N2[1][3]}: the steps 0->2 and 3->1 happen and their reverses cannot; such a step occurs with probability {Fr(N2[0][2] + N2[3][1], 24*16)} per digit step in the stationary chain')
want('E1 base 2 one-way', N2[0][2] > 0 and N2[2][0] == 0 and N2[3][1] > 0 and N2[1][3] == 0)
P(f'rho at M = 3, 5, 7, 11, 13, 30030: {[str(rho(m)) for m in (3, 5, 7, 11, 13, 30030)]}')
P('rho - 1 = 8M/((M - 2)(11M + 18)); rho = (a + 4M)/(a - 4M) with a = 11 M^2 - 36, so ln R = 4 artanh(4M/(11 M^2 - 36))'); P()

P('== E2 entropy production per digit step, n = 4 ==')
def bracket4(Mm):
    J = Fr(Mm*Mm - 1, 144*Mm**3); R = rho(Mm)**2
    return J*2*(R - 1)/(R + 1), J*(R*R - 1)/(2*R)
ok2 = mut2 = tot2 = 0
for Mm in list(range(10, 401)) + [30030]:
    lo, hi = bracket4(Mm); tol = Fr(3, Mm*Mm); tot2 += 1
    ok2 += (lo < hi and abs(99*Mm*Mm*lo - 1) <= tol and abs(99*Mm*Mm*hi - 1) <= tol)
    mut2 += (abs(98*Mm*Mm*lo - 1) <= tol and abs(98*Mm*Mm*hi - 1) <= tol)
P(f'M = 10..400 and 30030: both ends of 99 M^2 sigma within 3/M^2 of 1: {ok2} of {tot2}; mutant with 98: {mut2} of {tot2}')
want('E2 leading term 1/(99 M^2)', ok2 == tot2 and mut2 < tot2)
for Mm in (3, 5, 7, 11, 13, 30030):
    lo, hi = bracket4(Mm)
    P(f'  M = {Mm}: J = {Fr(Mm*Mm - 1, 144*Mm**3)}; 99 M^2 sigma between {dec(99*Mm*Mm*lo, 15)} and {dec(99*Mm*Mm*hi, 15)}; digit steps per nat of evidence about the direction between {lo.denominator // lo.numerator if False else (hi.denominator // hi.numerator)} and {-(-lo.denominator // lo.numerator)}')
P()

P('== E3 the constant for n summands ==')
cn = {}; okc = True
for n in range(4, 9):
    A = eulerian(n); xs = list(range(1, n + 2))
    poly = [[interp(xs, [Fr(Nformula(n, x, i, j)) for x in xs]) for j in range(n)] for i in range(n)]
    top0 = True; c = Fr(0); nz = 0
    for i in range(n):
        for j in range(i + 1, n):
            D = [A[i]*poly[i][j][t] - A[j]*poly[j][i][t] for t in range(n + 1)]
            top0 &= (D[n] == 0); d = D[n - 1]; nz += (d != 0); c += d*d/(A[i]*A[j])
    cn[n] = c; N = N30030[n]; Mm = 30030; Dn = factorial(n)*Mm**n; lo = hi = Fr(0); oneway = 0; live = 0
    for i in range(n):
        for j in range(i + 1, n):
            a = A[i]*N[i][j]; b = A[j]*N[j][i]
            if a == b: continue
            if a == 0 or b == 0: oneway += 1; continue
            live += 1; lo += Fr(2*(a - b)**2, (a + b)*Dn); hi += Fr((a - b)**2*(a + b), 2*a*b*Dn)
    near = abs(Mm*Mm*lo - c)*1000 <= c and abs(Mm*Mm*hi - c)*1000 <= c; okc &= (top0 and near and oneway == 0)
    P(f'  n = {n}: c_n = {c} = {dec(c, 12)}; pairs with a current {nz} of {n*(n-1)//2} (at M = 30030: {live}, one-way {oneway}); M^2 sigma at M = 30030 between {dec(Mm*Mm*lo, 12)} and {dec(Mm*Mm*hi, 12)}; within one part in 1000 of c_n: {near}; M^n coefficient zero: {top0}')
want('E3 constants', okc and cn[4] == Fr(1, 99)); P(f'c_4 = 1/99: {cn[4] == Fr(1, 99)}'); P()

P('== E4 one-way steps at shells 2, 3, 5, 7, 11, 13 ==')
same = True; iff = True; rows = []
for p in (2, 3, 5, 7, 11, 13):
    first = None; fl = None
    for n in range(2, 17):
        N = counts(n, p)
        supp = {(i, j) for i in range(n) for j in range(n) if N[i][j] > 0}
        pred = {(i, j) for i in range(n) for j in range(n) if j*p - i <= n*(p - 1) and (j + 1)*p - 1 - i >= 0}
        same &= (supp == pred); ow = sorted((i, j) for (i, j) in supp if (j, i) not in supp)
        iff &= (bool(ow) == (n >= p + 2))
        if ow and first is None: first = n; fl = ow
    rows.append((p, first, fl))
P(f'support = predicted set for n = 2..16 on all six shells: {same}; one-way steps exist exactly when n >= M + 2: {iff}')
P(f'(shell, first n with a one-way step, the steps): {rows}')
want('E4 one-way', same and iff); P()

P('== E5 which mirror reverses the current ==')
sym = inv = True; cases = 0
for n in range(2, 9):
    A = eulerian(n)
    for Mm in range(2, 41):
        N = counts(n, Mm); cases += 1
        sym &= all(N[i][j] == N[n-1-i][n-1-j] for i in range(n) for j in range(n))
        inv &= all(A[i]*N[i][j] - A[j]*N[j][i] == A[n-1-i]*N[n-1-i][n-1-j] - A[n-1-j]*N[n-1-j][n-1-i] for i in range(n) for j in range(n))
cyc = [(0, 2), (2, 3), (3, 1), (1, 0)]; img = [(3 - i, 3 - j) for i, j in cyc]
okx = 0
for _ in range(2000):
    L = 6; Mm = 30030; ds = [rng.randrange(Mm) for _ in range(L)]
    X = sum(d*Mm**k for k, d in enumerate(ds)); Xc = sum((Mm - 1 - d)*Mm**k for k, d in enumerate(ds)); okx += (X + Xc == Mm**L - 1)
P(f'n = 2..8, M = 2..40 ({cases} cases): N[i][j] = N[n-1-i][n-1-j]: {sym}; every current unchanged by the digit complement: {inv}')
P(f'the n = 4 cycle {cyc} goes to {img}: the same four steps in the same direction: {sorted(cyc) == sorted(img)}; digit complement is X -> M^L - 1 - X on 2000 of {okx} draws (shell 30030, 6 digits)')
want('E5 mirror', sym and inv and sorted(cyc) == sorted(img) and okx == 2000)
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
