# The mod 4 law for psi0, psi1, F0, F1 (worked 2026-12-16/17)

Notation. psi0, psi1, F0, F1 are Ramanujan's fifth order functions (Eulerian forms in `../mock.py`).
For psi0, M = 60m - 1; for psi1, M = 60m + 11. H(M) is the Hurwitz class number. eps(p) = -1 when
(3/p) = (5/p) = -1 (p = 7, 17, 43, 53 mod 60), else +1.

The law (from the Dec 16 novelty run): c odd iff M = p^(4a+1) t^2; c = 2 mod 4 iff
M = p1^(4a+1) p2^(4b+1) t^2, (t, p1 p2) = 1, (p1/p2) = -eps(p2); c = 0 mod 4 otherwise.

## Result

The law holds for every m up to 10,000,000 for both psi0 and psi1 (F0 and F1 are their even and odd
indices), with no misses. It splits into three steps, and each step holds on every m checked:

    c(m)  ==  Psi(m) + 2 D_sel(m)          (mod 4)     Step 1: proved below
    Psi(m) ==  H(M)                          (mod 4)     Step 2: proved on M = 3 mod 8 (P6 vi-vii); on M = 7 mod 8
                                                            reduced to a theta congruence (P6 viii); measured m <= 300,000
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

P6 (Step 2, where it stands on 2026-12-21; files in step2/). Proved pieces, then measured pieces.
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
  What finishes Step 2: the A half's theta congruence above. The piece to put in closed form next is U_15 of the
  15-term theta quotient from A's dissection (common factor 1/j(-q^3; q^4), the rest in q^60 and q^900);
  Chen-Garvan met the n = 3 case of the same object in their Lemma 3.7 and proved it with two U_3 eta-quotient
  identities proved on Gamma0(72). Here it is n = 15.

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

## What a full proof still needs (next steps)
1. Step 2 on M = 7 mod 8 (psi0 at even m, psi1 at odd m). The Appell-Lerch parts cancel exactly (P6 viii); what is
   left is one congruence of theta functions: G2 == 0 (mod 4), with G2 = partner's dissection theta part + even part
   of Y0 + U_15(theta part of A's dissection), and its psi1 analogue. Next: put U_15 of A's theta part in closed form
   (15-dissect 1/j(-q^3; q^4) = J2/(J1 J4)-type factor and the q^60 ratios, as Chen-Garvan did at n = 3), then the
   Sturm bound on the closed form, as in (vii). A second route through U_5 of the sixth order phi_-: Chen-Garvan
   Lemma 3.7 gives U_15(A(-q)) == U_5(phi_-) (mod 4) exactly, and phi_- = -m(q, q^3, q) - q J6^6/(J2^2 J3^3), so the
   same matching runs at n = 5 with 1/J1 in the theta part, where Ramanujan's 5-dissection of 1/J1 (dissect5.py)
   already applies.
2. Same three steps for Wang's other parity-type functions (T0, T1, U1 eighth order; sixth order), to see
   whether a (-1)^n partner on each Hecke cone matches a class number in the same way.

## Files
step3/ray_character.py, step3/step3_proof.py (P5, with outputs); step2/ (P6: stageA*.py, piece1_*.py, cusps_fast.py,
geneta.py, sturm_theta_half.py, dissect5.py, hm35.py, piece3_structure*.py, with outputs); step2/partner_vs_sigma.py;
hecke.py, check_hecke.py (P0); fast_mod4.py, check_fast_vs_euler.py (P1); law_check_big.py (the law to 10^7);
split_check.py (c == H + 2G); three_steps.py (Steps 1-3 and the W formula); scratch/ (exploration runs that
found the partner and the split).
