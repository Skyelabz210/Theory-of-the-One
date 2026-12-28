# item1_checks.py -- walk-through item 1, run in his frame:
#   coprimality in the primary; arbitrary moduli in every downstream and phase-locked tray; the inverse free by construction.
# Exact integers only. No float. K is read from two residues by one subtraction, never stored or carried.
# No extended Euclid, no pow(x,-1,m), no primality test anywhere in this file.
# Every inverse used is READ OFF the construction (or, in K6, found by direct search) and then checked by one multiplication.
# A Fermat power appears only in sections A, I and K, and the fuse and mixed-radix digits only in section K,
# where they are the things under test, the way his own contrast gate does it (cram-substrate audit.py:503).
import random, time
from math import gcd
random.seed(3637)
checks = 0; mismatches = 0
def chk(ok, note=""):
    global checks, mismatches
    checks += 1
    if not ok:
        mismatches += 1
        print("    MISMATCH:", note)
SAFE = [2, 3, 5, 7, 11, 13]
M6 = 30030
I128 = 2 ** 127 - 1
def tower(seed, bits_limit):
    Ps = [seed]
    while Ps[-1].bit_length() <= bits_limit: Ps.append(Ps[-1] * (Ps[-1] + 1))
    return Ps

print("A. THE FERMAT POWER u^(m-2) ON HIS TRAYS (arbitrary moduli): on how many units is it the inverse?")
for m, what in [(37, "star tray of 36"), (30031, "star tray of the Safe Basis"), (60061, "star tray, c = 2"), (1333, "tower tray 1332+1"),
                (121, "sister tray"), (484, "sister tray"), (65536, "sister tray beside 65537"), (36, "shell"), (30030, "Safe Basis product")]:
    units = [u for u in range(1, m) if gcd(u, m) == 1]
    right = sum(1 for u in units if (u * pow(u, m - 2, m)) % m == 1)
    print("   tray %-6d (%-27s): right on %6d of %6d units" % (m, what, right, len(units)))
chk((2 * 7508) % 15015 == 1 and pow(2, 15013, 15015) == 8192)
print("   arrow paper's own example: 2*7508 mod 15015 = %d ; 2^15013 mod 15015 = %d" % ((2 * 7508) % 15015, pow(2, 15013, 15015)))

print()
print("B. THE FREE INVERSE, BOTH WAYS, AND THE STAR READ ON ANY SHELL: P*(-1) = 1 mod (P+1); (P+1) = 1 on the shell; K = (r - v) mod (P+1)")
shells = [("36", 36), ("30030 (Safe Basis)", 30030), ("2^16 (beside 65537)", 2 ** 16), ("12!", 479001600), ("10^400 + 7", 10 ** 400 + 7),
          ("2^4423 - 1", 2 ** 4423 - 1), ("a random 20000-bit integer", random.getrandbits(20000) | 1 << 19999)]
