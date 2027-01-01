from math import gcd, lcm, prod
M = 30030
S = (260, 365, 584, 819, 242)
B = S + (1332,)
print("M*A_ADJ", M*(M+1), "P1/2", M*(M+1)//2)
for cfg in (S, B):
    print("cfg", cfg)
    for a in cfg:
        d = gcd(M, a)
        locks = [d] + [gcd(a, b) for b in cfg if b != a] + [gcd(a, 30029)]
        L = lcm(*locks)
        print(" ", a, "d", d, "a/d", a // d, "pair gcds", {b: gcd(a, b) for b in cfg if b != a}, "gcd(a,30029)", gcd(a, 30029), "L_j", L, "A/L", a // L, "T05-caught", a - a // L, "T03f-only", a // L - 1)
print("R sisters only", lcm(*[a // gcd(M, a) for a in S]), "L", M * lcm(*[a // gcd(M, a) for a in S]))
print("30029 prime?", all(30029 % p for p in range(2, 174)))
print("30031 =", [p for p in range(2, 200) if 30031 % p == 0])
# faults
sig = {}
for p in (2,3,5,7,11,13):
    sig[p] = [a for a in B if gcd(M, a) % p == 0]
print("signatures", sig)
print("per-sister caught per address", {a: sum(p-1 for p in (2,3,5,7,11,13) if gcd(M,a) % p == 0) for a in B+(4,17,121,484)})
print("549120+952380 =", 549120 + 952380, "= 30030*", (549120 + 952380) / 30030 if False else (549120+952380)//30030, (549120+952380) % 30030)
def fac(n):
    out = {}; q = 2
    while q * q <= n:
        while n % q == 0:
            out[q] = out.get(q, 0) + 1; n //= q
        q += 1
    if n > 1: out[n] = out.get(n, 0) + 1
    return out
print("549120", fac(549120), "952380", fac(952380), "1501500", fac(1501500), "67995", fac(67995), "26461631", fac(26461631), "26461631-67995", 26461631-67995)
sig_prod = 11**6 * 13 * 17 * 19
print("Sigma", sig_prod, "11^6", 11**6, "13*17*19", 13*17*19, "gcd(M,Sigma)", gcd(M, sig_prod), "lcm(M,Sigma)", lcm(M, sig_prod))
P1 = M*(M+1)
print("P1", P1, "gcd(Sigma,P1)", gcd(sig_prod, P1), "t0", sig_prod // gcd(sig_prod, P1), "lcm(P1,Sigma)", lcm(P1, sig_prod), fac(P1))
for tup in ((11**6, 13, 17, 19), (11, 13, 17, 19), (11**6, 13), (17, 19), (11**6,)):
    s = prod(tup); print(tup, "prod", s, "t0", s // gcd(s, P1))
print("K window", -(M//2), M//2, "lift pos", (M//2 + 0) , "x", 15015*M, "neg", -15014*M - 1, "alias pos", 15016*M, "alias neg", -15015*M - 1)
print("lift2 pos", (P1//2)*P1, "P2", P1*(P1+1))
print("toy", 30*31, 930*(3+5+9+11), 930*4)
print("x=P1 mod 23", P1 % 23, "mod17", P1 % 17, "mod 19", P1 % 19, "mod 37", P1 % 37)
