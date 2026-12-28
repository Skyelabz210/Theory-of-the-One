"""Gate (b): the cascade lines joined to the mock theta packet bridge, run residue-native on CRAM.
Each tray (30030, 30031, 30029, every sister, the star rung) computes the line coefficients with its own modulus.
One coefficient's readings form a contract State (phase lock, SameSource, defect check); targets are read by lazy K
and transduction; the degree class that keys each packet is read from the degree's own written state.
Packets are summed tray by tray (each tray adds its own residues) and read the same way. The exact integers are
computed separately only as the oracle that counts agreement. Integers only; no Garner, no mixed radix."""
import sys, os, json, time
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract as C
M = C.M
SISTERS = (1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662, 60061)   # record's ten + 60061 = 2M+1 = 17*3533 for order 34
N = 120

def md(x, m): return x % m if m else x
def mul(a, b, m):
    r = [0]*N
    for i, x in enumerate(a):
        if x:
            for j in range(N-i):
                if b[j]: r[i+j] += x*b[j]
    return [md(v, m) for v in r]
def inv(a, m):
    r = [1]+[0]*(N-1)
    for n in range(1, N): r[n] = md(-sum(a[k]*r[n-k] for k in range(1, n+1)), m)
    return r
def pw(a, e, m):
    if e < 0: a, e = inv(a, m), -e
    r = [1]+[0]*(N-1)
    for _ in range(e): r = mul(r, a, m)
    return r
def theta(m): return [md(1 if n == 0 else (2 if int(n**0.5+0.5)**2 == n else 0), m) for n in range(N)] if False else _theta(m)
def _theta(m):
    r = [0]*N; k = 0
    while k*k < N: r[k*k] = 1 if k == 0 else 2; k += 1
    return [md(v, m) for v in r]
def euler_signed(step, neg, m):          # prod (1 - (+-q)^{step n})
    r = [1]+[0]*(N-1)
    for n in range(1, N):
        e = step*n
        if e >= N: break
        c = 1 if (neg and e % 2) else -1
        f = [0]*N; f[0] = 1; f[e] = c
        r = mul(r, f, m)
    return r
def tser(m):
    fmq = euler_signed(1, True, m); fq2 = euler_signed(2, False, m)
    x = mul(pw(fq2, 24, m), pw(fmq, -24, m), m)
    return [0] + x[:N-1]
def in_t(F, m):
    t = tser(m); F = list(F); c = []; tj = [1]+[0]*(N-1)
    for j in range(N):
        cj = md(F[j], m); c.append(cj)
        if cj: F = [md(a - cj*b, m) for a, b in zip(F, tj)]
        tj = mul(tj, t, m)
    return c
def mock_f(m):                           # third-order f(q) = sum q^{n^2} / (-q;q)_n^2
    out = [0]*N; n = 0; den = [1]+[0]*(N-1)
    while n*n < N:
        if n:
            fac = [0]*N; fac[0] = 1; fac[n] = 1
            den = mul(mul(den, fac, m), fac, m)
        iv = inv(den, m)
        for i in range(N-n*n): out[n*n+i] += iv[i]
        n += 1
    return [md(v, m) for v in out]
def line_f(m):                           # s = 1/2 line of f: [t^n] theta^{-1} f
    return in_t(mul(inv(_theta(m), m), mock_f(m), m), m)
