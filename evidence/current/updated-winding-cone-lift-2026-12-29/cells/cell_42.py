# Cell 42 of the session notebook (notebook.ipynb in this folder).
# Intake audit of the other sessions' load-bearing claims by an independent route: exact condition of the two-flank check, carry-chain flank reads and currents, the squares lines read from the other …
# Run run_rj35228zpfy4ddy6vbthh0rws9, admitted 2026-12-30 00:38:08 UTC, 3.5 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time, random
from math import gcd, factorial
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_intake_other_sessions.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)
def el(): return int(time.time() - t0)
M = 30030
seed = int.from_bytes(os.urandom(4), 'big'); rng = random.Random(seed)

PRE = """PREREGISTERED (29 Dec 2026, 18:25). INTAKE of eight attachments from other sessions; the load-bearing claims rerun by the route (new code from the equations, a new printed seed, full windows, other shells, computed sets, a short reason per claim). Nothing is imported from those sessions.
I1 (another Claude session; exact condition of the two-flank check). The check is complete exactly when the window M(cM - 1) does not exceed lcm(cM - 1, cM + 1). It fails only at c = 1 with M odd, on exactly (M - 1)^2 (source, wrong value) pairs, the pairs X and X +- (M^2 - 1)/2. Reason: agreeing reads give a number of the window equal to X modulo the lcm; the lcm is c^2 M^2 - 1 for cM even and half of that for cM odd; the half exceeds the window unless c = 1. Checks: every source and every wrong value at shells 2..40, c = 1..4, the accepted set against the predicted set; shell 15015 at c = 2 and 3.
I2 (another agent, no run of its own; carry chain). The count matrix N of n summands in base M is the identity modulo M - 1 exactly when gcd(n!, M - 1) = 1, and (-1)^n times the reversal modulo M + 1 exactly when gcd(n!, M + 1) = 1. Checks: n = 2..8, M = 2..80, computed set against predicted set.
I3 (the same agent). For n >= 4 and every M >= 2 the chain has a nonzero current: on the edge (0, M) with no way back when 2 <= M <= n - 2, on the edge (0, n - 2) when M >= n - 1; for n = 2, 3 every current is zero. The current on (0, n - 2) is (M^2 - 1) q(M) / (n! M^(n-1)) with q a polynomial of degree n - 4 whose leading coefficient is n (2^(n-2) (n - 5) + n + 1) / n!. Checks: n = 2..9, M = 2..n + 13.
I4 (the same agent's cusp argument, restated in my terms). For odd s, J = floor((s-1)/4), m0 = s - 4J, the J coefficients of the line for 2s squares satisfy, for k' = 0..J-1, sum_j K_j (-1)^j 2^(2s-12j) [X^(k'-J+j)] psi^(2s-8j) phi4^(8j) = -4 e sum_(d | m) chi4(d) d^(s-1), m = m0 + 4k', e = (-1)^((s-1)/2), psi = sum X^(i(i+1)/2), phi4 = sum (-1)^i X^(i^2). Checks: every odd s from 9 to 101 against the judge of sections 27 and 28. I4b (measured, no kill): the same equations for k' = J..J+3 with the term D 2^(2s-1) [X^(k'-J)] psi^(2s) added. Mutants: K_J moved by 1; the sign e flipped.
I5 (closed forms generated from I4, not fitted). With K_(J-k) = (-1)^(J-k) 2^(12(J-k)-2s) (-4e) P_k(s): P_k = sum_(d | m0+4k) chi4(d) d^(s-1) - sum_(i<k) P_i c_(i,k)(s). Expected: P_1, P_2, P_3 on s = 4n+1 equal the other session's fitted forms; in P_4 the coefficient of 17^(s-1) is 1 and of 13^(s-1) is 4s - 78 (the other agent's prediction); on s = 4n+3 the second-last coefficient is K_(n-1) = (-1)^n 2^(s-19) (7^(s-1) + (4s - 18) 3^(s-1) - 4s + 17) (mine, derived before this run). Every rung k = 0..6 equals the judge on every line that has it.
I6 (exploration, no kill): the same sum on even s, searched for a divisor-sum form.
I7 (another agent's stacking note, no run of its own, plus mine). Its arithmetic: 37, 71, 73, 107, 109 prime; 6^2, 27^2, 33^2 = -1 mod 37, 73, 109; 109 | 2M - 1 and 107M + 1, 71 | 24M + 1, 107 | 26M - 1; one-subtraction reads of K on those trays. Mine: a star number 6n(n-1) + 1 is 1 mod 36 exactly when n is not 2 mod 3, and then it is 36k + 1 with k a generalized pentagonal number and 24k + 1 = (2n - 1)^2; so 37 and 73 (k = 1, 2) are followed by 181 (k = 5), not 109 (k = 3). Reason: 6n(n-1)/36 = n(n-1)/6, an integer iff 3 | n(n-1); n = 3j gives j(3j-1)/2, n = 3j+1 gives j(3j+1)/2.
I8 (mine, applying the closed-space obstruction to the record's source seam). On a closed ring the wave operator sums to zero, so a one-signed source alone has no field. With the uniform background, W h = carry - 1/M has the solution h(g) = t(M - t)/(2M), t = (g + 1) mod M, zero only at the wrap; the pull across an interval of half-side r around the wrap is 1 - (2r + 1)/M. Einstein's form on small shells: mean -1/(M lambda), flux 1 + lambda sum_B phi.
A claim that fails is listed; the run continues."""
P(PRE); P(f'seed: {seed}'); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---------------- I1 ----------------
P('== I1 the exact condition of the two-flank check ==')
set_ok = True; cases = 0; fail_rows = []
for Mm in range(2, 41):
    for c in (1, 2, 3, 4):
        A1 = c*Mm - 1; A2 = c*Mm + 1; W = Mm*A1; acc = set()
        for X in range(W):
            g = X % Mm; slo = X % A1; sup = X % A2
            for gc in range(Mm):
                if gc != g and (c*(slo - gc)) % A1 == (c*(gc - sup)) % A2: acc.add((X, gc))
        cases += W*(Mm - 1); L = A1*A2//gcd(A1, A2); pred = set()
        if W > L:
            for X in range(W):
                for Y in (X + L, X - L):
                    if 0 <= Y < W: pred.add((X, Y % Mm))
        set_ok &= (acc == pred)
        if acc: fail_rows.append((Mm, c, len(acc)))
