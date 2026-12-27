import sys; sys.path.insert(0, '.')
from lseries import *
T = 120
# H-M (4.1): A(q) = -m(q, q^4, q^2); A(q) = sum q^(n+1) (-q^2;q^2)_n / (q;q^2)_{n+1}
A = -mfun(1, 1, 4, 1, 2, T)
print("A via m:", A.intlist(0, 25))
# Eulerian A
def eul_A(T):
    tot = [0]*(T+1)
    n = 0
    while n+1 <= T:
        t = [0]*(T+1); t[n+1] = 1
        for i in range(1, n+1):
            for e in range(T, 2*i-1, -1): t[e] += t[e-2*i]
        for i in range(0, n+1):
            k = 2*i+1
            for e in range(k, T+1): t[e] += t[e-k]
        tot = [x+y for x, y in zip(tot, t)]; n += 1
    return tot
print("A Euler :", eul_A(25))
