# The mod 4 law for psi0, psi1, F0, F1 (worked 2026-12-16 to 12-24)

Notation. psi0, psi1, F0, F1 are Ramanujan's fifth order functions (Eulerian forms in `../mock.py`).
For psi0, M = 60m - 1; for psi1, M = 60m + 11. H(M) is the Hurwitz class number. eps(p) = -1 when
(3/p) = (5/p) = -1 (p = 7, 17, 43, 53 mod 60), else +1.

The law (from the Dec 16 novelty run): c odd iff M = p^(4a+1) t^2; c = 2 mod 4 iff
M = p1^(4a+1) p2^(4b+1) t^2, (t, p1 p2) = 1, (p1/p2) = -eps(p2); c = 0 mod 4 otherwise.

## Result

The law is proved for psi0, psi1, F0 and F1 at every m (2026-12-24). It also holds on every m up to 10,000,000
for psi0 and psi1 (F0 and F1 are their even and odd indices), with no misses. It splits into three steps,
each proved:

    c(m)  ==  Psi(m) + 2 D_sel(m)          (mod 4)     Step 1: proved below
    Psi(m) ==  H(M)                          (mod 4)     Step 2: proved, M = 3 mod 8 (P6 vi-vii) and M = 7 mod 8
                                                            (P6 ix, U_5 of the sixth order phi_-), 2026-12-24
    D_sel(m) == G(M)                         (mod 2)     Step 3: proved (P4, P5), 2026-12-21

so c(m) == H(M) + 2 G(M) (mod 4). Here Psi is a new partner series built on Andrews' own cone
(sign (-1)^n in place of (-1)^j), D_sel counts the cone terms where the two signs differ, and
G(M) = 1 exactly when M = p1^(4a+1) p2^(4b+1) t^2 with both p_i split in Q(sqrt 15) and eps(p_i) = -1,
i.e. both prime ideals over p_i lie outside the principal class of Z[sqrt 15] (class number 2, the class
read by the genus character (5/.)). With the published mod 4 law for H (Chen-Garvan 2022, Thm 2.5,
from Hasse and Pizer), the three steps give the law exactly (derivation below).

