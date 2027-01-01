# PREREG P3: von Staudt-Clausen, Bernoulli denominators, dimensions of level-one modular forms, the discriminant Delta, and the weights p - 1 for the lanes of S6 (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no S6 lanes or sisters are loaded through the contract module,
so there is no cram_preflight. Exact integers and Fractions only: no floats, no `/` on ints, no random module, no numpy, no mpmath, no Garner / mixed radix, no Fermat inverse
(no inverse is used at all). Helpers: S/tests/nt.py (primes_upto, frac_str). One process. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P3.md; the register records (statements read in full from workbench/t2) U03-fifth-operator:0017, :0019, :0020;
U04-prime-family:0019, :0020, :0022, :0023, :0024, :0025, :0026, :0035, :0160; U05-fifth2-offbyone:0017, :0018, :0020, :0027, :0028, :0032; U06-briefing-cascade:0018.
**Not available in this session**: the uploaded texts Prime_family_forced (uploads_txt/e64003ed) and the skill text SKILL_prime_family_spacetime.md (the 29 upload and census inputs are
not in the repository or the project files). The register records above are verbatim extractions from those uploads, so every claim below is anchored to a record; the direct
re-read of the source text is node P3.6 (BLOCKED until the uploads are attached again).
Literature is cited only as a pointer (von Staudt 1840, Clausen 1840; Ramanujan 1916 for the tau congruences; Swinnerton-Dyer, LNM 350 (1973) for the exceptional primes;
Lehmer and later searches for the non-ordinary primes 2411 and 7758337633). I state these from memory, I have not re-read them here, and no gate depends on them:
where a congruence form I remember does not hold in the window, the run prints the first failing n, the search of P3.4d gives the form that does hold, and the
difference is a FRICTION, not a gate change.

## 1. Windows and definitions

- Bernoulli window: B_0..B_120 (k <= 120), B_1 = -1/2 convention (from the recurrence below); the Akiyama-Tanigawa oracle gives +1/2 for B_1, so k = 1 is excluded from the oracle comparison only.
- For even k >= 2: D_k = the denominator of B_k in lowest terms (positive); VSC(k) = {p prime : (p - 1) | k}; prod(k) = product of VSC(k).
- Modular-form window: even weights k = 0..120, level one (SL_2(Z)). Odd weights: dim M_k = 0 (since -I acts by (-1)^k); weight 1 is the lane-2 weight p - 1 = 1.
- Delta window: tau(n) for n = 1..2,500. The brief asks for n <= 2,000; 2,500 is a superset chosen so that the window contains the non-ordinary prime 2,411 (P3.4e).
  Every congruence node below runs on n <= 2,500 and also prints its n <= 2,000 sub-result.
- sigma_b(n) = sum of d^b over the positive divisors d of n, exact integers.
- "Lane weight" of p in S6 is p - 1: 1, 2, 4, 6, 10, 12.

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P3.1 Bernoulli numbers and von Staudt-Clausen (brief P3.1; rids U03-fifth-operator:0020, U04-prime-family:0022, :0160)
- **P3.1a** B_0..B_120 exactly as Fractions from sum_{j=0}^{m} C(m+1, j) B_j = 0 (m >= 1), B_0 = 1. Gate (PASS needs all): B_12 = -691/2730; B_2, B_4, B_6, B_8, B_10 = 1/6, -1/30, 1/42, -1/30, 5/66;
  B_1 = -1/2; B_k = 0 for every odd k in [3, 120]. Printed: B_60 numerator digit count and D_60. Predicted PASS.
- **P3.1b** Oracle: the Akiyama-Tanigawa algorithm (a separate Fraction triangle) for B_0..B_40, equal to P3.1a at every k in [0, 40] except k = 1, where the two conventions give +1/2 and -1/2 (both printed). Predicted PASS (40 of 40).
- **P3.1c** von Staudt-Clausen in the window: for every even k in [2, 120] (60 weights): D_k = prod(k), and B_k + sum_{p in VSC(k)} 1/p is an integer (both checked, both printed as counts). Predicted PASS (60 of 60, 60 of 60).
- **P3.1d** Mutants that must be caught: (i) the rule "p | k" in place of "(p - 1) | k" disagrees with D_k at some even k <= 120 (first k printed; predicted k = 2, since VSC(2) = {2, 3} while {p : p | 2} = {2}); (ii) the recurrence with C(m, j) in place of C(m + 1, j)
  disagrees with the oracle at some k <= 40; (iii) a copy of B with B_12 replaced by -691/2310 fails the P3.1c check at k = 12. Gate: all three caught. Predicted PASS.

