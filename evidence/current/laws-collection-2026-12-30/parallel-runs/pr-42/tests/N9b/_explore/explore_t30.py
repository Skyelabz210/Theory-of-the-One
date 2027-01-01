# exploration only (disclosed in prereg): closed-form histogram of T30 faults and miss counts
from math import gcd
M = 30030; S6 = (2, 3, 5, 7, 11, 13)
H = {}
for p in S6:
    for c in range(1, p):
        for sg in (1, -1):
            H[sg*(M//p)*c] = (p, c, M - (M//p)*c)
print(len(H), sum(v[2] for v in H.values()))
def missed(A): return sum(v[2] for d, v in H.items() if d % A == 0)
zero = [A for A in range(1, 3001) if missed(A) == 0]
print('zero-miss A <= 100:', [A for A in zero if A <= 100])
print('smallest zero-miss A >= 2:', next(A for A in zero if A >= 2))
print('coprime A>=13 all zero in [13,3000]:', all(missed(A) == 0 for A in range(13, 3001) if gcd(A, M) == 1))
print('non-coprime A in [13,3000] with zero misses count:', len([A for A in zero if gcd(A, M) > 1 and A >= 13]), [A for A in zero if gcd(A, M) > 1][:12])
print('A=11:', missed(11), 'A=13:', missed(13), 'A=1:', missed(1), 'A=4 per lane:', [sum(v[2] for d, v in H.items() if d % 4 == 0 and v[0] == p) for p in S6])