exp_rows = [(Mm, 1, (Mm - 1)**2) for Mm in range(3, 41, 2)]
P(f'shells 2..40, c = 1..4: {cases} (source, wrong value) cases; accepted set = predicted set at every (shell, c): {want("I1 sets", set_ok)}')
P(f'(shell, c) with any accepted wrong value: exactly the odd shells at c = 1, with (M - 1)^2 pairs each: {want("I1 rows", fail_rows == exp_rows)}; e.g. {fail_rows[:4]}')
Mo = 15015
for c in (1, 2, 3):
    A1 = c*Mo - 1; A2 = c*Mo + 1; acc = 0; n = 50000
    for _ in range(n):
        X = rng.randrange(Mo*A1); g = X % Mo
        for d in (7507, 7508, rng.randrange(1, Mo)):
            gc = (g + d) % Mo; acc += ((c*(X % A1 - gc)) % A1 == (c*(gc - X % A2)) % A2)
    P(f'shell 15015 (lane 2 removed), c = {c}: flanks {A1}, {A2}, gcd {gcd(A1, A2)}; shifts 7507, 7508 and a random one accepted on {acc} of {3*n}')
    want(f'I1 15015 c={c}', (acc > 0) == (c == 1))
P(f'({el()} s)'); P()

# ---------------- I2, I3 ----------------
P('== I2, I3 the carry chain: both flank reads and the currents ==')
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
assert counts(2, 4) == [[10, 6], [6, 10]] and eulerian(4) == [1, 11, 11, 1]
lo_ok = up_ok = 0; grid = 0; lo_bad = []; up_bad = []
for n in range(2, 9):
    f = factorial(n)
    for Mm in range(2, 81):
        N = counts(n, Mm); grid += 1
        isI = all((N[i][j] - (i == j)) % (Mm - 1) == 0 for i in range(n) for j in range(n))
        isF = all((N[i][j] - (-1)**n*(i + j == n - 1)) % (Mm + 1) == 0 for i in range(n) for j in range(n))
        a = (isI == (gcd(f, Mm - 1) == 1)); b = (isF == (gcd(f, Mm + 1) == 1)); lo_ok += a; up_ok += b
        if not a: lo_bad.append((n, Mm))
        if not b: up_bad.append((n, Mm))
