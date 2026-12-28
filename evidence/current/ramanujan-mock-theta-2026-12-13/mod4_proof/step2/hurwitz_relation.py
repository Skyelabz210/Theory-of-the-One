"""Step 2 as a class number relation. Psi = N / theta4 with N the (-1)^n cone sum, so
   Psi(m) == H(M) (mod 4) for all m   <=>   sum_k (-1)^k H(M - 60 k^2) == N(m) (mod 4) for all m
(theta4 * Psi = N, and theta4 has integer coefficients with constant term 1).
Here we compute the left side exactly (rationals) and compare with N and with other cone quantities."""
import sys
from fractions import Fraction
import cypari2; pari = cypari2.Pari()
L = int(sys.argv[1]) if len(sys.argv) > 1 else 400
def H(n): return Fraction(str(pari.qfbhclassno(n))) if n > 0 else (Fraction(-1, 12) if n == 0 else Fraction(0))
def cone(which, N):
    S = [0]*(N+1); D = [0]*(N+1); n = 1 if which == 0 else 0
    while True:
        js = range(-n, n) if which == 0 else range(-n, n+1)
        base = n*(5*n-1)//2 if which == 0 else n*(5*n+3)//2
        sh = n if which == 0 else 2*n+1
        if min(base - j*(3*j+1)//2 for j in js) > N: break
        sn = 1 if n % 2 == 0 else -1
        for j in js:
            e = base - j*(3*j+1)//2
            for ee, s in ((e, sn), (e+sh, (-sn if which == 0 else sn))):
                if ee <= N: S[ee] += s; D[ee] += 1
        n += 1
    return S, D
for which, B, m0 in ((0, -1, 1), (1, 11, 0)):
    Ncone, D = cone(which, L)
    rows = []; bad = 0
    for m in range(m0, L+1):
        M = 60*m + B
        tw = sum((-1)**abs(k) * H(M - 60*k*k) for k in range(-200, 201) if M - 60*k*k >= 0)
        un = sum(H(M - 60*k*k) for k in range(-200, 201) if M - 60*k*k >= 0)
        R = tw - Ncone[m]
        if R.denominator != 1 or R % 4: bad += 1
        rows.append((m, M, tw, Ncone[m], R, un, D[m]))
    print(f"{'psi0' if which == 0 else 'psi1'}: sum_k (-1)^k H(M-60k^2) - N(m) not 0 mod 4 on {bad} of {L+1-m0}")
    for r in rows[:30]: print("  m=%d M=%d twisted=%s N=%d diff=%s untwisted=%s D=%d" % (r[0], r[1], r[2], r[3], r[4], r[5], r[6]))
