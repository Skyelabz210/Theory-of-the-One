"""Exact-integer verification of The Prime Family Compendium (29 Nov 2026).
Integers and fractions.Fraction only. No floating point anywhere.
Each check prints: id | claim | computed | CONFIRMED / DOES-NOT-YET-MATCH."""
from fractions import Fraction
from math import gcd
from itertools import product

results = []
def chk(cid, claim, computed, ok):
    tag = "CONFIRMED" if ok else "DOES-NOT-YET-MATCH"
    results.append((cid, tag))
    print(f"[{cid}] {tag} | {claim} | {computed}")

def lcm(a, b): return a * b // gcd(a, b)
def phi(n): return sum(1 for a in range(1, n + 1) if gcd(a, n) == 1)
def isprime(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True
def order(a, m):
    if gcd(a, m) != 1: return None
    k, x = 1, a % m
    while x != 1:
        x = x * a % m; k += 1
    return k

P = [2, 3, 5, 7, 11, 13]; M = 30030

# ---------- §1 computational claim ----------
B = [4, 6, 9]  # overlapping list
ret = next(d for d in range(1, 1000) if all(d % m == 0 for m in B))
chk("1.1", "least return time of diagonal = lcm(B), B=[4,6,9]", f"first return {ret}, lcm {lcm(lcm(4,6),9)}", ret == 36)
img = {tuple(x % m for m in B) for x in range(36)}
chk("1.2", "with overlap only compatible readings realizable", f"{len(img)} realized of {4*6*9} raw tuples", len(img) == 36)
img = {tuple(x % p for p in P) for x in range(M)}
chk("1.3", "pairwise coprime primary -> bijection Z/30030 onto product", f"{len(img)} distinct of {M}", len(img) == M)
neg_ok = all((-x) % m == (M - x) % m for x in range(1, 50) for m in P)
chk("1.4", "negative sources use least nonnegative residues consistently", f"(-x mod m == (M-x) mod m) for x<50: {neg_ok}", neg_ok)

# ---------- §2 CLASS-R / CLASS-F ----------
okR = True
for m in range(2, 61):
    for u in range(m):
        g = gcd(u, m)
        for b in range(m):
            sols = [k for k in range(m) if (u * k - b) % m == 0]
            if (b % g == 0) != (len(sols) > 0): okR = False
            if sols and len(sols) != g: okR = False  # unique mod m/g  <=> g solutions mod m
chk("2.1", "u*k=b mod m solvable iff gcd(u,m)|b; k unique mod m/gcd", f"exhaustive m<=60: {okR}", okR)
okF = all((all(gcd(a, m) == 1 for a in range(1, m)) == isprime(m)) for m in range(2, 301))
chk("2.2", "every nonzero has inverse iff m prime", f"exhaustive m in 2..300: {okF}", okF)
okI = all(a * pow(a, p - 2, p) % p == 1 for p in range(2, 300) if isprime(p) for a in range(1, p))
chk("2.3", "a^-1 = a^(p-2) for prime p, a!=0", f"all primes <300: {okI}", okI)
okS = all(len({a * a % p for a in range(1, p)}) == (p - 1) // 2 for p in range(3, 300) if isprime(p))
chk("2.4", "nonzero squares mod odd p number (p-1)/2", f"all odd primes <300: {okS}", okS)
chk("2.5", "2 has order 6 mod 9", f"ord_9(2)={order(2,9)}", order(2, 9) == 6)
r15 = [x for x in range(15) if x * x % 15 == 1]
chk("2.6", "1 has four square roots mod 15", f"{r15}", len(r15) == 4)
chk("2.7", "X and X+30030 coincide on primary", f"{all((x+M)%p==x%p for x in range(-50,50) for p in P)}", all((x+M)%p==x%p for x in range(-50,50) for p in P))
units = {m: (phi(m), m - 1) for m in [11, 13, 36, 37, 49, 73]}
exp = {11: (10, 10), 13: (12, 12), 36: (12, 35), 37: (36, 36), 49: (42, 48), 73: (72, 72)}
chk("2.8", "units among nonzero residues 11:10/10 13:12/12 36:12/35 37:36/36 49:42/48 73:72/72", f"{units}", units == exp)
chk("2.9", "in Z/49, 7*7=0", f"7*7 mod 49 = {49 and 7*7 % 49}", 7 * 7 % 49 == 0)

# ---------- §3 atlas ----------
chk("3.1", "1+1=0 mod 2 with quotient carry 1", f"divmod(2,2)={divmod(2,2)}", divmod(2, 2) == (1, 0))
chk("3.2", "2 and 5 divide SCALE=10000 (no inverse); 3003 coprime", f"gcd(2,1e4)={gcd(2,10000)} gcd(5,1e4)={gcd(5,10000)} gcd(3003,1e4)={gcd(3003,10000)}", gcd(3003, 10000) == 1)
sg3 = [r for r in (1, 2) if (2 * r + 1) % 3 == 0]; sg5 = [r for r in range(1, 5) if (2 * r + 1) % 5 == 0]
chk("3.3", "SG (r,2r+1): mod 3 excludes r=1; mod 5 excludes r=2", f"mod3 {sg3}, mod5 {sg5}", sg3 == [1] and sg5 == [2])
firstm1 = next(p for p in range(3, 100) if isprime(p) and any(a * a % p == p - 1 for a in range(p)))
chk("3.4", "2^2 = -1 mod 5, first odd prime with -1 a square", f"4 mod 5={4%5}=-1; first odd p: {firstm1}", firstm1 == 5)
chk("3.5", "gcd(260,365)=5", f"{gcd(260,365)}", gcd(260, 365) == 5)
pairs = [(a, b, b - a) for a, b in [(5, 7), (5, 11), (7, 11)]]
chk("3.6", "(5,7) twin; (7,11) sole gap-4 pair in {5,7,11}", f"{pairs}", [g for *_, g in pairs] == [2, 6, 4])
# cusp form dimensions, level 1 weight k: dim M_k = floor(k/12)+(0 if k%12==2 else 1) for even k>=0 ; S_k = M_k - 1 for k>=4
def dimS(k):
    if k % 2 or k < 4: return 0
    dM = k // 12 + (0 if k % 12 == 2 else 1)
    return dM - 1
dims = [dimS(l - 1) for l in (5, 7, 11, 13)]
chk("3.7", "dim S_{l-1}(SL2Z) for l=5,7,11,13 = 0,0,0,1", f"{dims}", dims == [0, 0, 0, 1])
r13 = [r for r in range(13) if 24 * r % 13 == 1]
# partitions exact
N = 1500
p = [0] * (N + 1); p[0] = 1
for j in range(1, N + 1):
    for n in range(j, N + 1):
        p[n] += p[n - j]
chk("3.8", "24r=1 mod 13 -> r=6, p(6)=11 not 0 mod 13", f"r={r13}, p(6)={p[6]}, p(6) mod 13={p[6]%13}", r13 == [6] and p[6] == 11)

# ---------- §4 families / carriers ----------
okL = True
for l in [q for q in range(2, 60) if isprime(q)]:
    for a in range(1, l):
        for b in range(l):
            roots = {r for r in range(l) if r % l == 0 or (a * r + b) % l == 0}
            want = {0, (-b * pow(a, l - 2, l)) % l}
            if roots != want or ((len(roots) == 2) != (b % l != 0)): okL = False
chk("4.1", "(r,ar+b) at prime l: forbidden {0,-b/a}, two distinct iff l!|b", f"exhaustive primes <60: {okL}", okL)
tw = [n + 1 for n in range(5, 100000) if isprime(n) and isprime(n + 2)]
chk("4.2", "twin midpoints beyond (3,5) are multiples of 6", f"{len(tw)} twin pairs to 1e5, all mid%6==0: {all(m%6==0 for m in tw)}; e.g. 6*20=120 neighbors 119=7*17,121=11^2", all(m % 6 == 0 for m in tw))
trip = {(x % 6, x % 35, x % 143) for x in range(M)}
g = (gcd(6, 35), gcd(6, 143), gcd(35, 143))
rec = all(((x % 6) % 2, (x % 6) % 3, (x % 35) % 5, (x % 35) % 7, (x % 143) % 11, (x % 143) % 13) == tuple(x % q for q in P) for x in range(M))
chk("4.3", "6,35,143 pairwise coprime, product 30030, 30030 distinct triples, recover lanes", f"gcds {g}, product {6*35*143}, triples {len(trip)}, recovery {rec}", g == (1, 1, 1) and 6 * 35 * 143 == M and len(trip) == M and rec)
def off(ms, rs):
    m = 1
    for q in ms: m *= q
    return next(x for x in range(m) if all(x % q == r for q, r in zip(ms, rs)))
offs = {"385": off([5, 7, 11], [4, 5, 6]), "35": off([5, 7], [4, 5]), "55": off([5, 11], [4, 6]), "77": off([7, 11], [5, 6])}
chk("4.4", "offsets 385->369, 35->19, 55->39, 77->61", f"{offs}", offs == {"385": 369, "35": 19, "55": 39, "77": 61})
chk("4.5", "products 1001=7*11*13, 2730=2*3*5*7*13, 3003=3*7*11*13", f"{7*11*13},{2*3*5*7*13},{3*7*11*13}", (7*11*13, 2*3*5*7*13, 3*7*11*13) == (1001, 2730, 3003))
chk("4.6", "phi(3003)=1440", f"{phi(3003)}", phi(3003) == 1440)
u = phi(M); fr = Fraction(u, M)
pct_num = u * 1000000 // M  # exact floor of percent*10^4, display only
chk("4.7", "30030 has 5760 units; 5760/30030 ~ 19.18%", f"phi={u}; fraction={fr} = {u}/{M}; 10^6*fraction floor={pct_num} (i.e. 19.1808..%)", u == 5760)
chk("4.8", "4 is smallest composite; 6 smallest product of two distinct primes", f"{next(n for n in range(2,10) if not isprime(n))}, {min(a*b for a in P for b in P if a<b)}", min(a*b for a in P for b in P if a<b)==6 and next(n for n in range(2,10) if not isprime(n))==4)

# ---------- §5 worked examples ----------
inv2 = pow(2, 9, 11)
ok_sheet = True
for X in range(M):
    r, s = X % 2730, X % 11
    k = 6 * (s - r) % 11
    if r + 2730 * k != X: ok_sheet = False
X = -1; r, s = X % 2730, X % 11; k = 6 * (s - r) % 11
chk("5.1", "2730=2 mod 11, 2^-1=6; sheet formula recovers all 30030; X=-1 -> r=2729,s=10,k=10, addr 30029", f"2730%11={2730%11}, inv2={inv2}, all30030={ok_sheet}, X=-1: r={r} s={s} k={k} addr={r+2730*k}, signed quotient {(-1-2729)//2730}", 2730 % 11 == 2 and inv2 == 6 and ok_sheet and (r, s, k, r + 2730 * k) == (2729, 10, 10, 30029))
pairs = [(a, b) for a in range(77) for b in range(143)]
comp = [(a, b) for a, b in pairs if a % 11 == b % 11]
per_a = {sum(1 for b in range(143) if a % 11 == b % 11) for a in range(77)}
F = lambda x: x * x + 3 * x + 7
fails = sum(1 for a, b in comp if F(a) % 77 % 11 != F(b) % 143 % 11)
img = {(x % 77, x % 143) for x in range(1001)}
chk("5.2", "11011 raw pairs, 1001 compatible, 13 b per a, F=x^2+3x+7 zero failures, Z/1001 = fiber product", f"raw {len(pairs)}, compat {len(comp)}, per-a {per_a}, F-failures {fails}, image of Z/1001 = compat set: {img==set(comp)}", len(pairs) == 11011 and len(comp) == 1001 and per_a == {13} and fails == 0 and img == set(comp))
chk("5.3", "id x (+1) sends (0,0) to (0,1), incompatible", f"(0,1): 0%11={0} vs 1%11={1}", 0 % 11 != 1 % 11)
Mk, A, X = 36, 37, 100
r, s = X % Mk, X % A; k = (s - r) * pow(Mk, -1, A) % A; k2 = (r - s) % A
X2 = X + Mk * A
chk("5.4", "K-Elim M=36,A=37,X=100: r=28,s=26,k=2; X+1332 same readings quotient 39", f"r={r} s={s} k={k} (r-s mod 37={k2}); X2={X2}: r={X2%Mk} s={X2%A} q={X2//Mk}", (r, s, k, k2, X2 % Mk, X2 % A, X2 // Mk) == (28, 26, 2, 2, 28, 26, 39))
inv = pow(36, -1, 37 * 37)
chk("5.5", "36^-1 mod 37^2 = -(1+37), not -1", f"inv={inv}, 1369-38={1369-38}, 36*inv%1369={36*inv%1369}, 36*(-1)%1369={36*-1%1369}", inv == 1369 - 38)
chk("5.6", "M^2=901800900; X=-1 readings 30029 and 901800899; higher reduces to lower", f"M^2={M*M}, {(-1)%M}, {(-1)%(M*M)}, {((-1)%(M*M))%M}", M * M == 901800900 and (-1) % (M * M) == 901800899 and ((-1) % (M * M)) % M == 30029)
chk("5.7", "mod-17 sister: 0 -> 0, M -> 8", f"{0%17}, {M%17}", M % 17 == 8)

# ---------- §6 exterior register ----------
chk("6.1", "30030*17*19=9699690; 143*17=2431", f"{M*17*19}, {143*17}", M * 17 * 19 == 9699690 and 143 * 17 == 2431)
chk("6.2", "65537=2^16+1, 2^17-1, 2^19-1 prime; 65537 is 17 bits", f"{2**16+1} prime={isprime(65537)}, bits={(65537).bit_length()}; {2**17-1} prime={isprime(2**17-1)}; {2**19-1} prime={isprime(2**19-1)}", isprime(65537) and isprime(2**17 - 1) and isprime(2**19 - 1) and (65537).bit_length() == 17)
chk("6.3", "23=2*11+1 prime; 11960=2^3*5*13*23=46*260", f"{2*11+1}, {2**3*5*13*23}, {46*260}", 2**3 * 5 * 13 * 23 == 11960 == 46 * 260)
chk("6.4", "365=5*73, 584=8*73, lcm(260,365)=18980=260*73=52*365", f"{5*73},{8*73},{lcm(260,365)},{260*73},{52*365}", lcm(260, 365) == 18980 == 260 * 73 == 52 * 365 and 584 == 8 * 73)
chk("6.5", "dividing by gcd 5 exposes 73: 365/5", f"{365//5} (exact, 365%5={365%5})", 365 % 5 == 0 and 365 // 5 == 73)
# Bernoulli exact
def bern(n):
    Bn = [Fraction(0)] * (n + 1); Bn[0] = Fraction(1)
    from math import comb
    for m in range(1, n + 1):
        Bn[m] = -sum(comb(m + 1, j) * Bn[j] for j in range(m)) / (m + 1)
    return Bn[n]
B12 = bern(12)
chk("6.6", "B12 = -691/2730", f"{B12}", B12 == Fraction(-691, 2730))
# tau via q prod (1-q^n)^24
T = 30
c = [0] * (T + 1); c[0] = 1
for n in range(1, T + 1):
    for _ in range(24):
        for i in range(T, n - 1, -1):
            c[i] -= c[i - n]
tau = lambda n: c[n - 1]
sig11 = lambda n: sum(d ** 11 for d in range(1, n + 1) if n % d == 0)
tau_ok = all((sig11(n) - tau(n)) % 691 == 0 for n in range(1, T + 1))
chk("6.7", "tau(2)=-24, sigma11(2)=2049, diff 2073=3*691; tau=sigma11 mod 691", f"tau(2)={tau(2)}, sigma11(2)={sig11(2)}, diff={sig11(2)-tau(2)}={3}*{691}; congruence n=1..30: {tau_ok}", tau(2) == -24 and sig11(2) == 2049 and sig11(2) - tau(2) == 2073 == 3 * 691 and tau_ok)

# ---------- §7 limits of inference ----------
Fq = lambda x, y: (x - x * y, y + x * x)
E = lambda x, y: x * x + y * y
ok_inner = all(x * (-x * y) + y * (x * x) == 0 for x in range(-20, 21) for y in range(-20, 21))
ok_E = all(E(*Fq(x, y)) == (1 + x * x) * E(x, y) for x in range(-20, 21) for y in range(-20, 21))
s0 = (2, 0); s1 = Fq(*s0); s2 = Fq(*s1)
s3 = Fq(-6, 8)
chk("7.1", "increment orthogonal; E(F)=(1+x^2)E; (2,0): 4,20,100; (-6,8) -> 3700", f"inner0={ok_inner}, identity={ok_E}, orbit {s0}->{s1}->{s2} energies {E(*s0)},{E(*s1)},{E(*s2)}; F(-6,8)={s3} E={E(*s3)}", ok_inner and ok_E and (E(*s0), E(*s1), E(*s2), E(*s3)) == (4, 20, 100, 3700))
ok_cong = all(tuple(v % (pr**e) for v in Fq(x + pr**e, y)) == tuple(v % (pr**e) for v in Fq(x, y)) for pr in (2, 3, 5, 7) for e in (1, 2, 3) for x in range(-5, 6) for y in range(-5, 6))
chk("7.2", "integer polynomial map respects congruences at prime powers", f"{ok_cong}", ok_cong)
cp = Fraction(3, 7) * Fraction(5, 11) * Fraction(6, 13)
chk("7.3", "(3/7)(5/11)(6/13)=90/1001; 6*10*12 vs 90; 2<7", f"{cp}; 6*10*12={6*10*12} (<=90 is {6*10*12<=90}); 2<7 {2<7}", cp == Fraction(90, 1001))
sq = sorted({a * a % 11 for a in range(1, 11)}); nsq = sorted({(-a * a) % 11 for a in range(1, 11)})
chk("7.4", "squares mod 11 {1,3,4,5,9}; negatives {2,6,7,8,10}; -m^2 never hits square slots", f"{sq}, {nsq}, overlap {set(sq)&set(nsq)}, -m^2 slots for m in 0..10: {sorted({(-m*m)%11 for m in range(11)})}", sq == [1, 3, 4, 5, 9] and nsq == [2, 6, 7, 8, 10])
chk("7.5", "DCCMS page 8: 13+8=21, 21=0 mod 7, 6*6=1 mod 7, 21/7=3", f"{13+8}, {21%7}, {36%7}, {21//7} rem {21%7}", 13 + 8 == 21 and 21 % 7 == 0 and 36 % 7 == 1)

# ---------- §8 controls ----------
chk("8.1", "ord_11(4)=5, ord_121(4)=55, ord_121(81)=5, |U(121)|=110, 11 nonunit", f"{order(4,11)}, {order(4,121)}, {order(81,121)}, {phi(121)}, gcd(11,121)={gcd(11,121)}", (order(4, 11), order(4, 121), order(81, 121), phi(121)) == (5, 55, 5, 110))
prog = {5: 4, 7: 5, 11: 6, 35: 19, 55: 39, 77: 61, 385: 369}
counts = {}; allpass = True
for m, a in prog.items():
    ns = [n for n in range(N + 1) if m * n + a <= N]
    counts[m] = len(ns)
    if any(p[m * n + a] % m for n in ns): allpass = False
chk("8.2", "partition controls through 1500: counts 300,214,136,43,27,19,3 all pass", f"{counts}, all pass={allpass}, p(1500)={p[1500]}", list(counts.values()) == [300, 214, 136, 43, 27, 19, 3] and allpass)

print()
bad = [c for c, t in results if t != "CONFIRMED"]
print(f"TOTAL {len(results)} checks; CONFIRMED {len(results)-len(bad)}; DOES-NOT-YET-MATCH {len(bad)} {bad}")
