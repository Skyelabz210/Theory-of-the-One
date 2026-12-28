"""ramB2_d14b_judge.py -- the exact judge of the line of f_2s (sums of 2s squares), s = 1 mod 4, by a route of its own: outside the tray path and
different from the harness's Z class.  Route: the log-derivative (J.C.P. Miller) recurrence for powers of a series with integer coefficients, in
exact Python integers:
      P = sum p_k x^k with p_0 = 1 and an integer alpha (either sign):   c_0 = 1,   n c_n = sum_{k = 1..n} ((alpha + 1) k - n) p_k c_(n-k)
(the division by n is exact; the remainder is asserted to be 0).  phi^(2s), f(-q)^b and f(q^2)^a come from it; the products f(-q)^b f(q^2)^a are exact
convolutions; c_delta and G_delta (his Lambert series, the Eisenstein part) are the harness's own definitions, evaluated on the harness's exact lists.
Then the triangular solve at addresses 1..n (the n-th product starts at address n with coefficient 1) and the residual over all N addresses.
The route is validated first on s = 21 against the judge integers of the first pass (D14_squares_s21_line.csv, made by the harness's Z class in 466 s).
Usage (from /home/claude/results/):  nice -n 10 python3 -I /home/claude/agents/ramB/src/ramB2_d14b_judge.py
Integers only; timings by time.perf_counter_ns in whole milliseconds."""
import os, sys, time, json, csv, hashlib
from math import gcd
from functools import reduce
from operator import mul as _mul
exec(compile(open('/home/claude/agents/ramB/src/ramB2_common.py').read(), 'ramB2_common.py', 'exec'), globals())
T0 = time.perf_counter_ns()
LOGL = []


def log(s):
    LOGL.append(str(s))
    print(s, flush=True)


def euler_zigzag(n):          # Seidel-Entringer boustrophedon, integers: 1, 1, 1, 2, 5, 16, 61, ...
    row = [1]
    for _ in range(n):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
    return row[-1]