P(f'n = 2..8, M = 2..80 ({grid} pairs): N = I mod (M - 1) exactly when gcd(n!, M - 1) = 1 on {lo_ok}; N = (-1)^n reversal mod (M + 1) exactly when gcd(n!, M + 1) = 1 on {up_ok}; exceptions {lo_bad[:5]} {up_bad[:5]}')
want('I2', lo_ok == grid and up_ok == grid)
stat = True; zero23 = True; pos = 0; posn = 0; oneway = 0; lead_ok = []; deg_ok = []
for n in range(2, 10):
    A = eulerian(n); qs = []
    for Mm in range(2, n + 14):
        N = counts(n, Mm); stat &= all(sum(A[i]*N[i][j] for i in range(n)) == Mm**n*A[j] for j in range(n))
        if n <= 3: zero23 &= all(A[i]*N[i][j] == A[j]*N[j][i] for i in range(n) for j in range(n)); continue
        posn += 1
        if Mm <= n - 2: ok = (N[Mm][0] == 0 and N[0][Mm] > 0); oneway += ok
        else: ok = (A[0]*N[0][n-2] - A[n-2]*N[n-2][0] > 0)
        pos += ok; qs.append(Fr(A[0]*N[0][n-2] - A[n-2]*N[n-2][0], Mm*(Mm*Mm - 1)))
    if n >= 4:
        d = qs[:]; lead = None
        for lvl in range(n - 3):
            if lvl == n - 4: lead = d[0]/factorial(n - 4)
            d = [d[i+1] - d[i] for i in range(len(d) - 1)]
        deg_ok.append(all(v == 0 for v in d)); lead_ok.append(lead == Fr(n*(2**(n-2)*(n - 5) + n + 1), factorial(n)))
P(f'Eulerian law stationary at every (n, M): {want("I3 stationary", stat)}; n = 2, 3: every current zero: {want("I3 zero", zero23)}')
P(f'n = 4..9, M = 2..n+13: the named edge carries a positive current on {pos} of {posn} (of them {oneway} one-way edges (0, M) with M <= n - 2): {want("I3 positive", pos == posn)}')
P(f'current on (0, n-2) = (M^2 - 1) q(M)/(n! M^(n-1)) with q of degree n - 4: {deg_ok}; leading coefficient n(2^(n-2)(n-5) + n + 1)/n!: {lead_ok}')
want('I3 polynomial', all(deg_ok)); want('I3 leading', all(lead_ok)); P(f'({el()} s)'); P()

# ---------------- judge for the squares lines (as in sections 27, 28) ----------------
def zigzag(Nn):
    prev = [1]; z = [1]
    for n in range(1, Nn + 1):
        row = [0]*(n + 1)
        for k in range(1, n + 1): row[k] = row[k-1] + prev[n-k]
        prev = row; z.append(row[n])
    return z
def mul(A, B, L):
    C = [0]*L
    for i, a in enumerate(A[:L]):
        if a:
            for j in range(min(L - i, len(B))):
                b = B[j]
                if b: C[i+j] += a*b
    return C
def inv(A, L):
    B = [0]*L; B[0] = 1
    for n in range(1, L): B[n] = -sum(A[k]*B[n-k] for k in range(1, n + 1) if k < len(A))
    return B
def spow(A, e, L):
    if e < 0: A = inv(A, L); e = -e
    R = [1] + [0]*(L - 1)
    while e:
        if e & 1: R = mul(R, A, L)
        A = mul(A, A, L); e >>= 1
    return R
def euler(L):
    A = [1] + [0]*(L - 1)
    for n in range(1, L):
        for i in range(L - 1, n - 1, -1): A[i] -= A[i-n]
    return A
