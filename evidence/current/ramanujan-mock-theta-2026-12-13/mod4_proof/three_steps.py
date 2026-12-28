"""The three steps of the mod 4 law, checked for every m up to N, for psi0 (M = 60m-1) and psi1 (M = 60m+11).
Integers only (numpy int64 arrays as exact integer storage).

Andrews' cone: psi0: n >= 1, -n <= j <= n-1, exponents Q = n(5n-1)/2 - j(3j+1)/2 and Q + n (branch 0, 1)
               psi1: n >= 0, -n <= j <= n,   exponents Q = n(5n+3)/2 - j(3j+1)/2 and Q + 2n+1
  S_j   = sum (-1)^j  (q^Q - q^(Q+shift))     (Andrews' sign: theta4*psi0 = -S_j, theta4*psi1 = S_j)
  S_n   = psi0: sum (-1)^n (q^Q - q^(Q+n));  psi1: sum (-1)^n (q^Q + q^(Q+2n+1))   (the partner)
  D     = number of cone terms at m (all signs dropped) = T(M)/2, T = ideal count in Z[sqrt 15]
  D_eq  = psi0: number of cone terms at m with j == n (mod 2);
          psi1 (D_sel): number with (branch 0 and j != n mod 2) or (branch 1 and j == n mod 2),
          i.e. in both cases the terms where Andrews' sign and the partner's sign differ by 2 mod 4
  Psi   = S_n / theta4 (mod 4: theta3 * S_n)
Step 1 (proved, elementary):  c(psi0;m) == -Psi(m) ... see REPORT for the signs; checked here.
Step 2 (measured):            Psi(m) == +-H(M) (mod 4), H = Hurwitz class number.
Step 3 (measured; proof sketch in REPORT): D_eq(m) == G(M) (mod 2) whenever c(m) is even, and
   W = 2 D_eq - D satisfies |W| = (1/2) prod_{p split, eps(p)=+1} (e_p+1) * prod_{other p} [e_p even].
"""
import sys
from fractions import Fraction
import numpy as np
import cypari2; pari = cypari2.Pari()
N = int(sys.argv[1])
def cone(which):
    Sj = np.zeros(N+1, np.int64); Sn = np.zeros(N+1, np.int64); D = np.zeros(N+1, np.int64); Deq = np.zeros(N+1, np.int64)
    n = 1 if which == 0 else 0
    while True:
        if which == 0: js = np.arange(-n, n, dtype=np.int64); base = n*(5*n-1)//2; sh = n
        else: js = np.arange(-n, n+1, dtype=np.int64); base = n*(5*n+3)//2; sh = 2*n+1
        e = base - js*(3*js+1)//2
        if e.min() > N: break
        sj = np.where(js % 2 == 0, 1, -1); sn = 1 if n % 2 == 0 else -1; eq = ((js - n) % 2 == 0).astype(np.int64)
        for ee, br in ((e, 1), (e + sh, -1)):
            ok = ee <= N
            np.add.at(Sj, ee[ok], br*sj[ok])
            # partner sign: psi0 -> (-1)^n (1 - q^n);  psi1 -> (-1)^n (1 + q^(2n+1))
            np.add.at(Sn, ee[ok], (br if which == 0 else 1)*sn)
            np.add.at(D, ee[ok], 1)
            # selected terms: where the Andrews sign and the partner sign differ (psi1) / agree (psi0, then flipped below)
            if which == 0: sel = eq
            else: sel = (1 - eq) if br == 1 else eq
            np.add.at(Deq, ee[ok], sel[ok])
        n += 1
    return Sj, Sn, D, Deq
def th3(s):
    t = s.copy(); k = 1
    while k*k <= N: t[k*k:] += 2*s[:N+1-k*k]; k += 1
    return t
def leg(a, p):
    r = pow(a % p, (p-1)//2, p); return -1 if r == p-1 else r
def eps(p): return -1 if (leg(3,p) == -1 and leg(5,p) == -1) else 1
lines = []
for which, B, m0, name, sgn in ((0, -1, 1, 'psi0', -1), (1, 11, 0, 'psi1', 1)):
    Dsel_name = 'D_eq' if which == 0 else 'D_sel'
    Sj, Sn, D, Deq = cone(which)
    c = (sgn*th3(Sj)) % 4; Psi = th3(Sn) % 4
    Dsel = Deq
    bad1 = []; bad2p = []; bad2m = []; bad3 = []; badW = []; nev = 0
    for m in range(m0, N+1):
        M = 60*m + B
        # step 1: c == sgn*Psi + 2*Deq (mod 4)   [identity form found below, then checked]
        if (int(c[m]) - (int(Psi[m]) + 2*int(Dsel[m]))) % 4: bad1.append(m)
        H = Fraction(str(pari.qfbhclassno(M))); H = int(H)
        if (int(Psi[m]) - H) % 4: bad2p.append(m)
        if (int(Psi[m]) + H) % 4: bad2m.append(m)
        f = pari.factor(M); fl = [(int(f[0][i]), int(f[1][i])) for i in range(len(f[0]))]
        prod = 1
        for p, e in fl:
            if int(pari.kronecker(60, p)) == 1 and eps(p) == 1: prod *= (e+1)
            elif e % 2: prod = 0
        W = 2*int(Dsel[m]) - int(D[m])
        if 2*abs(W) != prod: badW.append(m)
        if c[m] % 2 == 0:
            nev += 1
            op = [(p, e) for p, e in fl if e % 2]
            G = 1 if (len(op) == 2 and all(e % 4 == 1 and eps(p) == -1 for p, e in op)) else 0
            if (int(Dsel[m]) - G) % 2: bad3.append(m)
    lines.append(f"{name} m={m0}..{N}: step1 c == Psi + 2*{Dsel_name} mod 4 misses {bad1[:5]} | "
                 f"step2 Psi == +H misses {len(bad2p)}, Psi == -H misses {len(bad2m)} (first {bad2p[:3]} / {bad2m[:3]}) | "
                 f"step3 {Dsel_name} == G mod 2 on {nev} even c: misses {bad3[:5]}; |W| formula misses {badW[:5]}")
    print(lines[-1]); sys.stdout.flush()
open(f"three_steps_N{N}.txt", "w").write("\n".join(lines) + "\n")