for name, P in shells:
    A = P + 1
    ok = (P * (A - 1)) % A == 1 and A % P == 1 % P
    if P == 30030: ok &= all(A % p == 1 for p in SAFE)             # the adjacent tray is 1 on every lane of the primary
    for _ in range(300):
        X = random.randrange(P * A)
        r = X % P; v = X % A
        K = (r - v) % A
        ok &= (K == X // P)
        for b in (121, 484, 39, 2 ** 40 * 3 ** 20):                # arbitrary downstream trays, shared factors allowed
            ok &= ((r % b + (K % b) * (P % b)) % b == X % b)
    chk(ok, name)
    print("   shell %-27s: inverse read off, 300 windings by one subtraction, 1200 readings on trays 121, 484, 39, 2^40*3^20: %s" % (name, "all exact" if ok else "MISMATCH"))

print()
print("C. THE TOWER P(t+1) = P(t)*(P(t)+1): every rung read flat from its own pair; coprimality by construction")
for seed, lim in ((36, 1200000), (30030, 1200000)):
    t0 = time.time(); Ps = tower(seed, lim); T = len(Ps) - 1
    X = random.randrange(Ps[T]); ks = []
    for t in range(T):
        P = Ps[t]; A = P + 1
        k = ((X % P) - (X % A)) % A                    # one subtraction per rung, no rung reads another
        chk(k == (X % Ps[t + 1]) // P); ks.append(k)
    order = list(range(T)); random.shuffle(order)
    acc = X % seed
    for t in order: acc += ks[t] * Ps[t]               # X = r0 + sum k_t*P_t, in any order
    chk(acc == X, "telescoping %d" % seed)
    As = [P + 1 for P in Ps[:T]]
    for t in range(T - 1):
        chk(As[t + 1] == As[t] * As[t] - As[t] + 1)                        # the trays generate themselves
        chk(As[t + 1] % As[t] == 1 and As[t + 1] % seed == 1)              # each new tray is 1 on every earlier tray and on the seed
    for t in range(min(T, 12)):                                            # sum_{i<=t} P(t+1)/A(i) = P(t+1)/P(0) - 1, in integers
        top = Ps[t + 1]
        chk(all(top % As[i] == 0 for i in range(t + 1)) and sum(top // As[i] for i in range(t + 1)) == top // seed - 1)
    print("   seed %-5d: %d rungs, top modulus %d bits; %d windings read flat from one source and recombined in shuffled order: exact; %ds"
          % (seed, T, Ps[T].bit_length(), T, int(time.time() - t0)))
    print("        bits per rung: %s" % ", ".join(str(P.bit_length()) for P in Ps[:10]))
Ps = tower(36, 400)
chk(Ps[4] <= I128 < Ps[5])
print("   the same tower as compiled in NINE65 (cram_anchor.rs, i128 words; cram_gates.rs:310 'representable to exactly depth 4'):")
print("        P(4) = %d (%d bits) fits i128 ; P(5) has %d bits. The word, not the method, ends at depth 4." % (Ps[4], Ps[4].bit_length(), Ps[5].bit_length()))

print()
print("D. THE COMPENDIUM CAPSTONE (2026-08-22): N = 35113, written there as 'Full reconstruction: Requires second anchor A2 = 977. CRT reconstruction'")
N = 35113
r0 = N % 36; v0 = N % 37; k0 = (r0 - v0) % 37
r1 = N % 1332; v1 = N % 1333; k1 = (r1 - v1) % 1333
chk(k0 == 13 and k1 == 26 and r0 + 36 * k0 + 1332 * k1 == N and k0 + 37 * k1 == 975)
print("   rung 0 (36/37)    : r=%-3d v=%-3d k0 = (r-v) mod 37   = %d" % (r0, v0, k0))
print("   rung 1 (1332/1333): r=%-3d v=%-3d k1 = (r-v) mod 1333 = %d" % (r1, v1, k1))
print("   winding over 36 = k0 + 37*k1 = %d ; N = %d + 36*%d + 1332*%d = %d. Two subtractions; no 977, no CRT step." % (k0 + 37 * k1, r0, k0, k1, r0 + 36 * k0 + 1332 * k1))

print()
print("E. ARBITRARY DOWNSTREAM TRAYS AT ANY DEPTH ON A FIXED PRIMARY (his 2026-11-17 'Unbounded tower formulation')")
print("   identity: A = c*M+1  =>  A^n = c_n*M + 1, c_n = (A^n - 1)/M, and M*(A^n - c_n) = 1 mod A^n  (inverse read off at every depth)")
for M, A, nmax in ((36, 37, 400), (30030, 30031, 150), (36, 73, 150), (65536, 65537, 100)):
    X = random.randrange(M * A ** nmax)
    r = X % M; prev = None; ok = True; flat_fail = 0
    for n in range(1, nmax + 1):
        An = A ** n; cn = (An - 1) // M
        ok &= (An - 1) % M == 0 and (M * (An - cn)) % An == 1
        k_n = (cn * (r - X % An)) % An                                 # K = c(r - v)
        ok &= (k_n == (X // M) % An)
        if prev is not None: ok &= (k_n % (A ** (n - 1)) == prev)       # k_(n+1) mod A^n = k_n
        prev = k_n
        if n >= 2 and A == M + 1 and ((r - X % An) % An) != (X // M) % An: flat_fail += 1
    Xs = random.randrange(M * A ** nmax); kk = (((A ** nmax - 1) // M) * (Xs % M - Xs % A ** nmax)) % A ** nmax
    ok &= (kk == Xs // M)
    chk(ok, "depth %d/%d" % (M, A))
    print("   primary %-5d, trays %d^n, n = 1..%d (top %d bits): K exact and coherent at every depth: %s%s"
          % (M, A, nmax, (M * A ** nmax).bit_length(), ok,
             ("; the level-one constant -1 reused at depth n >= 2 is wrong at %d of %d depths (his note says so)" % (flat_fail, nmax - 1)) if A == M + 1 else ""))
ok = True
for _ in range(2000):
    M = random.randrange(2, 10 ** 9); c1 = random.randrange(1, 10 ** 6); c2 = random.randrange(1, 10 ** 6)
    A = (c1 * M + 1) * (c2 * M + 1); c = (A - 1) // M
    ok &= (c == c1 * c2 * M + c1 + c2) and (M * (A - c)) % A == 1
chk(ok); print("   star trays are closed under products: 2000 random (c1*M+1)*(c2*M+1), multiplier read as (A-1)/M, inverse A-c checked: %s" % ok)

print()
print("F. THE FLUID TRAYS (ns3d_n32_ntt6.rs:58-70): the stored inverse table is the star read over the grid shell N = 32")
NTT6 = [769, 929, 1153, 1217, 1409, 1601]
ROOTS6 = [251, 701, 286, 540, 10, 109]              # NTT_ROOTS_6, quoted from the code
N_INV_3D_6 = [18, 694, 617, 1110, 765, 1479]        # N_INV_3D_6, quoted from the code
for p, w, stored in zip(NTT6, ROOTS6, N_INV_3D_6):
    c = (p - 1) // 32; inv32 = p - c
    ok = (p - 1) % 32 == 0 and (32 * inv32) % p == 1 and pow(inv32, 3, p) == stored and pow(w, 16, p) == p - 1
    chk(ok, "tray %d" % p)
    print("   tray %-4d = %2d*32 + 1 : 32^-1 = -%d ; (-%d)^3 mod tray = %-4d = stored N_INV_3D ; root %d has root^16 = -1" % (p, c, c, c, pow(inv32, 3, p), w))
print("   the same transform on trays that are products and powers of those (arbitrary moduli; nothing here is tested for primality):")
def ntt(vec, w, m):
    n = len(vec)
    return [sum(vec[j] * pow(w, (j * k) % n, m) for j in range(n)) % m for k in range(n)]
def transform_check(m, w, label):
    n = 32
    ok = pow(w, 16, m) == m - 1 and (m - 1) % n == 0
    ninv = m - (m - 1) // n                           # 32^-1 read off: m = c*32 + 1
    ok &= (n * ninv) % m == 1
    winv = pow(w, n - 1, m); ok &= (w * winv) % m == 1  # w^-1 = w^31, read off w^32 = 1
    ok &= all(gcd(d, m) == 1 for d in range(1, 769))  # every public divisor |k|^2 <= 768, and 2, 5, is a unit on the tray
    for _ in range(20):
        a = [random.randrange(m) for _ in range(n)]; b = [random.randrange(m) for _ in range(n)]
        fa = ntt(a, w, m); fb = ntt(b, w, m)
        back = [(x * ninv) % m for x in ntt(fa, winv, m)]
        ok &= (back == a)
        conv = [(x * ninv) % m for x in ntt([(x * y) % m for x, y in zip(fa, fb)], winv, m)]
        ok &= (conv == [sum(a[j] * b[(k - j) % n] for j in range(n)) % m for k in range(n)])
    chk(ok, label)
    print("   tray %-22s %-34s: 20 round trips and 20 cyclic convolutions against the integer sum: %s" % (m, label, "all exact" if ok else "MISMATCH"))
transform_check(769, 251, "(his tray, for reference)")
m2 = 769 * 769; transform_check(m2, pow(251, 769, m2), "769^2, root 251^769")
def lift_root(mods, roots):                           # one residue per factor tray -> one residue on the product tray, by idempotent sum
    Mp = 1
    for q in mods: Mp *= q
    total = 0
    for q, w in zip(mods, roots):
        co = Mp // q
        u = next(x for x in range(1, q) if (co * x) % q == 1)      # found by direct search and one product check; no Euclid
        total += w * co * u
    return Mp, total % Mp
m3, w3 = lift_root(NTT6[:2], ROOTS6[:2]); transform_check(m3, w3, "769*929")
m6, w6 = lift_root(NTT6, ROOTS6); transform_check(m6, w6, "all six as ONE tray")
print("   a root manufactured by adjacency: tray 2^32 + 1 with root 2 (2^32 = -1 on the tray, so 2 has order 64; 64^-1 = -2^26 read off)")
mF = 2 ** 32 + 1; n = 64; ok = pow(2, 32, mF) == mF - 1 and (64 * (mF - 2 ** 26)) % mF == 1 and (2 * (mF - 2 ** 31)) % mF == 1
ninv = mF - 2 ** 26; winv = mF - 2 ** 31
for _ in range(10):
    a = [random.randrange(mF) for _ in range(n)]; b = [random.randrange(mF) for _ in range(n)]
    fa = ntt(a, 2, mF); fb = ntt(b, 2, mF)
    ok &= ([(x * ninv) % mF for x in ntt(fa, winv, mF)] == a)
    conv = [(x * ninv) % mF for x in ntt([(x * y) % mF for x, y in zip(fa, fb)], winv, mF)]
    ok &= (conv == [sum(a[j] * b[(k - j) % n] for j in range(n)) % mF for k in range(n)])
chk(ok)
print("        length-64 transform, 10 round trips and 10 convolutions: %s" % ("all exact" if ok else "MISMATCH"))

print()
print("G. DynCRT AS CODED (dyn_crt.rs:63-78, 367-389, dated 2026-07-27) BESIDE THE TOWER: growth per step, exact bit lengths")
S8 = 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19
EXT = [23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
       157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251]
chk(len(EXT) == 46)
m = S8; steps_to_i128 = None
for i, q in enumerate(EXT):
    m *= q
    if steps_to_i128 is None and m > I128: steps_to_i128 = i + 1
print("   DynCRT: S8 product is %d bits; its whole 46-entry table brings it to %d bits; it leaves the i128 word after %d table entries," % (S8.bit_length(), m.bit_length(), steps_to_i128))
print("           and extend_basis reads each new lane through to_i128() (Garner), so its growth ends at the 127-bit word.")
print("   tower from the same S8 product, bits per rung: %s" % ", ".join(str(P.bit_length()) for P in tower(S8, 3000)[:9]))
print("   recorded prime-supply scaffold (recumbant_crt/SKILL.md:79, 2026-04-17): 5,688 tiers for 80,461 bits. The tower from 36 passes 80,461 bits at rung %d."
      % next(t for t, P in enumerate(tower(36, 90000)) if P.bit_length() > 80461))

print()
print("H. GARNER'S FUSE BESIDE THE ADJACENT TRAY, on the uploaded V7 note's own example")
for X in (13, 13 + M6, M6 - 1, M6):
    r = X % M6; v = X % (M6 + 1); K = (r - v) % (M6 + 1)
    lane = lambda q: (r % q + (K % q) * (M6 % q)) % q
    chk(K == X // M6 and all(lane(q) == X % q for q in (17, 19, 121, 11 ** 6, 998244353)))
    print("   X = %-6d six lanes %-22s adjacent tray reads %-5d K = %d ; trays 17, 19, 121, 11^6, 998244353 read from (r,K): authentic"
          % (X, tuple(X % p for p in SAFE), v, K))
chk(all(13 % p == (13 + M6) % p for p in SAFE))
print("   13 and 30043 carry the same six residues. Garner returns 13 for both. The adjacent tray tells them apart inside residues.")

print()
print("I. THE ARROW TEST'S MATRIX INVERSE (arrow_step.rs:215-262, Fermat pivot, dated 2026-08-12) ON ARBITRARY LANES")
n = 8
H = [[0] * n for _ in range(n)]
for i in range(n): H[i][i] = 3; H[i][(i + 1) % n] = 1; H[i][(i - 1) % n] = 1
def det_bareiss(Mx):
    k = len(Mx); a = [row[:] for row in Mx]; sign = 1; prev = 1
    for i in range(k - 1):
        if a[i][i] == 0:
            for j in range(i + 1, k):
                if a[j][i] != 0: a[i], a[j] = a[j], a[i]; sign = -sign; break
            else: return 0
        for j in range(i + 1, k):
            for c in range(i + 1, k): a[j][c] = (a[j][c] * a[i][i] - a[j][i] * a[i][c]) // prev
        prev = a[i][i]
    return sign * a[k - 1][k - 1]
def minor(Mx, i, j): return [[Mx[r][c] for c in range(len(Mx)) if c != j] for r in range(len(Mx)) if r != i]
D = det_bareiss(H)
adj = [[(-1) ** (i + j) * det_bareiss(minor(H, j, i)) for j in range(n)] for i in range(n)]
prod = [[sum(adj[i][k] * H[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
chk(D == 2205 and all(prod[i][j] == (D if i == j else 0) for i in range(n) for j in range(n)))
print("   heat stencil [1,3,1], dimension 8: det = %d, and adj(H)*H = %d*I over the integers: ONE integer matrix, read lanewise on any tray" % (D, D))
def fermat_mat_inv(Mx, m):          # line-for-line port of mat_inv_mod: Gauss-Jordan, pivot inverse = pivot^(m-2)
    k = len(Mx); a = [[x % m for x in row] for row in Mx]; inv = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    for col in range(k):
        piv = next((r for r in range(col, k) if a[r][col] != 0), None)
        if piv is None: return None
        if piv != col: a[col], a[piv] = a[piv], a[col]; inv[col], inv[piv] = inv[piv], inv[col]
        pinv = pow(a[col][col], m - 2, m)
        a[col] = [(x * pinv) % m for x in a[col]]; inv[col] = [(x * pinv) % m for x in inv[col]]
        for r in range(k):
            if r != col and a[r][col] != 0:
                f = a[r][col]
                a[r] = [(x - f * y) % m for x, y in zip(a[r], a[col])]; inv[r] = [(x - f * y) % m for x, y in zip(inv[r], inv[col])]
    return inv
def is_inverse(B, Mx, m):
    k = len(Mx)
    return all(sum(B[i][t] * Mx[t][j] for t in range(k)) % m == (1 if i == j else 0) for i in range(k) for j in range(k))
print("   tray       det is a unit there   the Fermat-pivot routine returns     adj(H) read on the tray")
for m in (2, 11, 13, 17, 19, 998244353, 3, 5, 7, 8, 121, 169, 1147, 30031, 11 ** 6, 9, 25, 49, 91):
    unit = gcd(D, m) == 1
    B = fermat_mat_inv(H, m)
    fer = "None (refuses)" if B is None else ("a true inverse" if is_inverse(B, H, m) else "a matrix that does NOT invert")
    adj_ok = all(sum((adj[i][t] % m) * (H[t][j] % m) for t in range(n)) % m == ((D % m) if i == j else 0) for i in range(n) for j in range(n))
    chk(adj_ok)
    print("   %-10d %-21s %-36s adj*H = %d*I : %s" % (m, "yes" if unit else "no", fer, D % m, adj_ok))


print()
print("K. HIS ANSWER, MEASURED THE WAY HIS ARROW TEST MEASURES IT: a step is reversible exactly when no two states land on one (fiber size 1)")
from collections import Counter
A6 = M6 + 1; L = 4
print("   K1. the Garner / mixed-radix fuse (six residues -> one canonical integer), over %d laps of the Safe Basis, %d states:" % (L, L * M6))
fuse = Counter(tuple(X % p for p in SAFE) for X in range(L * M6))
pair = Counter((tuple(X % p for p in SAFE), X % A6) for X in range(L * M6))
chk(set(fuse.values()) == {L} and len(fuse) == M6 and set(pair.values()) == {1})
print("        fuse: %d images, every fiber exactly %d  -> %d states merged onto each, not reversible" % (len(fuse), L, L))
print("        six residues with the adjacent tray: %d images, every fiber exactly 1 -> reversible" % len(pair))
print("   K2. the lane-to-lane carry event of an addition, 100,000 random pairs on the Safe Basis:")
lost = 0; read = 0
for _ in range(100000):
    a = random.randrange(M6); b = random.randrange(M6); s = a + b
    if (a % M6) + (b % M6) != s % M6: lost += 1                      # the fuse of the sum is not the sum of the fuses
    K = ((s % M6) - (s % A6)) % A6                                   # the same event read from the adjacent tray
    if K == s // M6: read += 1
chk(read == 100000)
print("        the fused value loses the carry in %d of 100,000 sums; the adjacent tray reads the carry (0 or 1) in %d of 100,000" % (lost, read))
print("   K3. mixed-radix digits make one lane wait on another: stepping X to X+1 over all %d residues of the Safe Basis" % M6)
def digits(x, order):
    out = []
    for m in order: out.append(x % m); x //= m
    return out
wait = 0; longest = 0
for X in range(M6):
    d0 = digits(X, SAFE); d1 = digits((X + 1) % M6, SAFE)
    changed = sum(1 for u, v in zip(d0, d1) if u != v)
    if changed > 1: wait += 1
    longest = max(longest, changed)
chk(wait == M6 // 2 and longest == 6)
print("        %d of %d steps change more than one digit (longest chain %d digits, in sequence). On the trays every lane steps by its own +1: 0 of %d wait." % (wait, M6, longest, M6))
print("   K4. the Fermat power u -> u^(m-2) as a map on the units of a tray: images and largest fiber")
for m in (484, 65536, 36, 30030, 121, 30031):
    units = [u for u in range(1, m) if gcd(u, m) == 1]
    img = Counter(pow(u, m - 2, m) for u in units)
    undone = sum(1 for u in units if (u * pow(u, m - 2, m)) % m == 1)
    print("        tray %-6d: %6d units -> %6d images, largest fiber %d ; dividing by u and multiplying back returns the value for %d of %d units"
          % (m, len(units), len(img), max(img.values()), undone, len(units)))
print("   K5. the prime-power division of the fused fluid step (ns3d_n32.rs:258-271: garner4(...) / n6, n6 = 32^6 = 2^30, truncating)")
n6 = 32 ** 6; ok = True
for _ in range(1000):
    y = random.randrange(10 ** 12)
    ok &= (y * n6) // n6 == y and (y * n6 + n6 - 1) // n6 == y and (y * n6 + n6) // n6 == y + 1
chk(ok)
print("        fused: every quotient has exactly %d preimages (1000 random quotients checked at both ends) -> %d bits dropped per division, not reversible" % (n6, n6.bit_length() - 1))
ok = True
for p in NTT6:
    c = (p - 1) // 32; inv = pow(p - c, 6, p)
    ok &= (n6 * inv) % p == 1
    imgs = [(x * inv) % p for x in range(p)]
    ok &= len(set(imgs)) == p and all((y * n6) % p == x for x, y in enumerate(imgs))
chk(ok)
print("        on the six trays: multiply by (32^-1)^6 with 32^-1 = -c read off; every fiber 1 on every tray, and multiplying by 2^30 returns every value: %s" % ok)
print("   K6. one fold of the heat step, then unfold, 200 random states per tray")
def matvec(Mx, v, m): return [sum(Mx[i][j] * v[j] for j in range(len(v))) % m for i in range(len(v))]
for m in (8, 121, 169, 1147, 30031):
    B = fermat_mat_inv(H, m)
    u = next(x for x in range(1, m) if (x * (D % m)) % m == 1)        # the one public unit, found by direct search, checked by the product
    back_f = 0; back_a = 0
    for _ in range(200):
        v = [random.randrange(m) for _ in range(n)]
        w = matvec(H, v, m)
        if B is not None and matvec(B, w, m) == v: back_f += 1
        if [(u * x) % m for x in matvec(adj, w, m)] == v: back_a += 1
    chk(back_a == 200)
    print("        tray %-6d: unfold with the Fermat-pivot matrix returns %3d of 200 states ; unfold with adj(H) and one public unit returns %3d of 200" % (m, back_f, back_a))

print()
print("TOTAL checks = %d, mismatches = %d" % (checks, mismatches))
