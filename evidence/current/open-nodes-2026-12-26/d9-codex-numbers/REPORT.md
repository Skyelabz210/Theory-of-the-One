# D9 / P9: the Dresden Codex numbers modulo 12 (agent codexD9)

**Result.** D9 on the register's literal rule (every table passes) is FAIL (ARITHMETIC). 4 of the 9 core tables pass (N1 7 of 7 numbers, N2 12 of 12, W4 13 of 13, W5 8 of 8); 5 fail (N3, W1, W2, W3, W6). Over the union of the core tables 45 of 146 distinct numbers carry a prime factor above 7 that is +-5 mod 12. The register's own P9 numbers pass: their primes from 11 up are exactly 13, 23 and 73. Slip test (D9d): of the 32 failing eclipse numbers (W1), 30 equal his corrected value; the 2 that differ (353, 1748), and the failing lower step 178 (W2), are on the unaltered page image as transcribed (12 of 12 readings at places where his transcription and his corrected chronology differ), so the slip hypothesis is REJECTED_BY_GATE for them. The image test for N3 and for three W6 numerals is BLOCKED (B2, B3). Table in section 1.1, printed output in section 2.

Written 2026-12-26 for Anthony Diaz's register (Working laws, Part VI, node D9 "Codex numbers", observation P9).
Preregistration: `D9_prediction.md`, sha256 `0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43` (written and hashed before any table number was factored). The scripts `D9_factor_tables.py`, `D9_extensions.py`, `D9_slip_test.py`, `D9_image_readings.py` and `D9_cofactors.py` refuse to run if the file differs; the logs of the first four print "prediction sha256 verified" and the cofactor script checks without printing; `D9_rules_check.py` only reads the scripts.
Evidence grades used: ARITHMETIC (exact integer or exact rational result of a script), OBSERVED (read by eye by this agent on the unaltered page image), HYPOTHESIS_ACTIVE, REJECTED_BY_GATE.

## 0. Words used

- D9 is the test node; P9 is the observation it tests. A prime "above 7" is a prime p >= 11. "+-1 mod 12" means p mod 12 is 1 or 11 (the register calls such a prime bright); "+-5 mod 12" means p mod 12 is 5 or 7 (dark). Register law S4: a prime p >= 5 divides some star number S_n = 6n(n-1)+1 exactly when p is bright.
- The register's rule (Part VI): PASS = "holds on all numbers"; FAIL = "a prime factor = +-5 mod 12 above 7 (17, 19, 29, 31, 41, 43, 53, 67, 79, 89 and so on): the hypothesis is dropped".
- His transcription table (asked for on 5 Dec 2026) is not among the files of this job (see BLOCKED B1). A "table" below is a named set of numbers taken from one source file by one rule, fixed in the preregistration. Core tables (the verdict): N1, N2, N3, W1 to W6. N = numbers his files name as codex numbers; W = numbers his files write as read from the pages.
  - N1: the register's P9 list 260, 365, 584, 780, 819, 11960, 18980. N2: his closing spans and cycles (README finding 4, CODEX_PIECES section 1), 12 numbers. N3: the F24 correction numbers 33280, 35620, 68900, 185120.
  - W1: `transcribed_upper` of his 69-station eclipse CSV (68 numeric). W2: `transcribed_lower_step` of the same file. W3: Venus pages F46 to F50, 4 steps and 20 running totals. W4: F24 right-hand table 2920 x k (k = 1 to 12) and the ring number 2200. W5: F63 to F64 lower table 91 x k (k = 1 to 8). W6: `value` column of `shell_columns_proposed.csv` (22 rows).
  - Reported beside the verdict: X1 `corrected_upper`, X2 `corrected_advance`, X3 `transcribed_upper_advance` (absolute value), X4 Dresden Long Counts of the literature file, X5 codex periods of `integers_and_periods.csv`, X6 period constants of the Rust sources, X7 distinct `table_maya_day`, S1 single digits. Controls (not Codex): M1 ten monument intervals, M2 monument Long Count day numbers.
- Positional numeral convention: place values 1, 20, 360, 7200, 144000 from the right (third place 18 x 20 = 360); 1.13.4.0 = 11960, 6.2.0 = 2200. A number is counted once per table in the verdict; every row is kept in the CSV.
- Test nodes: D9a star numbers; D9b Safe Basis lanes; D9c primes above 13 with exact chances; D9d slip test; D9e pass rate against generic integers. "M1" below as a chance model is 2^-k (k = number of distinct primes >= 11 in the table); "M2" is the exact hypergeometric chance C(B,k)/C(N,k) over the N primes in [11, largest prime found], B of them bright; "M3" treats each number n as an independent uniform integer in [1, n] (the control for D9e). Not to be confused with the control tables M1 and M2 of section 3.3 of the preregistration; where both occur the text says "chance model" or "control table".

## 1. Results

### 1.1 D9 on the register's literal rule: FAIL (ARITHMETIC)

5 of the 9 core tables contain a prime above 7 that is +-5 mod 12; 4 do not. Over the union of the core tables: 146 distinct numbers, 45 of them fail, 66 distinct primes >= 11 occur (K = 66). By the register's own rule a FAIL drops the hypothesis. The two tables that carry the register's own numbers pass (N1 and N2); so do the two tables that are multiples of one period (W4 = 2920 x k, W5 = 91 x k).

| table | distinct numbers (rows) | pass | fail | k primes >= 11 | chance 2^-k | exact chance M2 | verdict |
|---|---|---|---|---|---|---|---|
| N1 register P9 list | 7 | 7 | 0 | 3 (13, 23, 73) | 1.250e-1 | 21/170 | PASS |
| N2 closing spans and cycles | 12 | 12 | 0 | 3 (13, 23, 73) | 1.250e-1 | 21/170 | PASS |
| N3 F24 corrections | 4 (5) | 1 | 3 | 4 (13, 53, 89, 137) | 6.250e-2 | 11/261 | FAIL |
| W1 eclipse, written upper numbers | 68 | 36 | 32 | 50 | 8.881e-16 | 1.967e-16 | FAIL |
| W2 eclipse, written lower steps | 4 (69) | 3 | 1 | 4 (37, 59, 89, 157) | 6.250e-2 | 91/2728 | FAIL |
| W3 Venus F46-F50 steps and totals | 23 (40) | 18 | 5 | 13 | 1.220e-4 | 15149909/307999027518 | FAIL |
| W4 F24 right table and ring | 13 | 13 | 0 | 2 (11, 73) | 2.500e-1 | 9/34 | PASS |
| W5 F63-F64 lower table | 8 | 8 | 0 | 1 (13) | 5.000e-1 | 1/1 | PASS |
| W6 proposed numerals | 18 (22) | 14 | 4 | 10 | 9.765e-4 | 1781897842940017/2504402157165443775 | FAIL |

Pass counts include the numbers with no prime above 7 (vacuous passes): W1 34 + 2, W3 14 + 4, W6 5 + 9. The chance columns are truncated decimals printed by the run (section 2.1). Reported beside the verdict (not in it): X1 corrected upper numbers 36 of 69 pass, 33 fail; X2 corrected advances 177 and 148 pass, 178 = 2*89 fails; X5 codex periods 7 of 7 pass; X4 literature Long Counts 8 of 22 pass; controls M1 5 of 10 pass, M2 34 of 74 factorable numbers pass (one row is the number 0, not factored; one row at or above 3.317e24 was not factored). Full table in section 2.1.

### 1.2 The failing numbers (ARITHMETIC; each with the offending prime and its residue mod 12)

