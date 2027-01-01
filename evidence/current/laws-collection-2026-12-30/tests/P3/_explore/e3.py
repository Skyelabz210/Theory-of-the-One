# exploration only: congruences and the lane search
import sys, time, json
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt
tau = json.load(open("tauA.json"))      # tau[n] for n = 0..2000, tau[0] = 0
W = 2000
assert len(tau) == W + 1


def sig_table(k, W):
    s = [0] * (W + 1)
    for d in range(1, W + 1):
        dk = d ** k
        for m in range(d, W + 1, d):
            s[m] += dk
    return s


def holds(mod, f, nmax=W, cond=None):
    bad = []
    for n in range(1, nmax + 1):
        if cond and not cond(n):
            continue
        if (tau[n] - f(n)) % mod:
            bad.append(n)
    return bad


S = {k: sig_table(k, W) for k in (1, 3, 5, 7, 9, 11)}
print("mod 7  n*s3  :", holds(7, lambda n: n * S[3][n])[:5])
print("mod 5  n*s3  :", holds(5, lambda n: n * S[3][n])[:5], len(holds(5, lambda n: n * S[3][n])))
print("mod 5  n*s1  :", holds(5, lambda n: n * S[1][n])[:5])
print("mod 5  n*s9  :", holds(5, lambda n: n * S[9][n])[:5])
print("mod 25 n*s9  :", holds(25, lambda n: n * S[9][n])[:5])
print("mod 27 n^2 s7:", holds(27, lambda n: n * n * S[7][n])[:5])
print("mod 691 s11  :", holds(691, lambda n: S[11][n])[:5])
for e in range(1, 20):
    if holds(2 ** e, lambda n: S[11][n], cond=lambda n: n % 8 == 1):
        print("n=1 mod 8: max e with tau = s11 mod 2^e:", e - 1)
        break
for r, c, e in ((3, 1217, 13), (5, 1537, 12), (7, 705, 14)):
    print("n=%d mod 8: tau = %d*s11 mod 2^%d:" % (r, c, e), holds(2 ** e, lambda n: c * S[11][n], cond=lambda n: n % 8 == r)[:5])
# 23
qr23 = {(x * x) % 23 for x in range(1, 23)}
bad = [n for n in range(1, W + 1) if n % 23 and n % 23 not in qr23 and tau[n] % 23]
print("23 vanishing bad:", bad[:5], "QR", sorted(qr23))
# legendre check by nt.jacobi
assert all((nt.jacobi(n, 23) == 1) == (n % 23 in qr23) for n in range(1, 23))
# forced classes
for l in (2, 3, 5, 7, 11, 13, 17, 19, 23, 691):
    forced = []
    for c in range(l):
        mem = [n for n in range(1, W + 1) if n % l == c]
        if mem and all(tau[n] % l == 0 for n in mem):
            forced.append(c)
    print("forced classes mod", l, forced)
# tau(p) mod p
for p in (2, 3, 5, 7, 11, 13):
    print("tau(%d)=%d mod p = %d" % (p, tau[p], tau[p] % p))
nonord = [p for p in nt.primes_upto(W) if tau[p] % p == 0]
print("nonordinary p<=2000:", nonord)

# search
t0 = time.time()
sig_cache = {}


def search(l, W=W):
    sols = []
    # prefix filter on n <= 40, then full check
    for b in range(1, 2 * l + 1, 2):
        sg = [0] * 41
        for d in range(1, 41):
            db = pow(d, b, l)
            for m in range(d, 41, d):
                sg[m] += db
        for a in range(0, l):
            ok = True
            for n in range(2, 41):
                if (pow(n, a, l) * sg[n] - tau[n]) % l:
                    ok = False
                    break
            if ok:
                # full verification
                full = True
                sgf = None
                for n in range(1, W + 1):
                    # sigma_b(n) mod l
                    pass
                sols.append((a, b))
    return sols


def verify(l, a, b, W=W):
    sg = [0] * (W + 1)
    for d in range(1, W + 1):
        db = pow(d, b, l)
        for m in range(d, W + 1, d):
            sg[m] += db
    return [n for n in range(1, W + 1) if (pow(n, a, l) * sg[n] - tau[n]) % l]


for l in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 691):
    c = search(l)
    full = []
    for (a, b) in c:
        v = verify(l, a, b)
        if not v:
            full.append((a, b))
    print("l", l, "prefix survivors", len(c), "full forms", full[:30], len(full), "t", time.time() - t0)