def chi4(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def divs(n): return [d for d in range(1, n + 1) if n % d == 0]
ZIG = zigzag(120)
def target(s, L):
    T = [0]*L; n = 0
    while n*n < L: T[n*n] = 1 if n == 0 else 2; n += 1
    r = spow(T, 2*s, L)
    if s % 2 == 1:
        En = ZIG[s-1]; g = gcd(4, En); cn, D = 4//g, En//g
        S = lambda n: 2**(s-1)*sum(chi4(n//d)*d**(s-1) for d in divs(n)) + (-1)**((s-1)//2)*sum(chi4(d)*d**(s-1) for d in divs(n))
    else:
        Tn = ZIG[s-1]; g = gcd(2**(s+1), Tn); cn, D = 2**(s+1)//g, Tn//g
        if s % 4 == 0: S = lambda n: (-1)**n*sum((-1)**d*d**(s-1) for d in divs(n))
        else: S = lambda n: (-1)**(n-1)*sum((-1)**(d + n//d)*d**(s-1) for d in divs(n))
    t = [0]*L
    for n in range(1, L):
        num = D*r[n] - cn*S(n); assert num % 2 == 0; t[n] = num//2
    return t, D, r, cn
LMAX = 40; E = euler(LMAX); Em = [c*(-1)**i for i, c in enumerate(E)]; E2 = [0]*LMAX
for i, c in enumerate(E):
    if 2*i < LMAX: E2[2*i] = c
XS = [0] + spow(mul(E2, inv(Em, LMAX), LMAX), 24, LMAX)[:LMAX-1]      # x = q (E(q^2)/E(-q))^24, the collapse of the basis: g_j = theta^(2s) x^j
def line(s, extra=8):
    J = (s - 1)//4; L = J + extra + 1; t, D, r, cn = target(s, L); G = []; cur = r
    for j in range(1, J + 1): cur = mul(cur, XS, L); G.append(cur)
    K = []
    for j in range(1, J + 1): K.append(t[j] - sum(G[i][j]*K[i] for i in range(j - 1)))
    mism = sum(1 for n in range(J + 1, L) if sum(G[i][n]*K[i] for i in range(J)) != t[n])
    return dict(s=s, J=J, K=K, D=D, cn=cn, mism=mism, G=G, L=L)
def cusp_R(s, J, K, upto):
    Lx = J + 6; psi = [0]*Lx; i = 0
    while i*(i + 1)//2 < Lx: psi[i*(i + 1)//2] = 1; i += 1
    phi = [0]*Lx; m = 0
    while m*m < Lx: phi[m*m] = (1 if m == 0 else 2)*(-1)**m; m += 1
    r8 = spow(mul(phi, inv(psi, Lx), Lx), 8, Lx); p2s = spow(psi, 2*s, Lx); cur = p2s; cols = []
    for j in range(1, J + 1): cur = mul(cur, r8, Lx); cols.append(cur)
    R = []
    for kp in range(upto):
        v = Fr(0)
        for j in range(1, J + 1):
            idx = kp - J + j
            if 0 <= idx < Lx: v += K[j-1]*(-1)**j*Fr(2)**(2*s - 12*j)*cols[j-1][idx]
        R.append(v)
    return R, p2s

P('== I4 the squares lines read from the other end ==')
LN = {s: line(s) for s in range(9, 102)}
def basis_old(s, j, L): return [0]*j + mul(spow(Em, 4*s - 24*j, L), spow(E2, 24*j - 2*s, L), L)[:L-j]
coll = all(basis_old(s, j, LN[s]['L']) == LN[s]['G'][j-1] for s in (9, 15, 20, 23) for j in range(1, LN[s]['J'] + 1))
rec = (LN[9]['K'] == [24416, -256] and LN[11]['K'] == [1109416, -944768] and LN[15]['K'] == [5980796664, -42401497344, 1224439808])
P(f'judge: the basis written as theta^(2s) x^j equals the product form of section 28 on 18, 30, 40, 46 squares: {want("I4 collapse", coll)}; the recorded lines for 18, 22, 30 squares reproduced: {want("I4 record", rec)}; later-address mismatches on lines 18..202 squares: {sum(v["mism"] for v in LN.values())}')
want('I4 later', sum(v['mism'] for v in LN.values()) == 0)
eqs = bad = eqs2 = bad2 = 0; mutK = mutE = lines_odd = 0
for s in range(9, 102, 2):
    Q = LN[s]; J, K, D = Q['J'], Q['K'], Q['D']; e = (-1)**((s - 1)//2); m0 = s - 4*J; lines_odd += 1
    R, p2s = cusp_R(s, J, K, J + 4)
    rhs = [-4*e*sum(chi4(d)*d**(s-1) for d in divs(m0 + 4*kp)) + (D*2**(2*s - 1)*p2s[kp - J] if kp >= J else 0) for kp in range(J + 4)]
    for kp in range(J + 4):
        if kp < J: eqs += 1; bad += (R[kp] != rhs[kp])
        else: eqs2 += 1; bad2 += (R[kp] != rhs[kp])
    Km = list(K); Km[-1] += 1; Rm, _ = cusp_R(s, J, Km, J); mutK += any(Rm[kp] != rhs[kp] for kp in range(J))
    mutE += any(R[kp] != -rhs[kp] for kp in range(J))
P(f'odd s = 9..101 ({lines_odd} lines, 18 to 202 squares): the J equations below the theta term: {eqs - bad} of {eqs} hold: {want("I4 cusp", bad == 0)}; four more equations per line with the theta term (I4b): {eqs2 - bad2} of {eqs2} hold')
P(f'mutants: last coefficient moved by 1 breaks the equations on {mutK} of {lines_odd} lines; sign e flipped breaks them on {mutE} of {lines_odd}')
want('I4 mutants', mutK == lines_odd and mutE == lines_odd); P(f'({el()} s)'); P()

# ---------------- I5 rungs generated from the system ----------------
P('== I5 every rung as a closed form, generated (not fitted) ==')
def padd(a, b): return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(max(len(a), len(b)))]
def pmul(a, b):
    r = [Fr(0)]*(len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i+j] += x*y
    return r
def ptrim(a):
    a = [Fr(v) for v in a]
    while len(a) > 1 and a[-1] == 0: a.pop()
    return a
def interp(xs, ys):
    n = len(xs); dd = [Fr(y) for y in ys]
    for lvl in range(1, n):
        for i in range(n - 1, lvl - 1, -1): dd[i] = (dd[i] - dd[i-1])/(xs[i] - xs[i-lvl])
    poly = [Fr(0)]; bas = [Fr(1)]
    for i in range(n):
        poly = padd(poly, [dd[i]*c for c in bas]); bas = pmul(bas, [Fr(-xs[i]), Fr(1)])
    return ptrim(poly)
def cpoly(m0, k, kp):
    d = kp - k; Lx = d + 1; psi = [0]*Lx; i = 0
    while i*(i + 1)//2 < Lx: psi[i*(i + 1)//2] = 1; i += 1
    phi = [0]*Lx; m = 0
    while m*m < Lx: phi[m*m] = (1 if m == 0 else 2)*(-1)**m; m += 1
    xs = []; ys = []; pa = spow(psi, 2*m0 + 8*k, Lx)
    for n in range(k, k + d + 1): xs.append(m0 + 4*n); ys.append(mul(pa, spow(phi, 8*(n - k), Lx), Lx)[d])
    return interp(xs, ys)
def rungs(m0, kmax):
    Ps = []
    for kp in range(kmax + 1):
        Pk = {}
        for d in divs(m0 + 4*kp):
            if chi4(d): Pk[d] = padd(Pk.get(d, [Fr(0)]), [Fr(chi4(d))])
        for k in range(kp):
            c = cpoly(m0, k, kp)
            for b, pol in Ps[k].items(): Pk[b] = padd(Pk.get(b, [Fr(0)]), [-v for v in pmul(pol, c)])
        Ps.append({b: ptrim(p) for b, p in Pk.items() if any(v != 0 for v in p)})
    return Ps
def peval(Pk, s): return sum(sum(c*s**i for i, c in enumerate(pol))*Fr(b)**(s - 1) for b, pol in Pk.items())
def pstr(Pk):
    parts = []
    for b in sorted(Pk, reverse=True):
        pol = Pk[b]; terms = [f'{pol[i]}' + ('' if i == 0 else (' s' if i == 1 else f' s^{i}')) for i in range(len(pol) - 1, -1, -1) if pol[i] != 0]
        parts.append('(' + ' + '.join(terms).replace('+ -', '- ') + ')' + ('' if b == 1 else f' {b}^(s-1)'))
    return ' + '.join(parts)
F = lambda *a: [Fr(v) for v in a]
R1 = rungs(1, 6); R3 = rungs(3, 6)
exp1 = {5: F(1), 1: F(-5, 4)}; exp2 = {9: F(1), 3: F(-1), 5: F(-30, 4), 1: F(130, -112, 8)}
exp3 = {13: F(1), 9: F(-54, 4), 3: F(54, -4), 5: F(1155, -212, 8), 1: [Fr(-4756), Fr(12604, 3), Fr(-408), Fr(32, 3)]}
P(f's = 4n+1: P_1 = {pstr(R1[1])}; equal to the other agent\'s formula: {want("I5 P1", R1[1] == exp1)}')
P(f'P_2 = {pstr(R1[2])}; equal to the other session\'s fitted form: {want("I5 P2", R1[2] == exp2)}')
P(f'P_3 = {pstr(R1[3])}; equal to the other session\'s fitted form: {want("I5 P3", R1[3] == exp3)}')
P(f'P_4 = {pstr(R1[4])}')
P(f'in P_4 the coefficient of 17^(s-1) is 1 and of 13^(s-1) is 4s - 78 (the other agent\'s prediction): {want("I5 P4", R1[4].get(17) == F(1) and R1[4].get(13) == F(-78, 4))}')
P(f'P_5 = {pstr(R1[5])}')
exq1 = {7: F(-1), 3: F(18, -4), 1: F(-17, 4)}
P(f's = 4n+3: P_0 = {pstr(R3[0])}; P_1 = {pstr(R3[1])}; equal to the form derived before the run: {want("I5 Q1", R3[1] == exq1)}; P_2 = {pstr(R3[2])}')
tot = ok = 0; per = {}
for s in range(9, 102, 2):
    Q = LN[s]; J, K = Q['J'], Q['K']; e = (-1)**((s - 1)//2); Rr = R1 if s % 4 == 1 else R3
    for k in range(0, min(J, 7)):
        pred = (-1)**(J - k)*Fr(2)**(12*(J - k) - 2*s)*(-4*e)*peval(Rr[k], s); tot += 1; good = (pred == K[J-k-1]); ok += good
        per[(s % 4, k)] = per.get((s % 4, k), [0, 0]); per[(s % 4, k)][0] += good; per[(s % 4, k)][1] += 1
P(f'rungs k = 0..6 against the judge on every odd line 18..202 squares: {ok} of {tot}: {want("I5 rungs", ok == tot)}; by (s mod 4, rung): ' + ', '.join(f'({a},{k}) {v[0]}/{v[1]}' for (a, k), v in sorted(per.items())))
s = 11; n = 2; v = (-1)**n*Fr(2)**(s - 19)*(7**(s-1) + (4*s - 18)*3**(s-1) - 4*s + 17)
P(f'22 squares from the s = 4n+3 form: K_1 = {v} (the judge of section 27: 1109416; the 1927 print: 1103272); 30 squares: K_2 = {(-1)**3*Fr(2)**(15 - 19)*(7**14 + 42*3**14 - 43)} (record: -42401497344)')
lastpow = {2*s: (abs(LN[s]["K"][-1]) & (abs(LN[s]["K"][-1]) - 1) == 0) for s in range(9, 21)}
P(f'last coefficient a pure power of 2, by line: {lastpow}'); P(f'({el()} s)'); P()

# ---------------- I6 even s, exploration ----------------
P('== I6 even s: the same sum, searched for a divisor-sum form (no kill) ==')
def cands(u, s):
    Dv = divs(u); e = s - 1
    return {'sum d^e': sum(d**e for d in Dv), 'odd d': sum(d**e for d in Dv if d % 2), '(-1)^d': sum((-1)**d*d**e for d in Dv), '(-1)^(u/d)': sum((-1)**(u//d)*d**e for d in Dv), '(-1)^(d+u/d)': sum((-1)**(d + u//d)*d**e for d in Dv), 'u/d odd': sum(d**e for d in Dv if (u//d) % 2), 'u/d even': sum(d**e for d in Dv if (u//d) % 2 == 0)}
found = {}
for s in range(14, 61, 2):
    Q = line(s); J, K = Q['J'], Q['K']; m0 = s - 4*J; R, _ = cusp_R(s, J, K, J)
    for div_ in (1, 2, 4):
        if any((m0 + 4*kp) % div_ for kp in range(J)): continue
        tab = [cands((m0 + 4*kp)//div_, s) for kp in range(J)]
        for name in tab[0]:
            vals = [tb[name] for tb in tab]
            if all(vals) and len({R[kp]/vals[kp] for kp in range(J)}) == 1:
                found.setdefault((s % 4, f'u = m/{div_}, {name}'), []).append((s, R[0]/vals[0], Q['cn']))
for key, lst in sorted(found.items()):
    P(f's = {key[0]} mod 4, form [{key[1]}]: holds on {len(lst)} lines s = {[a for a, b, c in lst][:6]}...; constant R/form: {[str(b) for a, b, c in lst][:5]}; constant / numerator of the Eisenstein constant: {[str(b/c) for a, b, c in lst][:5]}')
if not found: P('no candidate form fits')
P(f'({el()} s)'); P()

# ---------------- I7 the stacking note and the star numbers ----------------
P('== I7 the stacking note, and star numbers ==')
def isp(n):
    if n < 2: return False
    i = 2
    while i*i <= n:
        if n % i == 0: return False
        i += 1
    return True
a1 = all(isp(p) for p in (37, 71, 73, 107, 109)) and 35 == 5*7 and (36 % 37, 27*27 % 73, 33*33 % 109) == (36, 72, 108)
a2 = ((2*M - 1) % 109 == 0 and (107*M + 1) % 109 == 0 and (24*M + 1) % 71 == 0 and (26*M - 1) % 107 == 0 and (8*M + 1) % 37 == 0 and (27*M + 1) % 73 == 0 and 107*M + 1 == 109*29479 and 16206*109 == 1766454)
P(f'37, 71, 73, 107, 109 prime, 35 = 5 x 7, 6^2 = 27^2 = 33^2 = -1 on 37, 73, 109: {want("I7 primes", a1)}; 109 | 2M - 1 and 107M + 1, 71 | 24M + 1, 107 | 26M - 1, 37 | 8M + 1, 73 | 27M + 1, 16206 x 109 = 1766454: {want("I7 seats", a2)}')
trip = [R for R in range(6, 6001, 6) if isp(R*R + 1) and isp(2*R*R + 1) and isp(3*R*R + 1)]
P(f'radii R <= 6000 with R^2 + 1, 2R^2 + 1, 3R^2 + 1 all prime: {len(trip)}; the first: {trip[:8]} (the note checked 6..30 and found 6 alone)')
mult = {37: -8, 73: -27, 109: 2, 71: -24, 107: 26}; rd = {}
for p, mu in mult.items():
    okp = 0
    for _ in range(20000):
        X = rng.randrange(M*(M - 1)); g = X % M; okp += ((mu*(X % p - g)) % p == (X//M) % p)
    rd[p] = (okp, pow(M, -1, p) == mu % p)
P(f'K mod p by one subtraction and the multiplier read off the flank (37: -8, 73: -27, 109: 2, 71: -24, 107: 26): right of 20000, and multiplier = extended Euclid: {rd}')
want('I7 reads', all(v == (20000, True) for v in rd.values()))
def genpent(k):
    j = 0
    while j*(3*j - 1)//2 <= k:
        if k in (j*(3*j - 1)//2, j*(3*j + 1)//2): return True
        j += 1
    return False
st_ok = True; ks = []
for n in range(1, 5001):
    S = 6*n*(n - 1) + 1
    if n % 3 != 2:
        k = (S - 1)//36; st_ok &= (S % 36 == 1 and genpent(k) and 24*k + 1 == (2*n - 1)**2)
        if n <= 12: ks.append((S, k))
    else: st_ok &= (S % 36 == 13)
P(f'star numbers 6n(n-1) + 1, n = 1..5000: 1 mod 36 with k = (S - 1)/36 generalized pentagonal and 24k + 1 = (2n - 1)^2 when n is not 2 mod 3, 13 mod 36 otherwise: {want("I7 star", st_ok)}')
P(f'(star number, k): {ks}; 109 = 36 x 3 + 1: star number {109 in [6*n*(n-1)+1 for n in range(1, 10)]}, 3 pentagonal {genpent(3)}')
fx = all((3*m*m - 1)//2 == 36*((m*m - 1)//24) + 1 for m in range(1, 6001) if m % 6 in (1, 5))
P(f'the exponents (m^2 - 1)/24 of the closed form of f (m = 1, 5 mod 6) are those k, and 36k + 1 = (3m^2 - 1)/2, m up to 6000: {want("I7 f exponents", fx)}')
P(f'flanks of the shell M^2 (multiple c = M): M^2 - 1 = 30029 x 30031: {M*M - 1 == 30029*30031}; M^2 + 1 = 73 x 12353437: {M*M + 1 == 73*12353437}, 12353437 prime: {isp(12353437)}, M mod 73 = {M % 73}')
def order(a, p):
    k = 1; v = a % p
    while v != 1: v = v*a % p; k += 1
    return k
P(f'on tray 37: side 6 has order {order(6, 37)}, shell 36 order {order(36, 37)}, M order {order(M, 37)}; on tray 73: M has order {order(M, 73)}'); P(f'({el()} s)'); P()

# ---------------- I8 the carry as a one-signed source on the closed ring ----------------
P('== I8 the carry as a one-signed source on the closed ring ==')
zs = True; wh = 0; whn = 0
for Mm in (6, 10):
    Nr = Mm*(Mm - 1)*(Mm + 1)
    for _ in range(25):
        f = [rng.randrange(-1000, 1000) for _ in range(Nr)]
        zs &= (sum(f[(X + 1) % Nr] + f[(X - 1) % Nr] - f[(X + Mm) % Nr] - f[(X - Mm) % Nr] for X in range(Nr)) == 0)
    h = [Fr(((X % Mm + 1) % Mm)*(Mm - (X % Mm + 1) % Mm), 2*Mm) for X in range(Nr)]
    for X in range(Nr):
        whn += 1; wh += (h[(X + 1) % Nr] + h[(X - 1) % Nr] - h[(X + Mm) % Nr] - h[(X - Mm) % Nr] == (X % Mm == Mm - 1) - Fr(1, Mm))
P(f'closed rings of shells 6 and 10 (every X of M(M-1)(M+1)): the wave operator sums to zero on 50 random fields: {want("I8 sum zero", zs)}; W h = carry - 1/M at every X: {wh} of {whn}')
want('I8 small', wh == whn)
H = [((g + 1) % M)*(M - (g + 1) % M) for g in range(M)]
okH = sum(H[(g + 1) % M] + H[(g - 1) % M] - 2*H[g] == 2*M*(g == M - 1) - 2 for g in range(M))
P(f'Safe Basis shell, every phase g: W h = carry - 1/M with h = t(M - t)/(2M): {okH} of {M}; h = 0 only at the wrap: {[g for g in range(M) if H[g] == 0] == [M - 1]}; largest h = {Fr(max(H), 2*M)} at g = {H.index(max(H))}')
want('I8 Safe Basis', okH == M)
pulls = []
for r in (0, 1, 10, 100, 1000, 15014):
    fl = Fr(H[(M - 1 + r + 1) % M] - H[(M - 1 + r) % M] + H[(M - 1 - r - 1) % M] - H[(M - 1 - r) % M], 2*M); pulls.append((r, str(fl), fl == 1 - Fr(2*r + 1, M)))
P(f'pull across the two ends of an interval of half-side r around the wrap, (r, pull, equal to 1 - (2r+1)/M): {pulls}')
want('I8 pull', all(p[2] for p in pulls))
def solve(Mm, lam):
    A = [[Fr(0)]*(Mm + 1) for _ in range(Mm)]
    for i in range(Mm): A[i][i] = Fr(-2) - lam; A[i][(i + 1) % Mm] += 1; A[i][(i - 1) % Mm] += 1
    A[Mm - 1][Mm] = Fr(1)
    for c in range(Mm):
        pv = next(r for r in range(c, Mm) if A[r][c] != 0); A[c], A[pv] = A[pv], A[c]; iv = 1/A[c][c]; A[c] = [v*iv for v in A[c]]
        for r in range(Mm):
            if r != c and A[r][c] != 0:
                fct = A[r][c]; A[r] = [a - fct*b for a, b in zip(A[r], A[c])]
    return [A[i][Mm] for i in range(Mm)]
for Mm in (6, 30, 66):
    hh = [Fr(((g + 1) % Mm)*(Mm - (g + 1) % Mm), 2*Mm) for g in range(Mm)]; hm = sum(hh)/Mm; row = []
    for lam in (Fr(1, 10), Fr(1, 1000), Fr(1, 100000)):
        ph = solve(Mm, lam); mean = sum(ph)/Mm; src = Mm - 1; B = [(src + d) % Mm for d in (-1, 0, 1)]
        flux = ph[(src + 2) % Mm] - ph[(src + 1) % Mm] + ph[(src - 2) % Mm] - ph[(src - 1) % Mm]
        dev = max(abs(ph[g] - mean - (hh[g] - hm)) for g in range(Mm))
        row.append((str(lam), mean == -1/(Mm*lam), flux == 1 + lam*sum(ph[g] for g in B), int(dev*10**9)))
        want(f'I8 lambda {Mm} {lam}', mean == -1/(Mm*lam) and flux == 1 + lam*sum(ph[g] for g in B))
    P(f'shell {Mm}, Einstein\'s form (W - lambda) phi = carry: (lambda, mean = -1/(M lambda), flux = 1 + lambda sum_B phi, floor(10^9 x largest |phi - mean - (h - mean h)|)): {row}')
P(f'({el()} s)'); P()
P(f'claims failed: {failed if failed else "none"}   ({el()} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