- N3 (3): 35620 = 2^2*5*13*137 [137 = 5]; 68900 = 2^2*5^2*13*53 [53 = 5]; 185120 = 2^5*5*13*89 [89 = 5]. 33280 = 2^9*5*13 passes. All four are multiples of 260 with cofactors 128, 137, 265 = 5*53, 712 = 2^3*89 (D9_cofactors_log.txt), and each is k x 584 - c: 57 x 584 - 8, 61 x 584 - 4, 118 x 584 - 12, 317 x 584 - 8.
- W2 (1): 178 = 2*89 [89 = 5], at station 23 only.
- W3 (5): 326 = 2*163 [163 = 7]; 820 = 2^2*5*41 [41 = 5]; 1160 = 2^3*5*29 [29 = 5]; 2078 = 2*1039 [1039 = 7]; 2572 = 2^2*643 [643 = 7]. All 20 totals equal the running sum of the four steps 236, 90, 250, 8 and the last total is 2920 = 5 x 584 (D9d, W3 block).
- W6 (4): 380 = 2^2*5*19 [19 = 7]; 1806 = 2*3*7*43 [43 = 7]; 21920 = 2^5*5*137 [137 = 5]; 55339760 = 2^4*5*7*17*5813 [17 = 5, 5813 = 5].
- W1 (32): listed with factorisations in section 2.1.

### 1.3 What passes and what the failing numbers have in common (HYPOTHESIS_ACTIVE for the explanation; the counts are ARITHMETIC)

Every number of N1 and N2 is a cycle number (260, 365, 584 or 819) times a cofactor whose primes lie in {2, 3, 7, 23, 73}: cofactors 1, 3, 7, 8, 28, 46 = 2*23, 73, 146 = 2*73, 224 = 2^5*7 (D9_cofactors_log.txt). N2 adds five numbers to N1 (1820, 2920, 7280, 37960, 58240); each is such a multiple. The failing N3 numbers are also multiples of 260, but their cofactors 137, 265 and 712 bring in 137, 53 and 89. The running sums of the eclipse table and the Venus table behave like generic integers: W1 has 36 passes where independent uniform integers of the same sizes give 32.746 on average (upper tail 0.250895); X1 has 36 where 33.215 are expected (0.289997); W3 has 18 where 13.246 are expected (0.030042). Pass counts clearly above the generic rate occur only for N2 (upper tail 0.000290) and W4 (2.325e-5), the two tables that are products of cycle numbers (section 1.4, D9e).

### 1.4 Extension nodes (each with its preregistered pass and fail)

- D9a star numbers: PASS (ARITHMETIC). All 66 core primes >= 11 were tested; 65 are <= 10000 and for them the search n = 1..p covers a full period: bright 33, each divides some S_n; dark 32, none divides any S_n; exceptions to "divides some S_n iff +-1 mod 12": none. The one core prime above 10000, 10039 (7 mod 12), was searched over n = 1..10039: no S_n. Over all tables: primes <= 10000 bright 157 (all divide some S_n), dark 142 (none). Core primes that are themselves star numbers: 13 = S_2, 37 = S_3, 73 = S_4, 181 = S_6, 337 = S_8, 433 = S_9. N1's primes: 13 = S_2; 73 = S_4; 23 is not a star number and divides S_7 = 253 = 11*23 (least n = 7). S_77 = 35113 = 13*37*73 checked. File `D9_star_check.csv` has every prime of every table (537 primes).
- D9b Safe Basis lanes: PASS (ARITHMETIC). Lane 11 divides no number of N1 or N2. N1 and N2 use the lanes 2, 3, 5, 7, 13 (N1: 2 divides 5 of 7 numbers, 3 divides 2, 5 divides 5, 7 divides 1, 13 divides 5; N2: 10, 2, 10, 4, 9 of 12) and none divides by 11. Lane 11 occurs in other core tables: W1 6 numbers (2244, 3278, 4488, 9537, 10571, 11781), W3 1 (2662), W4 2 (2200, 32120), W6 2 (220, 2193400); all per-table counts in section 2.2 and `D9_lanes.csv`.
- D9c primes above 13: PASS on N1 (ARITHMETIC): the primes >= 11 of N1 are exactly 13, 23, 73, so 23 and 73 are the only primes above 13 in N1 (and in N1 union N2). Over the whole core set the answer is no: 66 primes >= 11, 64 of them above 13 (31 bright, 33 dark); 62 of them are neither 23 nor 73; the 33 dark ones (17, 19, 29, 31, 41, 43, 53, 79, 89, 101, 137, 149, 163, 173, 211, 223, 257, 269, 281, 293, 353, 439, 593, 643, 691, 967, 1039, 1063, 1181, 1277, 3041, 5813, 10039) are the failing primes. Over all 19 tables, 537 primes >= 11 occur, 259 of them +-5 mod 12 (section 2.1). Exact chances for the seven N1 sizes, each number an independent uniform integer in [1, n] (code checked against exhaustive enumeration on three small cases, section 2.2): all seven 13-smooth 1.262e-5; all seven {2,3,5,7,11,13,23,73}-smooth 5.049e-5 (the set of primes above 13 inside {23, 73}; equal to {23, 73} exactly 9.050e-6); the set of distinct primes above 13 has at most two members (any two primes) 0.008482 (0 primes 1.262e-5, 1 prime 0.000538, 2 primes 0.007931); at most two members and all +-1 mod 12 0.001696; chance model 2^-3 = 0.125000; M2 = C(9,3)/C(17,3) = 21/170 = 0.123529. No threshold is applied to these. Exact fractions in `D9_N1_chances.txt`.
- D9d slip test: the preregistered prediction (a failing number that differs from his corrected value sits at a broken chain, the page gives the corrected value) FAILS on all three parts; no slip was found (section 1.5).
- D9e pass rate against generic integers: PASS for N2 and W4 only; FAIL for N1, N3, W1, W2, W3, W5, W6 at the preregistered threshold 0.05/9 = 1/180 (exact upper tails: N1 0.015057, N2 0.000290, N3 0.868563, W1 0.250895, W2 0.643001, W3 0.030042, W4 2.325e-5, W5 0.025821, W6 0.071929).

### 1.5 D9d: are the failing numbers transcription slips? No for the eclipse table W1 and W2 (ARITHMETIC for the chain; OBSERVED for the page); N3 and three W6 numerals BLOCKED (B2, B3)

