from fractions import Fraction as F
from math import factorial
def euler_row(n):
    A = {(1, 0): 1}
    for m in range(2, n+1):
        for j in range(m):
            A[(m, j)] = (j+1)*A.get((m-1, j), 0) + (m-j)*A.get((m-1, j-1), 0)
    return [A[(n, j)] for j in range(n)]
def dist(n, M, w0=1, div=None):
    # digit weights: digit 0 has weight w0, others 1; returns dict sum->weight, total
    base = [w0] + [1]*(M-1)
    W = [1]
    for _ in range(n):
        new = [0]*(len(W)+M-1)
        for s, c in enumerate(W):
            for d, w in enumerate(base): new[s+d] += c*w
        W = new
    return W, sum(base)**n
def P(n, M, w0=1, D=None):
    W, tot = dist(n, M, w0)
    D = D or M
    Pm = [[F(0)]*n for _ in range(n)]
    for i in range(n):
        for s, c in enumerate(W):
            Pm[i][(i+s)//D] += F(c, tot)
    return Pm
def stationary(pi, Pm):
    n = len(pi)
    return all(sum(pi[i]*Pm[i][j] for i in range(n)) == pi[j] for j in range(n))
bad1 = []; bad2 = []
for n in range(3, 6):
    pi = [F(a, factorial(n)) for a in euler_row(n)]
    for M in range(2, 6):
        if stationary(pi, P(n, M, w0=2)): bad1.append((n, M))
        if stationary(pi, P(n, M, D=M+1)): bad2.append((n, M))
        assert stationary(pi, P(n, M))
print('doubled digit 0 stays stationary at:', bad1)
print('floor/(M+1) stays stationary at:', bad2)
