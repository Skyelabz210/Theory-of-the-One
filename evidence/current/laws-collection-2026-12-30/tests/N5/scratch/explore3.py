# formula-derived predictions only (no data sweeps)
from math import gcd, lcm, prod
M = 30030; S6 = (2,3,5,7,11,13)
def classify(sis):
    out = {}
    for a in sis:
        d = gcd(M, a)
        L = lcm(d, *[gcd(a, b) for b in sis if b != a])
        P = a - a // d; Q = a // d - a // L; N = a // L - 1
        out[a] = (d, L, P, Q, N)
    return out
for name, sis in (("A", (260,365,584,819,242)), ("B", (260,365,584,819,242,1332))):
    c = classify(sis)
    print(name, c)
    P = sum(v[2] for v in c.values()); Q = sum(v[3] for v in c.values()); N = sum(v[4] for v in c.values())
    print(" per X: P", P, "Q", Q, "N", N, "total", P+Q+N, "sum(a-1)", sum(a-1 for a in sis))
    print(" x30030: P", P*M, "Q", Q*M, "N", N*M, "total", (P+Q+N)*M)
    # pairwise gcds
    pg = {}
    for i in range(len(sis)):
        for j in range(i+1, len(sis)):
            g = gcd(sis[i], sis[j]); pg[(sis[i], sis[j])] = g
    print(" nontrivial pairs", {k: v for k, v in pg.items() if v > 1}, "count", sum(1 for v in pg.values() if v > 1), "of", len(pg), "values", sorted(set(v for v in pg.values() if v > 1)))
    print(" lock checks per state: lanes 6, primary-sister", len(sis), "pairs", len(pg), "total", 6+len(sis)+len(pg), "x30030 =", (6+len(sis)+len(pg))*M)
U = M * sum(p-1 for p in S6)
print("fault universe", U, "per lane", [M*(p-1) for p in S6])
def guarded(sis): return {p for a in sis for p in S6 if gcd(M, a) % p == 0}
def lockcount(sis):
    g = guarded(sis)
    caught = sum(M*(p-1) for p in S6 if p in g); return caught, U - caught, sorted(set(S6) - g)
for name, sis in (("A", (260,365,584,819,242)), ("B", (260,365,584,819,242,1332)), ("A-242", (260,365,584,819)), ("A-819", (260,365,584,242)), ("{242}", (242,)), ("{121}", (121,)), ("{11}", (11,))):
    print(name, lockcount(sis))
print("lane signatures (B):", {p: [a for a in (260,365,584,819,242,1332) if gcd(M, a) % p == 0] for p in S6})
Sig = 11**6 * 13 * 17 * 19
print("11^6", 11**6, "13*17*19", 13*17*19, "Sigma", Sig, "11^6*4199", 1771561*4199, "gcd(M,Sig)", gcd(M, Sig), "lcm(M,Sig)", lcm(M, Sig), "210*Sig", 210*Sig)
A = M + 1; MA = M * A
print("M*A", MA, "Sigma/143", Sig // 143, "lcm(M,A,Sig)", lcm(M, A, Sig), "MA*(Sig/143)", MA * (Sig // 143), "lcm(161051,17,19)", lcm(11**5, 17, 19))
print("MA mod 11^6", MA % 11**6, "MA mod 17", MA % 17, "MA mod 19", MA % 19, "Sig mod M", Sig % M, "Sig mod A", Sig % A)
print("toy", 30*31, 30*31*(3+5+9+11), 30*31*4)
print("lift", 15015*M, -15014*M - 1, "P1", MA, "P1//2", MA//2, "second lift x", (MA//2)*MA, "P2", MA*(MA+1))
print("S2 sizes", lcm(M, 242), lcm(M,260), lcm(M,365), lcm(M,584), lcm(M,819), lcm(M,1332))
print("11^5", 11**5, "gcd(Sig, M*A)", gcd(Sig, MA))
print("T30 check: 750750 =", M*25, "1051050 =", M*35, "T32 total", 549120+952380, (549120+952380)/M if False else (549120+952380)//M, (549120+952380) % M, "2*750750", 2*750750)
print("4290*128", 4290*128, "4290*222", 4290*222, "M//7", M//7)
print("is 30029 prime", all(30029 % q for q in range(2, 174)), "30031", [q for q in range(2, 200) if 30031 % q == 0])
