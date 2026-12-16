# cram_native_f.py -- division-free (homogeneous) form of the three-plane fixture, read natively through an adjacent star pair.
#
# Goal: remove the two things the last battery still borrowed from outside the lanes:
#   (1) the declared scale (reduced denominators came from the exact oracle fl.py),
#   (2) the pole refusal (a lane inversion that raises ZeroDivisionError).
# Method: carry every state as (numerators n_d[i], n_J[i]; ONE common denominator D) and clear denominators with products only.
# The step then uses +, -, * and nothing else, so it runs inside any ring Z/m, with no inverse, no gcd, no Garner, no mixed radix.
# The only reading of a lane pair is the one-subtraction K read of the adjacent star pair A = c*M + 1 (c = 4).
#
# Rules kept: A1 integer arithmetic only (timings are perf_counter_ns integers); A2 no Garner / mixed radix / CRT cascade anywhere;
# the exact oracle (fl.py) is imported only AFTER the lane runs and is used only to check, never to supply a scale or a modulus.
import ast, inspect, random, sys, time
import gmpy2
from gmpy2 import mpz

C = 4                                   # star constant: A = C*M + 1, so M^-1 == -C (mod A)
SCALE = 10000                           # the fixture's b
BOUND_C = 47                            # b_{t+1} = 4*b_t + 47 bits (derived below, checked against the real sizes every step)

def hstep(nd, nJ, D, m):
    """One fluid step on (n_d[3], n_J[3], D) with d = n_d/D, J = n_J/D.  Only + - *  (reduced mod m when m is given).
    rho_i = R_i / D with R_i = SCALE*D + n_d[i];  P = R0*R1*R2;  new common denominator E = 6*D*P.
    q_i = [ (n_d_i - 3 n_J_i) * P + 3 * n_J_i^2 * (P / R_i) ] / E."""
    red = (lambda x: x % m) if m is not None else (lambda x: x)
    R = [red(SCALE * D + nd[i]) for i in range(3)]
    Pi = [red(R[1] * R[2]), red(R[0] * R[2]), red(R[0] * R[1])]          # P / R_i, without dividing
    P = red(Pi[0] * R[0])
    E = red(6 * red(D * P))
    Q = [red((nd[i] - 3 * nJ[i]) * P + 3 * red(nJ[i] * nJ[i]) * Pi[i]) for i in range(3)]
    Dn = [red(6 * red(P * nd[i])) for i in range(3)]                       # d_i over E
    Jn = [red(6 * red(P * nJ[i])) for i in range(3)]                       # J_i over E
    u = [red(Q[i] + Jn[i]) for i in range(3)]
    rest = [red(Dn[i] - Q[i] - u[i]) for i in range(3)]
    nd2 = [red(u[(i - 1) % 3] + rest[i] + Q[(i + 1) % 3]) for i in range(3)]
    nJ2 = [red(u[(i - 1) % 3] - Q[(i + 1) % 3]) for i in range(3)]
    return nd2, nJ2, E

def run_exact(T, nd0=(1, -1, 0), nJ0=(0, 0, 0), D0=1):
    """independent exact-integer reference of the SAME division-free recurrence (big integers, no residues)."""
    nd = [mpz(x) for x in nd0]; nJ = [mpz(x) for x in nJ0]; D = mpz(D0); hist = []
    for _ in range(T):
        nd, nJ, D = hstep(nd, nJ, D, None); hist.append((nd, nJ, D))
    return hist

def run_lane(m, T, nd0=(1, -1, 0), nJ0=(0, 0, 0), D0=1):
    """the same recurrence inside Z/m.  Takes only the modulus and the step count -- no oracle value, no scale."""
    m = mpz(m)
    nd = [mpz(x) % m for x in nd0]; nJ = [mpz(x) % m for x in nJ0]; D = mpz(D0) % m
    for _ in range(T):
        nd, nJ, D = hstep(nd, nJ, D, m)
    return nd + nJ + [D]                                                  # seven residues: 3 n_d, 3 n_J, D

def centred_K(r, v, A):
    """winding of the pair (r = X mod M, v = X mod A): K = C*(r - v) mod A, centred.  One subtraction, one reduction."""
    K = (C * (r - v)) % A; h = A // 2
    return ((K + h) % A) - h

def sign_of(Kc, r):
    return 1 if (Kc > 0 or (Kc == 0 and r > 0)) else (-1 if Kc < 0 else 0)

def view_of(Kc, r, M, B):
    """Universal Projection: read X in any modulus B from (K, r) without forming X and without an inverse."""
    return (r + (Kc % B) * (M % B)) % B

def bits_of(x):
    return int(x).bit_length()

def ms(t0):
    return (time.perf_counter_ns() - t0) // 1_000_000

