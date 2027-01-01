# PREREG P6: Residue-class saturation of the tiers, the transport core and M by the primes; unit-survival fractions on composite power bases; transport core against the decimal scale; the 'forbidden carry ratio' table (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no lanes or sisters are loaded through the contract module, so there is no cram_preflight.
Exact integers and Fractions only: no floats, no `/` on ints, no random module, no numpy; decimals by nt.decimal_str (display only). Helpers: S/tests/nt.py (primes_upto, decimal_str). One process. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P6.md; the register records (statements read in full from workbench/t2): U03-fifth-operator:0011, :0016, :0018; U04-prime-family:0003, :0014, :0037, :0038,
:0056, :0057; U05-fifth2-offbyone:0013, :0045; U02-register-V-VII:0006; and, for the word "forbidden", `git grep -il forbidden` on the repository at 4f1ea619 (20 files: contract modules, open-node reports,
the mathematics review of 2026-11-16, theory_of_the_one.md, a fluid-loop script); in the register records the only mathematical use of "forbidden" is the local linear test's "forbidden roots"
(U04-prime-family:0014, :0056, :0057). **Not available in this session**: the skill text SKILL_prime_family_spacetime.md (source of the saturation percentages, the 177 missing classes, the power-base survival
percentages and the forbidden-carry table, all known here only through the brief's quotation) and the upload Prime_family_forced; their anchor re-read is P6.6 (BLOCKED).

## 1. Windows and definitions
- Primes p <= 10^6 (sieve). For a modulus m, the unit classes are r in [0, m) with gcd(r, m) = 1; a class is occupied at N when some prime p <= N has p = r mod m; least(r) = the least such prime;
  N*(m) = max over unit classes of least(r) (the exact N at which m first becomes fully occupied). Primes dividing m occupy no unit class and are skipped.
- Moduli: 30, 210, 2,310, 3,003, 30,030. N grid: 10^3, 10^4, 5 * 10^4, 10^5, 150,000, 10^6.
- Unit-survival fraction of a pair (r, r + g) on a modulus m: #{r unit : r + g unit} / phi(m); exact, by marking (for each prime q | m strike the classes r = 0 and r = -g mod q in a bytearray of length m), and by the CRT product
  prod over odd q | m of ((q - 2)/(q - 1) if q does not divide g else 1) (for even m and even g the factor at 2 is 1).

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P6.1 Saturation (brief P6.1; rids U03-fifth-operator:0016, U04-prime-family:0003, :0037)
- **P6.1a** phi of the five moduli: 8, 48, 480, 1,440, 5,760. Gate. Predicted PASS.
- **P6.1b** Occupied counts at each N on the grid (table printed) and N*(m) for the five moduli. Gate: N*(30,030) = 464,561 (U03-fifth-operator:0016: "the first prime completing all 5,760 unit classes modulo 30,030 occurs at 464,561").
  Predicted PASS. Recorded: N* of 30, 210, 2,310 and 3,003; the skill's "3,003 fully occupied by 150,000" is gated in P6.1c.
- **P6.1c** At N = 150,000: 3,003 has all 1,440 classes occupied; 30,030 has 5,760 - 177 = 5,583 occupied (177 missing; the brief's quotation of the skill: 96.9%). Gate: both. Predicted PASS (both are the skill's numbers;
  if the count differs, the exact count is printed and the difference is a FRICTION).
- **P6.1d** The missing classes of 30,030 at N = 150,000: exact histograms of r mod 3, 7, 11, 13 (and mod 5, 2 for completeness), and for each q in {3, 7, 11, 13} the dispersion D_q = sum over the q - 1 unit classes c mod q of
  (n_c - E)^2 / E with E = (number missing)/(q - 1), as an exact Fraction, and D_q / (q - 2). Gate (my reading of "clustering in the 13-lane"): D_13 / 11 is the largest of the four normalised values. No prediction is made.
  Control: the same statistic for all 5,760 unit classes is 0 for every q (each unit class mod q holds 5,760/(q - 1) classes exactly). Gate includes the control.

### P6.2 Unit survival on composite power bases (brief P6.2)
- **P6.2a** On the bases 9 * 25 * 49 * 11 * 13 = 1,576,575, 27 * 25 * 49 * 11 * 13 = 4,729,725 and 27 * 125 * 49 * 11 * 13 = 23,648,625 (all three marked in full, no scaled-down analogue needed): twin survival (g = 2) = 33/128 and
  gap-6 survival = 33/64 on each, by marking and by the CRT product. Gate: 6 of 6 by marking, 6 of 6 by product, and the fractions are equal across the three bases (exponent independence). Predicted PASS.
  The bases are used here only as moduli for counting residues; nothing is computed in a prime-power lane (the architecture's no-prime-power rule concerns compute lanes, and this is a counting check of the skill's statement).

### P6.3 Survival on 30,030, 3,003 and 210 (brief P6.3)
- **P6.3a** Gaps 2, 4, 6, 12, 30 on the three moduli: marking = CRT product, 15 of 15. Gate. Predicted PASS. Printed: the 15 Fractions. These are the local factors used in P4.5 and P5 (cross-reference: P4.5a counted 3,003 and 30,030 directly).

### P6.4 Transport core and the decimal scale (brief P6.4; rids U04-prime-family:0037, :0038)
- **P6.4a** gcd(p, 10,000) for p in S6: 2 and 5 give p, the others 1; gcd(3,003, 10,000) = 1; 3,003 * 10 = 30,030; phi(3,003) = 1,440; 10,000 = 2^4 * 5^4. Gate. Predicted PASS.

### P6.5 The 'forbidden carry ratio' table (brief P6.5)
- **P6.5a** The skill's numbers as quoted by the brief, base [2, 3, 5, 7]: twin 75.0%, SG 68.75%, cousin 87.5%, sexy 93.75%, Goldbach 43.75%. The definition is not stated in any source available here. The run computes,
  for twin, cousin, sexy and SG on 210, six exactly stated candidates and prints each as a Fraction and percent:
  K1 = 1 - (unit survival); K2 = 1 - (survival over all 210 residues: r and partner both units); K3 = (number of base primes with two distinct forbidden roots) / 4 (the local linear test, U04-prime-family:0056);
  K4 = (total forbidden roots over the four primes) / (2 + 3 + 5 + 7); K5 = 1 - (unit survival counted over the odd primes only, i.e. on 105); K6 = (number of base primes q with at least one forbidden root other than r = 0) / 4.
  Goldbach is not defined as a pair (r, partner) without a target N, so it is reported as not computable here. Status: BLOCKED(definition not stated) unless one candidate gives all four of twin, SG, cousin, sexy exactly,
  in which case PASS with that candidate recorded as the hypothesis that matches.

### P6.6 Source anchors
- **P6.6a** The skill's saturation numbers, power-base percentages and forbidden-carry table re-read from the skill text. BLOCKED(the skill text is not present in this session).

## 3. Frictions known before the run
F1. "Clustering in the 13-lane" has no stated measure; P6.1d uses an exact dispersion statistic as my reading and says so.
F2. P6.5: no definition of "forbidden carry ratio" exists in the sources available here; the candidates are mine.
F3. K1 already gives 11/16 = 68.75% for twin, cousin and SG on 210 (computed by hand: (1/2)(3/4)(5/6) = 5/16 survive); so K1 reproduces the SG number but gives the same value for twin and cousin, which the skill separates.
