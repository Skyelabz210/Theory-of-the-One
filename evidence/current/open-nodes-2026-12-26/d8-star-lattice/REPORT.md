# D8 coefficient lattice: report of agent latticeD8

Node D8 of the working-laws register ("coefficient lattice"), run for Anthony Diaz (CRAM / Theory-of-the-One program). Date 2026-12-26 (UTC). Every file named here is in `/home/claude/results/latticeD8/`; `MANIFEST.md` lists all files, `D8_file_inventory.txt` carries sizes and full sha256 of every file (written after this report). Cell numbers refer to `/home/claude/results/log.md` (cell descriptions there; the full text of the descriptions truncated with "…" is in `notebook.ipynb`).

Code blocks marked `text` below are verbatim excerpts of printed output saved in the named file (checked line by line against the files by `d8_report_check.py`, log `D8_report_excerpt_check_log.txt`). Blocks marked `mine` are my own tables.

---

## 1. Result in one screen

**D8 = PASS (the register's rule, applied as written before the run).** 17 series x 6 primes = 102 tests; threshold 0.05/102 = 1/2040, written in `D8_prediction.txt` (sha256 `d6263a358d36fb5dbaf2a4bd37421f41e1a096bb53322b1a83e1e57e11b4a7c6`, written 19:18:44 UTC, before any residue was counted at a star index).

- **30 of 102 tests reach** the threshold, 72 do not, 0 UNSETTLED (evidence grade MEASURED). Reaching tests by prime p = 2, 3, 5, 7, 11, 13: 3, 5, 6, 7, 5, 4.
- Strongest: Q:f and Q:chi mod 3. Pearson X2 = 14985361122507799238/86917919613498225 = 1.72408e+2; exact tail **3.65484e-33**; star counts [411, 35, 37] against all-n counts [775586, 317065, 307350] (cell 200, `D8_102_tests.csv`).
- Exact tails (rational arithmetic) for the 34 tests with at most 3 residue cells (p = 2, 3); for the 68 tests with p >= 5 an integer enclosure L <= tail <= U with every rounding in the safe direction; the decision is certified for all 102 (UNSETTLED 0). No floating point on any result path. The chi-square approximation appears only as "baseline (IEEE 754)" and decides nothing (section 5).
- The register's Fail reading ("the lattice has no coefficient footprint at this size, and only the exponent reading (L1) stays") **does not apply** to this data.

**What the footprint is (node chain, sections 6 and 8).** The star indices are all 1 mod 12; every prime factor of every star number is 1 or 11 mod 12 (ARITHMETIC: hand proof, sieve 816 of 816); and the stars have more divisors than random positions with those two properties. Matched on those three features, the third-order footprint (Q:f, Q:phi, Q:psi, Q:chi at p = 2..13) is gone (N12 PASS: 0 of 32 triples remain). Two relatives of the star lattice, S_k - 60 and S_k - 84, show the same footprint (N11 PASS), so it is not tied to the constant 1 in 2 S_k = 3 (2k-1)^2 - 1. What remains after all three matchings is a fifth-order Q:phi1 excess at p = 7, 11, 13 that replicates in an independent window (N13 PASS: upper tails 3.19e-4, 5.89e-4, 1.119e-3); its cause is not identified (node N14 PENDING).

| result | evidence grade |
|---|---|
| 30 of 102 tests reach 1/2040; strongest exact tail 3.65484e-33 | MEASURED (exact / certified enclosure) |
| 0 of 102 reach when the reference is the class n = 1 mod 12 (N1) | MEASURED (exact / certified enclosure) |
| every prime factor of S_k is 1 or 11 mod 12 | ARITHMETIC (hand proof, section 8) plus sieve 816 of 816 (MEASURED) |
| jitter nodes N6..N13 (Monte Carlo, K = 100000 sets, resolution 1/100001) | MEASURED (empirical tails, not exact) |
| third-order footprint carried by class, prime-factor type and divisor count | MEASURED (N12) |
| Watson factor-pair formula is the reason the divisor structure matters | ARITHMETIC (formula, 0 of 30000 differ) for the formula; HYPOTHESIS_ACTIVE for "this is the mechanism" |
| fifth-order phi1 excess beyond the three matchings | MEASURED (N13, one data source, Bonferroni over 3) |
| why phi1 and why S_k - 60 / S_k - 84 show other residues (section 6, N12) | HYPOTHESIS_ACTIVE (node N14 PENDING) |

---

## 2. Words used

- **Q:X(n)**: the coefficient of q^n in (q;q)_inf * X(q), (q;q)_inf = prod_{k>=1}(1 - q^k). An ordinary integer, may be negative. X runs over the seventeen mock theta functions of Ramanujan's last letter: order 3: f, phi, psi, chi; order 5: f0, f1, F0, F1, phi0, phi1, psi0, psi1, chi0, chi1; order 7: three functions called F0, F1, F2 in the letter and named **G0, G1, G2** in the files (so they are not confused with order 5 F0, F1).
- **Residue of Q:X(n) mod p**: the non-negative remainder; p in {2, 3, 5, 7, 11, 13} (the Safe Basis, product 30030, read from the mod-30030 row); 17 and 19 in node N3 (mod 323). No prime powers as lane moduli.
- **Star number** S_k = 6k(k-1)+1 (1, 13, 37, 73, 121, ...); **star index** = the position n = S_k. 483 star indices up to 1,400,000 (S_483 = 1,396,837); 816 up to 4,000,000; 1155 up to 8,000,000.
- **All n**: every position 0..1,400,000 (T = 1,400,001 positions).
- **Pearson statistic** X2 = sum over residues a of (O_a - E_a)^2 / E_a with O_a = star counts, E_a = s N_a / T; kept as an exact rational.
- **Exact tail**: the probability, when the 483 star positions are replaced by a uniformly random 483-subset of the T positions, that X2 is at least the stars' X2 (ties count).
- **REACHES**: exact tail < 1/2040 (D8). **Enclosure** [L, U]: integer bounds with L <= tail <= U.
- **Window 1 / 2 / 3**: positions 0..1.4M, 1.4M..4M, 4M..8M.
- **Class**: positions n = 1 mod 12. **Split**: positions all of whose prime factors are 1 or 11 mod 12. **Bucket** B_i: the class positions between the midpoints to the neighbouring stars; B_i*: the split ones among them. **Jitter**: one position drawn uniformly from each bucket (a jittered set). **tau(n)**: number of divisors of n.
- **Statistic A**: X2 against the all-n counts, two-sided empirical tail p2 = min(1, 2(1 + min(n_ge, n_le))/(K+1)); **statistic B**: X2 against the split-class counts, upper tail (1 + n_ge)/(K+1). A **triple** is (series, prime, statistic). **R10**: the 32 triples that reached in N10a (22, type A) and N10 (10, type B).
- "Claude's" marks my own choices (register P8: the form of the claim is Claude's). Undo for each is in section 11.

---

## 3. The series and their checks

Source of formulas (from the literature, cited in section 12): S. P. Zwegers, *Mock Theta Functions*, arXiv:0807.4834 (thesis 2002) for the seventeen definitions and Watson's formula for f; Hickerson (order 7) and Andrews (order 5) double sums as printed there; Wikipedia "Mock modular form" for the relations among the third-order functions. `gen17.c` builds the seventeen Q:X series by add/subtract recurrences (Watson's sum for Q:f), modulo 30030, 2147145001 and 2147024881 (large-prime lanes used only to lift to exact integers), to q^1,400,000; later to q^4,000,000 and q^8,000,000 (mod 30030) and q^1,400,000 mod 323.

Cell 91 "latticeD8: generate the 17 series (plus Watson sum and (q;q)) mod 30030 and both lane primes to q^1,400,000", file `gen17_run_log.txt` (lines 1-14, 15, 28, 41):

```text
compile line: gcc -O3 -march=native -o gen17 gen17.c ; run line: nice -n 10 ./gen17 M 1400000 OUT 30000
--- modulus 30030  N 1400000  rc 0  seconds 65.9
series built: modulus 30030, N = 1400000, NCHK = 30000
CHECK C1 chi0 (definition, to NCHK) = 2 F0 - phi0(-q): 0 of 30001 differ
CHECK C2 chi1 (definition, to NCHK) = 2 F1 + phi1(-q)/q: 0 of 30001 differ
CHECK C7 phi0(q) -> phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n: 0 of 1400001 differ
CHECK C8 phi1(q) -> phi1(-q), /q = -sum (-1)^n q^(n^2+2n) (q;q^2)_n: 0 of 1400000 differ
CHECK C3 f + 4 psi(-q) = theta4(q)/(-q;q): 0 of 1400001 differ
CHECK C4 2 phi(-q) - f = theta4(q)/(-q;q): 0 of 1400001 differ
Euler products and Watson sum done
CHECK C5 4 Q:chi - Q:f = 3 theta4(q^3)^2: 0 of 1400001 differ
CHECK C6 Q:f (definition) = Q:f (Watson's sum): 0 of 1400001 differ
modulus 30030: 19 rows of 1400001 written
sha256 ser17_30030_1400000.bin = be7d3ed2b5507f3d9fa5c1e67eb9e09b9e96cce9a255d4859c317c53c135fc9e  size 106400076 (expected 106400076)
--- modulus 2147145001  N 1400000  rc 0  seconds 75.3
--- modulus 2147024881  N 1400000  rc 0  seconds 85.4
total seconds 228.0
```

Cell 138 "latticeD8: exact verification of the 17 series (lifts, shared arrays, direct q^300, literature identities)", file `verify_series_log.txt` (lines 22, 36, 49, 68, 71-73, 75-76, 78-79, 81-84, 86-88):

```text
overall max |c| over all 19 rows: 84
lane 2147145001: total differing entries over 12 rows: 0
lane 2147024881: total differing entries over 12 rows: 0
C summary: all 17 rows agree with the direct computation to q^300: True
  order 7 Q:G0 (F0 of Ramanujan) vs double sum: 0 of 1400001 coefficients differ 
  order 7 Q:G1 (F1 of Ramanujan) vs double sum: 0 of 1400001 coefficients differ 
  order 7 Q:G2 (F2 of Ramanujan) vs double sum: 0 of 1400001 coefficients differ 
  order 5 Q:f0 vs double sum: 0 of 1400001 coefficients differ 
  order 5 Q:f1 vs double sum: 0 of 1400001 coefficients differ 
  order 5 Q:F0 * (q^2;q^2) vs (q;q) * double sum: 0 of 1400001 coefficients differ 
  order 5 Q:F1 * (q^2;q^2) vs (q;q) * double sum: 0 of 1400001 coefficients differ 
  order 5 Q:psi1: 0 of 1400001 coefficients differ 
  order 5 Q:psi0: 0 of 1400001 coefficients differ 
  order 5 Q:phi0: 0 of 1400001 coefficients differ 
  order 5 Q:phi1: 0 of 1400001 coefficients differ 
  order 5 Q:chi0 (to q^5000): 0 of 5001 coefficients differ
  order 5 Q:chi1 (to q^5000): 0 of 5001 coefficients differ
verify_series.py finished, 120 s
```

Reading: the two large-prime lanes agree after symmetric lift and reduce to the mod-30030 rows (0 differ); the lifted integers equal a direct exact-integer computation to q^300 for all 17 rows; the order-7 (Hickerson) and order-5 (Andrews) double sums, as printed in Zwegers' thesis, reproduce the rows to q^1,400,000; the chi0/chi1 triple sums (Zwegers p.83, "not proved there") match to q^5000. Cell 193 "latticeD8: compare the first terms of the 17 OEIS entries with the direct and the lifted series", file `oeis_compare_log.txt` (lines 3, 6, 19, 20):

```text
f    A000025: OEIS lists 60 terms starting at q^0; compared 60; direct-X match 60 of 60; lifted-Q:X-derived X match: True; lifted-derived X == direct X to q^300: True
chi  A053252: OEIS lists 101 terms starting at q^0; compared 101; direct-X match 101 of 101; lifted-Q:X-derived X match: True; lifted-derived X == direct X to q^300: True
G2   A053277: OEIS lists 71 terms starting at q^0; compared 71; direct-X match 71 of 71; lifted-Q:X-derived X match: True; lifted-derived X == direct X to q^300: True
ALL 17 AGREE
```

Longer windows (cells 325, 367, 319), files `D8_N4_gen_log.txt`, `D8_N8_gen_log.txt`, `D8_N3_log.txt`:

```text
gen17 modulus 30030, N = 4000000: rc 0 seconds 134.4
first 1,400,001 entries of each of the 19 rows versus the exact lifted integers reduced modulo 30030: differing entries 0 of 26600019
sha256 ser17_30030_4000000.bin = 22f46a942387856a4a1c0f4d52138eba6e2332141bab38239038410fc23d11ce  size 304000076
gen17 modulus 30030, N = 8000000: rc 0 seconds 421.4
first 4,000,001 entries of each of the 19 rows versus the N = 4,000,000 file: differing entries 0 of 76000019
sha256 ser17_30030_8000000.bin = 75921e4b39f78eec355f6290679739ea0c35ac6657daba5b7f29622d50219e78  size 608000076
rows modulo 323 versus the exact lifted integers reduced modulo 323: differing entries 0 of 26600019
```

The N = 4M and N = 8M runs repeat the internal checks C1-C8 with 0 differences (same logs). The .bin files are scratch in `/home/claude/agents/latticeD8/` (too large for the deliverable folder); hashes are in `D8_file_inventory.txt`.

---

## 4. Preregistration

Written before the counts they govern (each file printed its sha256 in the cell that wrote it; the `_sha256.txt` file next to it holds the full hash).

```mine
file                           written (UTC)   sha256 (first 16 hex; full hash in the _sha256.txt file)   before which counts
D8_prediction.txt              19:18:44        d6263a358d36fb5d  (full: d6263a358d36fb5dbaf2a4bd37421f41e1a096bb53322b1a83e1e57e11b4a7c6)   any residue at a star index
D8_prediction_addendum1.txt    19:31:20        940584c6820af78c   N1..N6
D8_prediction_addendum2.txt    19:35:59        7a2815698d718f07   N6b, N4a/b/c, N2 corrections
D8_prediction_addendum3.txt    19:42:16        b70fcd6937cbe84a   N2b, N5
D8_prediction_addendum4.txt    19:50:47        7c5d0ba8410deef3   N7
D8_prediction_addendum5.txt    19:57:52        e6871b85b30d639e   N9, N8
D8_prediction_addendum6.txt    20:03:53        1184803925fb3585   N10a, N10, N8 (redefined)
D8_prediction_addendum7.txt    20:20:23        5cd797c285113c2... (see _sha256.txt)   N11
D8_prediction_addendum8.txt    20:25:24        45a257a6c18aee0d   N12
D8_prediction_addendum9.txt    20:32:51        2612a1e298faa1ac   N13
```

The D8 text (section 1 of `D8_prediction.txt`): the register's own wording of D8, the statistic and null (section 4), the 102 tests and threshold (section 5), the enclosure method and the decision rule (section 6), and test nodes N1-N5 with claim, test, pass, fail, status. Reading rules R1-R3 were fixed in addendum 1 before N1 ran: for a test that reaches in D8, **R1** N1 not reached = the footprint is the class n = 1 mod 12; **R2** N1 reaches, N6 not = class plus position profile; **R3** N1 and N6 both = star-specific beyond class and profile.

Slip fix (one line): section 8 of `D8_prediction.txt` lists the N1 outcomes the wrong way round (N1 "pass" means no D8-reaching test still reaches, which is the class reading); addendum 1, rule R1, states it correctly and was written before N1 ran.

---

## 5. The D8 test and its 102 results

**Statistic and null (Claude's choice, form of the claim is Claude's, register P8).** For one (X, p): N_a = number of positions 0..1,400,000 with Q:X(n) = a mod p, O_a = number of the 483 star indices with Q:X = a mod p; cells with N_a = 0 dropped, m cells left. X2 = sum_a (T O_a - s N_a)^2/(T s N_a), a rational number. Null: the 483 stars are a uniformly random 483-subset of the T positions (multivariate hypergeometric law, ties count in the tail); exact mean E[X2] = (m-1)(T-s)/(T-1). For m = 1: X2 = 0, tail 1. For m <= 3 exact enumeration of every composition with integer keys kappa(o) = sum_a (T o_a - s N_a)^2 (L/N_a), L = lcm(N_a); tail as an exact fraction (`D8_exact_tails_m_le_3.tsv`). For m >= 4 exact enumeration is infeasible; the number of compositions of 483 into m cells is

```text
number of compositions of s = 483 into m cells, C(s+m-1, m-1) (upper bound on the sum over o in the exact tail):
  m =  4: 1.901e+7
  m =  5: 2.314e+9
  m =  7: 1.841e+13
  m = 11: 2.132e+20
  m = 13: 3.949e+23
  m = 17: 5.539e+29
  m = 19: 4.534e+32
```

(cell 345, `D8_collect_log.txt`), so `dp_tail.c` computes an **integer enclosure** L <= tail <= U by dynamic programming over the cells (probabilities held as integers in units of 2^-63, every product rounded down, statistic cut to a grid 1/D, rounding always in the direction that keeps L <= tail <= U; U includes every unit of probability lost); decision: REACHES iff U < 1/2040, NOT_REACHED iff L >= 1/2040, otherwise D x 4 (up to three times), then UNSETTLED. Unit tests on synthetic cases against brute force (cells 186, 238), files `dp_unit_test_log.txt`, `dp_unit_test_highm_log.txt` (lines 7-11):

```text
synthetic cases checked: 307  (cell-size modes {'uniform': 75, 'skew': 76, 'equal': 76, 'rare': 80}); exact_tail_enum vs brute force: 139 checked, 0 mismatches
ctarget=30: enclosure violations (exact outside [L,U]) = 0; wrong decisions at alpha 1/2040,1/20,1/3 = 0; median width = 0.099099; max width = 1.000000; decisions at alpha=1/20: REACHES 80, NOT_REACHED 189, UNSETTLED 38; max total mass lost to rounding = 548 units of 2^-63
ctarget=150: enclosure violations (exact outside [L,U]) = 0; wrong decisions at alpha 1/2040,1/20,1/3 = 0; median width = 0.080125; max width = 1.000000; decisions at alpha=1/20: REACHES 81, NOT_REACHED 191, UNSETTLED 35; max total mass lost to rounding = 659 units of 2^-63
ctarget=600: enclosure violations (exact outside [L,U]) = 0; wrong decisions at alpha 1/2040,1/20,1/3 = 0; median width = 0.049862; max width = 0.989189; decisions at alpha=1/20: REACHES 81, NOT_REACHED 193, UNSETTLED 33; max total mass lost to rounding = 864 units of 2^-63
guard test (largest cell smaller than s): raised as designed -> dp_tail failed: largest cell smaller than s
synthetic cases checked: 260  (cell-size modes {'uniform': 78, 'skew': 73, 'rare': 57, 'equal': 52}); exact_tail_enum vs brute force: 0 checked, 0 mismatches
ctarget=600: enclosure violations (exact outside [L,U]) = 0; wrong decisions at alpha 1/2040,1/20,1/3 = 0; median width = 0.039220; max width = 1.000000; decisions at alpha=1/20: REACHES 69, NOT_REACHED 176, UNSETTLED 15; max total mass lost to rounding = 1430 units of 2^-63
```

The 102 results (cells 200, 215, 218, 231; merged by `d8_merge.py` into `D8_102_tests.csv`, summary file `D8_102_tests_summary_log.txt`, full contents of the summary file below; columns: series, prime p, m = number of residue cells, X2, tail = exact value or enclosure [lower, upper], decision):

```text
rows written: 102
REACHES 30  NOT_REACHED 72  UNSETTLED 0  of 102
  p= 2: REACHES 3, NOT_REACHED 14
  p= 3: REACHES 5, NOT_REACHED 12
  p= 5: REACHES 6, NOT_REACHED 11
  p= 7: REACHES 7, NOT_REACHED 10
  p=11: REACHES 5, NOT_REACHED 12
  p=13: REACHES 4, NOT_REACHED 13
DP enclosure contained the exact tail in every m<=3 test: True
series  p   m   X2            tail (exact or [lower, upper])                 decision
f       2   2     3.45000e-4  1.00000e+0                            NOT_REACHED
phi     2   2     3.45000e-4  1.00000e+0                            NOT_REACHED
psi     2   2     1.70266e+1  3.80083e-5                            REACHES
chi     2   2     2.06576e+1  8.13863e-6                            REACHES
f0      2   2     5.17017e-1  6.91540e-1                            NOT_REACHED
f1      2   2     2.35214e+1  1.94437e-3                            NOT_REACHED
F0      2   2     2.05796e+0  1.57282e-1                            NOT_REACHED
F1      2   2     2.87544e+0  9.54980e-2                            NOT_REACHED
phi0    2   2     1.77191e+0  1.89148e-1                            NOT_REACHED
phi1    2   2     1.96465e+0  1.72717e-1                            NOT_REACHED
psi0    2   2     1.78357e+0  1.90595e-1                            NOT_REACHED
psi1    2   2     2.51571e+0  1.16408e-1                            NOT_REACHED
chi0    2   2     1.77191e+0  1.89148e-1                            NOT_REACHED
chi1    2   2     1.96465e+0  1.72717e-1                            NOT_REACHED
G0      2   2     3.08972e-1  1.00000e+0                            NOT_REACHED
G1      2   2     7.14097e+1  1.75075e-5                            REACHES
G2      2   2     3.08626e-1  1.00000e+0                            NOT_REACHED
f       3   3     1.72408e+2  3.65484e-33                           REACHES
phi     3   3     3.47777e+0  1.76138e-1                            NOT_REACHED
psi     3   3     2.86681e+1  1.18259e-6                            REACHES
chi     3   3     1.72408e+2  3.65484e-33                           REACHES
f0      3   3     2.04789e+0  3.61810e-1                            NOT_REACHED
f1      3   3     1.61338e+1  3.43275e-4                            REACHES
F0      3   3     7.92404e-1  6.80241e-1                            NOT_REACHED
F1      3   3     3.91959e+0  1.40592e-1                            NOT_REACHED
phi0    3   3     5.95008e+0  5.18040e-2                            NOT_REACHED
phi1    3   3     1.65152e+1  2.66050e-4                            REACHES
psi0    3   3     6.01677e-1  7.40247e-1                            NOT_REACHED
psi1    3   3     5.29234e+0  6.98499e-2                            NOT_REACHED
chi0    3   3     2.14418e+0  3.44200e-1                            NOT_REACHED
chi1    3   3     1.05678e+0  5.86099e-1                            NOT_REACHED
G0      3   3     1.54944e+1  5.18227e-4                            NOT_REACHED
G1      3   3     1.30503e+1  1.56052e-3                            NOT_REACHED
G2      3   3     7.04378e+0  2.92999e-2                            NOT_REACHED
f       5   5     2.40499e+2  [0, 2.467e-13]                        REACHES
phi     5   5     1.12063e+2  [0, 4.794e-13]                        REACHES
psi     5   5     3.32831e+1  [6.281e-6, 6.518e-6]                  REACHES
chi     5   5     3.03909e+2  [0, 1.879e-13]                        REACHES
f0      5   5     1.47404e+1  [6.034e-3, 6.157e-3]                  NOT_REACHED
f1      5   5     1.80569e+1  [1.647e-3, 1.686e-3]                  NOT_REACHED
F0      5   5     4.20500e+0  [3.766e-1, 3.784e-1]                  NOT_REACHED
F1      5   5     5.15099e+0  [2.693e-1, 2.710e-1]                  NOT_REACHED
phi0    5   5     3.24547e+1  [3.579e-6, 3.738e-6]                  REACHES
phi1    5   5     4.62415e+1  [1.818e-8, 1.926e-8]                  REACHES
psi0    5   5     1.35367e+1  [9.286e-3, 9.462e-3]                  NOT_REACHED
psi1    5   5     1.30105e+1  [1.153e-2, 1.175e-2]                  NOT_REACHED
chi0    5   5     5.51931e+0  [2.367e-1, 2.383e-1]                  NOT_REACHED
chi1    5   5     3.79444e+0  [4.337e-1, 4.355e-1]                  NOT_REACHED
G0      5   5     1.59170e+1  [4.552e-3, 4.650e-3]                  NOT_REACHED
G1      5   5     1.35286e+1  [1.085e-2, 1.103e-2]                  NOT_REACHED
G2      5   5     1.13429e+1  [2.482e-2, 2.521e-2]                  NOT_REACHED
f       7   7     2.59773e+2  [0, 5.096e-13]                        REACHES
phi     7   7     2.00663e+2  [0, 6.689e-13]                        REACHES
psi     7   7     3.37476e+1  [2.732e-4, 2.830e-4]                  REACHES
chi     7   7     3.30752e+2  [0, 4.420e-13]                        REACHES
f0      7   7     1.61602e+1  [1.789e-2, 1.831e-2]                  NOT_REACHED
f1      7   7     1.94403e+1  [6.636e-3, 6.813e-3]                  NOT_REACHED
F0      7   7     5.76710e+0  [4.291e-1, 4.322e-1]                  NOT_REACHED
F1      7   7     6.86781e+0  [3.162e-1, 3.190e-1]                  NOT_REACHED
phi0    7   7     4.09012e+1  [5.017e-6, 5.308e-6]                  REACHES
phi1    7   7     1.10294e+2  [4.673e-13, 1.708e-12]                REACHES
psi0    7   7     1.97318e+1  [4.408e-3, 4.547e-3]                  NOT_REACHED
psi1    7   7     1.81017e+1  [7.621e-3, 7.844e-3]                  NOT_REACHED
chi0    7   7     4.98268e+0  [5.441e-1, 5.471e-1]                  NOT_REACHED
chi1    7   7     7.12226e+0  [3.070e-1, 3.100e-1]                  NOT_REACHED
G0      7   7     1.63984e+1  [2.733e-2, 2.765e-2]                  NOT_REACHED
G1      7   7     4.13830e+1  [3.039e-4, 3.165e-4]                  REACHES
G2      7   7     1.14834e+1  [8.355e-2, 8.485e-2]                  NOT_REACHED
f      11  11     2.70777e+2  [0, 1.173e-12]                        REACHES
phi    11  11     2.32543e+2  [0, 1.291e-12]                        REACHES
psi    11  11     3.37621e+1  [3.439e-2, 3.603e-2]                  NOT_REACHED
chi    11  11     3.31740e+2  [0, 8.710e-13]                        REACHES
f0     11  11     1.62846e+1  [1.166e-1, 1.195e-1]                  NOT_REACHED
f1     11  11     4.24971e+1  [1.408e-3, 1.470e-3]                  NOT_REACHED
F0     11  11     6.13005e+0  [6.026e-1, 6.075e-1]                  NOT_REACHED
F1     11  11     6.91911e+0  [5.219e-1, 5.267e-1]                  NOT_REACHED
phi0   11  11     4.23604e+1  [5.751e-4, 6.084e-4]                  NOT_REACHED
phi1   11  11     1.30332e+2  [3.773e-8, 3.820e-8]                  REACHES
psi0   11  11     2.07670e+1  [3.593e-2, 3.720e-2]                  NOT_REACHED
psi1   11  11     1.89167e+1  [5.529e-2, 5.711e-2]                  NOT_REACHED
chi0   11  11     9.47283e+0  [4.740e-1, 4.804e-1]                  NOT_REACHED
chi1   11  11     1.04403e+1  [3.892e-1, 3.955e-1]                  NOT_REACHED
G0     11  11     1.64237e+1  [1.507e-1, 1.532e-1]                  NOT_REACHED
G1     11  11     1.02462e+2  [2.206e-4, 2.216e-4]                  REACHES
G2     11  11     1.14861e+1  [3.046e-1, 3.079e-1]                  NOT_REACHED
f      13  13     2.71681e+2  [0, 1.397e-12]                        REACHES
phi    13  13     2.43856e+2  [0, 1.454e-12]                        REACHES
psi    13  13     3.37621e+1  [7.172e-2, 7.191e-2]                  NOT_REACHED
chi    13  13     3.50964e+2  [0, 1.165e-12]                        REACHES
f0     13  13     1.62879e+1  [1.997e-1, 2.042e-1]                  NOT_REACHED
f1     13  13     4.89012e+1  [2.786e-3, 2.964e-3]                  NOT_REACHED
F0     13  13     6.13085e+0  [6.048e-1, 6.106e-1]                  NOT_REACHED
F1     13  13     6.91911e+0  [5.247e-1, 5.304e-1]                  NOT_REACHED
phi0   13  13     4.23808e+1  [2.467e-3, 2.620e-3]                  NOT_REACHED
phi1   13  13     1.30546e+2  [3.632e-7, 4.388e-7]                  REACHES
psi0   13  13     2.07905e+1  [8.086e-2, 8.355e-2]                  NOT_REACHED
psi1   13  13     1.89395e+1  [1.140e-1, 1.176e-1]                  NOT_REACHED
chi0   13  13     9.97809e+0  [5.817e-1, 5.893e-1]                  NOT_REACHED
chi1   13  13     1.08131e+1  [5.089e-1, 5.167e-1]                  NOT_REACHED
G0     13  13     1.64237e+1  [1.971e-1, 1.998e-1]                  NOT_REACHED
G1     13  13     1.02678e+2  [9.405e-4, 9.556e-4]                  NOT_REACHED
G2     13  13     1.14861e+1  [3.094e-1, 3.130e-1]                  NOT_REACHED
the REACHES tests, series by series:
  f    : p = [3, 5, 7, 11, 13]
  phi  : p = [5, 7, 11, 13]
  psi  : p = [2, 3, 5, 7]
  chi  : p = [2, 3, 5, 7, 11, 13]
  f0   : p = []
  f1   : p = [3]
  F0   : p = []
  F1   : p = []
  phi0 : p = [5, 7]
  phi1 : p = [3, 5, 7, 11, 13]
  psi0 : p = []
  psi1 : p = []
  chi0 : p = []
  chi1 : p = []
  G0   : p = []
  G1   : p = [2, 7, 11]
  G2   : p = []
D8_102_tests.csv e28290f9aab7bdc4d07abb716d2a8cabd42d6696ccd1f2e1c4a047ac37926824
D8_exact_tails_m_le_3.tsv 41925ea2563dd3787ffa7f930622f9d7571a6f89860174ea1c54614c55110262
```

Point of dependence: the 102 tests are not independent. Exact consequences of recorded relations: Q:chi = Q:f mod 3 (4 Q:chi - Q:f = 3 theta4(q^3)^2, check C5 above; their rows are identical: X2 1.72408e+2, tail 3.65484e-33), Q:chi0 = Q:phi0 mod 2 (chi0 = 2 F0 - phi0(-q); rows identical), and for p = 2 Q:f, Q:phi have a single non-dominant position (n = 0), so their X2 is 3.45000e-4 (cell split N = [1400000, 1]). The Bonferroni count 102 is the register's.

**Baseline (IEEE 754) against the exact values.** The chi-square approximation (m-1 degrees of freedom), computed only inside `baseline_ieee754_*` functions, is in the last column of `D8_102_tests.csv`; it never decides. Columns: series, order, prime, m, N_by_residue, O_by_residue, X2 numerator, X2 denominator, X2 decimal, E[X2], tail kind, tail lower, tail upper, ..., decision, baseline (IEEE 754) tail (last field). Verbatim rows (cell 231):

```text
chi,3,3,3,775586 317065 307350,411 35 37,14985361122507799238,86917919613498225,1.72408e+2,699759/350000,exact,3.65484e-33,3.65484e-33,,,7732452e68ce2597,,,True,REACHES,3.6479e-38
psi,3,2,2,1067898 332103,407 76,324068079575881,19032997616178,1.70266e+1,699759/700000,exact,3.80083e-5,3.80083e-5,,,213fa749959c1175,,,True,REACHES,3.6859e-05
G1,7,2,2,1399107 894,478 5,4793476738801,67126355646,7.14097e+1,699759/700000,exact,1.75075e-5,1.75075e-5,,,1fb9a90dd53cc3fd,,,True,REACHES,2.9023e-17
psi,3,11,11,998831 162303 34219 3119 492 99 106 615 2813 33697 163707,399 34 5 0 0 0 0 0 0 3 42,55447193536108568767212370466,1642286727689477513106121491,3.37621e+1,699759/70000,enclosure,3.439e-2,3.603e-2,317214347906416356,332335197609703735,,44,1486,,NOT_REACHED,2.0263e-04
psi,3,13,13,998831 162303 34219 3119 492 76 22 24 84 614 2813 33697 163707,399 34 5 0 0 0 0 0 0 0 0 3 42,55447193536108568767212370466,1642286727689477513106121491,3.37621e+1,2099277/175000,enclosure,7.172e-2,7.191e-2,661537349538967727,663307325849746917,,44,1486,,NOT_REACHED,7.3530e-04
```

Reading: baseline (IEEE 754) gives 3.6479e-38 where the exact tail is 3.65484e-33, 2.9023e-17 where it is 1.75075e-5, 7.3530e-04 where the enclosure is [7.172e-2, 7.191e-2], 2.0263e-04 where it is [3.439e-2, 3.603e-2]. The approximation misstates the tail by factors of 10^5 to 10^12 on these rows (small cells make chi-square inapplicable), which is why every decision here uses the exact tail or the enclosure.

---

## 6. Follow-up nodes (each written before its run; claim, test, pass, fail, status in section 9)

### N1: class-matched reference (cell 247, `D8_N1_log.txt`)

Test: same statistic, reference = all n = 1 mod 12 in 0..1,400,000 (T = 116,667; the 483 stars are among them), 102 tests, threshold 1/2040.

```text
N1 psi  p= 2 m= 2 T=116667 s=483 X2=3.4834e+0 tail exact 6.323e-2 -> NOT_REACHED [0.0s]
N1 chi  p= 2 m= 2 T=116667 s=483 X2=4.8532e+0 tail exact 3.071e-2 -> NOT_REACHED [0.0s]
N1 f    p= 3 m= 3 T=116667 s=483 X2=7.2263e+0 tail exact 2.672e-2 -> NOT_REACHED [0.5s]
N1 phi1 p= 7 m= 7 T=116667 s=483 X2=2.3412e+1 tail [8.75e-4, 9.11e-4] -> NOT_REACHED [0.7s]
N1 phi1 p=11 m=11 T=116667 s=483 X2=3.0925e+1 tail [2.55e-3, 2.69e-3] -> NOT_REACHED [0.6s]
cross-table (D8 all-n decision, N1 class-matched decision):
   ('NOT_REACHED', 'NOT_REACHED') 72
   ('REACHES', 'NOT_REACHED') 30
REACHES in D8 and in N1: 0 []
N1 decisions: REACHES 0  NOT_REACHED 102  UNSETTLED 0
N1 status (pass: no (X,p) that REACHED in D8 still REACHES; fail: some REACH in both): PASS
-- f mod 3: class c = n mod 12 -> counts of residues 0..2; share of residue 0
   c= 0: [56753, 30938, 28976]  share0 = 0.4864
   c= 1: [93600, 11435, 11632]  share0 = 0.8022
   c= 5: [93539, 11470, 11658]  share0 = 0.8017
   c= 7: [41274, 34782, 40611]  share0 = 0.3537
   c= 9: [94554, 11036, 11076]  share0 = 0.8104
```

Reading (R1): all 30 D8 reaches vanish when the reference is the class; the D8 footprint is the class n = 1 mod 12 (MEASURED). Descriptive: the share of residue 0 of Q:f mod 3 is 0.80-0.81 at n mod 12 in {1, 5, 9} and 0.35-0.59 elsewhere. Smallest class-matched tails: (phi1, 7) [8.75e-4, 9.11e-4], (phi1, 11) [2.55e-3, 2.69e-3].

### N2 and N2b: calibration of the machinery (cells 302, 306; `D8_N2_log.txt`, `D8_N2b_log.txt`)

N2: K = 5000 random 483-subsets of {0..1,400,000} (numpy default_rng seed 20261226), same statistic, for all 102 tests: (i) sample mean of X2 against the exact mean; (ii') consistency of the sets-at-or-above count with the D8 enclosure (added in addendum 2 because criterion (iii) cannot fail: its share is at most 2/K = 4.0e-4 < 1/2040); (iii) as written.

```text
N2 f    p= 2 m= 2 (i) mean X2 3.4500e-4 vs exact 9.9965e-1 z^2=0 VIOLATES | (ii') sets>=stars 5000/5000 vs D8 tail [1.00e+0, 1.00e+0] ok | (iii) share 0 ok
N2 phi  p= 2 m= 2 (i) mean X2 3.4500e-4 vs exact 9.9965e-1 z^2=0 VIOLATES | (ii') sets>=stars 5000/5000 vs D8 tail [1.00e+0, 1.00e+0] ok | (iii) share 0 ok
violations: (i) 2 of 102 (chance expectation about 0.27); (ii') 0 of 102 (chance expectation about 0.01); (iii) 0 of 102 (cannot occur by construction, share <= 2/K = 0.00040)
N2 status (pass: no violation of (i), (ii'), (iii)): FAIL
largest z^2 among (i): 5.997  (3-sigma limit is 9);  number of tests with z^2 > 4: 4  (chance expectation about 4.6 of 102 for a normal statistic)
N2b f    p=2 m=2 exact mean by enumeration = 9.9965571e-1  closed form = 9.9965571e-1  EQUAL
N2b f    p=3 m=3 exact mean by enumeration = 1.9993114e+0  closed form = 1.9993114e+0  EQUAL
N2b: 34 tests, 0 differences; status PASS [20 s]
```

Reading: N2 status FAIL by its literal rule; the two violations are (f, 2) and (phi, 2), where the only non-dominant position is n = 0 (none of the 5000 random sets contained it; expected 1.7), so the sample variance is 0 and the normal 3-sigma rule cannot hold (slip: criterion (i) is a normal approximation and does not apply to a two-point law with a single-position cell). N2b (addendum 3, written before it ran) replaces it with an exact check: sum over all compositions of P(o) X2(o) equals the closed form (m-1)(T-s)/(T-1) in all 34 tests with m <= 3: PASS. The Monte Carlo mean of X2 and the sets-at-or-above counts agree with the exact tails everywhere else (criterion (ii') 0 of 102 violations).

### N3: extension lanes 17 and 19 (cell 319, `D8_N3_log.txt`)

Series regenerated modulo 323 = 17 x 19; same statistic against all n; 2 x 17 = 34 tests; threshold 0.05/34 = 1/680.

```text
N3 f    p=17 m=17 T=1400001 s=483 X2=2.7195e+2 tail [0, 1.95e-12] -> REACHES [0.3s]
N3 chi  p=17 m=17 T=1400001 s=483 X2=3.5413e+2 tail [0, 1.77e-12] -> REACHES [0.4s]
N3 phi1 p=17 m=17 T=1400001 s=483 X2=1.5448e+2 tail [1.19e-4, 1.43e-4] -> REACHES [0.3s]
N3 f    p=19 m=19 T=1400001 s=483 X2=2.7196e+2 tail [6.13e-12, 1.18e-11] -> REACHES [0.5s]
N3 chi  p=19 m=19 T=1400001 s=483 X2=3.5643e+2 tail [0, 2.07e-12] -> REACHES [0.6s]
N3 phi1 p=19 m=19 T=1400001 s=483 X2=1.4303e+2 tail [4.82e-4, 5.08e-4] -> REACHES [0.3s]
N3: REACHES 8, NOT_REACHED 26, UNSETTLED 0 of 34; threshold 1/680
REACHES: [('f', 17), ('phi', 17), ('chi', 17), ('phi1', 17), ('f', 19), ('phi', 19), ('chi', 19), ('phi1', 19)]
N3 status (pass: some test REACHES; fail: none): PASS
```

Reading: the extension lanes show the same family (f, phi, chi, phi1). No class-matched or jitter control was run for 17 and 19 (node N3b PENDING, section 9). Slip fix (one line): the claim sentences of N3 and N5 say "no footprint" while their pass rule is "some test REACHES"; the pass rule is applied (addendum 1).

### N4: second window (cells 325 and 339, `D8_N4_log.txt`)

Claude's reading: the register gives no definition of a "second tower"; "other windows" is read literally: stars 484..816 (333 stars, S_816 = 3,990,241) against all n in 1,400,001..4,000,000 (T = 2,600,000). Three versions (addendum 2): N4a all-n reference (exact tails), N4b class reference (T = 216,667), N4c jitter control (K = 20000, seed 20261230).

```text
window 2: positions 1400001 to 4000000 (T = 2600000 ); stars k = 484..816: 333
N4a (all n of the window, exact tails): REACHES 17, NOT_REACHED 85, UNSETTLED 0
N4b (all n = 1 mod 12 of the window, T = 216667): REACHES 0, NOT_REACHED 102, UNSETTLED 0
N4c (jitter control in the window): empirical tail < 1/2040 in 0 tests: []
smallest N4c empirical tails: [('0.00179', 'phi', 5), ('0.00289', 'phi', 7), ('0.00649', 'phi', 11), ('0.00759', 'phi', 13), ('0.01494', 'f', 11), ('0.01494', 'f', 13), ('0.01599', 'f', 7), ('0.01634', 'psi', 5), ('0.01644', 'chi', 13), ('0.01664', 'chi', 11)]
  psi  p= 5: N6b tail 0.00038 | D8 REACHES     | N4a NOT_REACHED | N4b NOT_REACHED | N4c tail 0.01634
  phi1 p= 7: N6b tail 0.00059 | D8 REACHES     | N4a NOT_REACHED | N4b NOT_REACHED | N4c tail 0.49122
  f    p=11: N6b tail 0.00072 | D8 REACHES     | N4a REACHES     | N4b NOT_REACHED | N4c tail 0.01494
N4a status (pass: some test REACHES): PASS
N4b status (pass: some test REACHES): FAIL
N4c status (pass: some empirical tail < 1/2040): FAIL
```

Reading: the all-n footprint returns in window 2 (17 of 102; f and chi at p = 3, 5, 7, 11, 13 among them) but disappears with the class reference (N4b) and the jitter control (N4c) does not reach 1/2040. The window-1 jitter tails of (psi, 5) and the phi1 tests did not come back (psi 5: 0.00038 to 0.01634; phi1 7: 0.00059 to 0.49122). Each window alone is under-powered for the third-order family (333 and 483 stars), which led to the pooled node N7.

### N5: lattice-shifted index sets (cell 309, `D8_N5_log.txt`)

Index sets {S_k + c} for c in {-12, -1, +1, +12} against all n; 4 x 102 = 408 tests; threshold 0.05/408 = 1/8160 (c = -12 drops k = 1: 482 positions; c = -12 and +12 keep the class 1 mod 12).

```text
c=-12: REACHES 17, NOT_REACHED 85, UNSETTLED 0
c=-1: REACHES 40, NOT_REACHED 62, UNSETTLED 0
c=+1: REACHES 26, NOT_REACHED 76, UNSETTLED 0
c=+12: REACHES 31, NOT_REACHED 71, UNSETTLED 0
N5 totals: REACHES 114  UNSETTLED 0  of 408
N5 status (pass: some test REACHES; fail: none): PASS
DESCRIPTIVE: Pearson X2 of the sets S_k + c for the 30 tests that REACHED in D8   (c=-12, c=-1, stars c=0, c=+1, c=+12)
  f    p= 3: 1.323e+2  2.063e+2  1.724e+2  6.045e+0  8.430e+1
  psi  p= 5: 9.728e+0  4.988e+2  3.328e+1  1.649e+1  4.278e+0
```

Reading: shifted sets, including the two that keep the class (c = -12, +12), reach too; the all-n comparison does not separate the star lattice from its neighbours, which agrees with R1.

### N6 and N6b: jitter control (class and size matched) (cells 257, 282; `D8_N6_log.txt`, `D8_N6b_log.txt`)

Control: for each star i, one position drawn uniformly from the class positions between the midpoints to the neighbouring stars (bucket B_i); K = 20000 jittered sets (seed 20261227) in N6, K = 200000 in 10 blocks (seed 20261229) in N6b; empirical tail (1 + #{sets with X2 >= stars})/(K+1), against the same all-n counts, decided by exact fraction against 1/2040.

```text
N6 psi  p= 5 m= 5 X2(stars)=3.3283e+1 jitter X2 median 9.427e+0 q99 2.435e+1 max 3.993e+1 | sets with X2 >= stars: 8 of 20000 -> empirical tail 0.00044 -> REACHED (D8 all-n: REACHES)
N6: tests with empirical tail < 1/2040: 1 [('psi', 5)]
among the 30 tests that REACHED in D8: empirical tails range 0.0004 to 0.6167 ; number with empirical tail < 0.05: 23 of 30
N6 status (pass: some (X,p) with empirical tail < 1/2040; fail: none): PASS
N6b psi  p= 5 m= 5 X2(stars)=3.3283e+1 sets with X2 >= stars: 76 of 200000 (N6 at K=20000: 8) -> empirical tail 0.000384 -> REACHED (D8 all-n: REACHES)
N6b: tests with empirical tail < 1/2040: 1 [('psi', 5)]
smallest empirical tails: [('0.000384', 'psi', 5), ('0.000599', 'phi1', 7), ('0.000614', 'phi', 13), ('0.000639', 'phi1', 11), ('0.000679', 'psi', 7), ('0.000729', 'f', 11), ('0.000729', 'f', 13), ('0.000759', 'f', 7), ('0.000779', 'chi', 13), ('0.000814', 'chi', 11), ('0.000909', 'psi', 3), ('0.000914', 'phi', 11), ('0.000919', 'chi', 7), ('0.001064', 'f', 5)]
among the 30 tests that REACHED in D8: empirical tail range 0.000384 to 0.619321 ; with empirical tail < 0.01: 23 of 30; < 0.05: 23 of 30
N6b status (pass: some (X,p) with empirical tail < 1/2040; fail: none): PASS
```

Reading: by its literal rule N6 and N6b PASS on one test, (psi, 5): 8 of 20000 then 76 of 200000 jittered sets at or above the stars. The next tails (6.0e-4 to 1.1e-3) are close to the threshold; 23 of the 30 D8 reaches have an empirical tail below 0.01. Window 2 (N4c) does not reproduce (psi, 5), so N7 pools both windows.

### N7: pooled jitter control over both windows (cell 348, `D8_N7_log.txt`)

Stars 1..816 (all S_i <= 4,000,000; T = 4,000,001; s = 816), K = 100000 in 5 blocks (seed 20261231), 102 tests, threshold 1/2040. Designed after N6b and N4 were seen, so its reaches are one data set and not a replication (addendum 4).

```text
N7 f    p= 3 m= 3 X2(stars)=2.6858e+2 sets with X2 >= stars: 39 of 100000 -> empirical tail 0.000399 -> REACHED (D8 window 1: REACHES)
N7 psi  p= 3 m= 3 X2(stars)=4.2871e+1 sets with X2 >= stars: 14 of 100000 -> empirical tail 0.000149 -> REACHED (D8 window 1: REACHES)
N7 phi  p= 7 m= 7 X2(stars)=3.2179e+2 sets with X2 >= stars: 1 of 100000 -> empirical tail 0.000019 -> REACHED (D8 window 1: REACHES)
N7 phi  p=13 m=13 X2(stars)=3.7634e+2 sets with X2 >= stars: 1 of 100000 -> empirical tail 0.000019 -> REACHED (D8 window 1: REACHES)
N7 psi  p=13 m=13 X2(stars)=5.1948e+1 sets with X2 >= stars: 628 of 100000 -> empirical tail 0.006289 -> not reached (D8 window 1: NOT_REACHED)
N7: tests with empirical tail < 1/2040: 17 [('f', 3), ('psi', 3), ('chi', 3), ('f', 5), ('phi', 5), ('psi', 5), ('chi', 5), ('f', 7), ('phi', 7), ('psi', 7), ('chi', 7), ('f', 11), ('phi', 11), ('chi', 11), ('f', 13), ('phi', 13), ('chi', 13)]
number of tests with empirical tail < 0.01: 26 ; < 0.05: 41
N7 status (pass: some (X,p) with empirical tail < 1/2040; fail: none): PASS
```

Reading: pooled over 816 stars, 17 of 102 tests lie below 1/2040 against class-and-size-matched jitter: f and chi at p = 3, 5, 7, 11, 13; phi at p = 5, 7, 11, 13; psi at p = 3, 5, 7. The smallest empirical tail is 1.9e-5 = 2/100001 rounded (1 of 100000 sets at or above), the resolution limit of K = 100000.

### N9: jitter matched on the prime-factor class (cell 355, `D8_N9_log.txt`)

Arithmetic fact (Claude's, by hand, section 8): every prime factor of every star number is 1 or 11 mod 12. N9 restricts each bucket to the split positions B_i* (all prime factors 1 or 11 mod 12); K = 100000 (seed 20261232); upper tail as in N7.

```text
primes up to 4,000,000: 283146 ; primes that are not 1 or 11 mod 12: 141686 ; sieve done at 0.2 s
n = 1 mod 12 up to 4,000,000: 333334 ; of these with every prime factor 1 or 11 mod 12: 138773
star numbers 1..816 with every prime factor 1 or 11 mod 12: 816 of 816
factor-pair formula for Q:f(n), n = 1..30000, against row 0 (signed small-integer read of the mod-30030 residues): entries that differ: 0 of 30000
bucket sizes |B_i|: min 1 max 815 ; |B_i*|: min 1 max 336 ; buckets with |B_i*| = 1: 3 ; share of class members kept overall 
sum |B_i*| = 138612  sum |B_i| = 332928
N9 f    p= 3 m= 3 X2(stars)=2.6858e+2 jitter mean X2=4.0443e+2 ratio=6.641e-1 sets >= stars: 100000 of 100000 -> tail 1.000000 -> not reached (N7 tail 0.0003999; D8 window 1: REACHES)
N9 psi  p= 3 m= 3 X2(stars)=4.2871e+1 jitter mean X2=1.2257e+2 ratio=3.497e-1 sets >= stars: 100000 of 100000 -> tail 1.000000 -> not reached (N7 tail 0.0001499; D8 window 1: REACHES)
N9: tests with empirical tail < 1/2040: 0 []
smallest empirical tails: [('0.004329', 'phi1', 13), ('0.004689', 'phi1', 11), ('0.009209', 'phi1', 7), ('0.010949', 'f1', 3), ('0.020799', 'f1', 5), ('0.025739', 'f1', 7), ('0.036849', 'phi0', 7), ('0.037489', 'psi1', 3), ('0.038409', 'phi0', 11), ('0.039559', 'phi0', 13), ('0.049509', 'G1', 3), ('0.056139', 'psi1', 2), ('0.060839', 'G0', 3), ('0.061109', 'G1', 5)]
number of tests with empirical tail < 0.01: 3 ; < 0.05: 11
N9 status (pass: some (X,p) with empirical tail < 1/2040; fail: none): FAIL
```

Reading: N9 FAIL by its rule (0 of 102 upper tails below 1/2040). But for the 17 tests that reached in N7 every one of the 100000 prime-factor-matched sets has an X2 at or above the stars' (ratio stars / jitter mean between 0.3497 for (psi, 3) and 0.8087 for (chi, 13), addendum 6): the stars differ from the matched law in the other direction, which N9's upper-tail rule does not test. Slip fixes (one line each): my N9 reading line "fail = the N7 excess is accounted for" was incomplete and is withdrawn in addendum 6; the N9 cell's print "share of class members kept overall" came out empty (a code slip); the numbers are sum |B_i*| / sum |B_i| = 138612/332928 and 138773/333334 (class members up to 4M that are split), with decimals in `D8_file_inventory.txt`.

### N10a and N10: two statistics against the prime-factor-matched jitter (cell 364, `D8_N10_log.txt`)

Same buckets B_i* and stars 1..816 (T = 4,000,001), K = 100000 (seed 20261234), threshold 0.05/204 = 1/4080 (two statistics on 102 tests). **N10a (statistic A)**: two-sided p2 against the all-n counts. **N10 (statistic B)**: X2 against the split-class counts (T' = 138,773), upper tail.

```text
split class (n = 1 mod 12, 1 <= n <= 4,000,000, every prime factor 1 or 11 mod 12): T' = 138773
N10 psi  p= 2 A: X2all(stars)=2.5386e+1 jitter mean=8.9310e+1 ratio=2.842e-1 n_ge=100000 n_le=0 p2=0.000019 REACHED (below) | B: X2split(stars)=5.2611e+1 jitter mean=1.4304e+0 ratio=3.677e+1 n_ge=0 tail=0.000009 REACHED | O=[689, 127] E=['741.7', '74.3']
N10 f    p= 3 A: X2all(stars)=2.6858e+2 jitter mean=4.0447e+2 ratio=6.640e-1 n_ge=100000 n_le=0 p2=0.000019 REACHED (below) | B: X2split(stars)=4.7620e+1 jitter mean=2.1110e+0 ratio=2.255e+1 n_ge=0 tail=0.000009 REACHED | O=[693, 60, 63] E=['745.6', '33.8', '36.6']
N10 phi  p= 5 A: X2all(stars)=1.9015e+2 jitter mean=4.7833e+2 ratio=3.975e-1 n_ge=100000 n_le=0 p2=0.000019 REACHED (below) | B: X2split(stars)=5.0177e+1 jitter mean=4.5655e+0 ratio=1.099e+1 n_ge=0 tail=0.000009 REACHED | O=[462, 14, 69, 108, 163] E=['459.5', '11.8', '39.1', '76.9', '228.8']
N10a status (pass: some p2 < 1/4080; fail: none): PASS
N10: tests with upper tail < 1/4080: 10 [('psi', 2), ('chi', 2), ('f', 3), ('phi', 3), ('psi', 3), ('chi', 3), ('phi', 5), ('psi', 5), ('phi', 7), ('phi', 11)]
N10: number with tail < 0.01: 20 ; < 0.05: 25
N10 status (pass: some upper tail < 1/4080; fail: none): PASS
N10a direction among the reaching tests: below 22 , above 0
```

Reading: against the all-n counts the stars lie at the low end of the matched jitter (22 triples at p2 = 1.9e-5 = the resolution limit, all "below": psi and chi at p = 2; f, phi, psi, chi at p = 3, 5, 7, 11, 13): the stars are less far from the all-n residue proportions than random split positions. Against the split-class counts the stars deviate more than every matched set in 10 triples (stars' X2split 7 to 44 times the jitter mean). Example, (f, 3): stars O = [693, 60, 63] against jitter mean E = [745.6, 33.8, 36.6]: more nonzero values (123 of 816 against 70.4). Not reaching: (f1, 3), (phi1, 13) (direction above, tails 0.0109 and 0.0043 in N9), G1 at 7 and 11.

### N8: window 3 replication (cells 367 and 374, `D8_N8_gen_log.txt`, `D8_N8_log.txt`)

Stars 817..1155 (339 stars, S_817 = 4,000,033 ... S_1155 = 7,997,221; positions 4,000,001..8,000,000, T = 4,000,000, T' = 132,868), same two statistics on the 32 triples of R10, K = 100000 (seed 20261235), threshold 0.05/32 = 1/640. Written before the run (addendum 6; trigger: N10a or N10 passes).

```text
R10: A-type triples 22 , B-type triples 10 , |R10| = 32 ; Bonferroni threshold 0.05 / |R10| = 1/640
window 3: positions 4000001 to 8000000 (T = 4000000 ); n = 1 mod 12 in the window: 333333 ; split class (every prime factor 1 or 11 mod 12): T' = 132868
A-type triples replicated (p2 < threshold): 21 of 22 ; with p2 < 0.05: 22 ; stars below the jitter mean: 22 ; lower tail (1 + n_le)/(K + 1) < 0.05: 22
B-type triples replicated (upper tail < threshold): 9 of 10 ; with upper tail < 0.05: 10
A-type not replicated: [('phi', 3, '0.00183', 'below')]
B-type not replicated: [('phi', 3, '0.00938')]
exploratory, tests outside R10 below 1/4080: statistic A [] ; statistic B []
N8 status (pass: some triple of R10 with tail < 0.05 / |R10|; fail: none): PASS
N8 f    p= 3 A*: X2all(stars)=1.1151e+2 jitter mean=1.6077e+2 ratio=6.936e-1 n_ge=99976 n_le=25 p2=0.000519 lower tail=0.000259 (below) REPLICATED | B*: X2split(stars)=1.4328e+1 jitter mean=2.0065e+0 ratio=7.140e+0 n_ge=141 tail=0.001419 REPLICATED | O=[292, 23, 24] E=['311.1', '13.7', '14.2']
N8 psi  p= 3 A*: X2all(stars)=1.2895e+1 jitter mean=5.1797e+1 ratio=2.489e-1 n_ge=100000 n_le=0 p2=0.000019 lower tail=0.000009 (below) REPLICATED | B*: X2split(stars)=2.9475e+1 jitter mean=2.0068e+0 ratio=1.468e+1 n_ge=0 tail=0.000009 REPLICATED | O=[278, 32, 29] E=['307.0', '16.0', '16.0']
```

Reading: in positions never used before, 21 of the 22 type-A triples and 9 of the 10 type-B triples reach 1/640 with the same direction; all 22 and all 10 are below 0.05. The one triple that does not replicate at 1/640 is (phi, 3) (A p2 0.00183, B 0.00938). No test outside R10 reaches 1/4080 in window 3. This is the replication of the N10a / N10 result (evidence grade MEASURED, two independent windows).

### N11: norm-form relatives of the star lattice (cell 383, `D8_N11_log.txt`)

Algebra (Claude's, by hand): 2(S_i + c) = 3(2i-1)^2 - x^2 with c = (1 - x^2)/2; c = 0 is x = 1 (the stars); c = -60 is x = 11; c = -84 is x = 13; x coprime to 6 keeps the position odd and all prime factors 1 or 11 mod 12 for x = 11, 13 (checked: 802 of 802). Positions i = 15..816 (802; i >= 15 is the first position whose bucket range contains S_i - 84, since half the gap 6(i-1) must be at least 84), jitter buckets B_i* as in N9 / N10, K = 100000 (seed 20261236), the 32 triples of R10 decide, threshold 1/640. The stars set is the control and must repeat N10.

```text
R10: A-type 22 , B-type 10 , |R10| = 32 ; threshold 0.05 / |R10| = 1/640
split class: T' = 138773
sets: {'stars': (802, 1261, 3990241), 'c-60': (802, 1201, 3990181), 'c-84': (802, 1177, 3990157)} ; all members 1 mod 12, split-class and inside their own bucket range: asserted
N11 stars f    p= 3 A*: X2all=2.6372e+2 n_ge=100000 n_le=0 p2=0.000019 (below) PASS | B*: X2split=4.6995e+1 n_ge=0 tail=0.000009 PASS | O=[681, 59, 62]
N11 c-60  f    p= 3 A*: X2all=2.7805e+2 n_ge=100000 n_le=0 p2=0.000019 (below) PASS | B*: X2split=3.7643e+1 n_ge=0 tail=0.000009 PASS | O=[687, 53, 62]
N11 c-60  phi  p= 3 A*: X2all=4.0103e+1 n_ge=99057 n_le=946 p2=0.018939 (below) | B*: X2split=4.9296e+0 n_ge=12485 tail=0.124858 | O=[489, 210, 103]
N11 c-84  f    p= 3 A*: X2all=2.6139e+2 n_ge=100000 n_le=0 p2=0.000019 (below) PASS | B*: X2split=4.8777e+1 n_ge=0 tail=0.000009 PASS | O=[680, 60, 62]
N11 threshold 0.05 / |R10| = 1/640
N11 set stars: A-type triples below 1/640: 22 of 22; with p2 < 0.05: 22; direction below: 22, above: 0 | B-type triples below 1/640: 10 of 10; with tail < 0.05: 10
N11 set c-60: A-type triples below 1/640: 21 of 22; with p2 < 0.05: 22; direction below: 22, above: 0 | B-type triples below 1/640: 9 of 10; with tail < 0.05: 9
N11 set c-84: A-type triples below 1/640: 22 of 22; with p2 < 0.05: 22; direction below: 22, above: 0 | B-type triples below 1/640: 10 of 10; with tail < 0.05: 10
set passes (some R10 triple below 1/640): {'stars': True, 'c-60': True, 'c-84': True}
N11 status: PASS (both relatives pass: the footprint is shared by norm-form relatives)
```

Reading: the sets S_i - 60 and S_i - 84, which are not star numbers, show the same footprint (21 of 22 and 22 of 22 type-A, 9 of 10 and 10 of 10 type-B). The footprint is not specific to the constant 1 in 2 S_k = 3(2k-1)^2 - 1; it belongs to positions of the form (3M^2 - x^2)/2 with x coprime to 6. (phi, 3) is again the weakest member.

### N12: jitter matched on the divisor count (cells 387, 388, `D8_N12_log.txt`)

Addendum 8 (written before): the same as N11 with the bucket of position i for set c replaced by B_i^tau(c) = {n in B_i* : tau(n) = tau(S_i + c)}; K = 100000 (seed 20261237); decisive: the 32 triples of R10 for the star set; pass = none stays below 1/640; BLOCKED if more than half of the 802 star buckets have fewer than 5 members.

```text
divisor-count sieve checked against direct counting for n = 1..2000: True ; tau(12) = 6 , tau(1) = 1 , tau(4000000) = 63
stars: tau-matched bucket sizes: min 1, median 55.5, max 169; buckets with fewer than 5 members: 65 of 802; singletons: 25; mean tau of the set 4.346 (exact sum 3486 over 802 positions)
c-60: tau-matched bucket sizes: min 1, median 56.0, max 166; buckets with fewer than 5 members: 85 of 802; singletons: 30; mean tau of the set 4.231 (exact sum 3394 over 802 positions)
c-84: tau-matched bucket sizes: min 1, median 55.0, max 169; buckets with fewer than 5 members: 81 of 802; singletons: 25; mean tau of the set 4.236 (exact sum 3398 over 802 positions)
stars: mean tau of the set 4.346 ; mean tau over the 100000 jittered sets 4.346 ; integer sums: set 3486 x 100000 = 348600000 versus jitter 348600000
N12 stars psi  p= 2 A*: X2all=2.6500e+1 n_ge=48412 n_le=56387 p2=0.968250 (above) | B*: X2split=4.8443e+1 n_ge=56387 tail=0.563874 | O=[679, 123]
N12 stars f    p= 3 A*: X2all=2.6372e+2 n_ge=47291 n_le=53063 p2=0.945830 (above) | B*: X2split=4.6995e+1 n_ge=59062 tail=0.590624 | O=[681, 59, 62]
N12 stars phi  p= 3 A*: X2all=7.3269e+0 n_ge=95194 n_le=4861 p2=0.097239 (below) | B*: X2split=3.6355e+1 n_ge=7728 tail=0.077289 | O=[463, 193, 146]
N12 threshold 0.05 / |R10| = 1/640
N12 set stars: A-type triples below 1/640: 0 of 22; with p2 < 0.05: 0; direction below: 1, above: 21, equal: 0 | B-type triples below 1/640: 0 of 10; with tail < 0.05: 0
N12 set stars: tests outside R10 below 1/640 (descriptive): [('phi1', 7), ('phi1', 11), ('phi1', 13)]
N12 set c-60: A-type triples below 1/640: 0 of 22; with p2 < 0.05: 1; direction below: 21, above: 1, equal: 0 | B-type triples below 1/640: 0 of 10; with tail < 0.05: 2
N12 set c-60: tests outside R10 below 1/640 (descriptive): [('psi1', 2), ('psi1', 3), ('G0', 3), ('f1', 5), ('psi1', 5), ('G0', 5), ('f1', 7), ('psi1', 7), ('G0', 7), ('psi1', 11), ('G0', 11), ('psi1', 13), ('psi1', 2, 'B'), ('f1', 3, 'B'), ('psi1', 3, 'B'), ('f1', 5, 'B'), ('psi1', 5, 'B'), ('f1', 7, 'B'), ('psi1', 7, 'B'), ('f1', 11, 'B'), ('psi1', 11, 'B'), ('f1', 13, 'B'), ('psi1', 13, 'B')]
N12 set c-84: A-type triples below 1/640: 0 of 22; with p2 < 0.05: 4; direction below: 18, above: 4, equal: 0 | B-type triples below 1/640: 0 of 10; with tail < 0.05: 1
N12 set c-84: tests outside R10 below 1/640 (descriptive): [('G2', 3), ('phi0', 5), ('G2', 5), ('phi0', 7), ('phi1', 7), ('G2', 7), ('phi0', 11), ('phi1', 11), ('G2', 11), ('phi0', 13), ('phi1', 13), ('G2', 3, 'B'), ('psi0', 5, 'B'), ('psi0', 7, 'B'), ('phi1', 11, 'B')]
footprint remains (some R10 triple below 1/640): {'stars': False, 'c-60': False, 'c-84': False}
N12 status: PASS (no R10 triple of the stars stays below 1/640: the divisor-count matching explains the footprint)
```

Reading: with each position matched on its divisor count, the stars sit in the bulk of the matched jitter (type-A p2 between 0.097 and 0.99 in the printed lines; type-B tails 0.077 to 0.72); all 32 R10 triples fall away for the stars and for both relatives. Evidence grade MEASURED: the divisor count carries the third-order footprint in these 802 positions. Bucket coverage: 65 of 802 star buckets have fewer than 5 members (25 singletons), well under the BLOCKED limit of 401. Descriptive, no pass role (outside R10 and not corrected for the larger family of 204 tests per set): after matching, the stars show type-A (phi1, 7), (phi1, 11), (phi1, 13) with direction above (two-sided p2 124/100001, 46/100001, 84/100001); S_i - 60 shows psi1, f1 and G0; S_i - 84 shows G2, phi0, phi1, psi0. These lists are the lead for N13 and N14.

### N13: window 3 replication of the phi1 lead, divisor-count matched (cell 396, `D8_N13_log.txt`)

Addendum 9 (written before; it records that the window-3 split-class rows of N8 for phi1 had been printed before the addendum was written and that the divisor-count-matched jitter had not been run in window 3): stars 817..1155 (339), B_i^tau as in N12, K = 100000 (seed 20261238), type-A statistic, upper tail, threshold 0.05/3 = 1/60 for (phi1, 7), (phi1, 11), (phi1, 13).

```text
window 3: positions 4000001 to 8000000 (T = 4000000 ); n = 1 mod 12 in the window: 333333 ; split class: T' = 132868
divisor-count sieve checked against direct counting for n = 1..2000: True ; tau(12) = 6 , tau(1) = 1 , tau(8000000) = 70
stars 817..1155 (s = 339): tau-matched bucket sizes: min 1, median 153.0, max 230; buckets with fewer than 5 members: 11 of 339; singletons: 2; mean tau of the stars 4.814 (exact sum 1632)
integer tau sums: stars 1632 x 100000 = 163200000 versus jittered sets 163200000
N13 phi1 p= 7 A*: X2all(stars)=7.8046e+1 jitter mean=2.1337e+1 ratio=3.657e+0 n_ge=31 n_le=99969 upper tail=0.000319 two-sided p2=0.000639 (above) REPLICATED | B : X2split(stars)=1.7811e+1 n_ge=608 tail=0.006089 | O=[168, 43, 39, 14, 13, 22, 40] E=['188.5', '42.2', '25.9', '7.0', '6.9', '25.9', '42.5']
N13 phi1 p=11 A*: X2all(stars)=9.3920e+1 jitter mean=2.8631e+1 ratio=3.280e+0 n_ge=58 n_le=99942 upper tail=0.000589 two-sided p2=0.001179 (above) REPLICATED | B : X2split(stars)=2.2389e+1 n_ge=1143 tail=0.011439 | O=[168, 40, 39, 5, 8, 1, 1, 10, 7, 22, 38] E=['188.4', '41.6', '25.7', '2.6', '4.7', '0.5', '0.5', '4.8', '2.6', '25.8', '41.8']
N13 phi1 p=13 A*: X2all(stars)=9.8925e+1 jitter mean=3.2077e+1 ratio=3.083e+0 n_ge=111 n_le=99889 upper tail=0.001119 two-sided p2=0.002239 (above) REPLICATED | B : X2split(stars)=2.3333e+1 n_ge=2207 tail=0.022079 | O=[168, 40, 39, 4, 8, 1, 1, 1, 2, 10, 5, 22, 38] E=['188.4', '41.6', '25.7', '2.3', '4.6', '0.5', '0.5', '0.4', '0.4', '4.8', '2.3', '25.8', '41.8']
N13 threshold 0.05 / 3 = 1/60
N13 triples with upper tail below 1/60: [('phi1', 7, '0.000319'), ('phi1', 11, '0.000589'), ('phi1', 13, '0.001119')]
N13 triples not below 1/60: []
exploratory, tests outside the three triples with two-sided p2 below 1/4080 (statistic A): [] ; statistic B upper tail below 1/4080 (all tests): []
exploratory, number of tests with two-sided p2 < 0.05 (statistic A): 4 of 102 ; direction above among them: 4 , below: 0
N13 status (pass: some of the three triples with upper tail < 1/60; fail: none): PASS
```

Reading: for the fifth-order function Q:phi1 the stars' Pearson statistic against the all-n counts is 3.1 to 3.7 times the divisor-count-matched jitter mean in window 3, with upper tails 3.19e-4, 5.89e-4, 1.119e-3, all below 1/60 (evidence grade MEASURED, two windows, divisor count already matched). The residual is in the dominant residue cell: stars carry 168 positions with residue 0 against 188.4 to 188.5 expected, and the small cells 2 to 5 (residues 3, 4 mod 7) are over-represented (14 and 13 against 7.0 and 6.9 at p = 7).

---

## 7. Exploratory value counts (cell 380, not a node; `D8_explore_values_log.txt`)

```text
Q:f at the 483 star indices S_1..S_483 (exact lifted integers): value -> count [(-4, 37), (0, 411), (4, 35)]
Q:f at the 816 star indices S_1..S_816 (symmetric read): value -> count [(-4, 63), (0, 693), (4, 60)]
Q:f(n) = 0 for 2055678 of 4000000 = 0.5139 : all n = 1..4,000,000
Q:f(n) = 0 for 268349 of 333334 = 0.8050 : n = 1 mod 12 (class)
Q:f(n) = 0 for 127144 of 138773 = 0.9162 : n = 1 mod 12 with every prime factor 1 or 11 mod 12 (split class)
Q:f(n) = 0 for 141205 of 194561 = 0.7257 : n = 1 mod 12 with some prime factor 5 or 7 mod 12
Q:f(n) = 0 for 693 of 816 = 0.8492 : star indices S_1..S_816
mean divisor count tau(n): all n = 15.356 ; class = 5.947 ; split class = 3.395 ; non-split class = 7.766
  expected number with Q:f = 0: class jitter 643.3 of 802, split-class jitter 732.8 of 802
  expected mean divisor count: class jitter 5.660, split-class jitter 3.304
  c =    0: Q:f = 0 for 681 of 802; mean divisor count 4.346; positions with every prime factor 1 or 11 mod 12: 802 of 802; all inside their own bucket range: True
  c =  -60: Q:f = 0 for 687 of 802; mean divisor count 4.231; positions with every prime factor 1 or 11 mod 12: 802 of 802; all inside their own bucket range: True
  c =  -84: Q:f = 0 for 680 of 802; mean divisor count 4.236; positions with every prime factor 1 or 11 mod 12: 802 of 802; all inside their own bucket range: True
```

Reading: Q:f at the stars takes only the values -4, 0, 4. The share of zeros of Q:f falls as the mean divisor count rises across the groups: split class 0.9162 (tau 3.395), stars 0.8492 (4.346), class 0.8050 (5.947), non-split class 0.7257 (7.766), all n 0.5139 (15.356). The stars carry more nonzero values than random split positions (681 zeros of 802 against 732.8 expected) because they have more divisors (4.346 against 3.304). This led to N11 and N12.

---

## 8. Arithmetic facts used (Claude's proofs by hand, checked by computation)

1. **Prime factors of star numbers.** 2 S_k = 12k(k-1) + 2 = 3(2k-1)^2 - 1. An odd prime q dividing S_k divides 3(2k-1)^2 - 1, so 3 (2k-1)^2 = 1 mod q, 3 is a square modulo q, and q is 1 or 11 mod 12 (for q != 3; q = 3 cannot divide because 3(2k-1)^2 - 1 = -1 mod 3). The fact "3 is a quadratic residue mod an odd prime p != 3 exactly when p = 1 or 11 mod 12" is the supplementary law of quadratic reciprocity (from the literature, cited in section 12: Wikipedia "Legendre symbol", "Quadratic reciprocity"). Check: all 816 of 816 star numbers up to 4,000,000 have every prime factor 1 or 11 mod 12 (N9 line "star numbers 1..816 with every prime factor 1 or 11 mod 12: 816 of 816"). Also S_k = 1 mod 12.
2. **Factor-pair form of Watson's sum.** Watson's formula Q:f = 1 + 4 sum_{m>=1} (-1)^m q^{m(3m+1)/2}/(1 + q^m) (from the literature, Zwegers (1), cited in section 12; cell C6 above shows it equals the definition to q^1,400,000) expands to, for n >= 1, Q:f(n) = 4 * sum over m >= 1 and t >= 3m+1 with m t = 2n and m + t odd of (-1)^{m + (t-3m-1)/2} (my expansion, ARITHMETIC): the coefficient is a signed count over factor pairs of 2n; checked against row 0 of the mod-30030 array for n = 1..30000 (N9 cell: 0 of 30000 differ). A position with more divisors has more factor pairs, hence more chance of a nonzero value.
3. **Norm-form relatives.** 2(S_i + c) = 3(2i-1)^2 - x^2 with c = (1 - x^2)/2 (x odd, coprime to 6): c = -12 (x = 5), -24 (x = 7), -60 (x = 11), -84 (x = 13). For x = 11 and 13 every S_i + c has all prime factors 1 or 11 mod 12 (802 of 802, section 7 above); for x = 5 and 7 the primes 5 and 7 occur (642 and 687 of 802 positions stay split).

---

## 9. Test nodes (claim, test, pass, fail, status)

```mine
node  claim                                                   test                                                                  pass                                         fail                         status
D8    star-index residues of Q:X(n) carry a footprint at 1.4e6  17 series x 6 primes vs all n, exact tails / enclosures                  some test tail < 1/2040                       all 102 NOT_REACHED          PASS (30 of 102)
N1    the D8 pass is the class n = 1 mod 12                    reference = all n = 1 mod 12 (T = 116,667), 102 tests                 no D8-reaching test still reaches             some reaches in both         PASS (0 of 102)
N2    the machinery behaves under the null                     5000 random 483-subsets, (i) mean (ii') count vs enclosure (iii)      no violation                                  any violation                FAIL literal (2 degenerate (i) cases); superseded by N2b
N2b   exact mean equals the closed form                        34 tests with m <= 3 by enumeration                                   equality in all 34                            any difference               PASS
N3    extension lanes 17, 19 show a footprint                  series mod 323, 34 tests, 1/680                                       some test reaches                             none                         PASS (8 of 34)
N3b   the N3 reaches at 17, 19 are the class and the divisor count   N1 / N12-type controls for p = 17, 19                           none reaches                                  some reaches                 PENDING (not run)
N4a   window 2 (stars 484..816) agrees, all-n reference         exact tails, 102 tests, 1/2040                                         some test reaches                             none                         PASS (17 of 102)
N4b   window 2, class reference                                 T = 216,667, 102 tests                                                 some test reaches                             none                         FAIL (0 of 102)
N4c   window 2, jitter control                                   K = 20000, seed 20261230                                               some tail < 1/2040                            none                         FAIL (0 of 102; smallest 1.79e-3)
N5    shifted index sets show a footprint                       S_k + c, c in -12, -1, 1, 12; 408 tests, 1/8160                        some test reaches                             none                         PASS (114 of 408)
N6    D8 pass is class plus density profile                     class-and-size-matched jitter, K = 20000                               some tail < 1/2040                            none                         PASS literal ((psi,5) 4.4e-4)
N6b   replicate of N6, K = 200000                               seed 20261229                                                          some tail < 1/2040                            none                         PASS literal ((psi,5) 3.84e-4)
N7    pooled stars 1..816 sit in the tail of the matched jitter K = 100000, seed 20261231                                                   some tail < 1/2040                            none                         PASS (17 of 102); not a replication
N9    stars in the upper tail of prime-factor-matched jitter    K = 100000, seed 20261232                                              some tail < 1/2040                            none                         FAIL (0 of 102)
N10a  stars distinguishable in either direction (statistic A)   two-sided, K = 100000, seed 20261234, 1/4080                           some p2 < 1/4080                              none                         PASS (22 triples, all below)
N10   stars deviate more from split-class proportions (B)       upper tail, same draws, 1/4080                                         some tail < 1/4080                            none                         PASS (10 triples)
N8    N10a / N10 triples reach again in window 3                339 stars, K = 100000, seed 20261235, 1/640                            some triple of R10 < 1/640                    none                         PASS (21 of 22, 9 of 10)
N11   norm-form relatives S_i - 60, S_i - 84 share the footprint  802 positions, seed 20261236, 1/640                                   both relatives pass                           neither passes (mixed: one) PASS
N12   divisor-count matching removes the footprint             B_i^tau buckets, seed 20261237, 1/640                                  no R10 triple of the stars stays below 1/640  some stays                   PASS (0 of 32)
N13   phi1 excess beyond divisor count replicates in window 3   339 stars, seed 20261238, 1/60 on three triples                        some triple upper tail < 1/60                 none                         PASS (3 of 3)
N14   what carries the phi1 excess (and the residues that S_i - 60, S_i - 84 show after N12)   not yet defined beyond the lead lists in section 6, N12   to be written before the run          to be written                PENDING (not run)
N15   a window beyond 8,000,000 gives the same picture          series to q^16,000,000 (gen17 estimated 21 minutes, 1.2 GB scratch)  same R10 triples reach                        none                         PENDING (not run; over the 25-minute rule)
```

---

## 10. Combined reading

1. D8 is a PASS by the register's rule: the star-index residues of Q:X(n) differ from the all-n residues, exact tail down to 3.65484e-33 (MEASURED).
2. The all-n reference is dominated by the class: with the reference "all n = 1 mod 12" no test reaches (N1; reading R1). Neighbouring index sets S_k +/- 12 and S_k +/- 1 reach as well (N5). The first reading of the D8 pass is therefore "positions in the class n = 1 mod 12 have different residues of Q:X(n) from positions in general" (Q:f mod 3: share of residue 0 equals 0.80 to 0.81 at n = 1, 5, 9 mod 12).
3. Inside the class, the stars still differ from class-and-size-matched random positions in the third-order family (N7: 17 of 102 below 1/2040 pooled over 816 stars), but one window alone does not carry it (N6b, N4c).
4. The stars' prime factors are 1 or 11 mod 12 (ARITHMETIC). Against positions with that property the stars have a *smaller* X2 relative to the all-n counts (22 type-A triples, all below, p2 = 1.9e-5 at the resolution limit) and a *larger* X2 relative to the split-class counts (10 type-B triples); both replicate in 339 new stars (N8: 21 of 22 and 9 of 10).
5. The same holds for S_i - 60 and S_i - 84 (N11): the statement is about positions of the form (3M^2 - x^2)/2, not about the lattice constant.
6. Matching each position on its divisor count removes all 32 triples for the stars and both relatives (N12). In plain words: at third order the footprint is that star-type positions have more divisors than random positions of the same class and prime-factor type, and Q:f / Q:phi / Q:psi / Q:chi react to the divisor structure (Watson factor-pair form, section 8). Grade: the divisor count as carrier MEASURED (N12); "this is the mechanism" HYPOTHESIS_ACTIVE.
7. What the divisor count does not remove: fifth-order Q:phi1 at p = 7, 11, 13 (N12 descriptive lead, N13 replication: PASS, upper tails 3.19e-4, 5.89e-4, 1.119e-3 in window 3). Its cause is not identified (N14 PENDING). The other fifth- and seventh-order functions show a few leads after matching that are not decided (section 6, N12 lists), and in the D8 table the seventh-order G1 reaches at p = 2, 7, 11 without a tested explanation (N14).
8. For the register: the Fail reading (no coefficient footprint) is not what the data shows; the footprint that exists is arithmetic of the positions (class, prime-factor type, divisor count) plus the phi1 residue. The exponent reading (L1) was not tested here.

---

## 11. Claude's choices (undo for each: name the one you want, the data files stay)

1. Statistic: Pearson X2 against residue counts at all n; null: random 483-subset without replacement (multivariate hypergeometric; the sampling fraction 3.45e-4 makes the multinomial differ negligibly); ties count in the tail. Standard textbook constructions; the integer enclosure `dp_tail.c` is my own implementation of a dynamic programme over cells.
2. Thresholds: 1/2040 (register), 1/680 (N3), 1/8160 (N5), 1/4080 (N10a/N10: two statistics on 102 tests), 1/640 (N8, N11, N12: 0.05/32 over the R10 triples), 1/60 (N13: three triples).
3. "Other windows" read literally as position ranges (window 2 = 1.4M..4M, window 3 = 4M..8M); the register gives no definition of a second tower.
4. Jitter design: bucket = class positions between the midpoints to the neighbouring stars; K and seeds as listed; ties count; empirical tails (1 + count)/(K + 1), so the smallest reportable value is 1/100001 at K = 100000.
5. N7 pools two windows and was designed after N6b and N4 were seen: it is not a replication; N8, N11, N12 (windows) and N13 are the later checks.
6. Split-class definition: all prime factors 1 or 11 mod 12 (the star property); positions i = 15..816 for N11-N12 because S_i - 84 must lie in its own bucket range.
7. Direction labels: N10 and N8 label by the stars' X2 against the jitter mean; N11 and N12 by n_le against n_ge; N13 reports both.
8. Exact tau matching (not tau classes); buckets with few members make the matched jitter close to the stars; coverage reported (65 of 802 buckets with fewer than 5 members in N12, 11 of 339 in N13).
9. The evidence grade MEASURED is used for Monte Carlo tails with their resolution stated; exact tails are labelled "exact".

---

## 12. Literature (title, authors, year, link; what was taken from it)

- *Mock Theta Functions*, Sander P. Zwegers, PhD thesis Utrecht 2002 (arXiv 2008): https://arxiv.org/abs/0807.4834. Taken: the seventeen functions of Ramanujan's letter (4 third order, 10 fifth order, 3 seventh order); Watson's formula f(q) = (2/(q)_inf) sum (-1)^n q^{(3/2)n^2+(1/2)n}/(1+q^n) (introduction, eq. (1), attributed to G. N. Watson, J. London Math. Soc. 11 (1936) 55-80); Hickerson's order-7 double sums (Invent. Math. 94 (1988) 661-677, as printed on p. 67); Andrews's order-5 double sums (Trans. AMS 293 (1986) 113-134, as printed on pp. 72 and 79); the chi0 / chi1 triple sums on p. 83 ("not proved there"). Used for checks D1-D5 above.
- "Mock modular form", Wikipedia: https://en.wikipedia.org/wiki/Mock_modular_form. Taken: 2 phi(-q) - f(q) = f(q) + 4 psi(-q) = theta4(0,q) prod (1+q^r)^{-1}; 4 chi(q) - f(q) = 3 theta4^2(0,q^3) prod (1-q^r)^{-1}; chi0 = 2 F0(q) - phi0(-q), chi1 = 2 F1(q) + q^{-1} phi1(-q); the seventh-order definitions (its F1 sum starts at n >= 0, Ramanujan's letter and OEIS A053276 start at n >= 1; I follow the latter). Used for checks C1-C5.
- OEIS A000025 (https://oeis.org/A000025; generating function (1 + 4 sum (-1)^n q^{n(3n+1)/2}/(1+q^n)) / prod (1 - q^i)) and A053250-A053252, A053256-A053265, A053275-A053277 for the other sixteen: terms compared in `oeis_compare_log.txt` (60 to 101 terms each, all 17 agree).
- *Eichler-Selberg relations for the third-order mock theta functions*, Wei Wang, 2026: https://arxiv.org/abs/2606.22458 (abstract states Watson's Appell-Lerch form sum q^{n^2}/(-q;q)_n^2 = (2/(q;q)_inf) sum (-1)^n q^{(3/2)n^2+(1/2)n}/(1+q^n); read on the arXiv page).
- *The Corners of Ramanujan: Partial- and False-Theta Companions to Third-Order Mock Theta Functions*, George E. Andrews and Mohamed El Bachraoui, 2026: https://arxiv.org/abs/2610.25380. Consulted as 2026 third-order background only; no formula in my code depends on it.
- "Legendre symbol", Wikipedia: https://en.wikipedia.org/wiki/Legendre_symbol. Taken: for an odd prime p != 3, (3/p) = +1 if p = 1 or 11 (mod 12), -1 if p = 5 or 7 (mod 12). "Quadratic reciprocity", Wikipedia: https://en.wikipedia.org/wiki/Quadratic_reciprocity, supplement for q = +-3 (primes 1 or 11 mod 12 against 5 or 7 mod 12). Used for section 8, fact 1.

---

## 13. BLOCKED, not run, and what would unblock

- Nothing blocks the D8 decision: 102 of 102 certified, UNSETTLED 0.
- Monte Carlo resolution: the jitter nodes (N6..N13) report empirical tails with smallest value 1/(K+1) = 9.99990e-6 (one-sided) or 1.9e-5 (two-sided) at K = 100000; the exact law of the jittered statistic has no closed form, so no exact tails exist for them. Unblock: larger K (K = 10^7 costs about 100 times the 113 s of N10, over the 25-minute limit) or a different design.
- N3b (class and divisor controls for p = 17, 19), N14 (cause of the phi1 residue; the residues S_i - 60 and S_i - 84 show), N15 (window beyond 8M: gen17 to q^16,000,000 estimated at 3 times the 421 s of the 8M run, about 21 minutes, 1.2 GB scratch): PENDING, not run. Unblock for N15: a go-ahead for a job over the 25-minute rule.
- Exact enumeration for m >= 4: infeasible (section 5 counts); the enclosure certifies every decision, so nothing is open.

---

## 14. Friction and slips

- Preregistration section 8 lists N1 outcomes the wrong way round; addendum 1 R1 corrects it before N1 ran.
- N3 / N5 claim sentences say "no footprint" while the pass rule is "some test reaches": the pass rule is applied (addendum 1).
- N2 criterion (iii) cannot fail (share at most 2/K < 1/2040): criterion (ii') added in addendum 2.
- N2 criterion (i) fails for (f, 2), (phi, 2) because the only non-dominant position is n = 0 and the sample variance is 0: the exact check N2b replaces it (addendum 3).
- N6 / N6b pass literally on (psi, 5) while N4c (window 2) does not reproduce it: tension kept as node N7 (pooled), then N9-N13.
- N7 PASS and N9 FAIL point in different directions: N9's reading line was incomplete (stars are on the opposite side): withdrawn in addendum 6; N10a and N10 test both directions.
- N9 cell printed an empty "share of class members kept overall": numbers recomputed in `D8_file_inventory.txt`.
- Several cells filtered their stdout (`^N<k> ` lines) and hid the node status lines of N4, N7, N8, N9, N10: the lines are in the logs.
- The first gen17 run computed chi directly (quadratic time) and never finished (cancelled by me, PID 27751); chi0 and chi1 now come from the recorded relations, the direct definition runs to q^30000 (checks C1, C2).
- N6b first launch used a background process inside the cell, which is killed when the cell ends; rerun in the foreground with `await` (149.6 s).
- In the N12 script the display of the mean divisor count first used a float; patched to exact decimals before the run (the patch is in the cell 388 code).
- (phi, 3) is the weakest member of R10: not replicated at 1/640 in N8, missed by S_i - 60 in N11.

---

## 15. Reproduction

- `gen17.c` (sha256 `e83fa9a03639fba3db9e22c18101be5cbf627125efa9cdf755f953ee89016743`): `gcc -O3 -march=native -o gen17 gen17.c ; nice -n 10 ./gen17 <modulus> <N> <outfile> 30000`; moduli 30030 (N = 1400000, 4000000, 8000000), 2147145001, 2147024881, 323 (N = 1400000). Timings: 1.4M about 66 to 85 s per lane, 4M 134 s, 8M 421 s.
- Python scripts: `d8_lib.py`, `d8_run.py`, `d8_nodes.py`, `d8_merge.py`, `d8_n1.py`, `d8_n2.py`, `d8_n2b.py`, `d8_n3.py`, `d8_n4_gen.py`, `d8_n4.py`, `d8_n5.py`, `d8_n6.py`, `d8_n6b.py`, `d8_n7.py`, `d8_n9.py`, `d8_n10.py`, `d8_n8_gen.py`, `d8_n8.py`, `d8_explore_values.py`, `d8_n11.py`, `d8_n12.py`, `d8_n13.py`, `d8_collect.py`, `verify_series.py`, `oeis_compare.py`, `dp_unit_test.py`, `dp_unit_test_highm.py`, `d8_report_check.py`. Seeds: N2 20261226, N6 20261227, N6b 20261229, N4c 20261230, N7 20261231, N9 20261232, N10a/N10 20261234, N8 20261235, N11 20261236, N12 20261237, N13 20261238 (numpy default_rng). Each cell runs one process under `nice -n 10`.
- The bulky inputs are scratch under `/home/claude/agents/latticeD8/` (`ser17_30030_1400000.bin`, `ser17_2147145001_1400000.bin`, `ser17_2147024881_1400000.bin`, `ser17_323_1400000.bin`, `ser17_30030_4000000.bin`, `ser17_30030_8000000.bin`, `lift_rows_int64.npy`); sizes and sha256 in `D8_file_inventory.txt`.

---

## 16. Items for memory (with where each was learned)

1. D8 result: PASS, 30 of 102, strongest exact tail 3.65484e-33 (f and chi mod 3); reading: class n = 1 mod 12 + prime factors 1 or 11 mod 12 + divisor count account for the third-order footprint; Q:phi1 mod 7, 11, 13 is the residue beyond (N13). Learned in this run: sections 5-6.
2. Technical: a background process started with Popen inside a submit cell is killed when the cell ends; long jobs run in the foreground with `subprocess.run` and are waited on with `await`. Learned: N6b first launch.
3. gen17 timings: 1.4M about 66 to 85 s, 4M 134 s, 8M 421 s (load about 1). Learned: gen17 logs.
4. Q:f mod 3: share of residue 0 is 0.80 to 0.81 at n = 1, 5, 9 mod 12 and 0.35 to 0.59 elsewhere (N1 log). Q:f at the stars takes only the values -4, 0, 4 (explore log).
5. `/home/claude/results/log.md` holds the verbatim cell descriptions of the run (cell numbers used in this report).