def fresh_star(bits, rng):
    """M == 1 (mod 6) and A = C*M+1 == 5 (mod 6): both lanes are free of the primes 2 and 3, so every prime factor is >= 5 > deg 4."""
    while True:
        M = mpz(rng.getrandbits(bits)) | (mpz(1) << (bits - 1))
        M = M - (M % 6) + 1
        if M.bit_length() == bits and (C * M + 1) % 6 == 5:
            return M, C * M + 1

def read_pair(rM, rA, M, A):
    """derive (K, r, sign) for each of the seven numbers, plus the integer X = r + K*M as the declared boundary read."""
    out = []
    for r, v in zip(rM, rA):
        Kc = centred_K(r, v, A)
        out.append((Kc, r, sign_of(Kc, r), r + Kc * M))
    return out

def main():
    rng = random.Random(0x9A5C)
    print("=" * 110); print("H0  Source audit of the lane path and the derivation functions"); print("=" * 110)
    src = open(__file__).read(); tree = ast.parse(src)
    floats = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)]
    divs = [n for n in ast.walk(tree) if isinstance(n, ast.Div)]
    print("float literals: %d ; true-division operators: %d" % (len(floats), len(divs)))
    banned = {"invert", "gcd", "pow", "Fraction", "F", "states", "rstep", "fl", "garner", "radix", "crt", "isqrt", "sqrt", "float"}
    for fn in (hstep, run_lane, centred_K, sign_of, view_of, read_pair):
        names = {n.id for n in ast.walk(ast.parse(inspect.getsource(fn))) if isinstance(n, ast.Name)} | \
                {n.attr for n in ast.walk(ast.parse(inspect.getsource(fn))) if isinstance(n, ast.Attribute)}
        hit = sorted(names & banned)
        print("  %-12s banned names used: %s" % (fn.__name__, hit))
    print("the oracle module is imported below this line, after the lane code is defined")
    import fl                                                              # noqa: used only for checking
    OR = fl.states(9)                                                      # exact Fractions to step 9 (check only)

    print(); print("=" * 110)
    print("H1  The division-free form IS the fixture: n_i/D equals the exact-oracle d_i, J_i at every step (cross-multiplied, exact)")
    print("=" * 110)
    ref = run_exact(9)
    ok_all = True
    print("step | D bits (unreduced) | reduced den bits (oracle) | max |n| bits | a-priori bound b_t | bound holds | cross-mult equal d,J (6 values)")
    b = 1
    sizes = {}
    for t in range(1, 10):
        nd, nJ, D = ref[t - 1]
        b = 4 * b + BOUND_C
        dm = [OR[t][0][i] for i in range(3)] + [OR[t][1][i] for i in range(3)]
        ns = list(nd) + list(nJ)
        eq = all(ns[k] * mpz(dm[k].denominator) == mpz(dm[k].numerator) * D for k in range(6))
        amax = max([bits_of(abs(x)) for x in ns] + [bits_of(D)])
        red_den = max(x.denominator.bit_length() for x in dm)
        sizes[t] = (amax, b)
        ok_all &= eq and amax <= b
        print("%4d | %18d | %25d | %13d | %18d | %11s | %s" % (t, bits_of(D), red_den, max(bits_of(abs(x)) for x in ns), b, amax <= b, eq))
    print("H1 verdict: homogeneous recurrence equals the oracle through step 9: %s ; bit bound 4b+%d never violated: %s" % (ok_all, BOUND_C, ok_all))

    print(); print("=" * 110)
    print("H2  Native read: two lanes (M, A = 4M+1), window sized only from the a-priori bound b_t, K read at the end")
    print("=" * 110)
    print("columns: step | M bits | window bits | lane ms (M+A) | K-read ms | 7 integers exact | 6 signs | D>0 | 6 order tests (diff-lane) | 6 order tests (K,r) | views exact (4 moduli x 7)")
    for t in range(1, 10):
        b_t = sizes[t][1]
        mbits = (b_t + 1) // 2 + 6
        M, A = fresh_star(mbits, rng)
        t0 = time.perf_counter_ns(); rM = run_lane(M, t); rA = run_lane(A, t); t_lane = ms(t0)
        t1 = time.perf_counter_ns(); rd = read_pair(rM, rA, M, A); t_k = ms(t1)
        ex = [ref[t - 1][0][i] for i in range(3)] + [ref[t - 1][1][i] for i in range(3)] + [ref[t - 1][2]]
        exact = sum(1 for k in range(7) if rd[k][3] == ex[k])
        signs = sum(1 for k in range(6) if rd[k][2] == (1 if ex[k] > 0 else (-1 if ex[k] < 0 else 0)))
        dpos = rd[6][2] == 1
        # order of the three d's and of the three J's, two independent ways
        ord_diff = ord_kr = tot = 0
        for grp in ((0, 1, 2), (3, 4, 5)):
            for i, j in ((grp[0], grp[1]), (grp[0], grp[2]), (grp[1], grp[2])):
                truth = ex[i] < ex[j]
                dK = centred_K((rM[i] - rM[j]) % M, (rA[i] - rA[j]) % A, A)           # lane subtraction, then sign of the difference
                dr = (rM[i] - rM[j]) % M
                lane_lt = sign_of(dK, dr) < 0
                kr_lt = (rd[i][0], rd[i][1]) < (rd[j][0], rd[j][1])                    # lexicographic on (K, r)
                ord_diff += (lane_lt == truth); ord_kr += (kr_lt == truth); tot += 1
        views = 0; vt = 0
        for B in (30030, 509, 510510, 2 ** 64):
            for k in range(7):
                vt += 1; views += (view_of(rd[k][0], rd[k][1], M, B) == int(ex[k]) % B)
        print("%4d | %6d | %11d | %13d | %9d | %15s | %6s | %4s | %24s | %19s | %s" % (
            t, M.bit_length(), (M * A).bit_length(), t_lane, t_k, "%d/7" % exact, "%d/6" % signs, dpos,
            "%d/%d" % (ord_diff, tot), "%d/%d" % (ord_kr, tot), "%d/%d" % (views, vt)))
        sys.stdout.flush()

    print(); print("=" * 110)
    print("H3  Controls")
    print("=" * 110)
    # (a) window too small: K is still read, the answer is right only modulo M*A (deterministic wrap)
    t = 6; amax = sizes[t][0]
    M, A = fresh_star(amax // 2 - 12, rng)
    rM = run_lane(M, t); rA = run_lane(A, t); rd = read_pair(rM, rA, M, A)
    ex = [ref[t - 1][0][i] for i in range(3)] + [ref[t - 1][1][i] for i in range(3)] + [ref[t - 1][2]]
    wrong = sum(1 for k in range(7) if rd[k][3] != ex[k]); wrap = sum(1 for k in range(7) if (rd[k][3] - ex[k]) % (M * A) == 0)
    print("(a) undersized window, step %d: M bits %d (information floor about %d): wrong %d of 7 ; derived == true modulo M*A for %d of 7" % (
        t, M.bit_length(), amax // 2 + 1, wrong, wrap))
    # (b) moduli that share primes with the fixture's old denominators: no inverse is taken, so nothing is refused
    base = 5 * 7 * 59 * 113 * 2857
    t = 4; amax, b_t = sizes[t]; target = (b_t + 1) // 2 + 6
    print("(b) moduli containing the old pole primes (5, 7, 59, 113, 2857), step %d:" % t)
    for extra in (5, 7, 59, 113, 2857, base):
        while True:
            k = mpz(rng.getrandbits(max(target - bits_of(extra), 8))) | 1
            M = k * extra
            if M % 6 == 1 and (C * M + 1) % 6 == 5 and M.bit_length() >= target: break
        A = C * M + 1
        rM = run_lane(M, t); rA = run_lane(A, t); rd = read_pair(rM, rA, M, A)
        ex = [ref[t - 1][0][i] for i in range(3)] + [ref[t - 1][1][i] for i in range(3)] + [ref[t - 1][2]]
        print("    M divisible by %-9d : refused 0 ; 7 integers exact %d/7 ; gcd(M,A) = %d" % (extra, sum(1 for k in range(7) if rd[k][3] == ex[k]), int(gmpy2.gcd(M, A))))
    # (c) a true pole: rho_0 = 0 with J_0 != 0 -> D must be read as exactly 0 (undefined), never a wrong finite value
    for label, nd0, nJ0 in (("rho_0 = 0, J_0 = 3 (true pole)", (-SCALE, 5, 0), (3, 0, 0)), ("rho_0 = 0, J = 0 (0/0)", (-SCALE, 0, 0), (0, 0, 0))):
        exh = run_exact(1, nd0, nJ0)[0]
        M, A = fresh_star(200, rng)
        rM = run_lane(M, 1, nd0, nJ0); rA = run_lane(A, 1, nd0, nJ0); rd = read_pair(rM, rA, M, A)
        print("(c) %-34s : derived D = %d (exact D = %d) ; numerators n_d,n_J derived == exact: %s ; verdict %s" % (
            label, rd[6][3], exh[2], all(rd[k][3] == (list(exh[0]) + list(exh[1]))[k] for k in range(6)), "UNDEFINED (refuse)" if rd[6][3] == 0 else "finite"))
    # (d) the lane path never sees the oracle or a scale
    print("(d) run_lane signature: %s ; globals it can reach that mention the oracle: %s" % (
        inspect.signature(run_lane), [n for n in run_lane.__code__.co_names if n in ("fl", "OR", "states", "rstep")]))

if __name__ == "__main__":
    main()
