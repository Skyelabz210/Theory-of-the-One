from math import gcd, lcm
M = 30030; A = 30031
SA = (260, 365, 584, 819, 242); SB = SA + (1332,)
W = 3 * 30030 + 35
print("W counts: W0..W2", 3 * 30030, "W3", 35, "total", W)
for nm, S in (("A", SA), ("B", SB)):
    t = sum(a - 1 for a in S)
    print(nm, "sum(a-1)", t, "x90090", 90090 * t, "x596", 596 * t, "x30030", 30030 * t, "pm1 on 90090:", 90090 * len(S) * 2)
    P = sum(a - a // gcd(M, a) for a in S)
    print(" per-address P", P, "x30030", P * 30030, "x596", P * 596, "x90090", P * 90090)
    Q = sum(a // gcd(M, a) - a // lcm(gcd(M, a), *[gcd(a, b) for b in S if b != a]) for a in S)
    N = sum(a // lcm(gcd(M, a), *[gcd(a, b) for b in S if b != a]) - 1 for a in S)
    print(" Q", Q, "x30030", Q * 30030, "x596", Q * 596, "x90090", Q * 90090, " N", N, "x30030", N * 30030, "x596", N * 596, "x90090", N * 90090)
    pairs = len(S) * (len(S) - 1) // 2
    print(" sister locks per state", len(S) + pairs, "+ lane locks 6 =", len(S) + pairs + 6, "readings", 6 + 3 + len(S))
print("joint periods", [lcm(M, a) for a in (260, 584, 242, 1332)], sum(lcm(M, a) for a in (260, 584, 242)), sum(lcm(M, a) for a in (260, 584, 242, 1332)))
print("odd joint", lcm(M, 365), lcm(M, 819))
print("faults per sister alone (caught = 30030 * sum_{p|d}(p-1))")
for a in (260, 365, 584, 819, 242, 1332, 11, 121, 30031, 30029):
    d = gcd(M, a)
    print(" ", a, "d", d, [p for p in (2,3,5,7,11,13) if d % p == 0], 30030 * sum(p - 1 for p in (2,3,5,7,11,13) if d % p == 0))
print("W1 last", -450870420 + 30029 * 30029, "W2 last", -2 * 10**9 + 133333 * 30029)
print("pairs: M x a", {a: (M * a, lcm(M, a), M * a - lcm(M, a)) for a in (242, 260, 365, 584, 819)})
print("sister pairs inauthentic A:", {(a, b): a * b - lcm(a, b) for i, a in enumerate(SA) for b in SA[i+1:] if gcd(a, b) > 1})
print("77x143", 77 * 143, lcm(77, 143), 77 * 143 - lcm(77, 143))
print("toy", 30 * 31, 30 * 31 * 28, 30 * 31 * 4)
print("sigma", 11**6 * 13 * 17 * 19, "scaled", 121 * 13 * 17 * 19, "scaled mutant 121 143 17 19 lcm", lcm(121, 143, 17, 19), 121 * 143 * 17 * 19)
print("squares mod 11", sorted({x * x % 11 for x in range(11)}))
print("H1 count", sum(1 for x in range(22) if (x % 2) + 2 * (x % 11) == x))
print("nonzero delta classes for 242:", sum(1 for d in range(1, 242) if d % 22), sum(1 for d in range(1, 242) if d % 22 == 0))
print("period 11^6 vs M", lcm(M, 11**6 * 4199))
print("x//2730 check", 30029 // 2730, 2730 * 11)