def sparse_f(N):              # f(x) = prod (1 - x^k) = sum_j (-1)^j x^(j(3j-1)/2): {k: p_k}, k >= 1, k < N
    p = {}
    j = 1
    while j * (3 * j - 1) // 2 < N:
        sg = -1 if j & 1 else 1
        p[j * (3 * j - 1) // 2] = sg
        if j * (3 * j + 1) // 2 < N:
            p[j * (3 * j + 1) // 2] = sg
        j += 1
    return p


def sparse_theta(N):          # theta(x) = 1 + 2 sum_{j >= 1} x^(j^2)
    p = {}
    j = 1
    while j * j < N:
        p[j * j] = 2
        j += 1
    return p


def miller(p, alpha, N):
    """coefficients 0..N-1 of P^alpha, P = 1 + sum p_k x^k (p: {k: p_k}); exact integers, remainder 0 asserted"""
    ks = sorted(p)
    vs = [p[k] for k in ks]
    c = [0] * N
    c[0] = 1
    for n in range(1, N):
        tot = 0
        for k, v in zip(ks, vs):
            if k > n:
                break
            tot += ((alpha + 1) * k - n) * v * c[n - k]
        q, r = divmod(tot, n)
        assert r == 0, ('Miller recurrence not exact', n, alpha)
        c[n] = q
    return c


def dilate(c, d, N):
    out = [0] * N
    for i, v in enumerate(c):
        if i * d < N:
            out[i * d] = v
    return out


def conv(A, B, N):
    """first N coefficients of the product of two series (exact integers)"""
    return [sum(map(_mul, A[:n + 1], B[n::-1])) for n in range(N)]


def judge_line(G, s, N, log):
    t1 = time.perf_counter_ns()
    c = G['c_delta'](s)
    num, den = c.numerator, c.denominator
    nt = (s - 1) // 4
    phi = miller(sparse_theta(N), 2 * s, N)                                    # theta^(2s)
    ms_phi = ms_since(t1)
    ns = G['mini_ns'](G['Z'])
    Gd = G['G_delta'](ns, s).a
    V = [(phi[n] - (1 if n == 0 else 0)) * num - Gd[n] * (2 * den) for n in range(N)]       # 2 num f_2s
    ms_V = ms_since(t1)
    fm = {k: (-v if k & 1 else v) for k, v in sparse_f(N).items()}             # f(-q)
    half = (N + 1) // 2
    fh = sparse_f(half)
    TT = []
    for n in range(1, nt + 1):
        b, a = 4 * s - 24 * n, 24 * n - 2 * s
        A = miller(fm, b, N)                                                    # f(-q)^b
        Bq = dilate(miller(fh, a, half), 2, N)                                  # f(q^2)^a
        pr = conv(A, Bq, N)
        TT.append([0] * n + pr[:N - n])                                         # shifted by n: the n-th product starts at address n with 1
    ms_T = ms_since(t1)
    unit = all(TT[n - 1][n] == 1 and not any(TT[n - 1][:n]) for n in range(1, nt + 1))
    raw = []
    for n in range(1, nt + 1):
        raw.append(V[n] - sum(raw[i - 1] * TT[i - 1][n] for i in range(1, n)))
    res = V
    for n, X in enumerate(raw, 1):
        res = [r - X * t for r, t in zip(res, TT[n - 1])]
    bad = sum(1 for v in res if v)
    g = reduce(gcd, raw, 2 * num)
    left, coefs = 2 * num // g, [x // g for x in raw]
    exps = [(4 * s - 24 * n, 24 * n - 2 * s) for n in range(1, nt + 1)]
    line = '%d f_%d(q) = ' % (left, 2 * s) + ' + '.join('%d f^%d(-q) f^%d(q^2)' % (k, b, a) for k, (b, a) in zip(coefs, exps))
    log('  s = %d: c_delta = %d/%d; theta^%d by Miller %d ms; V and G_delta %d ms; %d products %d ms; total %d ms' % (s, num, den, 2 * s, ms_phi, ms_V - ms_phi, nt, ms_T - ms_V, ms_since(t1)))
    log('  the n-th product starts at address n with reading 1 and nothing before it: %s' % unit)
    log('  after taking off the %d terms, non-zero coefficients left of %d addresses: %d' % (nt, N, bad))
    return dict(s=s, raw=raw, left=left, coefs=coefs, exps=exps, line=line, bad=bad, g=g, nt=nt, unit=unit)


N = 2000
log('node D14b, judge step, started ' + utc_stamp())
log('route: log-derivative (Miller) recurrence for the powers in exact integers, plain exact convolution for the products; no float, no Garner, no mixed radix, no Fermat inverse')
G = load_harness(['/home/claude/agents/ramB/src/ramB_bigtray.py'])
G['Z'].N = N
G['T'].N = N
# the Euler (secant) numbers: his E_21 and E_25, by the boustrophedon and by the harness's own formula
for sx in (21, 25):
    k = (sx - 1) // 2
    a, b = euler_zigzag(2 * k), G['secant_numbers'](k)[k]
    log('E_%d = %d (zigzag %d, harness secant_numbers %d: equal %s)' % (sx, a, a, b, a == b))
    assert a == b
    G['EULER'][sx] = a
# validation of the route on s = 21 against the first-pass judge integers
rows = list(csv.DictReader(open('ramB/D14_squares_s21_line.csv')))
first_pass = [int(r['judge_integer']) for r in rows]
log('validation on s = 21 (the first pass judge, the harness Z class, 466 s):')
r21 = judge_line(G, 21, N, log)
same21 = r21['raw'] == first_pass
log('  raw coefficients %s' % r21['raw'])
log('  equal to the first-pass judge integers (%s): %s' % ('D14_squares_s21_line.csv, column judge_integer', same21))
log('  line: ' + r21['line'])
assert same21 and r21['bad'] == 0
# s = 25
log('judge for s = 25 (n = 6, 50 squares):')
pf = 'ramB/ramB2_d14b_prediction.txt'
log('prediction file %s: %d bytes, sha256 %s (unchanged since it was written)' % (pf, len(open(pf, 'rb').read()), hashlib.sha256(open(pf, 'rb').read()).hexdigest()))
r25 = judge_line(G, 25, N, log)
log('  raw coefficients of 2 num f_50: %s' % r25['raw'])
log('  gcd with 2 num: %d -> left %d, coefficients %s' % (r25['g'], r25['left'], r25['coefs']))
log('  line: ' + r25['line'])
n = 6
last, second = -(-16) ** n, (-1) ** n * 2 ** (25 - 13) * (5 ** 24 + 4 * 25 - 5)
log('  prediction: last coefficient %d: %s (judge %d); second-last %d: %s (judge %d); left side E_25 %d: %s (judge %d)'
    % (last, r25['coefs'][-1] == last, r25['coefs'][-1], second, r25['coefs'][-2] == second, r25['coefs'][-2], G['EULER'][25], r25['left'] == G['EULER'][25], r25['left']))
digits = [len(str(abs(x))) for x in r25['raw']]
log('  digits of the raw coefficients: %s' % digits)
log('total %d ms; finished %s' % (ms_since(T0), utc_stamp()))
os.makedirs('ramB', exist_ok=True)
json.dump(dict(s=25, route='Miller log-derivative recurrence, exact integers', raw=r25['raw'], left=r25['left'], coefs=r25['coefs'], exps=r25['exps'], residual_nonzero=r25['bad'],
               validated_on_s21=same21), open('ramB/ramB2_d14b_judge.json', 'w'))
open('ramB/ramB2_d14b_judge_log.txt', 'w').write('\n'.join(LOGL) + '\n')
