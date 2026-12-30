# Cell 7 of the session notebook (notebook.ipynb in this folder).
# Arrow threshold: carry chain symmetry, exact current polynomials in M, certificates for every base
# Run run_hejxbht50r7qyv1hfazfnxjxkj, admitted 2026-12-29 13:24:13 UTC, 2.7 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, itertools
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_t7_threshold.txt'); open(LOG,'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG,'a') as f: f.write(s+'\n')
print('cwd', os.getcwd(), '| workdir', WD, '| report present:', os.path.exists('/home/claude/results/OP2_winding_report.md'))

PRE = """PREREGISTERED (29 Dec 2026). Carry chain of n summands in base M; state = carry 0..n-1.
C1 complement symmetry P[n-1-i][n-1-j] = P[i][j] for every M >= 2, n >= 2 (digit complement d -> M-1-d).
C2 at n = 2 and 3 every current pi_i P_ij - pi_j P_ji is 0 for every M (forced by C1 plus stationarity).
C3 at n = 4: J02 = J23 = +(M^2-1)/(144 M^3), J01 = J13 = -(M^2-1)/(144 M^3), J03 = J12 = 0, as an identity in M, every M >= 2.
C4 for n = 4..10 some current is nonzero for every M >= 2 (one-signed shifted polynomial, plus direct values below M = n).
C5 one-way edges (P_ij > 0 = P_ji) exist exactly when 2 <= M <= n-2.
KILL: any M or n in range where an identity or certificate fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---------- exact chain by direct counting ----------
def digit_sum_counts(M, n):
    c = [1]
    for _ in range(n):
        new = [0]*(len(c)+M-1)
        for a, ca in enumerate(c):
            for d in range(M): new[a+d] += ca
        c = new
    return c
def holte_direct(M, n):
    cnt = digit_sum_counts(M, n)
    Pm = [[0]*n for _ in range(n)]
    for i in range(n):
        for s, c in enumerate(cnt):
            Pm[i][(i+s)//M] += c
    return Pm            # numerators over M**n
def eulerian(n):
    A = [1]
    for m in range(2, n+1):
        A = [(j+1)*(A[j] if j < len(A) else 0) + (m-j)*(A[j-1] if j >= 1 else 0) for j in range(m)]
    return A
def currents_direct(M, n):
    Pm = holte_direct(M, n); A = eulerian(n)
    return [[A[i]*Pm[i][j] - A[j]*Pm[j][i] for j in range(n)] for i in range(n)]   # over n! * M**n

# ---------- C1: symmetry, by bijection (exhaustive) and by counting (grid) ----------
P('== C1 complement symmetry ==')
bij_cases = [(2,4),(3,4),(4,3),(5,3),(3,5),(2,7),(6,3)]
tot = 0; bad = 0
for M, n in bij_cases:
    for d in itertools.product(range(M), repeat=n):
        s = sum(d); sc = n*(M-1) - s
        for c in range(n):
            out = (c+s)//M; outc = (n-1-c+sc)//M
            tot += 1
            if outc != n-1-out: bad += 1
P('bijection check, every digit tuple and every carry-in, cases', bij_cases, ': tested', tot, 'failures', bad)
grid_bad = 0; grid_n = 0; stat_bad = 0
for n in range(2, 11):
    A = eulerian(n)
    for M in range(2, 21):
        Pm = holte_direct(M, n); grid_n += 1
        if any(Pm[n-1-i][n-1-j] != Pm[i][j] for i in range(n) for j in range(n)): grid_bad += 1
        if any(sum(A[i]*Pm[i][j] for i in range(n)) != A[j]*M**n for j in range(n)): stat_bad += 1
        if any(sum(Pm[i]) != M**n for i in range(n)): stat_bad += 1
P('counting check, n = 2..10, M = 2..20:', grid_n, 'chains, symmetry failures', grid_bad, ', stationarity (Eulerian law) failures', stat_bad)
P('proof: with carry-in c and digits d, s = c + sum d = c_out*M + rho, 0 <= rho < M. Complement digits and carry-in n-1-c give')
P('       nM - 1 - s = (n-1-c_out)*M + (M-1-rho), so the carry-out is n-1-c_out. The map is a bijection on digit tuples. QED for every M, n.')
P()

# ---------- what symmetry + stationarity leave free ----------
def rank_fr(rows):
    rows = [r[:] for r in rows]; rk = 0; ncol = len(rows[0]) if rows else 0
    for col in range(ncol):
        piv = None
        for r in range(rk, len(rows)):
            if rows[r][col] != 0: piv = r; break
        if piv is None: continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        pv = rows[rk][col]
        rows[rk] = [x/pv for x in rows[rk]]
        for r in range(len(rows)):
            if r != rk and rows[r][col] != 0:
                f = rows[r][col]; rows[r] = [x - f*y for x, y in zip(rows[r], rows[rk])]
        rk += 1
    return rk
def free_current_dim(n):
    pairs = [(i,j) for i in range(n) for j in range(i+1,n)]; idx = {p:k for k,p in enumerate(pairs)}
    rows = []
    for (i,j) in pairs:                       # J_ij = J_{c(i)c(j)} = -J_{c(j)c(i)}
        r = [Fr(0)]*len(pairs); r[idx[(i,j)]] += 1; r[idx[(n-1-j, n-1-i)]] += 1; rows.append(r)
    for i in range(n):                        # stationarity: net current out of i is 0
        r = [Fr(0)]*len(pairs)
        for j in range(n):
            if j == i: continue
            if i < j: r[idx[(i,j)]] += 1
            else: r[idx[(j,i)]] -= 1
        rows.append(r)
    return len(pairs) - rank_fr(rows)
P('== C2: currents allowed by complement symmetry plus stationarity ==')
dims = {n: free_current_dim(n) for n in range(2, 13)}
P('free dimensions, n = 2..12:', [dims[n] for n in range(2,13)])
P('n = 2, 3 have dimension 0: every current is forced to 0, for every M. n = 4 has dimension 1: one circulation.')
c2_bad = 0
for n in (2,3):
    for M in range(2, 201):
        J = currents_direct(M, n)
        if any(J[i][j] != 0 for i in range(n) for j in range(n)): c2_bad += 1
P('direct check n = 2, 3, M = 2..200: chains with a nonzero current:', c2_bad)
P()

# ---------- polynomials in M ----------
def ptrim(a):
    a = list(a)
    while a and a[-1] == 0: a.pop()
    return a
def padd(a, b):
    r = [Fr(0)]*max(len(a), len(b))
    for i, x in enumerate(a): r[i] += x
    for i, x in enumerate(b): r[i] += x
    return ptrim(r)
def pscale(a, c): return ptrim([x*c for x in a])
def pmul(a, b):
    if not a or not b: return []
    r = [Fr(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        if x == 0: continue
        for j, y in enumerate(b): r[i+j] += x*y
    return ptrim(r)
def peval(a, x):
    v = Fr(0)
    for c in reversed(a): v = v*x + c
    return v
def pshift(a, s):
    r = []
    for c in reversed(a): r = padd(pmul(r, [Fr(s), Fr(1)]), [c])
    return r
def pstr(a):
    if not a: return '0'
    out = []
    for k, c in enumerate(a):
        if c == 0: continue
        out.append(f'({c})' + ('' if k == 0 else ('*M' if k == 1 else f'*M^{k}')))
    return ' + '.join(out)
def binom_poly(a, b, n):                      # C(a*M + b, n) as a polynomial in M
    r = [Fr(1)]
    for t in range(n): r = pmul(r, [Fr(b-t), Fr(a)])
    return pscale(r, Fr(1, math.factorial(n)))
def N_poly(i, j, n):                          # numerator count of P[i][j], valid for M >= n
    tot = []
    for r in range(0, j+1):
        tot = padd(tot, pscale(binom_poly(j+1-r, n-1-i, n), Fr((-1)**r*math.comb(n, r))))
    for r in range(0, j):
        tot = padd(tot, pscale(binom_poly(j-r, n-1-i, n), Fr(-((-1)**r)*math.comb(n, r))))
    return tot
NP = {}
for n in range(2, 11):
    NP[n] = [[N_poly(i, j, n) for j in range(n)] for i in range(n)]
# oracle fidelity of the polynomial against direct counting
orc_bad = 0; orc_n = 0; below = {}
for n in range(2, 11):
    for M in range(2, n+9):
        Pm = holte_direct(M, n)
        mism = sum(1 for i in range(n) for j in range(n) if peval(NP[n][i][j], M) != Pm[i][j])
        if M >= n:
            orc_n += 1; orc_bad += (mism > 0)
        else:
            below.setdefault(n, []).append((M, mism))
P('== polynomial form of the chain ==')
P('P[i][j]*M^n as a polynomial in M (inclusion-exclusion), against direct counting for n = 2..10, M = n..n+8:', orc_n, 'chains, mismatching chains', orc_bad)
P('below M = n the polynomial is not the count (entries that differ, by (M, count)):', {n: below[n] for n in sorted(below) if n >= 3})
P()

def J_poly(n):
    A = eulerian(n)
    return [[padd(pscale(NP[n][i][j], Fr(A[i])), pscale(NP[n][j][i], Fr(-A[j]))) for j in range(n)] for i in range(n)]   # over n! M^n
JP = {n: J_poly(n) for n in range(2, 11)}

P('== C3: n = 4, currents as polynomials (J = poly / (24 M^4)) ==')
for (i,j) in [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]:
    P(f'  J{i}{j} * 24 M^4 =', pstr(JP[4][i][j]))
target = pscale([Fr(0), Fr(-1), Fr(0), Fr(1)], Fr(1,6))      # M(M^2-1)/6  = 24 M^4 * (M^2-1)/(144 M^3)
neg = pscale(target, Fr(-1))
ok3 = (JP[4][0][2] == target and JP[4][2][3] == target and JP[4][0][1] == neg and JP[4][1][3] == neg and JP[4][0][3] == [] and JP[4][1][2] == [])
P('identity with +-(M^2-1)/(144 M^3) and the two zeros, coefficient by coefficient (valid for M >= 4):', ok3)
for M in (2, 3):
    J = currents_direct(M, 4); den = 24*M**4
    vals = {f'J{i}{j}': Fr(J[i][j], den) for (i,j) in [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]}
    want = Fr(M*M-1, 144*M**3)
    P(f'  M = {M} by direct counting:', {k: str(v) for k, v in vals.items()}, '| matches the formula:', vals['J02'] == want and vals['J23'] == want and vals['J01'] == -want and vals['J13'] == -want and vals['J03'] == 0 and vals['J12'] == 0)
bad3 = 0
for M in range(2, 301):
    J = currents_direct(M, 4); den = 24*M**4; want = Fr(M*M-1, 144*M**3)
    if not (Fr(J[0][2],den) == want and Fr(J[2][3],den) == want and Fr(J[0][1],den) == -want and Fr(J[1][3],den) == -want and J[0][3] == 0 and J[1][2] == 0): bad3 += 1
P('direct counting, M = 2..300: bases where the formula fails:', bad3)
P('in powers of 1/M: J02 = (1/144)(1/M - 1/M^3); the 1/M^2 term is absent. Cycle carrying it: 0 -> 2 -> 3 -> 1 -> 0.')
P()

P('== C4: n = 4..10, a current that is nonzero for every M >= 2 ==')
c4_ok = True
for n in range(4, 11):
    found = None
    for i in range(n):
        for j in range(i+1, n):
            p = JP[n][i][j]
            if not p: continue
            sh = pshift(p, n)                 # polynomial in x = M - n
            if all(c >= 0 for c in sh) and any(c > 0 for c in sh): found = (i, j, '+', sh); break
            if all(c <= 0 for c in sh) and any(c < 0 for c in sh): found = (i, j, '-', sh); break
        if found: break
    nz = sum(1 for i in range(n) for j in range(i+1, n) if JP[n][i][j])
    div = all(peval(JP[n][i][j], 1) == 0 and peval(JP[n][i][j], -1) == 0 for i in range(n) for j in range(n))
    small = []
    for M in range(2, n):
        J = currents_direct(M, n)
        small.append((M, sum(1 for i in range(n) for j in range(i+1, n) if J[i][j] != 0)))
    polyfit = all(all(peval(JP[n][i][j], M) == currents_direct(M, n)[i][j] for i in range(n) for j in range(n)) for M in range(2, n))
    span = rank_fr([[ (JP[n][i][j][k] if k < len(JP[n][i][j]) else Fr(0)) for i in range(n) for j in range(i+1, n)] for k in range(n+1)])
    ok = found is not None and all(c > 0 for _, c in small)
    c4_ok &= ok
    P(f'n = {n}: nonzero current edges (i<j) {nz} of {n*(n-1)//2}; free dimension {dims[n]}, dimension used {span}; every current divisible by (M^2-1): {div}')
    if found:
        i, j, sg, sh = found
        P(f'   certificate edge ({i},{j}): J*{math.factorial(n)}*M^{n} in x = M-{n} has all coefficients {"> = 0" if sg=="+" else "< = 0"}: [{", ".join(str(c) for c in sh)}]')
    P(f'   below M = n by direct counting (M, nonzero edges): {small}; current polynomials also right there: {polyfit}')
P('C4 holds for n = 4..10:', c4_ok)
P()

P('== C5: one-way edges ==')
def support_formula(M, n):                    # row i reaches j in [floor(i/M), n - ceil((n-i)/M)]
    return [[(i//M) <= j <= n - (-(-(n-i)//M)) for j in range(n)] for i in range(n)]
table = {}; sup_bad = 0
for n in range(2, 15):
    ow = []
    for M in range(2, 19):
        Pm = holte_direct(M, n); S = support_formula(M, n)
        if any((Pm[i][j] > 0) != S[i][j] for i in range(n) for j in range(n)): sup_bad += 1
        if any(Pm[i][j] > 0 and Pm[j][i] == 0 for i in range(n) for j in range(n)): ow.append(M)
    table[n] = ow
P('support formula against direct counting, n = 2..14, M = 2..18: mismatching chains', sup_bad)
P('bases with a one-way edge, by n:', {n: table[n] for n in range(2, 15)})
P('equals {2, ..., n-2} for every n in range:', all(table[n] == list(range(2, n-1)) for n in range(2, 15)))
P('so the entropy production is infinite exactly for 2 <= M <= n-2 and finite for M >= n-1 (at M = n-1 the zeros come in two-way pairs).')
P()
h = hashlib.sha256(open(LOG,'rb').read()).hexdigest(); print('log sha256', h)
