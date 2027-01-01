# PREREG P5: The register's presence rules (order 3, 5, 7 mock theta families) against the prime family flags: exact association tests, the sieve-coupling prediction for each pair, and the conductors of the rules (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no lanes or sisters are loaded through the contract module, so there is no
cram_preflight. Exact integers and Fractions only: no floats, no `/` on ints, no random module, no numpy, no logarithms; p-values are exact Fractions (printed as "p < 10^-e" by an integer comparison
and as a 6-place decimal via nt.decimal_str). Helpers: S/tests/nt.py (primes_upto, jacobi, kronecker, fisher_two_sided, hypergeom_pmf, divides_some_star, decimal_str). One process. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P5.md; the register text as extracted records (statements read in full from workbench/t2): U01-register-I-IV:0024, :0033, :0036, :0039,
:0045, :0049, :0057, :0062, :0066, :0067, :0078, :0093; U02-register-V-VII:0001, :0007, :0021, :0029, :0041, :0042, :0092, :0095, :0099; U03-fifth-operator:0066, :0088; and the repository's copy of the rules
in on-06:0127 and on-06:0175 (d3_lattice.py `present`). **Not available in this session**: the upload text uploads_txt/76fe3f32 (Working laws) itself; the records above are its verbatim extraction,
and the anchor re-read is node P5.6 (BLOCKED until the upload is attached again).

The rules as the register states them (checked against the records, as the brief asks): A present at l iff (10/l) = -1 (U01-register-I-IV:0033, L2); B iff (5/l) = -1 (:0036, L3); G iff (7/l) = -1 (:0039, L4);
C iff (5/l) = -1 and l mod 24 is not 7 or 13 (:0057, C1; the record adds the equivalent form "not both (-2/l) = -1 and (-3/l) = +1", gated in P5.1c). L9 (U03-fifth-operator:0066, :0088): no order-5 law at l = 5 and
no order-7 law at l = 7 because the symbols vanish. (a/l) is the Legendre symbol, 0 when l | a (U01-register-I-IV:0024). The brief's reading agrees with the records; no correction is needed.

## 1. Windows and definitions

- Primes l <= 10^6 (78,498 primes; sieve to 2,000,010 so that every flag is decided). P5.1 counts presence over all 78,498 primes. The association window W = primes 17 <= l <= 10^6 (78,492 primes): l <= 13 are left out
  because there l, l +- g, 2l + 1 or (l - 1)/2 can equal one of 2, 3, 5, 7, 11, 13, where the residue model of section 1 (units mod Q) does not describe them; the six left-out primes are reported in P5.5 one by one.
