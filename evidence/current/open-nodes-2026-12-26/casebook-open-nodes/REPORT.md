# casebookT report: the open tests T-1 to T-13 of the discovery casebook

Agent casebookT, 2026-12-26. Inputs were read only (paths, sizes and sha256 in `sources.txt`). Every number below is pasted from the printed output of a cell. Copies of the outputs are under `logs/`, the cell descriptions are in section 11, and every file with its sha256 is in `MANIFEST.md`. The preregistration (`prereg.txt`) and its addenda A1 to A5, each with its own sha256 file, were written before the cells they govern; what ran without one is listed in section 8 and is not counted as a test. No test here ran a CRAM configuration: all of them are arithmetic on p(n) mod l and on modular forms, so the contract module's `run_controls` was not exercised.

## 1. Results

| Row | Status | Result (exact, as printed) | Grade |
|---|---|---|---|
| T-1 | BLOCKED | A transfer test needs a fresh agent that has not seen the answer; I carry the casebook. The record's PASS (two misses reported there) stands as the record's. | none run |
| T-2 | BLOCKED | Blind runs with and without the skill need agents launched on his word. | none run |
| T-3 | PASS | Towers CSV: 14 rows, `zero_digits_of_p_on_the_whole_class` = 0 in every row (lanes 13, 17, 19, 23). Depth 1 from my tables: class-0 rows with p mod l nonzero are 0 of 6000000, 0 of 4285714, 0 of 2727273 on lanes 5, 7, 11 and 2109831 of 2307692 on lane 13. | ARITHMETIC |
| T-4 | left to him | PENDING (his call, F-2). Not touched. | n/a |
| T-5 | PASS | Closed form found: lambda_q = (3/q) a_h(q) (mod l), h the level-6 newform of weight 2k' in the table in 3.4. 14 of 14 series pass; hold-out 0 of 6 exact misses and 0 of 61 mod l misses on every series; 2781 exact equations, 0 failures. | ARITHMETIC; "for every q" is HYPOTHESIS_ACTIVE |
| T-6 | FAIL | Reproduced on lane 13 only. Lane 5 top-six-block Z2 = 10.543 at 30,000,000 and 7.773 at 300,000,000 (critical 6.635); octave test at 300,000,000 gives 5.615. Lane 7: 4.533 at 30,000,000, then 8.237 at 300,000,000. Lane 13: 0.207 and 0.431. | MEASURED |
| T-7 | FAIL | No split of class +1 gives one multiplier per cell (T-7, T-7b, T-7d: 0 cells fit in every split on every lane) or a monic quadratic per cell (every eligible cell inconsistent). The whole class has no polynomial in T(q^2) of degree up to 4 or 5 at 300,000,000 entries (T-7c). | ARITHMETIC (inconsistent systems), MEASURED (mismatch rates) |
| T-8 | PASS | Lane 17, class -1, q = 11, 30,000,000 entries: 966 addresses, 0 not zero. The coincidence is isolated (3 of 61 primes on lane 17, 5 of 61 on lane 19), and the explanation's prediction on lane 19 at 300,000,000 entries held (q = 37, 41 vanish on 76 and 52 addresses; q = 43, 47, 53 do not). | ARITHMETIC; the explanation is HYPOTHESIS_ACTIVE |
| T-9 | PARTIAL | The block is lifted: his chats can be searched from here. 3 of 34 cases checked against the chat itself (B-04, B-05, B-14), 0 contradicted, B-05 only partly located. 31 not run. | OBSERVED |
| T-10 | PASS on every statement run; his meaning OPEN | T-10.1 to T-10.4 PASS, T-10.5 identification, T-10.6 baseline (IEEE 754) within 1e-7. Which "five" he meant is not settled by any message found. | ARITHMETIC |
| T-11 | PASS first half; second half BLOCKED | Degree-2 class-0 polynomials on lanes 37, 41, 43, 47, 53, 59: 0 mismatches, equal to the staircase pairs, no degree 1. The match to the level-6 lifts is BLOCKED on which lifts and weights. | ARITHMETIC |
| T-12 | PASS | Lane 41 quartic [21, 19, 6, 26], lane 43 quartic [1, 16, 0, 15] (constant term first), rank 4, 0 mismatches, cubic and quadratic inconsistent; 16 rows each (the record has 14). | ARITHMETIC |
| T-13 | PASS | q = 7 gives degrees 2, 2, 2, 3 on lanes 11, 17, 19, 23 with 5563, 5760, 5799, 118 rows; the same as q = 5. | ARITHMETIC |

Grades: ARITHMETIC = exact integer or rational computation; MEASURED = exact counts with an exact test statistic; OBSERVED = read from text; HYPOTHESIS_ACTIVE and SPECULATIVE as in the working rules.

## 2. Words used, in plain terms