### P3.2 The sets D_k and the lanes of S6 (brief P3.2; rids U04-prime-family:0022, :0023, :0024, :0160, U05-fifth2-offbyone:0020, :0032, U03-fifth-operator:0020)
- **P3.2a** D_12 = 2,730, VSC(12) = {2, 3, 5, 7, 13} = S6 minus {11}, 2,730 * 11 = 30,030 = M, and 30,030 / 2,730 = 11 exactly (integer division with zero remainder). Predicted PASS.
- **P3.2b** The smallest even k with S6 contained in VSC(k) is k = 60; VSC(60) = {2, 3, 5, 7, 11, 13, 31, 61}; D_60 = 56,786,730 = 30,030 * 1,891 and 1,891 = 31 * 61 (the numbers of U04-prime-family:0023). Predicted PASS.
- **P3.2c** No D_k has support exactly S6 (U04-prime-family:0023 (b)): for every even k in [2, 120] from the Bernoulli table, and for every even k in [2, 6,000] from the rule prod(k) (P3.1c makes the rule exact in the
  Bernoulli window; above 120 it is the theorem's statement used as a formula, said so in the output), support(D_k) != S6; also, every k with S6 in VSC(k) has 31 * 61 | D_k. Predicted PASS.
- **P3.2d** Lane-membership table for even k = 2..60 (which of 2, 3, 5, 7, 11, 13 lie in VSC(k)) and counts over even k in [2, 120]: lane 2: 60, lane 3: 60, lane 5: 30, lane 7: 20, lane 11: 12, lane 13: 10;
  weights with 11 in VSC(k) but not 13 (10 | k, 12 does not divide k): 10 of them (all multiples of 10 except 60 and 120); smallest k with 11 in VSC(k): 10. Gate: the six counts, the 10, and the 10 as stated. Predicted PASS.
- **P3.2e** The words "11 does not divide D_12 (verified through B_60 in T27)" (U03-fifth-operator:0020): recorded, not gated: the list of even k <= 60 with 11 | D_k (predicted 10, 20, 30, 40, 50, 60) and the list with 11 not dividing D_k.
  The statement holds for D_12, which is what the record asserts; the printed list shows the exclusion is specific to weights with 10 not dividing k. See F2.

### P3.3 Dimensions of M_k and S_k, and the lane weights (brief P3.3; rids U03-fifth-operator:0017, :0019, U04-prime-family:0019, :0020, :0025, :0026, U05-fifth2-offbyone:0017, :0018, :0028)
- **P3.3a** dim M_k for even k in [0, 120] by the formula (floor(k/12) + 1, except floor(k/12) when k = 2 mod 12), dim S_k = dim M_k - 1 for k >= 4 and 0 for k in {0, 2}; odd k: 0.
  Gate: at the lane weights 1, 2, 4, 6, 10, 12 the cusp dimensions are 0, 0, 0, 0, 0, 1 in lane order, and dim M at those weights is 0, 0, 1, 1, 1, 2. Predicted PASS.
- **P3.3b** Oracle: dim M_k = #{(a, b) >= 0 : 4a + 6b = k} (the monomials E4^a E6^b, M_* = C[E4, E6]) for every even k in [0, 120], equal to P3.3a at all 61 weights. Predicted PASS.
- **P3.3c** The set {k even in [0, 120] : dim S_k = 0} printed; predicted {0, 2, 4, 6, 8, 10, 14} (U04-prime-family:0019 lists "4, 6, 8, 10, 14, ..."). Gate: equals that set. Predicted PASS. See F1 for the "...".
- **P3.3d** The lanes whose weight p - 1 has dim S_{p-1} = 0 and p >= 5: {5, 7, 11} exactly, and 13 is the first prime with dim S_{p-1} > 0 among all primes (checked over primes p <= 1,000 with dim from the formula). Predicted PASS.

### P3.4 Delta and tau (brief P3.4; rids U03-fifth-operator:0019, U04-prime-family:0025, U05-fifth2-offbyone:0018, :0028)
- **P3.4a** tau(n) for n <= 2,500 from Delta = q * (eta-cube series)^8, with prod (1 - q^n)^3 = sum_{k >= 0} (-1)^k (2k + 1) q^{k(k+1)/2} (Jacobi), squared three times. Oracle: an independent route,
  prod (1 - q^n) from Euler's pentagonal series, then the 24th power by repeated squaring (16 + 8), equal at every n <= 2,500. Gate (PASS needs all): the two routes agree at 2,500 of 2,500;
  tau(1..10) = 1, -24, 252, -1472, 4830, -6048, -16744, 84480, -113643, -115920; tau(11) = 534,612; tau(13) = -577,738. Predicted PASS.
- **P3.4b** Structure checks: tau(mn) = tau(m) tau(n) for every coprime pair m, n >= 2 with mn <= 2,500; tau(p^(j+1)) = tau(p) tau(p^j) - p^11 tau(p^(j-1)) for every prime power p^(j+1) <= 2,500;
  Deligne's bound tau(p)^2 <= 4 p^11 for every prime p <= 2,500 (an integer inequality). Mutant: a copy of tau with tau(1,000) increased by 1 must fail the multiplicativity check. Gate: all hold and the mutant is caught. Predicted PASS.
- **P3.4c** Classical congruences as I remember them, each tested on n <= 2,500 (first failing n printed if any; a failure here is FRICTION and the corrected form comes from P3.4d):
  (i) tau(n) = sigma_11(n) mod 691; (ii) tau(n) = n sigma_3(n) mod 7; (iii) tau(n) = n sigma_1(n) mod 5; (iv) tau(n) = n sigma_9(n) mod 25; (v) tau(n) = n^2 sigma_7(n) mod 27 for n prime to 3
  (all n also printed); (vi) tau(n) = sigma_11(n) mod 2^8 for n = 1 mod 8, with the largest j <= 16 such that the congruence holds mod 2^j on that class printed; (vii) tau(n) = 0 mod 23 for every n prime to 23 with (n/23) = -1.
  Gate: all seven hold. Predicted PASS (my least certain recollections are (iv) and (v)).
- **P3.4d** Form search (the brief's computed lane connection). For each l in {2, 3, 5, 7, 11, 13, 23, 691}: every form tau(n) = n^a sigma_b(n) mod l with a in [0, l - 1] and b odd in [1, 2l], tested on every n <= 2,500 prime to l
  (the forms that also hold on all n <= 2,500 are listed separately), plus for each l the vanishing form "tau(n) = 0 mod l whenever (n/l) = -1" (l odd). Recorded: the number of holding forms per l and the list
  (the first 12 per l; all for l <= 13). Gate (the brief's EXPECTED pattern): holding forms exist for l = 2, 3, 5, 7, 691; for l = 23 the vanishing form holds and no n^a sigma_b form does; for l = 11 and l = 13 nothing holds.
  Predicted PASS. Control (the search can find a form at l = 11 and 13): the same search run on the planted series n^3 sigma_5(n) must return (a, b) = (3, 5) among its holding forms at l = 11 and at l = 13; gate includes this.
- **P3.4e** tau(p) mod p for p in S6, and the primes p <= 2,500 with p | tau(p). Predicted: tau(p) = 0 mod p for p = 2, 3, 5, 7 and not for 11, 13 (tau(11) = 1 mod 11, tau(13) = 8 mod 13); the full list for p <= 2,500 is {2, 3, 5, 7, 2411}.
  Gate: both. Predicted PASS. Recorded connection: the lanes where Delta is non-ordinary are {2, 3, 5, 7} (the factors of 210, U01-register-I-IV:0110 calls them dark); the bright lanes 11 and 13 are ordinary.

### P3.5 The lcm of the lane weights (brief P3.5)
- **P3.5a** lcm(p - 1 : p in S6) = 60; the primes p with (p - 1) | 60 (from the 12 divisors of 60) are {2, 3, 5, 7, 11, 13, 31, 61}; 31 and 61 are the only ones beyond 13. Gate: all three. Predicted PASS.
- **P3.5b** Recorded only, no gate and no prediction: the list of even k <= 120 with VSC(k) contained in S6 (the weights whose Bernoulli denominator uses lanes of S6 only), and its largest member.

### P3.6 Source anchors (TESTSPEC anchor check)
- **P3.6a** Each record cited above re-read against its upload text (anchor string found at its line). BLOCKED(the uploads Prime_family_forced and the skill text are not present in this session).

## 3. Frictions known before the run (each becomes a printed check; none changes a gate)

F1. U04-prime-family:0019 writes dim S_k = 0 for k in {4, 6, 8, 10, 14, ...}. With the dimension formula the list of even k with dim S_k = 0 ends at 14 (dim S_16 = 1 and dim S_k >= 1 for every even k >= 16);
    the "..." is read as "and no others", and P3.3c prints the complete set.
F2. U03-fifth-operator:0020 writes "11 does not divide D_12 (verified through B_60 in T27)". 11 divides D_k for every k = 0 mod 10 (D_10 = 66 = 2 * 3 * 11), so the exclusion is a property of D_12, not of every D_k up to B_60;
    the record's words hold for D_12. P3.2e prints both lists.
F3. P3.1d (i): the first disagreement k = 2 is my prediction, printed against the observed value.
F4. The Delta window is 2,500, not 2,000 (section 1); every congruence node prints its n <= 2,000 sub-result too.

## 4. Output

run.py prints `NODE <id> <STATUS> | <text>` for every node above and `RESULT P3 ...` at the end; mk.py builds result.json from those lines through tests/mkresult.py; work/check_result.py must print OK.
