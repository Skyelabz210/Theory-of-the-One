"""Exact check of the step behind 125 | p(125n+74), p(125n+99), p(125n+124):
  (i)  p(25n+24) = 25*63*[q^n] E5^6/E1^7 (mod 125)        (the first term of the p(25n+24) identity)
  (ii) E5^6/E1^7 = E5^4 * E1^3 (mod 5)                     (E1^5 = E5 mod 5)
  (iii) E1^3 = sum (-1)^k (2k+1) q^{k(k+1)/2} (Jacobi): exponents = 0,1,3 (mod 5), and the exponents = 3 (mod 5) come
       only from k = 2 (mod 5), where 2k+1 = 0 (mod 5). So [q^n] E5^4 E1^3 = 0 (mod 5) for n = 2,3,4 (mod 5).
  Integers only."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lanewise_native import partitions, euler_E, series_mul, series_inv
ROOT = sys.argv[1]; N = 470
p = partitions(25 * N + 25, 0)
E1 = euler_E(N, 0); E5 = [0] * N
for i, v in enumerate(euler_E(N // 5 + 1, 0)):
    if 5 * i < N: E5[5 * i] = v
def pw(a, k):
    r = [1] + [0] * (N - 1)
    for _ in range(k): r = series_mul(r, a, N, 0)
    return r
F = series_mul(pw(E5, 6), series_inv(pw(E1, 7), N, 0), N, 0)
G = series_mul(pw(E5, 4), pw(E1, 3), N, 0)
i_ok = all((p[25 * n + 24] - 25 * 63 * F[n]) % 125 == 0 for n in range(N))
ii_ok = all((F[n] - G[n]) % 5 == 0 for n in range(N))
iii_ok = all(G[n] % 5 == 0 for n in range(N) if n % 5 in (2, 3, 4))
J = [0] * N; k = 0
while k * (k + 1) // 2 < N:
    J[k * (k + 1) // 2] += (-1) ** k * (2 * k + 1) if True else 0; k += 1
jac_ok = J == pw(E1, 3)
out = dict(n_range=f"n < {N}", step_i=i_ok, step_ii=ii_ok, step_iii=iii_ok, jacobi_cube=jac_ok)
json.dump(out, open(os.path.join(ROOT, "outputs", "followup_125_proof_check.json"), "w"), indent=1); print(out)