- Symbols: jacobi(d, l) from nt.py for odd l (equal to the Legendre symbol at odd primes l). l = 2 is reported in P5.5 with the Kronecker symbol and the note that the register's Legendre symbol is not defined there.
- Flags of l (nine): twin-lower (l + 2 prime), twin-upper (l - 2), cousin-lower/upper (l +- 4), sexy-lower/upper (l +- 6), SG (2l + 1 prime), safe ((l - 1)/2 prime), bright (l divides some star number 6n(n - 1) + 1).
  Bright is decided by (3/l) = +1 for l >= 5 (the star number's discriminant is 12 = 4 * 3; also U02-register-V-VII:0001); oracle: nt.divides_some_star for every prime l <= 5,000 (P5.2a).
- Rules (four): A, B, G, C as above. Conductors: A 40, B 5, G 28, C 120.
- Sieve prediction for (rule R, flag F): Q = lcm(conductor, 30,030). For a pair flag with offset g (twin, cousin, sexy; +g lower, -g upper), the admissible residues are the r mod Q with gcd(r, Q) = gcd(r + g, Q) = 1 (r - g for upper);
  for SG, gcd(r, Q) = gcd(2r + 1, Q) = 1; for safe, r = 2q + 1 over q mod Q with gcd(q, Q) = gcd(2q + 1, Q) = 1; for bright, the units r with (3/r) = +1. predicted(R | F) = #{admissible r : R(r)} / #{admissible r}, an exact Fraction.
  The same computed with Q' = lcm(conductor, 210) must give the same Fraction (the admissibility conditions factor over primes by CRT, and R depends only on r mod its conductor, whose primes lie in {2, 3, 5, 7}).
  This is the Hardy-Littlewood local model for the pair flags (equidistribution of the pairs over admissible classes, a conjecture for twins, used here as the prediction) and Dirichlet's theorem for bright.
- Association test (R, F) on W: the 2 x 2 table [[R and F, R and not F], [not R and F, neither]] with exact counts; exact two-sided Fisher p (sum of tables no more probable than the observed one). Big tables are handled without logarithms:
  the hypergeometric terms t_k = C(K, k) C(N - K, n - k) are exact integers, built from t_lo by t_(k+1) = t_k (K - k)(n - k) / ((k + 1)(N - K - n + k + 1)) (exact integer division, since every t_k is an integer); p = (sum of t_k <= t_obs) / C(N, n).
  Oracle: this equals nt.fisher_two_sided exactly on the 36 tables of the sub-window 17 <= l <= 2,000 (P5.3a).
- Sieve band test: observed count k of R among the n primes of W with flag F, against Binomial(n, predicted) by the exact two-sided tail (sum of pmf <= pmf(k)), with the same integer recursion
  (t_k = C(n, k) a^k (b - a)^(n - k) for predicted = a/b). Oracle: equals a direct Fraction sum on the sub-window (P5.3a).
- Bonferroni: alpha = 1/20; a family of m tests uses alpha/m. Labels (the brief's words): Fisher p > alpha/m: "independent in window"; else "association in window". For an association: binomial p > alpha/m: "explained by the sieve";
  else "left over".

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P5.1 Presence over the primes (brief P5.1; rids U01-register-I-IV:0033, :0036, :0039, :0057)
- **P5.1a** Residue classes that make each rule true: A on the 16 units mod 40, B on the 4 units mod 5, G on the 12 units mod 28, C on the 32 units mod 120; Dirichlet density = classes / units.
  Gate: A 8/16, B 2/4, G 6/12, C 12/32 (densities 1/2, 1/2, 1/2, 3/8); the class lists printed. Predicted PASS.
- **P5.1b** Observed presence counts over the 78,498 primes l <= 10^6 and over W, with the exact fraction and the binomial two-sided p against the density (Bonferroni over 4): gate: all four p > 1/80. Predicted PASS.
- **P5.1c** The two forms of C1 agree on every prime 7 <= l <= 10^6: "l mod 24 not in {7, 13}" and "not both (-2/l) = -1 and (-3/l) = +1" (both with (5/l) = -1). Gate: 0 disagreements. Predicted PASS.

### P5.2 Flags (brief P5.2; rids U02-register-V-VII:0001, :0007)
- **P5.2a** Bright by (3/l) = +1 equals nt.divides_some_star for every prime 5 <= l <= 5,000, and 2, 3 are dark. Gate. Predicted PASS.
- **P5.2b** Flag counts on W (nine flags) recorded; gate: the twin-lower count on W equals the twin-lower count of P4 minus the twin-lower primes below 17 (3, 5, 11) plus those near the top whose partner exceeds 10^6
  (computed, both printed): i.e. the count from this sieve equals a direct recount by trial-free lookup in a second, independently built sieve (nt.primes_upto(2,000,010) as a set). Predicted PASS.

### P5.3 Association and the sieve coupling (brief P5.3: the main product; rids as P5.1 plus U02-register-V-VII:0007)
- **P5.3a** Instrument oracles: on the sub-window 17 <= l <= 2,000, the fast Fisher p equals nt.fisher_two_sided for all 36 tables, and the fast binomial tail equals the direct Fraction sum for all 36. Gate. Predicted PASS.
- **P5.3b** Predictions: for each of the 36 (rule, flag) pairs, predicted(R | F) with Q equals the one with Q'. Gate: 36 of 36. Predicted PASS. Printed: the 36 exact Fractions. The brief's example (B, twin-lower) = 1/3 is gated
  here too (twin-lower l avoid l = 0 and l = 3 mod 5; of the remaining classes 1, 2, 4 only 2 is a non-residue). Predicted PASS.
- **P5.3c** The 36 Fisher tests on W (m = 36): table, p, label; and for each "association in window" the binomial band test against predicted(R | F): observed, predicted, difference, p, label. Gate: the list of "left over" pairs
  is empty (every association in the window is explained by the sieve). Predicted PASS. The number of associations is recorded and not predicted.
- **P5.3d** The register's own test (U02-register-V-VII:0007: brightness does not predict presence for A, B, G, C over 66 primes) on W: the four (rule, bright) pairs are "independent in window" (Fisher, m = 36 as in P5.3c).
  Gate. Predicted PASS (each predicted(R | bright) equals the rule's density: printed).

### P5.4 Mutants and power (brief P5.4)
- **P5.4a** Permuted rules: each of A, B, G, C with its truth values permuted over the primes of W by a Fisher-Yates shuffle driven by the exact LCG x_(k+1) = (6364136223846793005 x_k + 1442695040888963407) mod 2^64, x_0 = 1,
  j = x mod (i + 1). 36 Fisher tests (m = 36). Gate: none is "association in window". Predicted PASS (family-wise false-alarm chance at most 1/20).
- **P5.4b** Fake characters: rules (a/l) = -1 for a in {2, 3, 6, 11, 13} (conductors 8, 12, 24, 44, 13), 45 pairs (m = 45), full pipeline with Q = lcm(conductor, 30,030). Gate: no pair is "left over". Predicted PASS.
- **P5.4c** Planted association (power): rule P = B with every twin-lower prime l = 1 mod 4 set present, tested against twin-lower with the prediction of B (the residue part). Gate: the Fisher test reports "association in window"
  and the band test reports "left over". Predicted PASS (both).

### P5.5 Lane footprint and conductors (brief P5.5; rids U01-register-I-IV:0024, :0045, :0049, :0062, :0078, :0093, U03-fifth-operator:0066, :0088)
- **P5.5a** For l in S6 and for 17, 19, 23: (10/l), (5/l), (7/l) (Kronecker at l = 2), l mod 24, the presence of A, B, G, C (Legendre convention, 0 = absent), the nine flags, and membership in {5, 7, 11}. Gate (L9):
  at l = 5 the symbols (10/5) and (5/5) are 0, so A, B, C are absent; at l = 7 (7/7) = 0, so G is absent. Predicted PASS.
- **P5.5b** Conductors: the prime factors of 40, 5, 28, 120 lie in {2, 3, 5, 7}. Gate. Predicted PASS. Also: every symbol (d/l) written in a register record (U01, U02) whose statement contains "closure law", "sign" or "presence"
  is extracted by the pattern "(d/l)" and its prime factors listed; gate: all in {2, 3, 5, 7}. Predicted PASS. Recorded, not gated: every (d/l) anywhere in the U01 and U02 records with its record id. I already know of one with 13:
  U01-register-I-IV:0093, (13/l), the reach of the star numbers to the class 24 m = 1 mod l (24 S_n - 1 = (12n - 6)^2 - 13), which is a star-lattice law and not a presence or sign rule; it is printed with the others.

### P5.6 Source anchors
- **P5.6a** The rules re-read in the upload text 76fe3f32 (Part I, L1 to L10, C1 to C4). BLOCKED(the upload is not present in this session).

## 3. Frictions known before the run (each becomes a printed check; none changes a gate)
F1. The association window starts at 17, not at 2 (section 1); the six lane primes are shown one by one in P5.5a instead.
F2. The pair-flag predictions use the Hardy-Littlewood local model, a conjecture for twins; a "left over" pair would point either to a law-level association or to a failure of that model at 10^6, and would be followed by a longer window.
F3. U02-register-V-VII:0007's p-values are over 66 primes; P5.3d reruns the same question on 78,492 primes, so its p-values are not comparable number by number, only by label.
