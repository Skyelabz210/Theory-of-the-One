"""Closed forms for the theta halves (exact ints):
  P0(q) := sum_k Psi0(2k+1) q^k  ==?  -E(q) * rho(q)
  P1(q) := sum_k Psi1(2k)   q^k  ==?   E(q) / rho(q)
  E = J2^3 J3^2 J5 / (J1^4 J6),  rho(q) = (q, q^4; q^5)_inf / (q^2, q^3; q^5)_inf   (Rogers-Ramanujan: H(q)/G(q))
"""
import sys; sys.path.insert(0, '.')
K = int(sys.argv[1])
def prod_series(fac, n):
    """fac: list of (step, residue, power): prod over m>0, m == residue (mod step) of (1 - q^m)^power."""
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
def J(d, p): return (d, 0, p)          # (q^d; q^d)^p
n = K + 1
E = prod_series([J(2, 3), J(3, 2), J(5, 1), J(1, -4), J(6, -1)], n)
rho = prod_series([(5, 1, 1), (5, 4, 1), (5, 2, -1), (5, 3, -1)], n)
irho = prod_series([(5, 1, -1), (5, 4, -1), (5, 2, 1), (5, 3, 1)], n)
def mul(a, b):
    o = [0]*n
    for i, x in enumerate(a):
        if x:
            for j in range(n - i):
                if b[j]: o[i+j] += x*b[j]
    return o
P0c = [-x for x in mul(E, rho)]; P1c = mul(E, irho)
# partner halves straight from the cone (exact), Psi = N / theta4
T = 2*K + 2
def cone_partner(which):
    S = [0]*(T+1); m = 1 if which == 0 else 0
    while True:
        js = range(-m, m) if which == 0 else range(-m, m+1)
        base = m*(5*m-1)//2 if which == 0 else m*(5*m+3)//2
        sh = m if which == 0 else 2*m+1
        if min(base - j*(3*j+1)//2 for j in js) > T: break
        sn = 1 if m % 2 == 0 else -1
        for j in js:
            e = base - j*(3*j+1)//2
            if e <= T: S[e] += sn
            if e + sh <= T: S[e+sh] += (-sn if which == 0 else sn)
        m += 1
    return S
th3 = [0]*(T+1); th3[0] = 1; k = 1
while k*k <= T: th3[k*k] += 2; k += 1
# 1/theta4 exactly: theta4 = sum (-1)^k q^{k^2}; invert
th4 = [0]*(T+1); th4[0] = 1; k = 1
while k*k <= T: th4[k*k] += 2*(-1)**k; k += 1
inv = [0]*(T+1); inv[0] = 1
for i in range(1, T+1): inv[i] = -sum(th4[j]*inv[i-j] for j in range(1, i+1) if th4[j])
def mulT(a, b):
    o = [0]*(T+1)
    for i, x in enumerate(a):
        if x:
            for j in range(T+1-i):
                if b[j]: o[i+j] += x*b[j]
    return o
Psi0 = mulT(cone_partner(0), inv); Psi1 = mulT(cone_partner(1), inv)
ok0 = all(Psi0[2*k+1] == P0c[k] for k in range(K+1)); ok1 = all(Psi1[2*k] == P1c[k] for k in range(K+1))
out = f"K={K}: sum Psi0(2k+1) q^k == -E*rho exactly: {ok0};  sum Psi1(2k) q^k == E/rho exactly: {ok1}"
print(out); open(f"closed_forms_K{K}.txt", "w").write(out + "\n")
