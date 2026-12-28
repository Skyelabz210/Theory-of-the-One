"""Exact truncated q-series engine. Integers and Fractions only (no floating point)."""
from fractions import Fraction

def zero(N): return [0]*N

def mul(a, b, N):
    r = [0]*N
    for i, x in enumerate(a[:N]):
        if x:
            lim = N - i
            for j, y in enumerate(b[:lim]):
                if y: r[i+j] += x*y
    return r

def inv(a, N):
    """1/a for a[0] = +-1 (integer) or any Fraction-friendly a[0]."""
    a0 = a[0]
    r = [0]*N
    if a0 in (1, -1):
        r[0] = a0
        for n in range(1, N):
            s = 0
            for k in range(1, min(n, len(a)-1)+1):
                if a[k]: s += a[k]*r[n-k]
            r[n] = -s*a0
    else:
        r[0] = Fraction(1, 1)/a0
        for n in range(1, N):
            s = 0
            for k in range(1, min(n, len(a)-1)+1):
                if a[k]: s += a[k]*r[n-k]
            r[n] = -s/a0
    return r

def pw(a, e, N):
    if e < 0: a, e = inv(a, N), -e
    r = [1] + [0]*(N-1); b = a[:N] + [0]*(N-len(a))
    while e:
        if e & 1: r = mul(r, b, N)
        e >>= 1
        if e: b = mul(b, b, N)
    return r

def euler(N, m=1, sign=1):
    """prod_{n>=1} (1 - (sign*q)^{m n}) to O(q^N): sign=-1 gives prod(1-(-q)^{mn})."""
    r = [0]*N
    k = 0
    while True:
        done = True
        for kk in ([k] if k == 0 else [k, -k]):
            e = kk*(3*kk-1)//2
            if m*e < N:
                done = False
                c = -1 if kk % 2 else 1
                if sign == -1 and (m*e) % 2: c = -c
                r[m*e] += c
        if done and k > 0: break
        k += 1
    return r

def theta(N):
    r = [0]*N; n = 0
    while n*n < N:
        r[n*n] += 1 if n == 0 else 2; n += 1
    return r

def shift(a, k, N):  # q^k * a
    return ([0]*k + a)[:N]

def basis(N):
    """A = f^4(-q)/f^2(q^2), t = q f^24(q^2)/f^24(-q), with f(-q) = prod(1-(-q)^n) as in the paper."""
    fmq = euler(N, 1, -1)      # prod (1-(-q)^n)
    fq2 = euler(N, 2, 1)       # prod (1-q^{2n})
    A = mul(pw(fmq, 4, N), pw(fq2, -2, N), N)
    t = shift(mul(pw(fq2, 24, N), pw(fmq, -24, N), N), 1, N)
    return A, t

def tpowers(t, J, N):
    P = [[1]+[0]*(N-1)]
    for j in range(1, J+1): P.append(mul(P[-1], t, N))
    return P

def in_t(F, TP, J):
    """coefficients c_0..c_J with F = sum c_j t^j + O(q^{J+1}); TP = tpowers(t,J,N), t = q + O(q^2)."""
    F = list(F); c = []
    for j in range(J+1):
        cj = F[j]; c.append(cj)
        if cj:
            Tj = TP[j]
            for n in range(j, min(len(F), len(Tj))): F[n] -= cj*Tj[n]
    return c