What each ingredient of the law is (Claude's reading of Steps 1-3 and P3):
- the shape p^(4a+1) t^2 and p1^(4a+1) p2^(4b+1) t^2: the 2-part of the class number of Q(sqrt -M);
- (p1/p2): Redei's 4-rank of the class group of Q(sqrt -M);
- eps: which class of Z[sqrt 15] the primes over p fall in. eps(p) = -1 flips the Legendre condition.

## Proved identities

P0 (Andrews 1986, as quoted by Wang 2021 (5.10), (5.15); checked exactly here to q^3000, `check_hecke.py`):
  theta4(q) psi0(q) = -S0(q),  S0 = sum_{n>=1} sum_{j=-n}^{n-1} (-1)^j (1 - q^n) q^{n(5n-1)/2 - j(3j+1)/2}
  theta4(q) psi1(q) =  S1(q),  S1 = sum_{n>=0} sum_{j=-n}^{n}   (-1)^j (1 - q^{2n+1}) q^{n(5n+3)/2 - j(3j+1)/2}
  theta4 = 1 + 2 sum_{k>=1} (-1)^k q^{k^2} = (q;q)^2/(q^2;q^2).

P1 (1/theta4 == theta3 mod 4). theta4 = 1 + 2X, and (1 + 2X)(1 - 2X) = 1 - 4X^2, so
  1/theta4 == 1 - 2X == 1 + 2 sum_{k>=1} q^{k^2} = theta3 (mod 4).
  Hence c(psi0; m) == -(theta3 S0)(m), c(psi1; m) == (theta3 S1)(m) (mod 4). This is the exact generator
  `fast_mod4.py`, cross-checked against the Eulerian forms for every m <= 20,000 (`check_fast_vs_euler_out.txt`).

P2 (Step 1). Define the partner series on the same cone:
  Psi0 = (1/theta4) sum_{n>=1} sum_{j=-n}^{n-1} (-1)^n (1 - q^n)      q^{n(5n-1)/2 - j(3j+1)/2}
  Psi1 = (1/theta4) sum_{n>=0} sum_{j=-n}^{n}   (-1)^n (1 + q^{2n+1}) q^{n(5n+3)/2 - j(3j+1)/2}
  Term by term, Andrews' sign minus (for psi0, plus) the partner sign is 0 or +-2. Since theta3 == 1 (mod 2),
  2 theta3 Y == 2 Y (mod 4) for any integer series Y, so
    c(psi0; m) == Psi0(m) + 2 D_eq(m),   D_eq = #{cone terms at m with j == n (mod 2)}
    c(psi1; m) == Psi1(m) + 2 D_sel(m),  D_sel = #{branch q^Q with j != n} + #{branch q^(Q+2n+1) with j == n}
  (mod 4). Exact, elementary; it is the same move as Chen-Garvan Lemma 4.5 for the third order psi.

P3 (from the steps to the law). Assume Steps 2 and 3. Then c == H(M) + 2 G(M) (mod 4).
  - c odd iff H(M) odd iff M = p^(4a+1) t^2 (Chen-Garvan Thm 2.5(1); this also re-derives Wang's parity theorems).
  - In the shape M = p1^(4a+1) p2^(4b+1) t^2 the two primes have the same type: chi60, (5/.) and (12/.) are
    multiplicative, t^2 is 1 under each, and M = 59 or 11 mod 60 gives (5/M) = (12/M) = 1, so
    (5/p1) = (5/p2) and (12/p1) = (12/p2). So eps(p1) = eps(p2), and G = 1 iff eps(p2) = -1.
  - Chen-Garvan Thm 2.5(2): H == 2 (mod 4) iff that shape with (p1/p2) = -1 (symmetric, since M = 3 mod 4
    forces one p_i = 1 mod 4). So for eps = +1: c == 2 iff (p1/p2) = -1; for eps = -1: c == 2 iff (p1/p2) = +1.
    Both read (p1/p2) = -eps(p2). Outside the shape H == 0 and G = 0, so c == 0. That is the law.
  - F0, F1: c(F0; n) = c(psi0; 2n) and c(F1; n) = c(psi1; 2n+1) exactly (Wang Thm 5.5, from Lost Notebook
    Entries 3.4.4, 3.4.8), and 120n - 1, 120n + 71 are the M at those indices.

P4 (Step 3, the class-function half). For psi0 put u = 30n - 3 (branch q^Q) or 30n + 3 (branch q^(Q+n)),
  v = 6j + 1, so u^2 - 15 v^2 = 6M (Wang (5.12)). Wang's count shows these terms and their conjugates
  (u, -v) are one representative each of the classes of elements of norm 6M in Z[sqrt 15] under
  +-(4 + sqrt 15)^k, so D = T(M)/2 with T the ideal count (Wang Lemmas 2.3, 2.10).
  Reading n and j off u and v: j == n (mod 2) on a representative, and the matching condition on its
  conjugate, both say F(u, v) = 1 with
     F(u, v) = (12/v) * (-4/u) * lam(u),   lam(u) = +1 if u = 2 mod 5, -1 if u = 3 mod 5.
  F is a class function: under u + v sqrt15 -> (4 + sqrt 15)(u + v sqrt 15) = (4u + 15v) + (u + 4v) sqrt 15,
  lam flips (4u = -u mod 5), (-4/.) flips ((-4/(4u+15v)) = (-4/(-v)) = -(-4/v)), and
  (12/(u+4v)) = (-4/u)(-3/v) since 3 | u; the product is F again. F(-u, -v) = F(u, v) as well.
  So 2 D_eq = #{classes with F = +1} and W := 2 D_eq - D = (1/2) sum over classes of F.

P5 (Step 3, the product formula for W and D_sel == G; proved 2026-12-21). Exhaustive residue checks in step3/.
  Facts used. O = Z[sqrt 15] is the maximal order, class number 2, units +-(4 + sqrt 15)^k with
  N(4 + sqrt 15) = +1, and P2 P3 = (3 + sqrt 15). P2, P3 and P7 are non-principal (a^2 - 15 b^2 = +-2, +-3, +-7
  has no solution mod 5). Every alpha of norm 6M is (3 + sqrt 15) beta with N(beta) = -M, beta coprime to 30.
  By P4 (Wang's count) the classes of such alpha number T(M), the count of ideals of norm M, and
  class -> ideal (beta) is injective (two generators differ by a unit), so every ideal b of norm M is
  (beta) with N(beta) = -M, one class per ideal.
  Put g(beta) := F((3 + sqrt 15) beta); it depends on beta mod 60. G := (O/60O)^*, |G| = 960, N(G) = {1, 49}
  mod 60, S := {N = 1} (psi0's betas, N = -M = 1), S' := {N = 49} (psi1's betas). Exhaustive checks
  (step3/step3_proof.py, output step3_proof_out.txt; ray_character.py checks the F formula on both cones):
   (a) F equals the selection bit on every cone residue (u mod 60, v mod 12), psi0 and psi1, with
       lam(u) = +1 for u = 1, 2 mod 5 and -1 for u = 3, 4 mod 5 (psi0 meets u = 2, 3; psi1 meets u = 1, 4);
   (b) F is invariant under -1, 4 + sqrt 15 and conjugation on all 480 + 480 residues;
   (c) g is a homomorphism S -> {+-1} (230,400 pairs) and g(b0 s) = g(b0) g(s) for b0 in S', s in S;
   (d) h(pi) := g(conj(pi)/pi) = (N(pi)/5) for every pi in G;
   (e) g(7/(8 + sqrt 15)) = -1 = (7/5), where 8 + sqrt 15 (norm 49, not divisible by 7) generates P7^2.
  Proof of the formula. Extend g|S to a character chi of G (values roots of unity); chi(-1) = chi(eps) = 1 by (b).
  chi((beta)) := chi(beta) is then well defined on principal ideals prime to 30; extend it to all ideals prime
  to 30 (index 2). By (c), sum over classes of F = c * sum over ideals b of norm M of chi(b), |c| = 1 (c = 1 for
  psi0). That sum is multiplicative: inert p gives 1 or 0 ([e even]); split p = P P' gives
  sum_i chi(P)^i chi(P')^(e-i) with ratio r_p = chi(P')/chi(P). If P = (pi), r_p = h(pi) = (N(pi)/5) = (p/5)
  by (d) (N(pi) = +-p, (-1/5) = 1). If P is non-principal, P P7 = (pi) and r_p = h(pi)/r_7 = (7p/5)/(-1) = (p/5)
  by (d), (e). For split p, (3/p) = (5/p), so (p/5) = eps(p). Hence the local factor has modulus e_p + 1 when
  eps(p) = +1 and [e_p even] when eps(p) = -1, and
     |W| = (1/2) prod_{p split, eps(p)=+1} (e_p + 1) * prod_{p inert or eps(p)=-1} [e_p even].
  From |W| to D_sel == G (mod 2) on even c. Write T = A B I with A = prod over split eps=+1 of (e+1),
  B = same over split eps=-1, I = prod over inert [e even]; B' = prod over split eps=-1 of [e even]. Then
  D = T/2, W = +-A B' I/2, 2 D_sel = D + W, so D_sel = A I (B +- B')/4. c == D (mod 2), so c even means 4 | T.
   - I = 0: D_sel = 0, and G = 0 (an inert prime to an odd power is outside both shapes).
   - B' = 1 (every eps=-1 prime to an even power): B is odd, so 4 | A, D_sel = (A/4)(B +- 1) is even; G = 0.
   - B' = 0: D_sel = T/4, odd iff the 2-adic orders of the e_p + 1 add to 2. One prime with e = 3 mod 8 would give
     M = p^e t^2 == p^(-1) t^2 (mod 60), so p = 59 or 11 mod 60 and eps(p) = +1, against B' = 0. So exactly two
     primes carry e = 1 mod 4, every other exponent is even, one of them has eps = -1, and by P3 eps(p1) = eps(p2):
     that is G = 1. Conversely G = 1 puts us in this case with D_sel odd.
  So D_sel == G (mod 2) whenever c is even. The sign of W never enters.

P6 (Step 2, proved 2026-12-24; files in step2/). (i)-(vii) and (ix) are the proof; (viii) is the earlier n = 15 route.
  Proved. (i) The partner's cone is two Hickerson-Mortenson double sums:
     N0 = -q^2 f_{2,8,2}(q^5, q^6, q) - q f_{2,8,2}(q^8, q^3, q)
  (substitute r = n + j, s = n - j - 1; the cone is sg(r) = sg(s), r + s odd; split r, s by parity; exact check
  stageA.py). (ii) Their Theorem 0.4 (a = c = 2, b = 8, so b^2/a - c = 30) and j(q^6; q^2) = j(q^8; q^2) = 0,
  j(q^5; q^2) = q^-4 theta4, j(q^3; q^2) = -q^-1 theta4 give
     Psi0 = m(q^14, q^30, -1) - q^-2 m(q^4, q^30, -1) + Theta0 / theta4,
  Theta0 a theta quotient (their theta_{2,8,2} over Jbar_{0,30}^2). The theta4 that divides the cone cancels
  against the theta4 that j(x; q^2) produces. (iii) Both Appell-Lerch sums have only even powers of q, so the
  odd half of Psi0 (and the even half of Psi1, by the same steps) is a pure theta quotient. (iv) On that half
  M = 3 mod 8, and with Chen-Garvan (2.6), H(24n + 11) = [q^n] J3^3 J2^2 / J1^2 exactly, so the target is
  U_5 of an eta quotient of level 6: H(120k + 59) = [q^(5k+2)], H(120k + 11) = [q^(5k)].
  (v) psi1 the same way (stageA1.py, exact checks): N1 = f_{2,8,2}(q^2, q^3, q) + q f_{2,8,2}(q^4, q^5, q), and
  Theorem 0.4 with j(q^2; q^2) = j(q^4; q^2) = 0 gives
     Psi1 = q^-3 m(q^2, q^30, -1) - q^-1 m(q^8, q^30, -1) - (theta_{2,8,2}(q^2,q^3) + q theta_{2,8,2}(q^4,q^5)) / (Jbar_{0,30}^2 theta4).
  Both Appell-Lerch sums have only odd powers of q, so the even half of Psi1 is a pure theta quotient.
  (vi) Closed forms of the theta halves (2026-12-21, piece1_*.py). With E = J2^3 J3^2 J5 / (J1^4 J6) and
  rho = (q, q^4; q^5) / (q^2, q^3; q^5) (Rogers-Ramanujan H/G):
     sum_k Psi0(2k+1) q^k = -E(q) rho(q),    sum_k Psi1(2k) q^k = E(q) / rho(q).
  Proof: each side is Y(q) -+ Y(-q) for Y the theta part above; Y(q), Y(-q) and the target are written as
  124 + 124 (psi0) and 128 + 128 (psi1) generalized eta quotients (Robins); every ratio term/target is a
  modular function on Gamma1(960) (Robins' two conditions hold, weight 0, same q-offset). The difference f of
  sum - 1 has no poles in the upper half plane, so if f is not 0 its order at infinity is at most the sum over the
  other 2303 cusps of the deepest pole among the ratios: 51008 (psi0), 49728 (psi1). The q-expansions agree
  exactly through q^51020 and q^49730 (python-flint exact integers, piece1_flint_*.txt), so f = 0.
  (vii) Theta half congruence (sturm_theta_half.py): U_{5,2}(J3^3 J2^2/J1^2) == -E rho and
  U_{5,0}(J3^3 J2^2/J1^2) == E/rho (mod 4), proved: Ramanujan's 5-dissections of J1 and 1/J1 give U_5 exactly
  (85 terms each, dissect5.py); each term over E rho W (W = J1^4/J2^2 == 1 mod 4) is a modular function on
  Gamma1(60); times Delta it is a weight 12 cusp-form expression, == 0 (mod 4) through the Sturm bound 2304.
  With (iv) and (vi): Psi0(m) == H(60m - 1) for m odd and Psi1(m) == H(60m + 11) for m even (mod 4). PROVED.
  (viii) A half (M = 7 mod 8: psi0 m even, psi1 m odd), 2026-12-21, piece3_structure*.py. Chen-Garvan Lemma 3.1
  reduces it to G2 := sum_k [Psi0(2k) + (-1)^k N_A(15k)] q^(2k) == 0 (mod 4) and the psi1 analogue with
  -(-1)^k N_A(15k+9). Dissect the partner's Appell-Lerch sums with H-M Theorem 2.5 at n = 2 and A(-q) =
  -m(-q, q^4, q^2) at n = 15 (z' = -1; the formula checked exactly in hm35.py). U_15 keeps r = 0, 7, 10, 12
  (psi1: the four r with -2r^2 - r == 9 mod 15). The four surviving A-side families are m(-q^x, q^120, -1) with
  x = 58, 2, -22, -38 (psi1: 34, 26, -14, -46), the partner's are x = 58, -2, 38, -22 (psi1: 34, -26, 46, -14),
  and (2.2b) with z' = -1 matches them one to one with opposite signs: the Appell-Lerch parts cancel exactly
  (exact series check through q^80). So G2 = (theta part of the partner's dissection) + (even part of Y0)
  + U_15(theta part of A's dissection)(q^2), checked exactly through q^80, with no mock part left.
  Measured (stageB.py, stageB2.py, stageC.py, k <= 78 to 248; rerun 2026-12-21 after the series fix below):
  - G2 and its psi1 analogue are == 0 (mod 4) on every coefficient checked.
  - U_5(J3^3 J2^2/J1^2) == the closed forms (mod 4) on both theta halves (now proved, (vii)).
  The n = 15 route stops here: U_15 of A's theta part has no single closed form; (ix) proves the A half through
  U_5 of phi_- instead.
  (ix) A half, proved (2026-12-24, step2/piece3_*.py; the route through U_5 of the sixth order phi_-).
  Write N_A(n) for the coefficients of Chen-Garvan's A(q). Their Lemma 3.1, N_A(n) == (-1)^(n+1) H(8n - 1) (mod 4),
  turns the A half into (Z0, Z1 are names for this step only)
     Z0(q) := sum_k [Psi0(2k)   + (-1)^k N_A(15k)]     q^k == 0 (mod 4)   (psi0, m even, M = 120k - 1),
     Z1(q) := sum_k [Psi1(2k+1) - (-1)^k N_A(15k + 9)] q^k == 0 (mod 4)   (psi1, m odd,  M = 120k + 71).
  Exact pieces, each a published identity checked exactly here:
   - Chen-Garvan (3.11): U_3(A(-q)) = phi_-(q) - 4 E_CG, E_CG = q J1^2 J4^8 J6^2 / (J2^10 J3) (to q^305).
   - Hickerson-Mortenson (5.30): phi_- = -m(q, q^3, q) - P, P = q J6^6 / (J2^2 J3^3) (check_phim.py).
   - H-M Theorem 2.5 at n = 5, z' = -1, on m(q, q^3, q): U_{5,0} keeps r = 0, 3 and U_{5,3} keeps r = 1, 2. With
     (2.2b) the kept Appell-Lerch terms are -m(q^7, q^15, -1) + q^-1 m(q^2, q^15, -1) (psi0) and the negatives of
     q^-2 m(q, q^15, -1) - q^-1 m(q^4, q^15, -1) (psi1), which are exactly the partner's Appell-Lerch parts
     (P6 ii, v at q^(1/2)). They cancel: exact check to q^60 (psi0) and q^40 (psi1).
   - So Z0 = Ye - U_{5,0}[Theta_m + P] - 4 U_{5,0}[E_CG] and Z1 = Yo1 - U_{5,3}[Theta_m + P] - 4 U_{5,3}[E_CG]
     exactly, Theta_m the 5-term theta part of Theorem 2.5, Ye, Yo1 the even part of Y0 and the odd part of Y1.
   - H-M Theorem 0.3 (n = 1, p = 3: f_{2,8,2}(x, y, q) = f_{1,4,1}(x, y, q^2)) writes Y0 and Y1 as 18 theta
     quotients of level 180 each, equal to the 124- and 128-term Theorem 0.4 forms (to q^200 and q^150).
   - With (vi): Z0(q^2) = Y0(q) + q E(q^2) rho(q^2) - U_5[F(q^2)], q Z1(q^2) = Y1(q) - E(q^2)/rho(q^2) - U_5[q^-1 F(q^2)],
     F = Theta_m + P + 4 E_CG. These are 19 generalized eta quotients on the first side and 7 on the second.
  Modularity. R5 = eta(t) eta(75t)^3 / eta(5t)^2 is a holomorphic weight 1 form on Gamma0(300) with character
  (-3/.) (Gordon-Hughes-Newman: sum d r = 216, sum (300/d) r = 192). Multiply by
     h  = q^-1 (q^2, q^3; q^5)^2 (q^2; q^2)^3 / ((q, q^4; q^5)^2 (q^10; q^10)^2)                 (psi0),
     h1 = q^-1 (q^2, q^3; q^5)^3 (q^2; q^2)^3 / ((q, q^4; q^5)^3 (q^10; q^10)^2)                 (psi1).
  Then every term of the first side times h (h1), over R5, is a modular function on Gamma1(900), and every term of
  F (without E_CG) times h(q^5) (h1(q^5)), over R5, is one on Gamma1(300) (Robins' two conditions). U_5 maps
  Gamma1(300) to Gamma1(300), so Phi' := Z0(q^2) h - U_5[(Theta_m + P)(q^2) h(q^5)] is R5 times a modular function
  on Gamma1(900), and Phi' == Z0(q^2) h (mod 4), since 4 U_5[E_CG(q^2) h(q^5)] has integer coefficients times 4.
  The same for psi1 with q Z1(q^2) h1.
  Holomorphy. The order of U_5 f at a cusp s is at least min over j of ord_{a'/c'}(f) A h_s / (D h'), from
  [[1, j], [0, 5]] gamma_s = gamma' [[A, *], [0, D]]. Over the 2240 cusps of Gamma1(900) (width sum 259,200) the
  poles of Phi' away from infinity add to at most 44,640 (psi0) and 47,760 (psi1), and Phi' has order >= 0 at
  infinity. Two eta quotients of weight 5 clear them all:
     psi_0 = eta(t) eta(2t)^2 eta(5t)^2 eta(10t) eta(20t) eta(36t) eta(45t) eta(60t)^3 / (eta(12t) eta(30t)),  ord_inf 11,
     psi_1 = eta(2t)^2 eta(4t) eta(5t)^3 eta(6t)^2 eta(10t) eta(18t)^2 eta(30t) eta(60t) / (eta(3t) eta(12t) eta(36t)), ord_inf 5.
  Each psi_i / R5^5 is a modular function on Gamma1(900), and ord_s(psi_i) + ord_s(Phi') >= 0 at every cusp
  (smallest margins 0 and 1). So Phi' psi_i is a holomorphic weight 6 form on Gamma1(900) with integer coefficients.
  Self-test of the order formula: all 40 modular functions on Gamma1(900) and all 12 on Gamma1(300) used here have
  total order 0 over the cusps, and R5 has total order (1/12)(width sum) on both (piece3_valence_selftest_out.txt).
  Sturm. The bound is (6/12) [SL2(Z) : Gamma1(900)] = 259,200. Through q^259200 the coefficients of Phi' psi_i are
  == those of Z0(q^2) h psi_0 (q Z1(q^2) h1 psi_1) (mod 4), and these need Z0_k, Z1_k only for 2k + 1 <= 259,201.
  Those are == 0 (mod 4): three_steps_N300000.txt has Psi0(m) == H(60m - 1) and Psi1(m) == H(60m + 11) on every
  m <= 300,000, exactly, and with Lemma 3.1 that is Z0_k == Z1_k == 0 for 2k + 1 <= 300,000. Sturm's theorem
  mod 2, applied twice (the form divided by 2 is again integral), gives Phi' psi_i == 0 (mod 4) at every
  coefficient. h, h1 and psi_i lead with +-q^e and have integer coefficients, so they are units in Z((q)), and
  Z0 == Z1 == 0 (mod 4). With (vii): Psi0(m) == H(60m - 1) and Psi1(m) == H(60m + 11) (mod 4) for every m. PROVED.
  Files: piece3_terms.py, piece3_terms1.py (the terms), piece3_u5.py, piece3_psi1_setup.py (cancellation and the
  identities), y0_thm03.py, piece3_search.py, piece3_gsearch1.py (R5, h, h1), piece3_need.py, piece3_need1.py
  (pole bounds), piece3_psi_round.py, piece3_psi1_local.py (psi_0, psi_1), piece3_sturm_psi0.py,
  piece3_sturm_psi1.py (the proof checks), piece3_valence_selftest.py, with *_out.txt.

## Measured behavior

| Check | Range | Result | File |
| --- | --- | --- | --- |
| the law, psi0 | every m = 1..10,000,000 | 10,000,000 agree; odd 2,105,637, 2 mod 4 2,111,000, 0 mod 4 5,783,363 | law_check_big_N10000000.txt |
| the law, psi1 | every m = 0..10,000,000 | 10,000,001 agree; odd 2,105,615, 2 mod 4 2,114,018, 0 mod 4 5,780,368 | same |
| F0 (120n-1), F1 (120n+71) | n to 5,000,000 | no misses (even / odd m above) | same |
| Step 1 | m to 300,000, both | no misses (it is an identity; check of the code) | three_steps_N300000.txt |
| Step 2, Psi == +H(M) mod 4 | m to 300,000, both | no misses (Psi == -H disagrees on 77,967 / 78,071 m, so the sign is +) | same |
| Step 3, D_sel == G mod 2 on even c | 222,033 (psi0), 221,930 (psi1) even values | no misses | same |
| W product formula (proved in P5) | m to 300,000, both | no misses | same |
| c == H + 2G mod 4 on even c; c == H mod 2 | m to 100,000, both | no misses | split_check_N100000.txt |

W product formula (measured): |W| = (1/2) prod_{p split, eps(p)=+1} (e_p + 1) * prod_{p inert or eps(p)=-1} [e_p even].
That is the ideal sum of a character psi with psi((p)) = eps(p) on split primes: (e+1) when psi(P) = psi(P'),
the alternating sum [e even] when psi(P') = -psi(P). Step 3 follows from it: D_eq = (D + W)/2, and only |W| mod 4
enters. Example, both p_i with eps = -1: W = 0, D = 2 * odd, so D_eq is odd and G = 1.

Behavior that came out differently than expected, and why:
- Andrews' own sign (-1)^j carries a finer invariant. For M prime the cone sum S0 is +-1, and which sign is not
  read by any congruence on p (tested to modulus 960) nor by c/H mod 4 (tested mod 2,3,4,5,8,15,16). It is a
  Hecke-character sign of the same kind as Andrews-Dyson-Hickerson's sigma. It cancels between c and Psi
  because Psi carries the same cone. That is why the law sees only H and the class of Z[sqrt 15].
- The full unsigned cone convolved with theta3 matches no class number (tested H(dM), d in {1,3,4,5,12,15,20,60});
  the (-1)^n partner is the one of the eight sign patterns on the cone that matches H(M) on every m.
- Psi0 is not a rational combination of the ten fifth order functions at q, -q, q-shifted (exact solve,
  41 series, 81 coefficients): it is a new series on Andrews' cone.
- On the A half, U_15 of A's theta part (P6 viii) is not one eta quotient, and the even part of Y0 is not E times a
  Laurent polynomial in rho (ye_fit.py). So the proof does not put G in closed form. It puts G times h on Gamma1(900)
  as a sum of eta quotients and lets Sturm read it. The E_CG piece is the deepest pole (78,936 of the pole sum) and
  is a multiple of 4, so it is left out of the form, which keeps the needed coefficients inside the exact data.
- Y1 from Theorem 0.3 first came out with the wrong overall sign; with +1 on both theta_{1,3} terms it equals the
  Theorem 0.4 form (piece3_psi1_setup_out.txt).

## Implementation choices
- Series inverse fix (2026-12-21): lseries.L.inv started a running sum at the integer 0, so a term with
  nothing to add came out as Python's inexact 0.0 (A1 breach), which later sums could carry. Fixed to an exact Fraction start;
  every lseries-based check was rerun after the fix with the same outcomes (step2/rerun_after_inv_fix.txt).
- python-flint (exact fmpz series) for the 51,000-term checks of P6 (vi).
- Exact integers throughout; numpy int64 arrays are used only as integer storage and for shifted adds.
- Class numbers: PARI `qfbhclassno` (exact rationals; integers on every M here). Factorizations: PARI, and a
  smallest-prime-factor sieve to 6 * 10^8 for the ten-million run.
- The ten-million run reads c mod 4 from P1, not from the Eulerian form; P1 is an identity, and the two
  routes agree on every m <= 20,000.

## Next steps
1. Same three steps for Wang's other parity-type functions (T0, T1, U1 eighth order; sixth order), to see
   whether a (-1)^n partner on each Hecke cone matches a class number in the same way.
2. The finer sign that Andrews' (-1)^j carries on prime M (Measured behavior, first item) as a Hecke character, read the way W was in P5.

## Files
step3/ray_character.py, step3/step3_proof.py (P5, with outputs); step2/ (P6: stageA*.py, piece1_*.py, cusps_fast.py,
geneta.py, sturm_theta_half.py, dissect5.py, hm35.py, piece3_structure*.py, the P6 (ix) files listed there,
with outputs); step2/partner_vs_sigma.py;
hecke.py, check_hecke.py (P0); fast_mod4.py, check_fast_vs_euler.py (P1); law_check_big.py (the law to 10^7);
split_check.py (c == H + 2G); three_steps.py (Steps 1-3 and the W formula); scratch/ (exploration runs that
found the partner and the split).