Data-level (his station CSV, 69 stations; station 27 is "?"): 68 stations have a readable transcribed upper; at 9 of them it differs from his corrected upper (stations 1, 2, 4, 6, 10, 12, 14, 15, 24; differences -20, -1, -5, -1, +6, -80, +720, -1, +1). 32 of the 68 transcribed uppers fail D9; only 2 of those 32 differ from their corrected value (353 at station 2, corrected 354, which passes; 1748 at station 10, corrected 1742 = 2*13*67, which also fails with 67 = 7). The other 30 failing numbers equal their corrected values, so a slip cannot explain them; his corrected table itself has 33 failing numbers of 69, and 31 of the 68 stations fail in both the transcribed and the corrected column.
- Chain rule as preregistered (upper(i) - upper(i-1) = lower_step(i) at the station): the two differing numbers sit at broken links (+19 at station 2, +6 at station 10), but 8 of the 30 equal-to-corrected failing numbers also sit at a broken link (stations 7, 11, 13, 25, 26, 37, 50, 52). Literal verdict FAIL. Cause (ARITHMETIC): a link contains the previous upper number and the lower step, so a slip at station 10 also breaks the link at 11 (-6) and a slip at 12 breaks the link at 13 (+80), and the lower step reads 177 where the corrected advance is 178 at stations 6, 14, 29, 37, 52, 60.
- Refined rule (written after reading the station table; Claude's choice): a station is a slip candidate when its forward vote u(i-1) + L(i) and its backward vote u(i+1) - L(i+1) agree on one value different from the written number. Result: 0 of the 30 equal-to-corrected failing numbers have the signature; station 10 has it (both votes 1742 = the corrected value); station 2 does not (forward vote 334 because station 1 is also off, 157 against 177; backward vote 354 = the corrected value). Refined verdict FAIL on the preregistered "both" requirement. Whole table: 6 stations have the signature (4, 10, 12, 14, 23, 24).
- Printed `transcribed_upper_advance` disagrees with the difference of the printed uppers at one place: station 13 (printed 288, difference 228).
- Image test (OBSERVED; unaltered embedded JPEGs of the PDF, 684 x 1350; sha256 in section 3): 20 places read: 12 at places where his transcription differs from his corrected value (the test places) and 8 calibration places where the two agree (added after the first 12 readings; not preregistered). At the 12 test places the page shows the transcribed numeral at 12 of 12 and the corrected value at 0 of 12; at the 8 calibration places the reading equals the written value at 8 of 8 (`D9_image_readings.csv`; section 2.4). Among the 12 test places are the three numbers that fail D9 and differ from the corrected value: station 2 reads 17.13 = 353 (three dots over two bars; the corrected 354 would have four dots); station 10 reads 4.15.8 = 1748 (three dots over a bar in the units place; the corrected 1742 would be two dots); the W2 number 178 at station 23 reads red 8 over black 18 = 178 (three dots over three bars in the black digit; stations 24 and 26 read 17). Also read: station 1 reads 7.17 = 157; 4 and 6 (two lower places) read as transcribed; 12 reads 5.10.16 = 2016; 14 reads 8.13.2 = 3142; 15 reads 7.3.18 = 2598; 24 reads 11.10.4 = 4164; lower step 26 reads 8.17 = 177; lower step 50 reads 7.17 = 157. Calibration places (upper stations 3, 8, 9, 11, 13, 16, 17, 25): the reading equals the written value, which is also the corrected value, at 8 of 8. On F64 the recorded groups 1-06 and 1-07 read 3.0.16.0 = 21920 and 3.0.12.0 = 21840 side by side, as proposed. The slip hypothesis for 353, 1748 and 178 is REJECTED_BY_GATE: the numerals are on the page as transcribed; the differences are between the page and his corrected chronology.

### 1.6 BLOCKED (what would unblock)

- B1 his transcription table: not among the files of this job (no CSV or text of it in `_shared`, `results`, or the dccms clone; the closest are the station CSV and the page notes used above). Unblock: put the table, one number per row with page and row, where this job can read it; the recount is one added table definition in `D9_factor_tables.py` and a rerun (all rows already carry a table id).
- B2 image test for N3 (35620, 68900, 185120): the files place no numeral of these on a page region (they are standard readings; 33280 and 35620 are in his PDF 24 row note) and the F24 numerals were not legible to this agent at 684 x 1350 (native view). Unblock: his photograph of F24 or a sharper scan, with the pixel region of each numeral.
- B3 not tested: the W6 numerals 380 (1.1.0), 1806 (5.0.6) and 55339760 (19.4.6.1.10.0) were outside the preregistered image set (the preregistration names W1 and W2). They are fragments or columns proposed by his shell tool from recorded groups (group 1-17 of PDF 68, 2-18 of PDF 58, 1-54 of PDF 54). Unblock: his group-to-numeral map for those three groups (positions are in `D9_slip_test_log.txt`).

## 2. Printed output behind the numbers (verbatim excerpts)

All cells ran in a fresh python kernel, single process, with the preregistration hash verified first. Full logs are in this folder.

### 2.1 Cell "codexD9: factor every number of the preregistered tables exactly, write CSVs and log" (log `D9_factor_log.txt`)

```
prediction sha256 verified: 0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43
M2 rows skipped (>= 3.317e24): 1
distinct numbers factored: 830  rows: 1160

PER-TABLE SUMMARY (distinct numbers counted once; k = distinct primes >= 11)
N1  core      rows    7 distinct    7 | pass(with primes>7)    7 pass(vacuous)   0 FAIL    0 | k=   3 | M1 2^-3 = 1.250e-1 (truncated) | M2 C(9,3)/C(17,3) = 21/170 | PASS
N2  core      rows   12 distinct   12 | pass(with primes>7)   12 pass(vacuous)   0 FAIL    0 | k=   3 | M1 2^-3 = 1.250e-1 (truncated) | M2 C(9,3)/C(17,3) = 21/170 | PASS
N3  core      rows    5 distinct    4 | pass(with primes>7)    1 pass(vacuous)   0 FAIL    3 | k=   4 | M1 2^-4 = 6.250e-2 (truncated) | M2 C(14,4)/C(29,4) = 11/261 | FAIL
W1  core      rows   68 distinct   68 | pass(with primes>7)   34 pass(vacuous)   2 FAIL   32 | k=  50 | M1 2^-50 = 8.881e-16 (truncated) | M2 C(609,50)/C(1229,50) = 1.967e-16 (truncated) | FAIL
W2  core      rows   69 distinct    4 | pass(with primes>7)    3 pass(vacuous)   0 FAIL    1 | k=   4 | M1 2^-4 = 6.250e-2 (truncated) | M2 C(15,4)/C(33,4) = 91/2728 | FAIL
W3  core      rows   40 distinct   23 | pass(with primes>7)   14 pass(vacuous)   4 FAIL    5 | k=  13 | M1 2^-13 = 1.220e-4 (truncated) | M2 C(83,13)/C(171,13) = 15149909/307999027518 | FAIL
W4  core      rows   13 distinct   13 | pass(with primes>7)   13 pass(vacuous)   0 FAIL    0 | k=   2 | M1 2^-2 = 2.500e-1 (truncated) | M2 C(9,2)/C(17,2) = 9/34 | PASS
W5  core      rows    8 distinct    8 | pass(with primes>7)    8 pass(vacuous)   0 FAIL    0 | k=   1 | M1 2^-1 = 5.000e-1 (truncated) | M2 C(2,1)/C(2,1) = 1/1 | PASS
W6  core      rows   22 distinct   18 | pass(with primes>7)    5 pass(vacuous)   9 FAIL    4 | k=  10 | M1 2^-10 = 9.765e-4 (truncated) | M2 C(370,10)/C(759,10) = 1781897842940017/2504402157165443775 | FAIL
X1  secondary rows   69 distinct   69 | pass(with primes>7)   35 pass(vacuous)   1 FAIL   33 | k=  52 | M1 2^-52 = 2.220e-16 (truncated) | M2 C(609,52)/C(1229,52) = 4.417e-17 (truncated) | FAIL
X2  secondary rows   69 distinct    3 | pass(with primes>7)    2 pass(vacuous)   0 FAIL    1 | k=   3 | M1 2^-3 = 1.250e-1 (truncated) | M2 C(10,3)/C(20,3) = 2/19 | FAIL
X3  secondary rows   66 distinct   14 | pass(with primes>7)    6 pass(vacuous)   2 FAIL    6 | k=  12 | M1 2^-12 = 2.441e-4 (truncated) | M2 C(42,12)/C(83,12) = 7378/64619235 | FAIL
X4  secondary rows   23 distinct   22 | pass(with primes>7)    8 pass(vacuous)   0 FAIL   14 | k=  33 | M1 2^-33 = 1.164e-10 (truncated) | M2 C(28681,33)/C(57454,33) = 1.094e-10 (truncated) | FAIL
X5  secondary rows    7 distinct    7 | pass(with primes>7)    7 pass(vacuous)   0 FAIL    0 | k=   4 | M1 2^-4 = 6.250e-2 (truncated) | M2 C(42696,4)/C(85460,4) = 27688949598463902/444467301516829657 | PASS
X6  secondary rows   45 distinct   36 | pass(with primes>7)   21 pass(vacuous)   9 FAIL    6 | k=  16 | M1 2^-16 = 1.525e-5 (truncated) | M2 C(1589,16)/C(3202,16) = 63561768316402849628709257903541/4881546092553727594412255421258058568 | FAIL
X7  secondary rows  527 distinct  527 | pass(with primes>7)  198 pass(vacuous)   0 FAIL  329 | k= 469 | M1 2^-469 = 6.560e-142 (truncated) | M2 C(30333,469)/C(60776,469) = 4.515e-143 (truncated) | FAIL
M1  control   rows   10 distinct   10 | pass(with primes>7)    5 pass(vacuous)   0 FAIL    5 | k=  10 | M1 2^-10 = 9.765e-4 (truncated) | M2 C(23587,10)/C(47238,10) = 275796070073212143207122386127/286543753962872884541433542421732 | FAIL
M2  control   rows   81 distinct   75 | pass(with primes>7)   30 pass(vacuous)   4 FAIL   40 | k=  73 | M1 2^-73 = 1.058e-22 (truncated) | M2 n/a (largest prime above sieve) | FAIL
S1  digit     rows   19 distinct   19 | pass(with primes>7)    2 pass(vacuous)  15 FAIL    2 | k=   4 | M1 2^-4 = 6.250e-2 (truncated) | M2 C(2,4)/C(4,4) = 0/1 | FAIL

CORE UNION: distinct numbers 146, FAIL numbers 45, K = 66 distinct primes >= 11, M1 2^-K = 1.355e-20 (truncated)
OVERALL D9 on the literal rule (every core table must pass): FAIL

FAILING NUMBERS BY TABLE (number = factorisation; offending primes with residue mod 12):
  N1: 0 failing
  N2: 0 failing
  N3: 3 failing: 35620 = 2^2*5*13*137 [137(5)] | 68900 = 2^2*5^2*13*53 [53(5)] | 185120 = 2^5*5*13*89 [89(5)]
  W1: 32 failing: 353 = 353 [353(5)] | 1211 = 7*173 [173(5)] | 1748 = 2^2*19*23 [19(7)] | 1919 = 19*101 [19(7),101(5)] | 2244 = 2^2*3*11*17 [17(5)] | 3278 = 2*11*149 [149(5)] | 3455 = 5*691 [691(7)] | 3809 = 13*293 [293(5)] | 4340 = 2^2*5*7*31 [31(7)] | 4488 = 2^3*3*11*17 [17(5)] | 4842 = 2*3^2*269 [269(5)] | 5905 = 5*1181 [1181(5)] | 6082 = 2*3041 [3041(5)] | 6230 = 2*5*7*89 [89(5)] | 6408 = 2^3*3^2*89 [89(5)] | 6585 = 3*5*439 [439(7)] | 6939 = 3^3*257 [257(5)] | 7116 = 2^2*3*593 [593(5)] | 7441 = 7*1063 [1063(7)] | 7618 = 2*13*293 [293(5)] | 8149 = 29*281 [29(5),281(5)] | 8474 = 2*19*223 [19(7),223(7)] | 8651 = 41*211 [41(5),211(7)] | 9006 = 2*3*19*79 [19(7),79(7)] | 9537 = 3*11*17^2 [17(5)] | 10039 = 10039 [10039(7)] | 10216 = 2^3*1277 [1277(5)] | 10571 = 11*31^2 [31(7)] | 10925 = 5^2*19*23 [19(7)] | 11427 = 3*13*293 [293(5)] | 11604 = 2^2*3*967 [967(7)] | 11781 = 3^2*7*11*17 [17(5)]
  W2: 1 failing: 178 = 2*89 [89(5)]
  W3: 5 failing: 326 = 2*163 [163(7)] | 820 = 2^2*5*41 [41(5)] | 1160 = 2^3*5*29 [29(5)] | 2078 = 2*1039 [1039(7)] | 2572 = 2^2*643 [643(7)]
  W4: 0 failing
  W5: 0 failing
  W6: 4 failing: 380 = 2^2*5*19 [19(7)] | 1806 = 2*3*7*43 [43(7)] | 21920 = 2^5*5*137 [137(5)] | 55339760 = 2^4*5*7*17*5813 [17(5),5813(5)]
  X2: 1 failing: 178 = 2*89 [89(5)]
  X5: 0 failing
  X6: 6 failing: 93 = 3*31 [31(7)] | 116 = 2^2*29 [29(5)] | 399 = 3*7*19 [19(7)] | 6585 = 3*5*439 [439(7)] | 12053 = 17*709 [17(5)] | 7438784639 = 11^6*13*17*19 [17(5),19(7)]
  M1: 5 failing: 2922 = 2*3*487 [487(7)] | 8766 = 2*3^2*487 [487(7)] | 490862 = 2*83*2957 [2957(5)] | 696600 = 2^3*3^4*5^2*43 [43(7)] | 1841641600 = 2^7*5^2*575513 [575513(5)]
  S1: 2 failing: 17 = 17 [17(5)] | 19 = 19 [19(7)]

primes >= 11 found over all tables: 537  of them +-5 mod 12: 259
methods used: {'trial': 827, 'trial+rho': 2, 'zero (not factorable)': 1, 'one': 1}
```

The M2 control row count 81 and distinct 75 include the number 0 (not factorable): 30 + 4 + 40 = 74 factored numbers. Factoring by trial division with a sieve of primes to 10^7 (complete up to 10^14); for the 2 numbers above 10^14, trial division by the primes to 10^6 with a residual below 10^12 (prime by the same argument; the Miller-Rabin and rho helpers of the first run were never reached and were removed on 26 Dec 2026, see `D9_FIX_NOTE_2026-12-26.md`). Every factorisation is asserted to multiply back to the number.

### 2.2 Cell "codexD9: run D9a-D9c-D9e extension tests" (log `D9_extensions_log.txt`)

```
D9_factor_table.csv sha256: 8f0412f96723ab7bba361c72caaa2852079e04ccfe78fa8611cb72ad33b92831
table distinct |  div2  div3  div5  div7 div11 div13 | numbers divisible by 11 (first 12)
N1         7 |     5     2     5     1     0     5 | 0: 
N2        12 |    10     2    10     4     0     9 | 0: 
N3         4 |     4     0     4     0     0     4 | 0: 
W1        68 |    42    22    12    10     6     6 | 6: 2244 3278 4488 9537 10571 11781
W2         4 |     2     1     0     0     0     0 | 0: 
W3        23 |    23     6     6     3     1     3 | 1: 2662
W4        13 |    13     4    13     1     2     0 | 2: 2200 32120
W5         8 |     4     2     1     8     0     8 | 0: 
W6        18 |    16     6    15     4     2     2 | 2: 220 2193400
lanes dividing at least one number of N1 or N2: [2, 3, 5, 7, 13] | lanes dividing none: [11]
D9b numbers of N1 or N2 divisible by 11: [] -> PASS

checked: S_2 = 13, S_3 = 37, S_4 = 73, S_5 = 121, S_7 = 253, S_77 = 35113 = 13*37*73
  p = 13  mod 12 = 1  star number: S_2 = 13  least n with p | S_n: 2  S_2 = 13 = 13
  p = 23  mod 12 = 11  star number: no  least n with p | S_n: 7  S_7 = 253 = 11*23
  p = 73  mod 12 = 1  star number: S_4 = 73  least n with p | S_n: 4  S_4 = 73 = 73
D9a core union: primes <= 10000: bright 33 (dividing some S_n: 33), dark 32 (dividing some S_n: 0); exceptions to (divides some S_n) iff (+-1 mod 12): []
D9a all tables: primes <= 10000: bright 157 (dividing some S_n: 157), dark 142 (dividing some S_n: 0); exceptions to (divides some S_n) iff (+-1 mod 12): []
core primes above 10000 (range-limited at n <= 10000): [10039]
  p = 10039 mod 12 = 7: full-period search n = 1..10039 finds least n = None
core primes that are themselves star numbers (p, n with p = S_n): [(13, 2), (37, 3), (73, 4), (181, 6), (337, 8), (433, 9)]
D9a verdict on the core union: PASS | core primes tested: 66 | of them <= 10000: 65

N1 primes >= 11: [13, 23, 73] -> equals [13, 23, 73]: True -> PASS
core union: K = 66 primes >= 11; primes above 13: 64 | bright 31 | dark 33
core primes above 13 that are not 23 or 73: 62

unit tests of the exact inclusion-exclusion code against exhaustive enumeration:
  n_list [30, 36, 50]: all primes 53836 of 54000 = enumeration 53836; bright primes only 35154 = enumeration 35154   OK
  n_list [60, 45]: all primes 2700 of 2700 = enumeration 2700; bright primes only 1776 = enumeration 1776   OK
  n_list [48, 49, 50]: all primes 116460 of 117600 = enumeration 116460; bright primes only 68868 = enumeration 68868   OK

N1 sizes: [260, 365, 584, 780, 819, 11960, 18980] | primes above 13 up to 18980: 2152 (bright 1070 )
(a0) P(all seven numbers are 13-smooth) = 1.262e-5
(a)  P(all seven are {2,3,5,7,11,13,23,73}-smooth) = P(U inside {23,73}) = 5.049e-5
     P(U = {23,73} exactly) = 9.050e-6
(b)  P(U has 0 primes) = 1.262e-5 | P(|U| = 1) = 0.000538 | P(|U| = 2) = 0.007931 | P(|U| <= 2) = 0.008482
(b') P(|U| <= 2 and every prime of U is +-1 mod 12) = 0.001696
(c)  2^-3 = 0.125000 ; M2 = C(9,3)/C(17,3) = 21/170 = 0.123529

sieve limit = largest core number = 55339760
sieve of failing integers checked against trial division for m <= 5000 and against 930 factorised table numbers: OK
threshold for D9e PASS: exact upper tail < 0.05/9 = 1/180
table distinct observed_pass expected_pass(M3) P(passes >= observed) P(passes <= observed) | D9e verdict (core only)
N1      7     7     3.889      0.015057      1.000000 | FAIL
N2     12    12     6.171      0.000290      1.000000 | PASS
N3      4     1     1.590      0.868563      0.479128 | FAIL
W1     68    36    32.746      0.250895      0.819945 | FAIL
W2      4     3     2.780      0.643001      0.766807 | FAIL
W3     23    18    13.246      0.030042      0.990673 | FAIL
W4     13    13     5.735      2.325e-5      1.000000 | PASS
W5      8     8     5.085      0.025821      1.000000 | FAIL
W6     18    14    10.798      0.071929      0.978832 | FAIL
X1     69    36    33.215      0.289997      0.786688 | 
X2      3     2     2.079      0.775529      0.667170 | 
X3     14     8     9.470      0.869987      0.281368 | 
X5      7     7     3.185      0.003694      1.000000 | 
X7    527   198   179.641      0.051171      0.957658 | 
S1     19    17    18.780      0.999656      0.014619 | 

N1 generic pass probabilities b(n) = (integers <= n that pass)/n:
  n = 260: 172/260 = 0.6615
  n = 365: 230/365 = 0.6301
  n = 584: 346/584 = 0.5924
  n = 780: 447/780 = 0.5730
  n = 819: 462/819 = 0.5641
  n = 11960: 5278/11960 = 0.4413
  n = 18980: 8111/18980 = 0.4273
N1 all seven pass under M3 with probability 0.015057
N2 all twelve pass under M3 with probability 0.000290
```

In "U" above, U is the set of distinct primes above 13 that divide at least one of the seven numbers. X4, X6, M1 and M2 contain numbers above the sieve limit 55339760 and are marked "not computed" in the full log.

### 2.3 Cell "codexD9: run D9d slip tests on the station table, W2, W3, N3, W6 and hash the cited page images" (log `D9_slip_test_log.txt`)

```
stations with a readable transcribed upper: 68 | unreadable: [27]
stations where transcribed upper differs from his corrected upper: 9
  station 1 (53a col 0): transcribed 157 corrected 177 difference -20 | transcribed pass | corrected pass
  station 2 (53a col 1): transcribed 353 corrected 354 difference -1 | transcribed FAIL 353(5) | corrected pass
  station 4 (53a col 3): transcribed 674 corrected 679 difference -5 | transcribed pass | corrected pass
  station 6 (53a col 5): transcribed 1033 corrected 1034 difference -1 | transcribed pass | corrected pass
  station 10 (54a col 3): transcribed 1748 corrected 1742 difference +6 | transcribed FAIL 19(7) | corrected FAIL 67(7)
  station 12 (54a col 5): transcribed 2016 corrected 2096 difference -80 | transcribed pass | corrected pass
  station 14 (55a col 0): transcribed 3142 corrected 2422 difference +720 | transcribed pass | corrected FAIL 173(5)
  station 15 (55a col 1): transcribed 2598 corrected 2599 difference -1 | transcribed pass | corrected FAIL 113(5)
  station 24 (57a col 1): transcribed 4164 corrected 4163 difference +1 | transcribed pass | corrected pass
printed transcribed_upper_advance disagrees with the difference of the printed uppers at (station, printed, difference): [(13, 288, 228)]

failing W1 numbers (transcribed upper with a prime factor above 7 that is 5 or 7 mod 12): 32
 2 53a 1  353 = 353 | FAIL 353(5) | 354 (pass) | differs | 334 354 19 1 | BOTH-BROKEN
10 54a 3  1748 = 2^2*19*23 | FAIL 19(7) | 1742 (FAIL 67(7)) | differs | 1742 1742 6 -6 | SLIP-SIGNATURE
(30 further lines, all "equal": see D9_slip_test_log.txt)

prediction part 1: failing numbers that differ from the corrected value: [(2, 353), (10, 1748)]
  literal rule (chain broken at the station: upper(i) - upper(i-1) != lower_step(i)): broken at [(2, 19), (10, 6)] -> holds
prediction part 2: failing numbers equal to the corrected value: 30
  literal rule: equal-to-corrected failing numbers with the chain broken at the station: 8 [(7, 1211, 1), (11, 1919, -6), (13, 2244, 80), (25, 4340, -1), (26, 4488, -29), (37, 6408, 1), (50, 8651, 20), (52, 9006, 1)]
  refined rule (slip signature = both neighbours vote for one other value): equal-to-corrected failing numbers with a slip signature: 0 []
  refined rule: differing failing numbers with a slip signature: [(10, 1748, 1742)] of 2
  vote values at the differing failing numbers (station: forward vote, backward vote, corrected): [(2, 334, 354, 354), (10, 1742, 1742, 1742)]
D9d chain-and-corrected test, literal preregistered rule: FAIL
D9d chain-and-corrected test, refined slip-signature rule: FAIL

cross-table of the stations with a readable transcribed upper: (transcribed fails?, corrected fails?)
  transcribed fails & corrected fails: 31 | transcribed fails & corrected passes: 1 | transcribed passes & corrected fails: 2 | both pass: 34
  numbers of the corrected table that fail: 33 of 69
  all stations with a slip signature (station, written, chain value, written - chain value): [(4, 674, 679, -5), (10, 1748, 1742, 6), (12, 2016, 2096, -80), (14, 3142, 2421, 721), (23, 3986, 3987, -1), (24, 4164, 4163, 1)]
  class counts: {'INTACT': 38, 'SLIP-SIGNATURE': 6, 'IN-ONLY': 9, 'OUT-ONLY': 8, 'BOTH-BROKEN': 7, 'UNREADABLE': 1}

=== D9d for W2 (lower steps) ===
distinct lower steps: [148, 157, 177, 178] | failing: [(178, '2*89', 'FAIL 89(5)')]
  lower step 178 at station 23 (57a col 0): corrected advance 177, upper-strip advance 177, lower - corrected = +1
stations where the lower step differs from the corrected advance (station, lower step, corrected advance): [(6, 177, 178), (14, 177, 178), (23, 178, 177), (26, 177, 148), (29, 177, 178), (37, 177, 178), (50, 157, 177), (52, 177, 178), (60, 177, 178)]
corrected advances present: [148, 177, 178] with counts {148: 9, 177: 54, 178: 6} | {148: 'pass', 177: 'pass', 178: 'FAIL 89(5)'}

=== D9d for W3 (Venus steps and running totals): chain closure ===
rows read 20 | totals equal to the running sum of the steps: 20 | last total 2920 = 5 x 584: True
  F46 col 2: step 90 total 326 = 2*163 -> FAIL 163(7)
  F47 col 1: step 236 total 820 = 2^2*5*41 -> FAIL 41(5)
  F47 col 3: step 250 total 1160 = 2^3*5*29 -> FAIL 29(5)
  F49 col 2: step 90 total 2078 = 2*1039 -> FAIL 1039(7)
  F50 col 1: step 236 total 2572 = 2^2*643 -> FAIL 643(7)

=== D9d for N3 (F24 corrections): form k x 584 - c ===
  33280 = 57 x 584 - 8  = 2^9*5*13  | n/260 = 128 | pass
  35620 = 61 x 584 - 4  = 2^2*5*13*137  | n/260 = 137 | FAIL 137(5)
  68900 = 118 x 584 - 12  = 2^2*5^2*13*53  | n/260 = 265 | FAIL 53(5)
  185120 = 317 x 584 - 8  = 2^5*5*13*89  | n/260 = 712 | FAIL 89(5)

=== D9d for W6: source rows of the failing proposed numerals ===
  value 55339760 = 2^4*5*7*17*5813 | numeral 19.4.6.1.10.0 | pdf 54 register 1 group 1-54 at native x 134 y 597 | places 6 | FAIL 17(5),5813(5)
  value 1806 = 2*3*7*43 | numeral 5.0.6 | pdf 58 register 2 group 2-18 at native x 177 y 904 | places 3 | FAIL 43(7)
  value 21920 = 2^5*5*137 | numeral 3.0.16.0 | pdf 68 register 1 group 1-06 at native x 185 y 112 | places 4 | FAIL 137(5)
  (neighbour) value 21840 | numeral 3.0.12.0 | pdf 68 group 1-07 at x 252 y 113 | pass
  value 380 = 2^2*5*19 | numeral 1.1.0 | pdf 68 register 1 group 1-17 at native x 131 y 173 | places 3 | FAIL 19(7)
  value 21920 = 2^5*5*137 | numeral 3.0.16.0 | pdf 68 register 1 group 1-18 at native x 185 y 172 | places 4 | FAIL 137(5)
  (neighbour) value 21840 | numeral 3.0.12.0 | pdf 68 group 1-19 at x 250 y 173 | pass
```

The full 32-line table of failing W1 numbers (station, leaf, column, factorisation, corrected value, forward and backward votes, link values, class) is in `D9_slip_test_log.txt` and for all 69 stations in `D9_slip_test_stations.csv`.

### 2.4 Cell "codexD9: final page-reading record with calibration readings, and syntax-tree scan of the scripts for floating point and Fermat-type pow" (logs `D9_image_readings_log.txt`, `D9_rules_check_log.txt`)

```
prediction sha256 verified: 0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43
group | item | PDF page (Forstemann) | image sha256 (first 16) | view box, enlargement | digits read | value | transcribed | corrected | page = transcribed | page = corrected
differs | st 1 upper | 56 (F53) | b8f569d312b9728c | (80, 195, 230, 335) x4 | 7.17 | 157 | 157 | 177 | True | False
differs | st 2 upper | 56 (F53) | b8f569d312b9728c | (80, 195, 230, 335) x4 | 17.13 | 353 | 353 | 354 | True | False
differs | st 4 upper | 56 (F53) | b8f569d312b9728c | (60, 225, 625, 350) x2 | 15.14 | 314 (mod 360) | 674 | 679 | True | False
differs | st 6 upper | 56 (F53) | b8f569d312b9728c | (60, 225, 625, 350) x2 | 15.13 | 313 (mod 360) | 1033 | 1034 | True | False
differs | st 10 upper | 57 (F54) | c97471bec12c43c0 | (225, 235, 445, 345) x3 | 4.15.8 | 1748 | 1748 | 1742 | True | False
differs | st 12 upper | 57 (F54) | c97471bec12c43c0 | (60, 225, 625, 350) x2 | 5.10.16 | 2016 | 2016 | 2096 | True | False
differs | st 14 upper | 58 (F55) | 6aca6fcefcdf983a | (250, 185, 625, 250) x3 | 8.13.2 | 3142 | 3142 | 2422 | True | False
differs | st 15 upper | 58 (F55) | 6aca6fcefcdf983a | (60, 225, 625, 350) x2 | 7.3.18 | 2598 | 2598 | 2599 | True | False
differs | st 24 upper | 60 (F57) | 74a9fc53c9f0b405 | (60, 225, 625, 350) x2 | 11.10.4 | 4164 | 4164 | 4163 | True | False
differs | st 23 lower step (red digit over black digit) | 60 (F57) | 74a9fc53c9f0b405 | (60, 535, 625, 660) x2 | 8.18 | 178 | 178 | 177 | True | False
differs | st 26 lower step (red digit over black digit) | 60 (F57) | 74a9fc53c9f0b405 | (60, 535, 625, 660) x2 | 8.17 | 177 | 177 | 148 | True | False
differs | st 50 lower step (red digit over black digit) | 57 (F54) | c97471bec12c43c0 | (60, 1170, 625, 1280) x2 | 7.17 | 157 | 157 | 177 | True | False
calibration | st 3 upper | 56 (F53) | b8f569d312b9728c | (80, 150, 330, 345) x3 | 1.7.2 | 502 | 502 | 502 | True | True
calibration | st 8 upper | 57 (F54) | c97471bec12c43c0 | (60, 225, 625, 350) x2 | 3.15.8 | 1388 | 1388 | 1388 | True | True
calibration | st 9 upper | 57 (F54) | c97471bec12c43c0 | (225, 235, 445, 345) x3 | 4.6.5 | 1565 | 1565 | 1565 | True | True
calibration | st 11 upper | 57 (F54) | c97471bec12c43c0 | (225, 235, 445, 345) x3 | 5.5.19 | 1919 | 1919 | 1919 | True | True
calibration | st 13 upper | 57 (F54) | c97471bec12c43c0 | (60, 225, 625, 350) x2 | 6.4.4 | 2244 | 2244 | 2244 | True | True
calibration | st 16 upper | 58 (F55) | 6aca6fcefcdf983a | (60, 225, 625, 350) x2 | 7.12.16 | 2776 | 2776 | 2776 | True | True
calibration | st 17 upper | 58 (F55) | 6aca6fcefcdf983a | (60, 225, 625, 350) x2 | 8.3.13 | 2953 | 2953 | 2953 | True | True
calibration | st 25 upper | 60 (F57) | 74a9fc53c9f0b405 | (60, 225, 625, 350) x2 | 12.1.0 | 4340 | 4340 | 4340 | True | True
F64 group 1-06 (numeral 3.0.16.0, recorded at native x 185, y 112) | 68 (F64) | a5cf94a1f131084a | (90, 60, 540, 230) x2 | 3.0.16.0 | 21920 | proposed value in shell_columns_proposed.csv 21920 | page = proposed: True
F64 group 1-07 (numeral 3.0.12.0, recorded at native x 252, y 113) | 68 (F64) | a5cf94a1f131084a | (90, 60, 540, 230) x2 | 3.0.12.0 | 21840 | proposed value in shell_columns_proposed.csv 21840 | page = proposed: True

readings at places where his transcribed value differs from his corrected value: 12 | page equals transcribed: 12 | page equals corrected: 0 | page equals neither: 0
calibration readings at places where his transcribed value equals his corrected value: 8 | page equals transcribed (and corrected): 8 | page equals neither: 0
F64 readings equal to the proposed values: 2 of 2

D9_factor_tables.py: float literals 0 | true divisions 0 | float() calls 0 | math/numpy float calls 0 | three-argument pow calls 1 [(97, 'pow(a, d, n)')]
D9_extensions.py: float literals 0 | true divisions 0 | float() calls 0 | math/numpy float calls 0 | three-argument pow calls 0 []
D9_slip_test.py: float literals 0 | true divisions 0 | float() calls 0 | math/numpy float calls 0 | three-argument pow calls 0 []
D9_image_readings.py: float literals 0 | true divisions 0 | float() calls 0 | math/numpy float calls 0 | three-argument pow calls 0 []
D9_cofactors.py: float literals 0 | true divisions 0 | float() calls 0 | math/numpy float calls 0 | three-argument pow calls 0 []
total: {'floatlit': 0, 'truediv': 0, 'floatcall': 0, 'mathcall': 0, 'pow3': 1}
```

The one three-argument `pow` is `pow(a, d, n)` in `D9_factor_tables.py` line 97: the Miller-Rabin step, with d the odd part of n - 1. It is not a modular inverse and not an Euler-criterion test. It is reached only for numbers above 10^14, which are two rows of the reported-beside X4 and the control M2 (section 2.1, "methods used": trial+rho 2); no core table uses it. Fixed 26 Dec 2026: no row reached it (both rows are factored by trial division alone); the helper is removed and the rescan finds 0 three-argument pow calls (`D9_FIX_NOTE_2026-12-26.md`).

### 2.5 Cell "codexD9: N1-N3 as multiples of the cycle numbers" (log `D9_cofactors_log.txt`, verbatim)

```
N1: number = cycle number x cofactor (first cycle number among 260, 365, 584, 819 that divides it); cofactor factorisation and verdict
  260 = 260 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  365 = 365 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  584 = 584 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  780 = 260 x 3 | cofactor 3 = 3 | cofactor verdict pass | number verdict pass
  819 = 819 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  11960 = 260 x 46 | cofactor 46 = 2*23 | cofactor verdict pass | number verdict pass
  18980 = 260 x 73 | cofactor 73 = 73 | cofactor verdict pass | number verdict pass

N2: number = cycle number x cofactor (first cycle number among 260, 365, 584, 819 that divides it); cofactor factorisation and verdict
  260 = 260 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  365 = 365 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  584 = 584 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  780 = 260 x 3 | cofactor 3 = 3 | cofactor verdict pass | number verdict pass
  819 = 819 x 1 | cofactor 1 = 1 | cofactor verdict pass | number verdict pass
  1820 = 260 x 7 | cofactor 7 = 7 | cofactor verdict pass | number verdict pass
  2920 = 365 x 8 | cofactor 8 = 2^3 | cofactor verdict pass | number verdict pass
  7280 = 260 x 28 | cofactor 28 = 2^2*7 | cofactor verdict pass | number verdict pass
  11960 = 260 x 46 | cofactor 46 = 2*23 | cofactor verdict pass | number verdict pass
  18980 = 260 x 73 | cofactor 73 = 73 | cofactor verdict pass | number verdict pass
  37960 = 260 x 146 | cofactor 146 = 2*73 | cofactor verdict pass | number verdict pass
  58240 = 260 x 224 | cofactor 224 = 2^5*7 | cofactor verdict pass | number verdict pass

N3: number = cycle number x cofactor (first cycle number among 260, 365, 584, 819 that divides it); cofactor factorisation and verdict
  33280 = 260 x 128 | cofactor 128 = 2^7 | cofactor verdict pass | number verdict pass
  35620 = 260 x 137 | cofactor 137 = 137 | cofactor verdict FAIL 137(5) | number verdict FAIL 137(5)
  68900 = 260 x 265 | cofactor 265 = 5*53 | cofactor verdict FAIL 53(5) | number verdict FAIL 53(5)
  185120 = 260 x 712 | cofactor 712 = 2^3*89 | cofactor verdict FAIL 89(5) | number verdict FAIL 89(5)
```

The by-eye digit strings are typed observations in `D9_image_readings.py`; the script computes the page-image hashes, the positional values and the comparisons. How the readings were made: the page images are the JPEG streams embedded in the PDF, written out unchanged (`pdfimages -j`); the reading views were the pixel box named in the table, at native size or enlarged by an integer factor with nearest-neighbour copying (scratch files in `/home/claude/agents/codexD9/view/`, not deliverables, nothing drawn on them). Reading rule for a numeral: dots above a bar; a bar is 5, a dot is 1; the three vertical levels of an upper number read from the top as the 360, 20 and 1 places; a lower step is the red digit (20 place) over the black digit (1 place). The 8 calibration readings (group "calibration") were added after the first 12 readings, at places where his transcribed value equals his corrected value, to show that the reading method returns the written value where the page, his transcription and his corrected chronology agree; on F54 the neighbours of station 10 read 4.6.5 (station 9) and 5.5.19 (station 11), the printed values 1565 and 1919. They are not part of the preregistered test and do not enter the verdict.

## 3. Setup

- Source PDF (WDL item 11621, 78 pages): `/home/claude/agents/_shared/uploads_named/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf`, sha256 `ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`. Page key (README): PDF 32 to 63 = F29 to F60 (PDF = F + 3); PDF 65 to 78 = F61 to F74 (PDF = F + 4); his leaf code "54a" = F54 upper strip (PDF 57), "52b" = F52 lower strip (PDF 55).
- Page images cited (each the embedded JPEG written out unchanged by `pdfimages -j -f N -l N`, 684 x 1350; extraction repeated in the run and compared with the scratch copies: identical):
  - PDF page 56 (F53) sha256 `b8f569d312b9728c0728ecbd7a4e13c8fada9b2f30413fc60764cd0569e05a53`
  - PDF page 57 (F54) sha256 `c97471bec12c43c0d7b119dbb14c940b3ea272d6496e9795f8d9234fdad4a906`
  - PDF page 58 (F55) sha256 `6aca6fcefcdf983a52b0f0819c43993196dbbb9ff66d59fd07dafc103d130138`
  - PDF page 60 (F57) sha256 `74a9fc53c9f0b4059350dbedf16f394831809881082b4ce572a27fb82e9c9895`
  - PDF page 68 (F64) sha256 `a5cf94a1f131084aa516fa994bbac7ac15813349e775a8d09a97c72b3bd92679` (new; not in `dresden_page_images_source.txt`)
  - PDF pages 24, 54, 55, 59, 61 are hashed in `D9_image_sha256.txt` (PDF 24 reproduces the recorded `58654a8dc8b8d456ff56c345a63a1a6637e46d96c6290a1a15fe1c260d978528`). Pages 54, 55, 59, 61 are not cited for a reading.
- Size and sha256 of every deliverable of this folder: `MANIFEST.md`.
- Input files (sha256 of each) are listed in the preregistration, section 3. Station CSV sha256 `b8953c3cd3856178b7101a09b6247c234efb174baba35648590b301e0a1d0182`.
- Factoring: exact integers, trial division by a sieve of primes to 10^7 (complete for n up to 10^14); for n above 10^14, trial division to 10^6 with a residual below 10^12 proven prime by the same trial division (the first run's Miller-Rabin and rho helpers were never reached and were removed on 26 Dec 2026). No floating point on any path that produces a result; decimals are printed by integer arithmetic and marked truncated. The chances are exact rationals (Fraction and integer polynomial arithmetic), checked against exhaustive enumeration in D9c.
- Scripts (each self-contained, with a usage line, `python3 -I <script> /home/claude/results/codexD9`): `D9_factor_tables.py`, `D9_extensions.py`, `D9_slip_test.py`, `D9_image_readings.py`, `D9_cofactors.py`, and `D9_rules_check.py` (the syntax-tree scan of the other five). Run order as logged. All ran as single processes at low priority.

## 4. Friction as tests

| node | claim | test | pass | fail | status |
|---|---|---|---|---|---|
| D9 input | his transcription table is among the files | search `_shared`, results, dccms clone | table found | none found | BLOCKED (B1) |
| prereg W3 | W3 has 24 numbers | count in the run | 24 | other | FAIL: run reads 40 rows, 23 distinct (8 is a step only; the hashed file is unchanged and says 24) |
| station CSV | printed advance equals difference of printed uppers | recompute at every station | all equal | any differ | FAIL: station 13 prints 288, difference 228 |
| D9d chain, literal | a failing number equal to its corrected value has an intact chain | preregistered rule | none broken | any broken | FAIL: 8 of 30 broken, each next to a slip or a 177/178 step |
| D9d chain, refined | both differing failing numbers show a two-sided slip signature | forward and backward vote | 2 of 2 | fewer | FAIL: 1 of 2 (station 2 is next to the off-by-20 station 1) |
| D9d image | the page gives the corrected value, not the transcribed one | read 12 places on the unaltered pages where the two differ | corrected at all 12 | transcribed at any | FAIL: transcribed 12 of 12, corrected 0 of 12 |
| D9d image, reader check | the reading method returns the written value where page, transcription and corrected chronology agree | 8 calibration places (not preregistered) | 8 of 8 equal | any differ | PASS: 8 of 8 |
| D9e | table pass count above generic integers | exact upper tail < 1/180 | tail below | tail not below | PASS N2, W4; FAIL N1, N3, W1, W2, W3, W5, W6 |
| rule A1 | no floating point in the scripts | syntax-tree scan of the five analysis scripts (`D9_rules_check_log.txt`) | none found | any found | PASS: 0 float literals, 0 true divisions, 0 float() calls, 0 math or numpy float calls |
| rule A2 | no Fermat inverse or Euler-criterion `pow` in the scripts | the same scan, three-argument `pow` calls | none found | any found | FAIL on the literal scan of the first run: 1 found, `pow(a, d, n)` in `D9_factor_tables.py` line 97, the Miller-Rabin step (d = odd part of n - 1; not an inverse, not an Euler-criterion test); not reached by any row. Fixed 26 Dec 2026 by removing the helper; rescan: none found, outputs byte-identical (`D9_FIX_NOTE_2026-12-26.md`) |
| image rule | only the unaltered source image | reading views | native size only | enlarged views used | FAIL: enlarged views (integer nearest-neighbour, scratch) were used for reading; the evidence cited is the unaltered image, its hash and the pixel box |

## 5. Choices (Claude's) and their undo

1. Table set: core = N1, N2, N3, W1 to W6; X tables, S1, controls reported only. Undo: recount `D9_factor_table.csv` by `table` column.
2. S1 single digits kept out of the verdict (the digit alphabet contains 17 and 19). Undo: count the 17s and 19s as fails (the S1 row shows 2 failing digit values).
3. A number is counted once per table in the verdict (W2 has 69 rows and 4 distinct numbers). Undo: count rows (the CSV has every row).
4. The refined slip rule (forward and backward vote) was written after reading the station table. Undo: ignore it; the literal preregistered result is FAIL.
5. Enlarged views for reading the numerals (integer nearest-neighbour copies of named pixel boxes, scratch, not saved as deliverables). Undo: re-read from the native page images using the boxes in `D9_image_readings.csv`; if enlargement is not allowed, the 20 readings revert to PENDING.
6. Exact chance (b) uses primes above 13 up to 18980 and the uniform-integer model for each number independently; the seven numbers share factors (780 = 3 x 260), so (b) is the chance under that model, and no threshold is applied to it.
7. 8 calibration readings (group "calibration" in `D9_image_readings.csv`) were added after the first 12 readings; they are not preregistered and do not enter the verdict. Undo: ignore that group; the 12-of-12 result stands without it.
8. Miller-Rabin (`pow(a, d, n)`) as the primality step of Pollard-Brent for the 2 numbers above 10^14 (X4, M2). Undo: drop the step; those 2 rows become not factored and the core verdict does not change. (Done 26 Dec 2026: the rows stay factored, by trial division alone, and every output file is byte-identical.)

## 6. Facts learned from the files (for the coordinator)

- His transcription table of the codex numbers is not in the files; the station CSV (69 stations), `per_page_reading.csv`, `shell_signs_F24.md`, the F63-F64 note and `shell_columns_proposed.csv` are the closest written readings.
- At 12 of 12 places where his transcribed station numbers differ from his corrected chronology, the unaltered facsimile pages show the transcribed numeral; so the "corrected" chronology differs from the page at those stations (9 upper numbers, 3 lower steps). At 8 of 8 calibration places, where the two agree, the page shows the same value.
- His corrected chronology itself contains 178 = 2*89 six times (corrected advances: 148 x 9, 177 x 54, 178 x 6).
- The F64 recorded groups 1-06 and 1-07 read 3.0.16.0 and 3.0.12.0 side by side (the proposed values 21920 and 21840 are two numerals on the page).
- PDF 68 (F64) embedded image sha256 `a5cf94a1f131084aa516fa994bbac7ac15813349e775a8d09a97c72b3bd92679` and the hashes of PDF 54 to 61 are in `D9_image_sha256.txt`; the shared provenance file lists only PDF 24 and 49 to 53.
- The standing owner directive (AGENTS.md and RESEARCH_CONTINUITY.md in the dccms clone, 28 Nov 2026) was read; it adds no constraint on this job and the clone was not modified.
