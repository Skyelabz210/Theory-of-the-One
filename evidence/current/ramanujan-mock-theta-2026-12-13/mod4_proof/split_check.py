"""Measured split of the law into a class number part and a Z[sqrt 15] part.
For M = 60m-1 (psi0) and M = 60m+11 (psi1), and every m up to N:
  (a) c(m) == H(M) (mod 2), H = Hurwitz class number (PARI qfbhclassno, exact rational)
  (b) when c(m) is even:  c(m) == H(M) + 2 G(M) (mod 4), where
      G(M) = 1 iff M = p1^(4a+1) p2^(4b+1) t^2, (t, p1p2) = 1, with (3/p_i) = (5/p_i) = -1 for both,
             i.e. both p_i split in Q(sqrt 15) with prime ideals outside the principal class.
Integers only (H(M) is an integer here since M is not 3 times a square... checked)."""
import sys
from fractions import Fraction
import cypari2; pari = cypari2.Pari()
from fast_mod4 import c_mod4
N = int(sys.argv[1])
def leg(a, p):
    r = pow(a % p, (p - 1) // 2, p); return -1 if r == p - 1 else r
def G(M):
    f = pari.factor(M); op = [(int(f[0][i]), int(f[1][i])) for i in range(len(f[0])) if int(f[1][i]) % 2]
    if len(op) == 2 and all(e % 4 == 1 for _, e in op) and all(leg(3, p) == -1 and leg(5, p) == -1 for p, _ in op): return 1
    return 0
lines = []
for which, B, m0, name in ((0, -1, 1, 'psi0'), (1, 11, 0, 'psi1')):
    c = c_mod4(N, which); bad_a = []; bad_b = []; ev = 0; g1 = 0
    for m in range(m0, N + 1):
        M = 60 * m + B; H = Fraction(str(pari.qfbhclassno(M))); assert H.denominator == 1; H = int(H)
        if (int(c[m]) - H) % 2: bad_a.append(m); continue
        if c[m] % 2 == 0:
            ev += 1; g = G(M); g1 += g
            if (int(c[m]) - H - 2 * g) % 4: bad_b.append(m)
    lines.append(f"{name} m={m0}..{N}: (a) parity c == H(M): misses {bad_a[:5]}; (b) even c: {ev} cases, c == H + 2G mod 4 misses {bad_b[:5]}; G=1 in {g1} cases")
    print(lines[-1]); sys.stdout.flush()
open(f"split_check_N{N}.txt", "w").write("\n".join(lines) + "\n")
