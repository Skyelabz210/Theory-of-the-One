def prod_series(fac, n):
    s = [0]*n; s[0] = 1
    for step, res, pw in fac:
        m = res if res > 0 else step
        while m < n:
            for _ in range(abs(pw)):
                if pw > 0:
                    for i in range(n-1, m-1, -1): s[i] -= s[i-m]
                else:
                    for i in range(m, n): s[i] += s[i-m]
            m += step
    return s
def J(d, p): return (d, 0, p)
def Rfac(d, p): return [(5*d, d, p), (5*d, 4*d, p), (5*d, 2*d, -p), (5*d, 3*d, -p)]
def mul(a, b, n):
    o = [0]*n
    for i, x in enumerate(a[:n]):
        if x:
            for j in range(n - i):
                if b[j]: o[i+j] += x*b[j]
    return o
