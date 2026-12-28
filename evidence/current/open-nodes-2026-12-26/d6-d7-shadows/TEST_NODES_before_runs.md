# shadowD6D7: test nodes written before the runs

Written before any scan cell was run (the Q:phi0, Q:phi1 generation cell had finished; it checks only the series against the register generator).
"D6" = the register's node "break index from the shadows"; "D7" = "one action: the Hecke action gives all the laws".
Labels S1... are Claude's own nodes (Claude's framing, not rules of the researcher). Status is PENDING until the cell that decides it has printed.

Definitions used below (plain words)
- "Q:X" = (q;q)inf times the mock theta function X, stored modulo the two primes 2147145001 and 2147024881.
- "pair X->Y at prime l" = the law Q:X(l^2 n + r) = sign * Q:Y(n + t) for every n in the window, r and t from the register's rule L1.
- "present prime" = the family's presence law (L2, L3, L4, C1) says the pair exists; "absent (would-be) prime" = it does not.
- "first failing n" = the smallest n at which the equality fails; "defect" = Q:X(l^2 n + r) - sign * Q:Y(n + t) at that n, read in both lanes.
- "extras" = lattice points of the indefinite theta sum (the Hecke-type double sum) of norm l^2 * (target norm) that are not l times a lattice point.

## D7 (one action)

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| S1 | The order-5 and order-7 double sums quoted from Zwegers (Lemma 4.8, Prop. 4.5 / Hickerson) equal the stored series exactly. | Rebuild Q:f0, Q:f1 (A=diag(5,-2)) and Q:G0, Q:G1, Q:G2 (A=(3 4;4 3)) as signed lattice counts; compare with the stored rows on all 4,000,001 coefficients in both lanes. | 0 coefficients differ in every case. | Any difference; the form is then corrected once from the cited text and re-run. | PENDING |
| S2 | Multiplication of the shadow class by l gives the pair: X->Y exists exactly when class(X) = +-l class(Y) (mod 5 or mod 7), classes from the R-subscripts of Zwegers' G_{5,1}, G_{5,2}, G_7 / g_7. | Compute the pair list for every prime 5..337 and compare with the register's L5, L6, C2 lists (as coded from the register text). | Identical at all primes of each family (order 5: 65 primes, l=5 has no law, L9; order 7: 65 primes, l=7 has none). | First prime where the lists differ is recorded; derivation checked once. | PENDING |
| S3 | The sign is s' (class(X) = s' l class(Y)) times the ratio of the signs e_X/e_Y of the two shadow rows, read from the same R-subscripts: this gives kappa and eps5, eps7 with no fitted constant. | Compute the sign for every pair at every present prime; compare with L7, L8 (A, B, G), and with the data (whole-window equality in both lanes). | Equal to L7, L8 at every present prime AND whole-window equality holds with that sign at every present (prime, pair). | First mismatch recorded; derivation checked once. | PENDING |
| S4 | Presence for A and G = inertness of l in the field of the lattice (Q(sqrt 10) for A: x^2-10y^2; Q(sqrt 7) for G: det 7), because then every lattice point of norm l^2 m is l times a lattice point. | For all 66 primes, compare (10/l) = -1 and (7/l) = -1 (Jacobi by reciprocity, no Fermat) with the register's L2, L4 lists and with the data. | Same prime lists as L2, L4 (up to the register's own exception l = 251 for G). | Any prime where list and data differ is recorded. | PENDING |
| S5 | Family B (F0, F1, chi0, chi1) and family C (phi0, phi1): pair and sign follow from the same rule S2 + S3 using the R-rows of G_{5,1}, G_{5,2}; the presence laws (L3, C1) and the exclusion l = 7, 13 mod 24 are tested for a character-phase origin (the factor (-1)^k and the phases zeta24 in the rows for phi(+-q^{1/2})). | Compute the pair/sign for B, C at all 65 primes; compare with L5, C2, C3, C4 and the data. For the exclusion, test whether the ratio of row coefficients c_X(l mu)/c_Y(mu) is independent of mu (exact roots of unity as integers mod 240). | Pair and sign equal L5, C2-C4 at all present primes; constant-ratio test fails exactly at l = 7, 13 mod 24 among l = +-2 mod 5. | Whatever differs; the part stays an observed rule. | PENDING |
| D7 (register) | Reproduces L5 to L8 and C1 to C4 at all 66 primes with no fitted constant. | The above, run together; presence taken from S4 (A, G) and, for B and C, from S5. | All of L5-L8, C1-C4 reproduced at 66 primes, every constant derived. | First mismatch recorded and the derivation checked once. | PENDING |

## D6 (break index)

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| S6 | At a would-be (absent) prime the defect sequence D(n) = Q:X(l^2 n + r) - sign * Q:Y(n + t) equals the signed count of extras, n by n. | For the A and G families compute the signed extras in exact integers and compare with the measured D(n) on every n in the window, both lanes. | D(n) = signed extras for every n, every would-be pair tested. | Pairs where it differs are listed. | PENDING |
| S7 | First failing n of a would-be pair = the smallest n with nonzero signed extras (formula fixed before the run; no constant). | Apply to the 13 first failures listed in register item P5, then to every new first failure found on the 4,000,000 window (all lattice-admissible combinations, both signs). | At least 12 of the 13 first failures of P5 reproduced (exact n) and every new one. | Misses are listed; the formula is refitted ONCE; then only new breaks (not in the 13, not used for the refit) are tested. | PENDING |
| S8 | Family B and C breaks (4 of the 13: l=179 F1->F1, l=251 F1->F1, chi1->chi1, phi1->phi1) need a lattice for Q:F0 etc. in the stored normalisation (q;q)inf F(q); Zwegers' lattices are for (q^2;q^2)inf F(q). | Check whether the stored rows are lattice sums on the same form (support test on 30N+1) and whether the extras formula applies. | A lattice form is found for which S6 holds; else S8 is BLOCKED and the 4 entries are counted as misses. | n/a | PENDING |

Pass/fail for the register's own D6 and D7 are as in the register (D6: at least 12 of 13 and every new one; D7: L5-L8, C1-C4 at all 66 primes, no fitted constant).