- **lane l**: a prime l and the table of p(n) mod l, one array per lane.
- **address**: A = 24n - 1 for the index n of p(n).
- **class** of an address on lane l: the class of -A on lane l. Class 0 means l divides A (the casebook's "tower"), class -1 means -A is a non-residue mod l (the "law" class), class +1 means -A is a nonzero square mod l (the "pole" class).
- **T(q^2)**: Claude's reading of casebook B-34 and ledger L-52, an operator on a sequence f indexed by address: T f[A] = f[q^2 A] + (-3A/q) q^-2 f[A] + [q^2 divides A] q^-3 f[A/q^2], inverses mod l. The calibration C-B34 (section 4) reproduces all 7 casebook polynomials, which fixes the reading.
- **law multiplier**: (3/q) q^-2 (1 + q) mod l. **tower multiplier** (tow): lambda_q at odd depth from `square_relation_multipliers_by_lane_and_prime.csv`. **two-step product**: (T - law)(T - tow) applied to S = p mod l.
- **octave j**: the index range (2^j, 2^(j+1)].
- **level-6 newform**: a newform on Gamma_0(6) with Hecke eigenvalues a_h(q); its weight is 2k'.
- Items marked "Claude's" are my framings or candidates, not his text.

## 3. Row by row

### 3.1 T-1, T-2, T-4

T-1 and T-2 cannot run from here: they compare what a fresh agent does, and I am not one. To unblock T-1: a fresh agent on his word, given an object of his choosing (casebook 7.6 names this as the next test). To unblock T-2: his word to launch the two arms. T-4 is his call; I left it.

### 3.2 T-3

Towers CSV re-read (`T10_5b_T3_cell_output.txt`): 14 rows; lane 13 depths 1..4, lane 17 depths 1..4, lane 19 depths 1..3, lane 23 depths 1..3; every row has `zero_digits_of_p_on_the_whole_class` = 0. Depth 1 from my tables (class-0 rows, nonzero p mod l): lane 5 0 of 6000000; lane 7 0 of 4285714; lane 11 0 of 2727273; lane 13 2109831 of 2307692; lane 17 1656835 of 1764706; lane 19 1490135 of 1578948; lane 23 1239197 of 1304348; lane 29 398523 of 413793; lane 31 374345 of 387097. So class 0 is all zero on lanes 5, 7, 11 and mostly nonzero on lanes 13 to 31. PASS.

### 3.3 Generator and calibrations (gates for everything below)

- **G-1 PASS**: my blocked pentagonal-recurrence generator (`pgen.c`) against the bundle's scalar `p_mod.c` byte for byte, first 2,000,001 entries on lanes 5, 7, 11, 13, 17, 19, 23, 37, 59, and against exact integers for n up to 3000 (exact p(100) = 190569292): "G-1 total differing bytes/entries: 0". Times at N = 2,000,000, mine against the bundle: lane 5 648 ms against 13257 ms, lane 59 922 ms against 9301 ms.
- **Timing and the 25-minute rule**: lane 5 N = 1000000 290 ms; N = 10000000 3516 ms; estimate from that slice 30M about 18 s, 300M about 577 s. Measured: lane 5 at 300,000,000 in 369.025 s; lane 7 239.475 s; lane 13 250.801 s; lane 19 280.651 s. Tables: lanes 5, 7, 11, 13, 17, 19, 23 to 30,000,000 entries (14493 to 26290 ms each); lanes 29 to 59 to 12,000,000 entries (7032 to 15546 ms); lanes 5, 7, 13, 19 to 300,000,000 entries. Table sha256 are in `table_manifest.csv` and `table_manifest_300M.csv`.
- **C-B34 PASS** (operator and row convention): all 7 targets match with 0 mismatches. Lane 5 q=7 [2] on 239900 rows; lane 7 q=5 [5] on 493715; lane 13 q=5 [7] on 531693; lane 11 q=5 [1, 8] on 20945 (degree 1 fewest mismatches 18534); lane 17 q=5 [3, 9] on 1445 (1277); lane 19 q=5 [0, 1] on 1454 (1329); lane 23 q=5 [20, 19, 2] on 59 (52 at degree 1, 49 at degree 2). Coefficients are constant term first.

### 3.4 T-5: the closed form for the multiplier (PASS)

Claim (casebook): a candidate that fits all 61 primes on a lane. Series tested: S_odd(l) = (x;x)^(24-l) F and S_even(l) = (x;x)^23 F with F = 1 on lanes 5, 7, 13, E4^2 on 11, E4 on 17, E6 on 19, E4 E6 on 23: 14 series.

Printed results (`T5_cell_output.txt`):
- T-5.1, characteristic 0: "equations checked 2781 failures 0". The relation is exact over the integers with one integer lambda~_q per (series, q).
- T-5.2: "lambda mod lane equals the CSV value: compared 168 differences 0". Example, lane 5 even depth, q = 5, 7, 11: 23245050, 1322977768, -109174443828 (23245050 is the casebook's B-14 value, line "q = 5: lambda_q = 23245050").
- Deligne-type bound lambda^2 <= 4 q^(2k'-1): violations 0 of 182.
- T-5.3: each of the 14 series equals the Hecke eigenvalue of one level-6 newform times the character (3/.) (printed as d=+3), found on the fit primes q = 5, 7, 11, 13, 17, 19, 23, then checked on the hold-out primes q = 29, 31, 37, 41, 43, 47 in characteristic 0 (0 of 6 misses) and on all 61 CSV primes mod l (0 of 61 misses). All 14 PASS.
- T-5.4: a_h(2) = +-2^(k'-1) and a_h(3) = +-3^(k'-1) in all 14, the shape Atkin and Lehner give for a newform whose level is exactly divisible by 2 and 3.

**The forms** (weight 2k' = r + 2w - 1; r = 24 - l at odd depth and 23 at even depth, w the weight of F; form = PARI `mfeigenbasis` position, 1-based, in S_(2k')^new(Gamma_0(6))):

| Lane, depth | Weight 2k' | Form | a_2 | a_3 |
|---|---|---|---|---|
| 5 even | 22 | 2 | 1024 | 59049 |
| 5 odd | 18 | 3 | -256 | -6561 |
| 7 even | 22 | 2 | 1024 | 59049 |
| 7 odd | 16 | 3 | 128 | -2187 |
| 11 even | 38 | 1 | 262144 | 387420489 |
| 11 odd | 28 | 3 | -8192 | 1594323 |
| 13 even | 22 | 2 | 1024 | 59049 |
| 13 odd | 10 | 1 | -16 | 81 |
| 17 even | 30 | 1 | 16384 | 4782969 |
| 17 odd | 14 | 1 | 64 | -729 |
| 19 even | 34 | 1 | 65536 | 43046721 |
| 19 odd | 16 | 1 | -128 | -2187 |
| 23 even | 42 | 1 | 1048576 | 3486784401 |
| 23 odd | 20 | 1 | 512 | 19683 |

**Closed form**: lambda_q = (3/q) a_h(q) (mod l), with h the form in the row of the lane and depth. The (a_2, a_3) pair identifies the form without any labelling convention; LMFDB labels were not looked up.

**"Off by one, not wrong"**: the earlier search, which looked among level-1 forms only, is a correct technique whose candidate space lacked level 6, and the relation itself is exact (T-5.1). Something was missing inside a correct application.

**Overlap with existing methods, scoped**: the mechanism is Shimura's correspondence between T(q^2) on half-integral weight and T(q) on integral weight (Shimura 1973), with the shape of a_h at the primes dividing the level from Atkin-Lehner theory (1970). What this test adds is the identification of which level-6 newform and which character belong to each of the 14 series, with exact checks. The forms were found with PARI `mfinit` and `mfeigenbasis` (Belabas and Cohen 2018).

Grade: ARITHMETIC for the printed checks. That the form holds for every q beyond the 61 CSV primes and 6 exact hold-out primes is HYPOTHESIS_ACTIVE.

### 3.6 T-6: where the law-class zero share levels off (FAIL; reproduced on lane 13 only)

Set (preregistered): n in 1..N with A squarefree and class -1; zero means p(n) = 0 mod l. Test: exact Cochran-Armitage trend Z2 over the top six blocks (N/2^(i+1), N/2^i], and over absolute octaves; "levels off" means Z2 < 6.635, "still rising" means Z2 >= 6.635 with a positive sign. Critical values 6.635 (1%) and 10.828 (0.1%).

Calibration C-6, MATCH: lane 5 at 30,000,000 entries 11398575 addresses and 2361434 zeros, share 0.2071692; lanes 7, 13, 11 shares 0.1452663, 0.0772457, 0.0908708.

| Lane, N | Top-six-block Z2 (sign) | Octave Z2 (sign) | Reading |
|---|---|---|---|
| 5, 30,000,000 | 10.543 (+) | j = 19..23: 6.964 (+) | still rising |
| 5, 300,000,000 | 7.773 (+) | j = 22..27: 5.615 (+); descriptive j = 24..27: 1.080 (+) | block test rising, octave test levels off |
| 7, 30,000,000 | 4.533 (+) | j = 19..23: 1.327 (+) | levels off |
| 7, 300,000,000 | 8.237 (+) | j = 22..27: 8.166 (+) | still rising |
| 13, 30,000,000 | 0.207 (+) | j = 19..23: 0.066 (+) | levels off |
| 13, 300,000,000 | 0.431 (-) | j = 22..27: 0.224 (+) | levels off |
| 11 (control), 30,000,000 | 0.325 (-) | j = 19..23: 0.083 (+) | levels off |

Counts at 300,000,000 entries (addresses, zeros, share): lane 5 113986224, 23666263, 0.2076239; lane 7 119685595, 17421056, 0.1455568; lane 13 127013347, 9816575, 0.0772877. Octave shares j = 22..27: lane 5 0.2071272, 0.2072102, 0.2075753, 0.2075762, 0.2076121, 0.2076847 (partial j = 28: 0.2078361); lane 7 0.1454384, 0.1451567, 0.1453609, 0.1454931, 0.1455677, 0.1456336; lane 13 0.0775253, 0.0770986, 0.0772583, 0.0773259, 0.0773206, 0.0773166. All-ten-block statistic (descriptive): 9.793 (lane 5), 5.595 (7), 0.175 (13), 1.841 (11) at 30,000,000 entries and 21.118 for lane 5 at 300,000,000.

Verdict: the casebook's statement (share stops rising on lane 5 to 300,000,000 and on lanes 7, 13) holds as measured on lane 13 at both ranges. Lane 5 fails the primary test at both ranges and passes the octave test at 300,000,000. Lane 7 passes both tests at 30,000,000 and fails both at 300,000,000. The sources are `T6_main_cell_output.txt`, `T6_2_cell_log.txt`, `T6_3_cell_log.txt` and the octave CSVs.

**T-6.4 (descriptive, Claude's candidates; no pass or fail)**. Top block (N/2, N] at 300,000,000 entries against three limits: 1/l, l/(l^2-1), and S = 1 - prod_{i>=1}(1 - l^(1-2i)) cut at 8 terms (all three are Claude's candidates):

| Lane | Addresses | Zeros | Share | z2 against 1/l | z2 against l/(l^2-1) | z2 against S (8 terms) |
|---|---|---|---|---|---|---|
| 5 | 56993149 | 11838581 | 0.2077194 | 21225.9 | 130.3 (0.2083333) | 386.8 (0.2066645) |
| 7 | 59842845 | 8715055 | 0.1456324 | 3764.0 | 19.4 (0.1458333) | 24.2 (0.1454080) |
| 13 | 63506702 | 4907266 | 0.0772716 | 108.7 | 10.6 (0.0773810) | 4.9 (0.0773457) |

On lane 7 the top block at 30,000,000 entries sat at z2 0.1 from S (8 terms); at 300,000,000 it is 24.2. The top-block share is below l/(l^2-1) on every lane.

**T-6.5 (next node, preregistered in A3; the extrapolation is SPECULATIVE, Claude's)**. Weighted slope per octave over j = 22..27, in units of 1e-7, with exact standard error:

| Lane | Slope | Standard error | Fitted share at j = 27 | Octaves to l/(l^2-1) at constant slope (slope +1 se; -1 se) | Limit if the slope halves each octave |
|---|---|---|---|---|---|
| 5 | 805.1 | 339.7 | 0.2076945 | 7.9 (5.6; 13.7) | 0.2077750 |
| 7 | 823.8 | 288.2 | 0.1456380 | 2.4 (1.8; 3.6) | 0.1457204 |
| 13 | 100.2 | 211.9 | 0.0773206 | 6.0 (1.9; none) | 0.0773306 |

The increments between successive octaves have exact z2 below 6.635 in every case (largest 3.02, lane 13, octave 22 to 23). The constant slope and the halving slope are assumptions the numbers do not test.

**Next test nodes.** N = 600000000 is estimated at 1043 s = 17.4 min per lane (inside the 25-minute rule) and was not run: it adds one full octave, and with the standard errors above one octave cannot separate a constant slope from a halving one (Claude's judgement). A decisive range is about N = 10000000000: estimated 71018 s = 19.7 h per lane, table 10.0 GB. BLOCKED on compute (section 5).

### 3.7 T-7: class +1 split by a second class of the address (FAIL)

Claim: some split of the class +1 addresses by a second class of the address gives cells where one multiplier fits the single step T S[n] = mu S[n] with 0 mismatches.

**Where the text of "Update 53" came from.** `prereg.txt` was written before I found it, and says so ("this definition is mine"). It is in his chat f484a839, in Claude's message that ends with "Next tests, in order": "The +1 class: test whether it splits by a second class of the address (K = A on a sister lane) into pieces that each obey one multiplier." T-7 and T-7b used the class (-A/l') of the sister lane l'; T-7d (preregistered in A5 after the find) adds the residue A mod l' itself, which refines it.

Tests and results (30,000,000 entries on lanes 5, 7, 13 with lane 11 as control; q in 5, 7, 11, 13 other than the lane; class +1 with q^2 not dividing A; fit rule: every eligible cell has one multiplier with 0 mismatches and the eligible cells hold at least 90% of the rows):
- **T-7** (`T7_main_cell_output.txt`): best-multiplier mismatch rate equals chance 1 - 1/l for every split: whole class 0.800 (lane 5, q = 7), 0.857 (lane 7, q = 5), 0.923 (lane 13, q = 5), 0.908 (lane 11, q = 5). The finest split, A mod l^2, gives 0.798 (lane 5, q = 7), 0.855 (lane 7, q = 5), 0.918 (lane 13, q = 5) and 0.904 (lane 11, q = 5). No split fits for the same q on lanes 5, 7, 13.
- **T-7b** (A3), calibration 12 of 12 (lane, q) lines identical to the T-7 printout, every split printed: Part 1 (degree 1, including each (-A/l') for l' in 5, 7, 11, 13, 17, 19, 23 other than the lane): 0 cells fit in every split. Part 2 (monic quadratic per cell of at least 30 rows): every eligible cell inconsistent, 0 unique, 0 underdetermined, coverage 1.00. T-7b Part 1 FAIL, Part 2 FAIL.
- **T-7d** (A5), calibration 12 of 12 lines identical to the T-7 printout: splits A mod l' for l' in 5, 7, 11, 13, 17, 19, 23 other than the lane. Degree 1: 0 cells fit in every split on every lane; example lane 5, q = 7, A mod 23: 23 eligible cells, 0 fit, coverage 1.00, best mismatch rate 0.795. Degree 2: every eligible cell inconsistent (lane 5, q = 7, A mod 23: 23 eligible, 0 unique, 23 inconsistent, 0 underdetermined). "T-7d degree 1: FAIL", "T-7d degree 2: FAIL".
- **T-7c** (A4), whole class on the 300,000,000-entry tables: no polynomial of degree up to the largest testable one. Lane 5, q = 7: rows 2399001, 48959, 999, 20 for degrees 1 to 4. Lane 7, q = 5: 4937142, 197486, 7900, 315, 13 for degrees 1 to 5. Lane 13, q = 5: 5316922, 212678, 8506, 341, 13. Lane 13, q = 7: 2768077, 56491, 1153, 23. All inconsistent; largest testable degree 4 (20 rows), 5 (13), 5 (13), 4 (23). T-7c FAIL.
- **E-2** (exploratory, 30,000,000 entries): same picture; class 0 on lane 13 has degree 1 (q = 5: coefficient 3, root 10 = tower multiplier; q = 7: coefficient 5, root 8).

Grade: ARITHMETIC for the inconsistent systems, MEASURED for the mismatch rates. Class +1 has no multiplier and no small polynomial in T(q^2) under any split tried.

Claude's reading, SPECULATIVE and untested: a sequence from a form with poles (a weakly holomorphic form) would have no finite annihilating polynomial, because the Hecke operators act on an infinite-dimensional space there.

**Next test node (not run, named)**: T-7e, split S on class +1 into the Hecke orbit of the principal part and a holomorphic remainder and test the remainder for a finite annihilating polynomial. It needs the principal part written down first, which the casebook does not give.

### 3.8 T-8: the odd cell at lane 17, address prime 11 (PASS)

- **T-8.0 calibration**: "rows matched: 48 of 48" of `square_relation_two_multipliers_together.csv`.
- **T-8.1**: lane 17, class -1, q = 11, 30,000,000 entries, law 6, tow 15: addresses 966, two_step_not_zero 0, law_alone 848, tower_alone 920. It keeps vanishing. PASS.
- **T-8.2 context** (30,000,000 entries; class -1: addresses, not zero, law alone, tower alone): lane 17 q = 5: 22590, 20234, 20234, 21224; q = 7: 5880, 5222, 5222, 5550; q = 13: 495, 428, 428, 475. Lane 19 q = 5: 22737, 20656, 20656, 21556; q = 11: 972, 881, 881, 921. Lane 23 q = 5: 22957, 21861, 21932, 21964. Among these cells the product vanishes only at lane 17, q = 11.
- **Minimal polynomial** of T(11^2) on lane 17 class -1: degree 2 on 958 rows, coefficients [5, 13], that is T^2 + 13T + 5 = (T - 6)(T - 15) mod 17, so the two-multiplier product is the minimal polynomial itself at this q. Lane 17 q = 13: degree 2 on 491 rows, [6, 12].
- **Explanation (Claude's, found after the fact in E-1 and T-8.3, HYPOTHESIS_ACTIVE)**: on lane l, class -1, T(q^2) has minimal polynomial (T - law_q)(T - beta_q) with beta_q = (3/q) q^-2 a_h2(q), h2 the level-6 newform of weight l + 1 (lane 17: weight 18, (a_2, a_3) = (256, -6561); lane 19: weight 20, (a_2, a_3) = (-512, -19683)). The product (T - law)(T - tow) vanishes exactly when tow_q = beta_q, a coincidence between two correct level-6 eigenvalue sequences. Lane 17, q = 11: beta = 15 = tow. Lane 19, q = 37: beta = 15 = tow, law 0.
- **T-8.3 (is it isolated?) PASS**: the 61 primes q = 5..311 except the lane, with the CSV re-derived from the level-6 forms (0 differ on both lanes). Lane 17: C = 3 coincident primes, q = 11, 149, 191; share 0.0492 against chance 1/17 = 0.0588 and the bound 3/17 = 0.1765; exact P(X >= 3) = 0.7037; no residue class mod 17 filled. Lane 19: C = 5, q = 37, 41, 101, 137, 271; share 0.0820 against 1/19 = 0.0526 and 3/19 = 0.1579; P(X >= 5) = 0.2174; no class filled. "T-8.3 overall: PASS (the coincidences are isolated)".
- **T-8.4 (prediction preregistered in A2/A2b) PASS**: lane 19 at 300,000,000 entries, class -1, calibration lane 17 q = 11 reproduced (966, 0, 848, 920). Output (addresses, two_step_not_zero, law_alone, tower_alone): q = 37 (76, 0, 68, 66); q = 41 (52, 0, 46, 46); q = 43 (43, 40, 40, 42); q = 47 (29, 26, 26, 29); q = 53 (18, 17, 17, 17); the other primes 5 to 61 not zero (for instance q = 5 (227369, 209006, 209006, 215428)). P1 (q = 37, 41 vanish on at least 40 addresses) True; P2 (q = 43, 47, 53 do not) True. q = 41 was not part of what E-1 had seen; T-8.3 named it and T-8.4 tested it.

The remaining coincidence primes need larger tables: lane 19 q = 101 needs N = 3295569095 (estimated 13463 s = 224.4 min at 3300000000), q = 137 11155980815, q = 271 170799040895; lane 17 q = 149 15711397970, q = 191 42422432495. BLOCKED on compute (section 5).

### 3.9 T-9: re-attribute each case from the chat itself (PARTIAL)

Conversation search works from inside this session, so the casebook's stated block ("this chat cannot be searched from inside") is lifted. The casebook has 34 cases (B-01 to B-34). I read the pivot passages of three in chat f484a839:
- B-04: his remainder-of-5 message is in the chat, before the Claude text that turns it into an exact sum. No contradiction.
- B-05: his message listing the primes 2 3 5 7 11 13 and his message "PRIME POWERS BREAKSOUR SYSTEM REMENBER THE RRULES" are in the chat. The casebook's "pull in his partition work" and "follow the primes" wording appears in the chat only inside Claude's later skill and casebook text, not at the pivot turn: partly located.
- B-14: the module docstring "The closed forms are Claude's, found on 25 December 2026" is present in a cell of the chat. No contradiction.

31 cases NOT RUN. Next step for each: `read_conversation` at the cell or turn the case cites and compare its "what allowed it" with the words there. Searching for his words also returns Claude's later text that restates them, so the pivot turn itself must be read (friction F-9).

### 3.10 T-10: his "remainder of 5" (every statement PASS; his meaning OPEN)

**Where the lead is.** (S1) chat f484a839, his message of 24 Dec about 22:03: "... when all 17 of the mock data are applied, it jumps to the continuum with a remainder of 5, and this is an exact traversal ...". (S2) chat df230727, his message of 23 Dec about 13:20, cut off: "... they give you a continuum that is exact with a small remainder which is five and that". (S3) the same chat: Claude asked "Which five did you mean?" with readings (r1) five summands in the prototype's f, (r2) five coefficients in the continuum paper, (r3) a remainder near 5 x 10^-8; his reply "You get how you  my shit," has a word missing and the assistant declined to guess. No later message answers it. Every reading below is Claude's.

**Statements run** (`T10_main_cell_output.txt`, `T10_5b_T3_cell_output.txt`, `T10_5c_A2_estimates_cell_log.txt`):
- T-10.1 PASS, Z[x]/Phi_10: nonzero term indices [0, 1, 2, 3, 4], count 5; sum of terms (z^0..z^3) [0, -1, 1, -2]; B_5 = -4 * sum = [0, 4, -4, 8].
- T-10.2 PASS: for k = 1..60 the nonzero terms are exactly n = 0..k-1; B_1 = [4], B_2 = [0, 4].
- T-10.3 PASS, Z[x]/Phi_34: B_17 = [-4, 8, -4, 8, -8, 12, -8, 8, -4, 8, -12, 12, -8, 8, -8, 12], equals the document, 17 nonzero terms.
- T-10.4 PASS (the PROOF.md "five coefficients" reading): a_0..a_14 = [1, 1, -2, 3, -3, 3, -5, 7, -6, 6, -10, 12, -11, 13, -17]; a_1, a_2, a_3, a_5, a_8 = (1, -2, 3, 3, -6); sectors r to (n0, 24 n0 - 1, a): 1 to (1, 23, 1), 3 to (2, 47, -2), 4 to (8, 191, -6), 5 to (3, 71, 3), 9 to (5, 119, 3); majorant terms 1, 2, 1, 1/8, 1/256 with upper bound 4.128936827212 below 5; |a_n| <= 5 * 2^n for n up to 400 with sum |a_n| 2^-n = 2.846485511709; 5 * 2^n0 < 2^253 - 1 for n0 = 0..10.
- T-10.5 (identification, no pass or fail on his meaning): R = 5008876323699951171875/99341816764966045325620936704 = 0.00000005042062, gcd 1, numerator 5^25 * 7^5, denominator 2^28 * 3^20 * 2531 * 41934839. The exact remainder of the five-summand sum at q = 1/3 + i/4 is 0.00000000017032 (first omitted term j = 5), R is at least that remainder (True) and R / remainder = 296.019. T-10.5b (Claude's identification after the fact): R (1 - |q|^11) / |q|^25 = 117649/729 = (7/3)^6, with 4 (1 - |q|) = 7/3, so R = sum over i >= 0 of |q|^(25 + 11 i) (7/3)^6, a geometric tail whose ratio |q|^11 = |q|^(6^2 - 5^2) is the step from j = 5 to j = 6; (j - 5)(j - 6) >= 0 gives the bound for every j >= 5. T-10.5c: the largest of 1/|(-q;q)_j|^2 over j = 0..40 is 1.000000000 at j = 0, against (7/3)^6 = 161.384088 (j = 1..40: smallest 0.482006, largest 0.549996). How the prototype built R stays BLOCKED on the prototype file, which is not among my inputs.
- T-10.6, baseline (IEEE 754), not a result path: k = 5 direct -0.4721359549995796+6.155367074350515j, |direct - table| = 6.627e-09; k = 17 direct -1.7724742769483868+11.268285679040625j, |direct - table| = 3.199e-09; both within 1e-7 of the document's table.

"Five" appears in each reading: five nonzero terms in Z[x]/Phi_10 (T-10.1), five summands j = 0..4 (T-10.5), five sectors r = 1, 3, 4, 5, 9 (T-10.4), and R near 5 x 10^-8. The runs cannot say which one he meant. Needs his one-line answer.

### 3.11 T-11, T-12, T-13

**T-11 first half PASS** (class 0, q = 5, 12,000,000 entries, rows n up to N/q^4): one monic degree-2 polynomial per lane with 0 mismatches, no degree 1, equal to the staircase pairs. Lane 37 T^2+4T+32 on 498 rows (record 404; degree-1 fewest mismatches 472); lane 41 T^2+1T+35 on 450 (record 365; 431); lane 43 T^2+35T+28 on 429 (349; 414); lane 47 T^2+11T+45 on 392 (320; 377); lane 53 T^2+27T+14 on 348 (285; 333); lane 59 T^2+10T+50 on 312 (256; 302). The polynomials equal the record's; the row counts differ. **Second half (equal characteristic polynomials with the level-6 lifts) BLOCKED**: the casebook names no lift, weight or form, and the staircase CSV (columns lane, euler_power_r, vanishing_order_m, k_rem, class_0_dim, class_minus1_weight, class_minus1_dim, verified_status) has no lift column. To unblock: the relayed update's lift table or his statement of the weights.

**T-12 PASS** (class -1, q = 5, 12,000,000 entries, rows n up to N/q^8): lane 41 quartic coefficients (c0..c3) [21, 19, 6, 26], that is T^4+26T^3+6T^2+19T+21; lane 43 [1, 16, 0, 15], that is T^4+15T^3+16T+1; each on 16 rows (the record has 14), rank 4, 0 mismatches, cubic inconsistent, quadratic inconsistent. The relayed update's own polynomials were not available to me, so equality with them is not checked.

**T-13 PASS** (30,000,000 entries, class -1): q = 7 against q = 5. Lane 11: degree 2, 5563 rows, [2, 10] (q = 5: degree 2, 20945, [1, 8]). Lane 17: degree 2, 5760, [0, 13] (q = 5: 2, 21686, [3, 9]). Lane 19: degree 2, 5799, [9, 9] (q = 5: 2, 21827, [0, 1]). Lane 23: degree 3, 118, [6, 8, 18] (q = 5: 3, 882, [20, 19, 2]). Same degrees, each with at least 100 rows.

## 4. Operator calibration and what depends on it

T(q^2) is Claude's reading. C-B34 (3.3) reproduced all 7 casebook polynomials and row counts with 0 mismatches, so T-8, T-11, T-12 and T-13 are run with the reading confirmed, not flagged "unconfirmed". The two-multiplier CSV was reproduced on 48 of 48 rows (T-8.0).

## 5. BLOCKED and what would unblock it

| Item | Blocked on | Unblocks with |
|---|---|---|
| T-1 transfer test | a fresh agent with an unseen object | his word to launch one; the object of his choosing |
| T-2 blind runs | agents are launched only on his word | his word |
| T-6 decisive range, N about 10000000000 | compute: 71018 s = 19.7 h per lane, table 10.0 GB | a run allowance beyond the 25-minute rule, or a faster generator |
| T-6 N = 600000000 (1043 s = 17.4 min per lane) | not blocked; not run (3.6) | a go from the coordinator |
| T-8.4 other coincidence primes (lane 19 q = 101, 137, 271; lane 17 q = 149, 191) | compute: q = 101 alone needs N = 3295569095, 13463 s = 224.4 min at 3300000000 | the same |
| T-9, 31 cases | not blocked; budget | `read_conversation` at each cited turn |
| T-10, which "five" | his answer | one line from him |
| T-11 second half | which lifts and weights | the relayed update's table or his statement |
| T-12 equality with the update's polynomials | the update's text | the same |
| T-4 | his call | his decision |

## 6. Friction as tests (node, claim, test, pass, fail, status)

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| F-1 generator | my generator equals the bundle scalar and exact integers | G-1 on 9 lanes at 2,000,000 entries and exact p(n) for n up to 3000 | 0 differing bytes | any difference | PASS after one fix: the first build zeroed p(0); G-1 caught it, the fix `if (idx == 0) continue;` was made and the rerun gave 0 differences |
| F-2 T-8.4 row rule | A2's rows (q^2 not dividing A) reproduce the lane 17 calibration | first T-8.4 cell | (966, 0, 848, 920) | other | FAIL then PASS: it printed (958, 0, 841, 912); the parent preregistration has no q^2 condition; A2b restored the parent's convention and the rerun gave (966, 0, 848, 920) |
| F-3 T-7 printout | the T-7 printout shows every preregistered split | T-7b recomputes with every split printed and must reproduce the T-7 lines | 12 of 12 lines identical | any difference | PASS: 12 of 12; the printout had "A mod q", not in `prereg.txt`, and lacked the per-l' splits |
| F-4 Update 53 text | my T-7 definition equals the Update 53 wording | search his chat for the wording | same split family | different | PASS with a gap, closed: the wording names the address read on a sister lane; A mod l' was not covered; T-7d ran it (FAIL, section 3.7) |
| F-5 chat access | T-9 and T-10 are blocked because the chat cannot be searched | call conversation search | no hit | hits | FAIL of the claim: search works; both rows partly unblocked |
| F-6 T-10.5b remark | "largest 1/|(-q;q)_j|^2 over j <= 40 is far below it" | T-10.5c computes it | below (7/3)^6 | not below | PASS: 1.000000000 at j = 0 against 161.384088; the remark had no printed support when written |
| F-7 A2 sentence | "the other coincidence primes need N above 10^10" | T-10.5c computes N = 15 q^4 / (((l-1)/(2l)) (1 - 1/q^2)) | above for each | not above | FAIL for q = 101 on lane 19 (N = 3295569095, above 10^10 False); the others are above; A2b corrects it |
| F-8 first T-6.2 cell | the octave tables print for every octave | first T-6.2 cell | runs | error | FAIL then PASS: ZeroDivisionError on octave j = 0, which holds no addresses; guard added; printed numbers equal the rerun's |
| F-9 T-9 circularity | searching his words finds the pivot | search, then read the hit | hit is his message | hit is Claude's later text | PENDING: it can return Claude's later text that restates his words; the pivot turn must be read with `read_conversation` |
| F-10 residue symbols | the Legendre classes can be computed without Euler's criterion or a Fermat inverse | residue tables and Jacobi reciprocity, inverses by `pow(a, -1, m)`; checked by C-6 MATCH and C-B34 7 of 7 | match | mismatch | PASS |

## 7. Rule conflicts

1. The bundle's verifier and the casebook's original cell use Euler's criterion, and the working rules forbid Fermat inverses and Euler-criterion powers. I used residue tables and Jacobi reciprocity, with inverses by `pow(a, -1, m)` (F-10).
2. The casebook says T-9 and T-10 are blocked because the chat cannot be searched; it can (F-5).
3. The brief's list of read-only inputs does not name `/home/claude/bundle_x/...`; I read `p_mod.c` there. The folder is an extraction of the uploaded bundle made on 2026-12-25 18:23 by an earlier session. I did not write there. If the coordinator wants it excluded, G-1 can be rerun against a copy extracted from the upload.
4. The brief says all deliverables other than REPORT.md and MANIFEST.md are written from cells. `pgen.c` was first created with the Write tool, fixed with Edit, then re-saved from a cell with identical bytes.

## 8. What ran without a preregistration, and what came after the fact

- **E-1** (T-8 root analysis) and **E-2** (T-7 minimal-polynomial degrees) ran before addendum A1 and are exploratory. The T-8 explanation came from E-1 and T-8.3 after the fact, then the T-8.4 prediction was preregistered (A2) and run.
- **D-1** (T-6.4, three candidate limits on lanes 7 and 13 at 300,000,000) ran before A3 and is descriptive; the candidates are Claude's.
- **T-6.5** is SPECULATIVE by construction (A3).
- **T-10.5 and T-10.5b** identify the prototype remainder after the fact; they test no claim of his.
- The 6 x 10^8 run and T-7e were not run.

## 9. Literature

- Shimura, G. (1973). On modular forms of half integral weight. Annals of Mathematics, Second Series. https://doi.org/10.2307/1970831 (record: https://portal.mardi4nfdi.de/wiki/Publication:2562105).
- Atkin, A. O. L. and Lehner, J. (1970). Hecke operators on Gamma_0(m). Mathematische Annalen 185, 134-160. https://link.springer.com/doi/10.1007/BF01359701
- Belabas, K. and Cohen, H. (2018). Modular Forms in Pari/GP. arXiv:1810.00547. https://arxiv.org/abs/1810.00547

## 10. Worth remembering (for the coordinator; each with where it was learned)

1. T-10 lead locations and the closed form R = |q|^25 (7/3)^6 / (1 - |q|^11): his chats f484a839 (24 Dec about 22:03) and df230727 (23 Dec about 13:20, cut off, garbled answer to "which five"); R from T-10.5b.
2. Conversation search works from inside a session, so T-9 and T-10 are open to work: learned by calling it (F-5).
3. The text behind "Update 53" is in chat f484a839 (Claude's message ending "Next tests, in order"), not in any file: learned in the T-7 re-check.
4. The multiplier is lambda_q = (3/q) a_h(q) mod l with h a level-6 newform (table in 3.4): T-5.
5. The T-8 cell is a chance coincidence of two correct level-6 eigenvalue sequences; its prediction on lane 19 held: T-8.3 and T-8.4.
6. The generator makes the table for lane 5 to 300,000,000 in 369.025 s (lanes 7, 13, 19: 239.475, 250.801, 280.651 s); lane 5 at N = 2,000,000 took 648 ms against 13257 ms for the bundle's scalar: G-1.
7. T-6: lane 5 and lane 7 still rising at 300,000,000 by the primary tests, lane 13 flat.
8. T-7: class +1 has no multiplier and no polynomial of degree up to 5 under any split tried.

## 11. Run index (run id: cell description)

- run_jvqretex7fkrhe9x0xapfk09be: casebookT prereg: write preregistration text and sha256 before any test runs
- run_63vywvk1jawtsm1t2cf7zmcw1c: casebookT G-1 rerun: fixed generator (p(0) seed) verified against bundle scalar and exact integers, timed on 1M and 10M
- run_te1x5r9hq6f7taxdzktwsf9584: casebookT tables: generate p(n) mod l for lanes 5-23 to 30M and lanes 29-59 to 12M with the verified generator
- run_rv0t99fwp80wkt6aqnpdbt45np: casebookT table 300M: generate p(n) mod 5 to 300,000,000 for T-6 (timed estimate 577 s)
- run_1mbe78ba6ck4q014bnze3g5y93: casebookT C-B34 + T-8 + T-11 + T-12 + T-13 + T-3: operator calibration, 48-row check, lane 17 at 30M, degrees, class-0 polynomials
- run_fq2takagb2pcqx0m6t25byp6td: casebookT T-6: law-class squarefree zero share by top-anchored blocks, lanes 5, 7, 13, 11 at 30M and lane 5 at 300M, exact trend statistics
- run_swv2dts4s367acwkkz1nybtea9: casebookT T-5 env probe: cypari import, level-6 newform spaces, rational eigenforms of weight 10 to 42
- run_hh7dy68sz4r50s31jctyye96t0: casebookT T-5: exact eigenvalues of the square relation in characteristic 0, link to the CSV, identification with level-6 newforms (fit on 7 primes, hold-out on 6 exact and 61 mod l)
- run_1rghvsdj5vyx4spacyck9mnmj6: casebookT T-7: class +1 split by a second class of the address, single multiplier per cell, lanes 5, 7, 13 (11 control), q in 5, 7, 11, 13
- run_zh01cy6nvms543ztd4ba9wgdn3: casebookT T-7 next node: minimal polynomial degree of T(q^2) on class +1 and class 0, lanes 5, 7, 13, 11, q = 5, 7 (30M tables) (E-2)
- run_xbfqgnjfyyvbbxzp96hfvvefj2: casebookT T-8 why: roots of the minimal polynomial of T(q^2) against law and tower multipliers on lanes 17, 19, 23, q = 5..29 (E-1)
- run_j93swyhcyyaz4j7kmqagmq39k3: casebookT T-8 follow-up: second root against level-1 weight l+1 cusp eigenvalues (lanes 11, 17, 19), twists d and q^c (E-1)
- run_r55vza224t0bmrvkemszb5kfd6: casebookT T-8 follow-up 2: search the second root beta_q over rational newforms of level 1, 2, 3, 6 and weights 2 to 60 with twists d and q^c (E-1)
- run_1kex9zkzxxbecdwbcjzv2n2x3x: casebookT addendum A1: write the preregistration addendum for T-10, T-6.2, T-8.3, T-3 and T-9 and record its sha256
- run_w4dhjev3yz2t0k2ax0wk62back: casebookT T-10: exact packets in Z[x]/Phi_2k (k=1..60, order 10 and 34), the PROOF.md five-coefficient statements, the prototype remainder R, baseline (IEEE 754) endpoint check
- run_mnsezkp4cv2xect5604fa86wz3: casebookT T-10.5b closed form of the prototype remainder R, T-3 re-read of the towers CSV, and log copies of earlier cell outputs
- run_ztmyx8kdnms9sc8ktv4dr49ye8: casebookT T-8.3: second root of the lane 17 and lane 19 class -1 minimal polynomial against the tower multiplier at every prime q up to 311 (level-6 newforms from PARI)
- run_saxd6y8wp27ynqxr76evarhqzy: first T-6.2 cell, failed with ZeroDivisionError at the CSV step (F-8)
- run_awdaqdsrnkmn6fq7fhvpgrdcdk: casebookT T-6.2 rerun: absolute-octave shares and trends on lane 5 at 300,000,000 and on lanes 7, 13 and control 11 at 30,000,000, with CSV and log written
- run_rrrc9fzp9d9zwag6h52494ps0a: casebookT T-6.3: build the lane 7 and lane 13 tables to N = 300,000,000 with my generator (one at a time, nice 10) and run the top-six-block and octave trend tests on each
- run_tvt5tvc9hbcyyy9vpms91cb13p: casebookT addendum A2: write the preregistration of the T-8.4 prediction (lane 19, q = 37 and 41 vanish, q = 43, 47, 53 do not) and record its sha256
- run_khg8f1mpwjakf33xbcajm7gv8s: first T-8.4 cell, stopped at its calibration (F-2)
- run_dwnv7k7gw3ayq0gswxxh04kvkk: casebookT T-8.4 corrected: addendum A2b (row convention of the parent preregistration), lane 17 calibration, lane 19 table to N = 300,000,000, two-multiplier product at q = 5 to 61
- run_c9y9733dhkb92v5y3bn6w4phk7: casebookT T-6.4 descriptive: exact top-block (N/2, N] zero share against three candidate limits (1/l, l/(l^2-1), 8-term product) on lanes 5, 7, 13 at N = 300,000,000
- run_15jwe6zh3jktg5mm8x746h5wgw: casebookT addendum A3 (preregistration of T-6.5 and T-7b, written before they run), T-6.5 octave slopes and extrapolation (SPECULATIVE), byte copies of earlier run outputs into logs
- run_f9af86w6c8q811cmrw7hjtc5n9: casebookT T-7b: class +1 splits re-run with every split printed (calibrated against the T-7 printout), then the per-cell monic quadratic next node, lanes 5, 7, 13, 11 at 30M
- run_s3209fg3sr2bxn9x8q82s7te8d: casebookT T-7c: addendum A4, then whole-class +1 monic polynomial search up to degree 5 on the 300M tables (lanes 5, 7, 13), calibrated on the 30M tables against the E-2 counts
- run_c56bwpczm97yybcthvq194x6pf: first T-10.5c cell (seconds printed with a stray leading point)
- run_vh0j88av0e8q4s2224n6t4fymm: casebookT T-10.5c rerun with the seconds field fixed (the first run printed seconds with a stray leading point), same checks and estimates
- run_c88ys6a3e08jjxx275r0ck5y8f: casebookT T-7d: addendum A5 (Update 53 wording found in the chat), then class +1 split by the address read on a sister lane (A mod l' for l' in 5, 7, 11, 13, 17, 19, 23 minus l), degree 1 and per-cell degree 2, 30M tables
- run_kjtd8c6g8ts5gbar38e537gvn1: casebookT sources: write sources.txt (read-only inputs with sizes and sha256, his chats read by conversation search, literature, software) and count the casebook cases for T-9
- The environment for PARI, `casebookt-pari.0d15a4519f9a`, was made with `env_create` (no package added to the project environment).