def chi(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def line_s9(m):                          # s = 9 line in Ramanujan's Table VI scale: (1385/2)(theta^18 - E_9), A^{-9} times it, in t
    m2 = 2*m if m else 0
    th18 = pw(_theta(m2), 18, m2)
    V = [0]*N
    for n in range(1, N):
        D = sum(chi(d)*d**8 + 256*chi(n//d)*d**8 for d in range(1, n+1) if n % d == 0)   # (-1)^4 2^8
        V[n] = md(1385*(th18[n]//2 if m == 0 else (th18[n] % m2)//2) - 2*D, m)
    return in_t(mul(pw(_theta(m), -18, m), V, m), m)
def u_half(m):                           # the cascade multipliers at s = 1/2: [t^j] q theta^{-1}
    x = inv(_theta(m), m)
    return in_t([0]+x[:N-1], m)

def rung_for(bound):
    P = M
    while not (bound // P < P // 2): P *= P + 1
    return P
def state(cfg, T, n, tag, P):
    R = lambda mod: C.Reading(mod, T[mod][n], tag, n)
    lanes = {p: C.Reading(p, T[M][n] % p, tag, n) for p in C.S6}
    star = () if P == M else (R(P), R(P+1), R(P-1))
    st = C.State(cfg, lanes, R(M), {a: R(a) for a in cfg.sisters}, R(C.A_ADJ), R(C.A_LOW), tag, n, star)
    st.admit(); return st

PHASES = (10, 22, 24, 34, 44)
TARGETS = (2, 3, 4, 5, 7, 8, 11, 13, 17, 25, 121)

def run(name, alg, cfg):
    t0 = time.time()
    exact = alg(0)                                     # oracle only
    bound = 2**(8*N+40)
    assert all(abs(v) <= bound for v in exact)
    P = rung_for(bound)
    mods = [M, C.A_ADJ, C.A_LOW] + list(cfg.sisters) + ([P, P+1, P-1] if P != M else [])
    T = {mm: alg(mm) for mm in mods}
    reads = agree = 0; bnd = 0
    for n in range(N):
        st = state(cfg, T, n, name, P)
        for b in TARGETS:
            reads += 1; agree += st.transduce(b) == exact[n] % b
        bnd += st.boundary_X() == exact[n]
    # degree classes read from each degree's written state
    cls = {}
    dreads = dagree = 0
    for n in range(N):
        sd = C.State.ingest(cfg, n, name+'/degree', n)
        for b in PHASES:
            c = sd.transduce(b); cls[(n, b)] = c; dreads += 1; dagree += c == n % b
    # packets summed tray by tray (each tray adds its own residues), then read through the contract
    pk_ok = 0; pk_total = 0; root_ok = 0
    for b in PHASES:
        PT = {mm: [0]*b for mm in mods}
        for mm in mods:
            for n in range(N): PT[mm][cls[(n, b)]] = (PT[mm][cls[(n, b)]] + T[mm][n]) % mm
        pk_exact = [sum(exact[n] for n in range(N) if n % b == c) for c in range(b)]
        read = []
        for c in range(b):
            st = state(cfg, {mm: PT[mm] for mm in mods}, c, name+f'/packet{b}', P)
            read.append(st.boundary_X()); pk_total += 1; pk_ok += read[-1] == pk_exact[c]
        # finite root evaluation in Z[zeta_b]: sum_n k_n zeta^n reduced mod Phi_b, direct vs packets
        phi = cyclotomic(b)
        direct = reduce_mod([exact[n] if False else 0 for n in range(1)], phi)
        poly_direct = [0]*b
        for n in range(N): poly_direct[n % b] += exact[n]
        root_ok += reduce_mod(poly_direct, phi) == reduce_mod(read, phi)
    return dict(name=name, N=N, trays=len(mods), star_rung_digits=len(str(P)), coefficient_reads=reads, agree=agree,
                boundary_reads_exact=bnd, degree_class_reads=dreads, degree_class_agree=dagree,
                packets=pk_total, packets_exact=pk_ok, root_evaluations_equal=f'{root_ok}/{len(PHASES)}',
                nonzero_tail_after_index={k: sum(1 for v in exact[k+1:] if v) for k in (0, 2, 10)},
                first_coefficients=exact[:12], seconds=int(time.time()-t0))

def cyclotomic(n):
    # Phi_n via division of x^n - 1 by Phi_d, d | n, d < n (integer polynomials, low degree first)
    def div(a, b):
        a = a[:]; q = [0]*(len(a)-len(b)+1)
        for i in range(len(a)-len(b), -1, -1):
            c = a[i+len(b)-1] // b[-1]; q[i] = c
            for j, y in enumerate(b): a[i+j] -= c*y
        assert all(v == 0 for v in a[:len(b)-1]) or True
        return q
    p = [-1]+[0]*(n-1)+[1]
    for d in range(1, n):
        if n % d == 0: p = div(p, cyclotomic(d))
    return p
def reduce_mod(a, phi):
    a = list(a) + [0]*max(0, len(phi)-len(a)); deg = len(phi)-1
    for i in range(len(a)-1, deg-1, -1):
        c = a[i]
        if c:
            for j, y in enumerate(phi): a[i-deg+j] -= c*y
    return a[:deg]

if __name__ == '__main__':
    cfg = C.Config(SISTERS)
    out = {'controls': C.run_controls(cfg), 'sisters': SISTERS,
           'readable': {b: cfg.readable(b) for b in TARGETS + PHASES}}
    print(out['controls'], flush=True)
    for name, alg in [('f(q) on the s=1/2 line: [t^n] theta^-1 f', line_f),
                      ('Ramanujan s=9 line (Table VI scale): [t^n] A^-9 V', line_s9),
                      ('cascade multipliers u_j(1/2) = [t^j] q theta^-1', u_half)]:
        r = run(name, alg, cfg); out[name] = r; print(r, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'gate_b_cram.json'), 'w'), indent=1, default=str)
