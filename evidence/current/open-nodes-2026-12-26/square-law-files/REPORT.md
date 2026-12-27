# squareFiles: the two square-law result files, checked, recomputed and extended

Agent `squareFiles` · 26 Dec 2026 · one process at a time, `nice -n 10`, exact integers (A1), tables only to n = 3,000,000 (the brief).
Every number below is printed by a recorded cell (cell descriptions start with `squareFiles:`); exact outputs are pasted in section 7.

Inputs (shared copy and `uploads_named` copy are byte-identical, both CRLF line ends):
`square_law_pairs_checked.csv` sha256 `e5fe85baec88123fa5b3f555294242c5dcc13728c62a578896f0291974939a0b`;
`square_law_ladder_lanes_5_7_13.csv` sha256 `4fc842d05cacbc278672afeda9e738115d0063819816a832a01317d9e52026fb`.

## The four words, in plain language (read first)

- **Pair** (casebook B-09). A choice of an address A = 24n - 1 in the law class of a lane l (5, 7 or 13) and a multiplier m >= 5 coprime to 6 l (m may be composite or a prime power), with target n2 = (A m^2 + 1)/24 <= N, where no prime of m has its square dividing A. B-09 counts pairs and does not write this rule down. **Claude's reading ("V3")**: the rule just stated; it is the smallest one that reproduces every count in both files (section 5; undo: add or drop the categories in `pairs_run_log.txt`, no rerun).
- **Multiplier** (B-08, B-09; ledger L-09, L-18). The number M(A, m) mod l with p[A m^2] = p[A] x M(A, m) (mod l), where p[A] is p(n) read on lane l. M is the product over the prime powers q^j exactly dividing m of a^j (sigma(q^j) - e sigma(q^(j-1))), a = (3/q)/q^2 on the lane, e = (-A/q), with e = 0 when q divides A.
- **Law class** (B-08, B-14, B-23). The addresses A whose -A is a non-square mod l, written (-A/l) = -1. A square q^2 keeps the class, so A -> q^2 A stays inside it. On lanes 5, 7, 13 one multiplier fits every address of the class (B-23); lanes 11, 17, 19, 23 need the whole operator (B-34).
- **Rung** (B-24; ledger L-40, L-42). One row of the ladder file: the base address 527 (n = 22, p(22) = 1002) is replaced by 527 m^2, where m is the product of the first k "good" primes (a prime is good when its one-prime factor is not 0 on lanes 5, 7 and 13); the last row uses all 17,979 primes. The casebook's own word "rung" in B-13, B-17, B-18 means a level of the kernel product, a different thing. **Claude's reading**: "rung" = a row of the ladder file (undo: say "row").

**Setup note.** No CRAM configuration was run. Pair counts, multipliers and the ladder are plain lanewise modular arithmetic: each modulus is its own run; the sister 455 is its own modulus (d = gcd(30030, 455) = 455, guarding lanes 5, 7, 13) and is compared with the lanes only by reducing it mod 5, 7, 13. The contract module was not loaded and no four controls are shown; "a CRAM-instance run of the ladder" is node T16, PENDING.

## 1. Results

### 1.1 The pair file (`square_law_pairs_checked.csv`)

All four rows reproduce in every column I can compute (node T01 PASS, MEASURED). File value = my recount, 16 of 16 cells:

| lane | n up to | pairs | zero multiplier | m not a prime | largest m |
|---|---|---|---|---|---|
| 5 | 30,000,000 | 626,343 | 61,175 | 19,148 | 5,593 |
| 7 | 30,000,000 | 930,600 | 243,634 | 43,452 | 5,591 |
| 13 | 30,000,000 | 1,215,366 | 66,040 | 64,936 | 3,911 |
| 5 | 300,000,000 | 6,262,322 | 611,796 | 191,289 | 17,693 |

- **mismatches = 0** is recomputed on the pairs whose target n2 is inside this machine's p(n) tables (n2 <= 3,000,000): 62,675 (lane 5, both rows), 93,049 (lane 7), 121,366 (lane 13) pairs, 0 mismatches (T02 PASS, MEASURED). The two routes to the multiplier (divisor-sum form, one-prime recurrence) differ on 0 pairs on all four rows.
- **Beyond the tables**: 563,668 / 837,551 / 1,094,000 / 6,199,647 pairs of the four rows have n2 > 3,000,000 and cannot be checked here (T17 BLOCKED, section 4). A hash sample of 384 of them (3,000,000 < n2 <= 298,488,202) was judged by the Hardy-Ramanujan-Rademacher value of p(n2) (baseline (arbitrary-precision float)): 0 differ; 43 of the sample have multiplier 0 and the judge reads 0 on all 43 (T03 PASS).
- **Bundle columns** (2,077 / 2,483 / 2,371 / 10,867 pairs recomputed "by the bundle function", 0 differ): not recomputable, the multiplier function is not in the bundle on this machine (T04 BLOCKED).
- Largest m: it equals the largest m coprime to 6 l with A_min m^2 < 24 N, A_min the smallest address of the class (23, 23, 47, 23): 5,593 / 5,591 / 3,911 / 17,693 (ARITHMETIC, in `csv_internal_checks_log.txt` P7).
- Pairs grow like N: pairs per million of N on lane 5 are 20,878 (3x10^7), 20,874 (3x10^8), 20,873 (3x10^9), 20,872 (3x10^10).

### 1.2 The ladder file (`square_law_ladder_lanes_5_7_13.csv`)

- **14 of 14 rows reproduce** in every compared column: digits of m, address and n; multipliers and readings on lanes 5, 7, 13; sister 455; the direction columns (T05 PASS, MEASURED). Readings equal base reading (2, 1, 1) x multiplier on each lane.
- **order_reversed and one_prime_at_a_time read "same" on all 14 rungs**, including the last row, where the file has both cells blank (T06 PASS). Stepping reads the symbol at the current, growing address; the largest address stepped has 1,365,070 digits.
- **Direct readings.** The file has direct readings for rungs 0, 1 (exact p(n)) and 2 (lane files, n = 767,861) and none from rung 3 on ("beyond the files"). Rung 3 (m = 3553 = 11 x 17 x 19, n = 277,197,806) now has one: judge = law = (1, 5, 6) on lanes 5, 7, 13 and 201 on the sister 455 (T07 PASS, baseline (arbitrary-precision float)). 24 further points of the base-527 ladder with n2 up to 998,402,576 agree on lanes 5, 7, 13 and 455 (0 differ), and 74 squarefree m up to 369 agree with my tables on all four moduli.
- **Extension by one rung and more** (T08 PASS):

| rung | largest prime | digits of m / address / n | multipliers (5, 7, 13) | readings (5, 7, 13) | sister 455 | stepping, both orders |
|---|---|---|---|---|---|---|
| 14,090 good primes (file) | 199,999 | 67,903 / 135,808 / 135,807 | 1, 1, 3 | 2, 1, 3 | 302 | same |
| 30,000 good primes | 456,461 | 155,448 / 310,899 / 310,897 | 2, 1, 1 | 4, 1, 1 | 274 | same |
| all 117,098 good primes below 2,000,000 | 1,999,979 | 682,534 / 1,365,070 / 1,365,069 | 4, 6, 10 | 3, 6, 10 | 153 | same |
| all 148,928 primes below 2,000,000 | 1,999,993 | 867,973 / 1,735,948 / 1,735,946 | 0, 0, 0 | 0, 0, 0 | 0 | product only |

  The sister reduced mod 5, 7, 13 equals the lane readings on all three.

### 1.3 What the two files show together

1. **Ladder shape** (MEASURED). Every rung built from good primes reads nonzero on all three lanes (15 rows: the 13 numeric file rows, 30,000 and 117,098 good primes). The first prime with a zero factor is 43 on lane 5 and 89 on lanes 7 and 13; every row that contains bad primes reads 0 on all lanes (the file's "all 17979" row, and the 148,928-prime row). A product mod a prime l is 0 exactly when a factor is 0 (ARITHMETIC). Of the 17,979 primes in the file's range, 3,889 (21.6308%) are zero on at least one lane (lane 5: 2,283; lane 7: 1,517; lane 13: 751); of the 148,928 primes below 2,000,000, 31,830 (21.3727%): shares 12.5235% / 8.3658% / 4.1617% per lane against 1/8, 1/12, 1/24 (**Claude's model**: a prime is zero on lane l when q = -2 mod l and (-527/q) = -1; undo: delete the model line in the ladder log), and 41/192 = 21.3542% on at least one lane (T11 PASS: within 0.28 points on the file's range, within 0.04 points on the 2,000,000 range).
2. **Zero-multiplier share against n** (MEASURED, T09 and T19 PASS). Flat from 3x10^7 to 3x10^10, within 0.0035 points on every lane:

| lane | N = 30,000,000 | N = 300,000,000 | N = 3,000,000,000 | N = 30,000,000,000 |
|---|---|---|---|---|
| 5 | 61,175 / 626,343 = 9.7670% | 611,796 / 6,262,322 = 9.7695% | 6,118,052 / 62,619,522 = 9.7702% | 61,181,055 / 626,183,665 = 9.7705% |
| 7 | 243,634 / 930,600 = 26.1803% | | 24,363,764 / 93,063,932 = 26.1796% | 243,637,233 / 930,642,352 = 26.1795% |
| 13 | 66,040 / 1,215,366 = 5.4338% | | 6,610,968 / 121,605,746 = 5.4364% | 66,115,662 / 1,216,109,843 = 5.4367% |

   The N = 3x10^9 and 3x10^10 rows were counted, not table-checked (no p(n) table was built). **Why it is flat** (ARITHMETIC, then MEASURED, T10 PASS): the number of pairs for one m grows like N/m^2, and for a prime m = q the zero share is fixed by the symbol: q/(2(q+1)) when q = -2 mod l, 1/(q+1) when q = -1 mod l, 0 otherwise (V3 pair set). On 139 (lane, prime m) rows with m <= 241 every count is within q of the prediction and the largest difference is 10 (lane 13, m = 167: 237 observed, 247 predicted); 12 of the 48 rows with a nonzero share agree exactly, e.g. lane 5, m = 13: 32,772 of 70,586 pairs, predicted 32,772 (13/28). Four values of m carry 79.9837% (lane 5: m = 13, 23, 43, 49), 94.7462% (lane 7: 5, 19, 13, 47) and 92.9724% (lane 13: 11, 37, 49, 55) of the zero pairs; lane 7, m = 5 alone: 205,714 of 493,715 pairs (5/12). So the share is a convergent series in 1/m^2 that small m dominate.
   **Claude's reading** of the open item in B-09 ("where the law-class zero share levels off"): it concerns zeros of p(n) itself in the class (B-11, N-09), a different count from the multiplier zeros here; I did not recompute that count. Undo: if B-09 means the pair table's share, T09 answers it: flat.
3. **The files meet.** Ladder rung 3 (A = 527, m = 3553, n2 = 277,197,806) is itself one of the 6,262,322 pairs of the lane-5 row at 300,000,000 (gcd(m, 30) = 1, (-527/5) = -1, no square of 11, 17, 19 divides 527, n2 <= 300,000,000; prime 17 divides A: category C1, section 5). The pair counts for a single prime m equal the address counts of B-34 exactly: lane 5, m = 7: 239,900; lane 7, m = 5: 493,715; lane 13, m = 5: 531,693 (T18 PASS), so V3 is the set B-34 calls "class -1 addresses with q^2 not dividing A".
4. **Where the pair set stops, the third term starts** (MEASURED, T13 PASS). On the 690 / 2,388 / 3,170 pairs at n2 <= 3,000,000 that V3 leaves out (some q with q^2 dividing A) the one-term law fails on 577 / 1,989 / 2,946; first failing item lane 5: A = 1127 = 7^2 x 23, m = 7, n = 47, n2 = 2,301, table 0, one-term law 2. Adding the casebook's third term (B-34, [q^2 | A] q^-3 f[A/q^2]) gives 0 mismatches on those pairs and on all 60,800 / 90,322 / 117,325 single-prime checks (primes 5..300, every law-class address, 658 / 2,228 / 2,926 of them with q^2 | A). The one-term form is a correct application with a term missing (off by one).
5. **Beyond the files.** Pairs at N = 3,000,000,000, counted: lane 5 62,619,522 (zero 6,118,052; largest m 55,949), lane 7 93,063,932 (24,363,764; 55,949), lane 13 121,605,746 (6,610,968; 39,139); at N = 30,000,000,000: lane 5 626,183,665 (zero 61,181,055; largest m 176,929), lane 7 930,642,352 (243,637,233; 176,929), lane 13 1,216,109,843 (66,115,662; 123,769). Ladder: the three extension rows above; readings of the good-prime rungs at 30,000 and 117,098 primes are nonzero (4, 1, 1) and (3, 6, 10).

### 1.4 First differing item, and what could not be recomputed

- **First differing item in the files: none** in any column recomputed (T01, T02, T05, T06). The first difference met anywhere is the one-term law on a pair V3 leaves out (item 4 above).
- **Could not be recomputed** (what each needs, section 4): mismatches on 563,668 + 837,551 + 1,094,000 + 6,199,647 pairs beyond n = 3,000,000 (T17); the two bundle-function columns (T04); direct readings at rungs 5 and up, where n has 15 digits or more (no fast partition tool on this machine: no flint, gmpy2, PARI, Sage; the sympy judge reaches n near 10^9).

## 2. Test nodes (claim, test, pass, fail, status)

Full text and evidence per node: `test_nodes.csv`; the four nodes registered before their runs are in `test_nodes_before_runs.csv` (status PENDING at that time). Nodes T01-T07, T12-T15, T17-T19 were written after their runs; T08 had a first 30,000-prime timing run before it was written; T11's range below 200,000 was already in the earlier log; T09, T10 and the new parts of T08, T11 were registered before the run.

| id | status | claim (short) | evidence |
|---|---|---|---|
| T01 | PASS | V3 reproduces the four structure columns of all four rows | 16 of 16 cells equal |
| T02 | PASS | law holds on every pair with n2 <= 3,000,000 | 62,675 / 93,049 / 121,366 / 62,675 pairs, 0 mismatches |
| T03 | PASS | law holds on a sample beyond the tables | 384 pairs, 0 differ; 43 zero-multiplier pairs read 0; largest n2 298,488,202 |
| T04 | BLOCKED | bundle-function columns recomputable | function not on this machine; own two routes differ on 0 pairs |
| T05 | PASS | 14 ladder rows reproduce | no real difference; only the last row has blank file cells |
| T06 | PASS | both stepping orders give the product reading | 14 rungs same |
| T07 | PASS | rung 3 direct reading equals the law | (1, 5, 6, 201) = (1, 5, 6, 201); 24 more points to n2 = 998,402,576 equal |
| T08 | PASS | extension rungs consistent (sister flag, both orders; all-primes row reads 0) | three rows, flags 1, "same", 0/0/0/0 |
| T09 | PASS | zero share flat to N = 3x10^9 | +0.0032, -0.0007, +0.0026 points |
| T10 | PASS | prime-m zero count = pairs x z_q (+- q) | 139 of 139 within q; largest difference 10 |
| T11 | PASS | bad-prime shares 1/8, 1/12, 1/24, 41/192 | within 0.04 points for primes below 2,000,000 |
| T12 | PASS | negative controls fail loudly | 73% to 92% of checkable pairs mismatch |
| T13 | PASS | complete law (third term) holds | 0 mismatches, all checks |
| T14 | PASS | CSV files internally consistent, agree with B-09, B-24 | 24 PASS, 0 FAIL |
| T15 | PASS | judge agrees with own tables | 60 values, 0 differ |
| T16 | PENDING | CRAM-instance run of the ladder, four controls | not run |
| T17 | BLOCKED | law holds on every pair beyond n = 3,000,000 | needs tables, casebookT |
| T18 | PASS | V3 = B-34's address set | 239,900 / 493,715 / 531,693 equal |
| T19 | PASS | zero share still flat at N = 3x10^10 | +0.0035, -0.0008, +0.0029 points |

Counts: 16 PASS, 0 FAIL, 2 BLOCKED, 1 PENDING (19 nodes).

## 3. Method in one paragraph

Own exact p(n) mod M generator (`sq_ptable.c`, Euler's pentagonal recurrence, uint16 tables for M = 5, 7, 13, 455, n <= 3,000,000; 4.59 / 4.66 / 4.86 / 4.69 s), checked against exact Python integers to n = 40,000 and against the bundle's `p_mod.c` on all 3,000,001 entries of lanes 5, 7, 13 (0 differ), and sister 455 reduced mod 5, 7, 13 against the lane tables (0 of 3,000,001 differ). Pair enumeration (`sq_pairs.c`): every A = 24n - 1 in the class, every m coprime to 6 l, multiplier twice (divisor-sum form, recurrence), symbols by binary reciprocity, inverses by extended Euclid (no Fermat inverse). Ladder (`sq_ladder.py`): big-integer product tree, `jacobi`, `pow(x, -1, m)`. Judge (`sq_baseline_samples.py`, function `baseline_ieee754_hrr`): sympy `partition`, arbitrary-precision floating point, every number from it labelled baseline (arbitrary-precision float), never fed back. Wall-clock seconds in the logs are timings, not results.

## 4. BLOCKED, and what would unblock it

| node | blocked by | what unblocks it |
|---|---|---|
| T17 mismatches on pairs with n2 > 3,000,000 | the brief stops tables at 3,000,000 (heavy tables belong to casebookT) | p(n) mod 5, 7, 13 to 30,000,000 (extrapolated from 4.6 s per 3,000,000 entries and N^1.5: about 145 s per lane, 60 MB) and p(n) mod 5 to 300,000,000 (about 77 min, 600 MB); then `sq_pairs 5 300000000 p5.bin 300000000 1 5` checks all 6,262,322 pairs. These times are extrapolations, not measured. |
| T04 bundle-function columns | `partition_multiplier` (ledger L-40) exists only as ledger text; the bundle on this machine holds `p_mod.c`, `f_mod.c`, `type4_mod.c`, `verify_handoff_bundle.py` and data CSVs; the sample sets are not described | the function source and the sampling rule or seed behind 2,077 / 2,483 / 2,371 / 10,867 |
| direct reading at ladder rungs 5 and up | n has 15 digits at rung 5; the sympy judge reaches n near 10^9 (its largest point here: n2 = 998,402,576) | a fast partition-number program (FLINT `partitions_fmpz_ui`, PARI `numbpart`) on a machine that has it |
| T16 CRAM-instance run | not run | load the contract module and run rungs 0..14,090 as a CRAM instance, with the four controls |

## 5. Definitions the casebook leaves open (Claude's readings, with undo)

Three readings of "pair" at N = 3,000,000, where every pair has a p(n) table (output 7.4). Categories: C0 no prime of m divides A; C1 some prime of m divides A, none squared; C2 some prime q of m has q^2 dividing A.

| reading | rule | lane 5 / 7 / 13 pairs | forced-zero targets | B-09, B-11 |
|---|---|---|---|---|
| V1 | C0 + C1 + C2 | 63,365 / 95,437 / 124,536 | 5,866 / 23,562 / 6,118 | no match |
| V2 | C0 only (gcd(A, m) = 1) | 57,397 / 81,913 / 106,138 | 5,631 / 22,956 / 6,098 | no match |
| **V3** | C0 + C1 | **62,675 / 93,049 / 121,366** | **5,854 / 23,516 / 6,114** | **62,675 and 93,049 (B-09), 5,854 / 23,516 / 6,114 (B-11) exactly** |

V3 is also the only reading that reproduces all four file rows (T01) and B-34's address counts (T18). Undo: re-add the C2 lines (V1) or drop the C1 lines (V2) of `pairs_run_log.txt`; nothing is rerun.
Other readings, each fixed by arithmetic: m >= 5 and gcd(m, 6 l) = 1 (the law needs q >= 5 for (3/q) and q different from l for q^-2); e = 0 when q divides A, which the ladder itself uses (base 527 = 17 x 31); the bound n2 <= N inclusive or exclusive gives identical counts on all four rows (output 7.7); "mismatch" = p(n2) differs from p(n) M(A, m) mod l.

## 6. Friction, and rule notes

- The files carry CRLF line ends (pairs file 350 bytes, 5 CRLF; ladder file 1,239 bytes, 15 CRLF); blank cells: `largest_prime` of row 0 (m = 1), `direct_against_the_law` from rung 3 on, and `order_reversed`, `one_prime_at_a_time` of the last row. My copy (`ladder_recomputed_vs_csv.csv`) fills them: "same" in both.
- The brief's "bundle function" does not exist on this machine (T04).
- Brief says no tables beyond 3,000,000; I read "tables" as p(n) tables and counted pairs to N = 3x10^9 (3.2, 4.3, 6.0 s on lanes 5, 7, 13) and N = 3x10^10 (38.9, 70.6, 101.7 s) in the saved run. Undo: ignore the rows with N above 300,000,000 in `pairs_zero_share_extension.csv`.
- The casebook uses "rung" for two things (kernel level in B-13, B-17, B-18; ladder row in B-24 and the file name): see "The four words" at the top.
- The ladder log prints the bad-prime table once per extension token that needs primes below 2,000,000, so it appears twice with identical numbers.
- A1: the only floating point is the judge (labelled) and wall-clock timings; no Fermat inverse, no Garner, no mixed radix; percentages are printed by integer arithmetic.

## 7. Exact outputs

Each block is the saved output of the script named in its heading, pasted by program from the file in brackets, not retyped. Long lines are not wrapped. Blocks 7.4 and 7.9 are excerpts of their files; the heading of each says what was cut.

### 7.1 own p(n) tables and cross-checks, cell `squareFiles: build own p(n) mod 5, 7, 13, 455 tables to 3,000,000 and cross-check ...`  [ptable_check_log.txt]
```
own table  M=   5  N=3000000  4.59 s
own table  M=   7  N=3000000  4.66 s
own table  M=  13  N=3000000  4.86 s
own table  M= 455  N=3000000  4.69 s
M 5 entries 3000001 max value 4
M 7 entries 3000001 max value 6
M 13 entries 3000001 max value 12
M 455 entries 3000001 max value 454
sister 455 reduced mod 5 against the lane 5 table: 0 entries differ of 3000001
sister 455 reduced mod 7 against the lane 7 table: 0 entries differ of 3000001
sister 455 reduced mod 13 against the lane 13 table: 0 entries differ of 3000001
compile bundle p_mod.c rc 0 
bundle p_mod.c lane 5: 3000001 entries, 0 differ from own table; 6.02 s
bundle p_mod.c lane 7: 3000001 entries, 0 differ from own table; 7.31 s
bundle p_mod.c lane 13: 3000001 entries, 0 differ from own table; 6.04 s
exact p(n) to 40000 on Python integers: 1.7 s; p(40000) has 218 digits
own table M=5 against exact p(n), n<=40000: 0 differ
own table M=7 against exact p(n), n<=40000: 0 differ
own table M=13 against exact p(n), n<=40000: 0 differ
own table M=455 against exact p(n), n<=40000: 0 differ
scaling: own generator 3,000,000 entries took {5: 4.59, 7: 4.66, 13: 4.86, 455: 4.69}
```

### 7.2 internal consistency of both CSV files, `sq_csv_checks.py`  [csv_internal_checks_log.txt]
```
NOTE pairs file bytes  [350 bytes, CRLF line ends: 5, bare LF: 0, ends with newline: True]
PASS P1 header has the 9 expected columns  [['lane', 'n_up_to', 'pairs_checked', 'mismatches', 'pairs_whose_multiplier_reads_0', 'pairs_with_m_not_a_prime', 'largest_m', 'pairs_recomputed_by_the_bundle_function', 'of_those_differ']]
PASS P2 four data rows, every cell an integer
PASS P3 mismatches = 0 and of_those_differ = 0 on every row
PASS P4 zero-multiplier, composite-m and bundle-sample counts never exceed pairs_checked
PASS P5 lane 5: every count rises from n <= 30,000,000 to n <= 300,000,000
NOTE P6 scale: pairs(300M)/pairs(30M) on lane 5  [6262322/626343 = 9.99823 (pairs grow like n_up_to, so about 10)]
PASS P7 lane 5, n <= 30,000,000: largest m = largest m coprime to 6 x 5 with A_min m^2 < 24 n_up_to  [smallest address in the law class A_min = 23; bound isqrt = 5595; largest allowed m = 5593; file 5593]
PASS P7 lane 7, n <= 30,000,000: largest m = largest m coprime to 6 x 7 with A_min m^2 < 24 n_up_to  [smallest address in the law class A_min = 23; bound isqrt = 5595; largest allowed m = 5591; file 5591]
PASS P7 lane 13, n <= 30,000,000: largest m = largest m coprime to 6 x 13 with A_min m^2 < 24 n_up_to  [smallest address in the law class A_min = 47; bound isqrt = 3913; largest allowed m = 3911; file 3911]
PASS P7 lane 5, n <= 300,000,000: largest m = largest m coprime to 6 x 5 with A_min m^2 < 24 n_up_to  [smallest address in the law class A_min = 23; bound isqrt = 17693; largest allowed m = 17693; file 17693]
NOTE P8 lane 5, n <= 30,000,000: share of pairs whose multiplier reads 0  [61175/626343 = 0.09767; m not a prime: 0.03057; bundle sample share 0.00331]
NOTE P8 lane 7, n <= 30,000,000: share of pairs whose multiplier reads 0  [243634/930600 = 0.26180; m not a prime: 0.04669; bundle sample share 0.00266]
NOTE P8 lane 13, n <= 30,000,000: share of pairs whose multiplier reads 0  [66040/1215366 = 0.05433; m not a prime: 0.05342; bundle sample share 0.00195]
NOTE P8 lane 5, n <= 300,000,000: share of pairs whose multiplier reads 0  [611796/6262322 = 0.09769; m not a prime: 0.03054; bundle sample share 0.00173]
PASS P9 every number of casebook B-09 about these rows appears in the file  [missing: []]
PASS P10 and every one of those 11 numbers is a cell of the file
NOTE ladder file bytes  [1239 bytes, CRLF: 15, LF: 0]
PASS L1 header and every row have 17 cells  [17 columns, 14 rows]
PASS L2 rung counts  [['0', '1', '2', '3', '5', '10', '30', '100', '300', '1000', '3000', '10000', '14090', 'all 17979']]
PASS L3 rung counts strictly increase
PASS L4 largest prime does not decrease  [[11, 17, 19, 29, 59, 191, 797, 2753, 10433, 36013, 137197, 199999, 199999]]
PASS L5 digit counts do not decrease
NOTE L6 digits(address) - 2 digits(m) per row  [[1, 1, 2, 2, 2, 2, 3, 3, 2, 2, 2, 1, 2, 2]   (address = 527 m^2; 527 has 3 digits)]
NOTE L7 digits(address) - digits(n) per row  [[1, 1, 2, 1, 1, 1, 2, 2, 1, 2, 2, 1, 1, 1]   (n = (address + 1)/24)]
PASS L8 multipliers lie in 0..l-1 on each lane
PASS L9 reading = base reading x multiplier (mod l) on lanes 5, 7, 13, every row  [base readings {5: 2, 7: 1, 13: 1}; failing rows []]
PASS L10 sister 455 reading reduced mod 5, 7, 13 equals the three lane readings (no joining), every row  [failing rows []]
PASS L11 order_reversed and one_prime_at_a_time read "same" on rows 0..13
NOTE L12 blank cells  [[('0', 'largest_prime'), ('3', 'direct_against_the_law'), ('5', 'direct_against_the_law'), ('10', 'direct_against_the_law'), ('30', 'direct_against_the_law'), ('100', 'direct_against_the_law'), ('300', 'direct_against_the_law'), ('1000', 'direct_against_the_law'), ('3000', 'direct_against_the_law'), ('10000', 'direct_against_the_law'), ('14090', 'direct_against_the_law'), ('all 17979', 'order_reversed'), ('all 17979', 'one_prime_at_a_time'), ('all 17979', 'direct_against_the_law')]]
NOTE L13 direct_reading_from / direct_against_the_law by row  [[('0', 'exact p(n)', 'equal'), ('1', 'exact p(n)', 'equal'), ('2', 'lane files', 'equal'), ('3', 'beyond the files', ''), ('5', 'beyond the files', ''), ('10', 'beyond the files', ''), ('30', 'beyond the files', ''), ('100', 'beyond the files', ''), ('300', 'beyond the files', ''), ('1000', 'beyond the files', ''), ('3000', 'beyond the files', ''), ('10000', 'beyond the files', ''), ('14090', 'beyond the files', ''), ('all 17979', 'beyond the files', '')]]
PASS L14 last row (all 17979 primes) reads 0 on all three lanes and on the sister
PASS L15 casebook B-24 numbers (17,979 primes; 14,090 good; 30 primes largest 191: m 56, address 115, n 113 digits) against the file  [row 30: largest 191, digits 56/115/113]
PASS L16 row 0: address 527 (3 digits), n = 22 (2 digits), sister reading = 1002 mod 455
PASS L17 rungs 14090 and all 17979 both end at the prime 199999
NOTE L18 overall  [24 PASS, 0 FAIL, 11 NOTE]
```

### 7.3 pair rows, prime-m rule, negative controls, counting at N = 3x10^9 and 3x10^10, `sq_pairs_driver.py`  [pairs_driver_stdout.txt]
```
compile rc 0 warnings: none
ROWS OF THE FILE, recomputed (pairs V3 = categories 0 + 1; p(n) tables only to n = 3,000,000)
lane  5 N= 30,000,000: pairs   626,343 vs   626,343  zero   61,175 vs   61,175  m not prime  19,148 vs  19,148  largest m  5,593 vs  5,593  | checkable  62,675 mism 0  routes differ 0  excluded(q^2|A) 6,930  forced-zero targets 58,419
lane  7 N= 30,000,000: pairs   930,600 vs   930,600  zero  243,634 vs  243,634  m not prime  43,452 vs  43,452  largest m  5,591 vs  5,591  | checkable  93,049 mism 0  routes differ 0  excluded(q^2|A) 23,899  forced-zero targets 235,150
lane 13 N= 30,000,000: pairs 1,215,366 vs 1,215,366  zero   66,040 vs   66,040  m not prime  64,936 vs  64,936  largest m  3,911 vs  3,911  | checkable 121,366 mism 0  routes differ 0  excluded(q^2|A) 31,807  forced-zero targets 61,253
lane  5 N=300,000,000: pairs 6,262,322 vs 6,262,322  zero  611,796 vs  611,796  m not prime 191,289 vs 191,289  largest m 17,693 vs 17,693  | checkable  62,675 mism 0  routes differ 0  excluded(q^2|A) 69,187  forced-zero targets 584,160

T10  prime m: zero-multiplier pairs against pairs x z_q (z_q = q/(2(q+1)) if q = -2 mod l; 1/(q+1) if q = -1 mod l; else 0), rows N = 30,000,000
  lane 5: 50 prime m, 25 with z_q > 0, within tolerance q: 50/50;  largest |observed - predicted| = 4 at m = 103 (pairs 1132, observed 557, predicted 561, q = -2 mod l)
  lane 7: 46 prime m, 16 with z_q > 0, within tolerance q: 46/46;  largest |observed - predicted| = 6 at m = 103 (pairs 1212, observed 594, predicted 600, q = -2 mod l)
  lane 13: 43 prime m, 7 with z_q > 0, within tolerance q: 43/43;  largest |observed - predicted| = 10 at m = 167 (pairs 497, observed 237, predicted 247, q = -2 mod l)
   lane 5 m = 13 q = -2 mod l z_q = 13/28 pairs 70586 observed zero 32772 predicted 32772 diff 0
   lane 5 m = 19 q = -1 mod l z_q = 1/20 pairs 33150 observed zero 1658 predicted 1658 diff 0
   lane 5 m = 23 q = -2 mod l z_q = 23/48 pairs 22640 observed zero 10848 predicted 10848 diff 0
   lane 5 m = 29 q = -1 mod l z_q = 1/30 pairs 14251 observed zero 474 predicted 475 diff -1
   lane 5 m = 43 q = -2 mod l z_q = 43/88 pairs 6486 observed zero 3168 predicted 3169 diff -1
   lane 5 m = 53 q = -2 mod l z_q = 53/108 pairs 4270 observed zero 2095 predicted 2095 diff 0
   lane 5 m = 59 q = -1 mod l z_q = 1/60 pairs 3446 observed zero 57 predicted 57 diff 0

NEGATIVE CONTROLS (N = 3,000,000)
control lane 11, law class (-A/11) = -1              pairs  116,486  checked  116,486  mismatches  102,757  (88% )
control lane 5, other class (-A/5) = +1              pairs   62,173  checked   62,173  mismatches   49,756  (80% )
control lane 7, other class (-A/7) = +1              pairs   92,613  checked   92,613  mismatches   79,416  (85% )
control lane 13, other class (-A/13) = +1            pairs  121,243  checked  121,243  mismatches  111,930  (92% )
control lane 5, sign of e flipped                    pairs   62,675  checked   62,675  mismatches   46,234  (73% )
control lane 7, sign of e flipped                    pairs   93,049  checked   93,049  mismatches   69,616  (74% )
control lane 13, sign of e flipped                   pairs  121,366  checked  121,366  mismatches   98,662  (81% )

ZERO-MULTIPLIER SHARE BEYOND THE FILES (counting only; the pair set is V3)
  lane  5 N= 3,000,000,000: pairs   62,619,522  zero   6,118,052  share 9.7702%  m not prime 1,911,905  largest m 55,949  excluded(q^2|A) 691,629  routes differ 0  (3.2 s)
  lane  7 N= 3,000,000,000: pairs   93,063,932  zero  24,363,764  share 26.1796%  m not prime 4,353,057  largest m 55,949  excluded(q^2|A) 2,390,419  routes differ 0  (4.3 s)
  lane 13 N= 3,000,000,000: pairs  121,605,746  zero   6,610,968  share 5.4364%  m not prime 6,537,119  largest m 39,139  excluded(q^2|A) 3,186,570  routes differ 0  (6.0 s)
  lane  5 N=30,000,000,000: pairs  626,183,665  zero  61,181,055  share 9.7705%  m not prime 19,114,719  largest m 176,929  excluded(q^2|A) 6,915,652  routes differ 0  (38.9 s)
  lane  7 N=30,000,000,000: pairs  930,642,352  zero 243,637,233  share 26.1795%  m not prime 43,535,282  largest m 176,929  excluded(q^2|A) 23,904,515  routes differ 0  (70.6 s)
  lane 13 N=30,000,000,000: pairs 1,216,109,843  zero  66,115,662  share 5.4367%  m not prime 65,408,021  largest m 123,769  excluded(q^2|A) 31,870,440  routes differ 0  (101.7 s)

SHARE TABLE (zero-multiplier pairs / pairs)
  lane  5  N =     30,000,000       61,175 /      626,343 = 9.7670%   [file row, recomputed here]
  lane  5  N =    300,000,000      611,796 /    6,262,322 = 9.7695%   [file row, recomputed here]
  lane  5  N =  3,000,000,000    6,118,052 /   62,619,522 = 9.7702%   [extension (this report)]
  lane  5  N = 30,000,000,000   61,181,055 /  626,183,665 = 9.7705%   [extension (this report)]
  lane  7  N =     30,000,000      243,634 /      930,600 = 26.1803%   [file row, recomputed here]
  lane  7  N =  3,000,000,000   24,363,764 /   93,063,932 = 26.1796%   [extension (this report)]
  lane  7  N = 30,000,000,000  243,637,233 /  930,642,352 = 26.1795%   [extension (this report)]
  lane 13  N =     30,000,000       66,040 /    1,215,366 = 5.4338%   [file row, recomputed here]
  lane 13  N =  3,000,000,000    6,610,968 /  121,605,746 = 5.4364%   [extension (this report)]
  lane 13  N = 30,000,000,000   66,115,662 / 1,216,109,843 = 5.4367%   [extension (this report)]
written: ['pairs_by_m_first64.csv', 'pairs_driver_stdout.txt', 'pairs_negative_controls.csv', 'pairs_prime_m_zero_prediction.csv', 'pairs_recomputed_vs_csv.csv', 'pairs_run_log.txt', 'pairs_zero_share_by_octave.csv', 'pairs_zero_share_extension.csv']
```

### 7.4 the three readings of "pair", the first differing item, sha256, float scan, `sq_report_facts.py`  [report_facts_stdout.txt, cut before the inventory]
```
(a) THREE READINGS OF "PAIR" at N = 3,000,000 (p(n) tables exist for every pair here); V1 = categories 0+1+2, V2 = category 0, V3 = categories 0+1
    category 0: no prime of m divides A; 1: some prime of m divides A, none squared; 2: some prime q of m has q^2 dividing A
    lane  5: pairs V1 63,365  V2 57,397  V3 62,675 (casebook B-09: 62,675)   forced-zero targets V1 5,866  V2 5,631  V3 5,854 (casebook B-11: 5,854)   one-term law mismatches / pairs: cat 0 0/57,397, cat 1 0/5,278, cat 2 577/690
    lane  7: pairs V1 95,437  V2 81,913  V3 93,049 (casebook B-09: 93,049)   forced-zero targets V1 23,562  V2 22,956  V3 23,516 (casebook B-11: 23,516)   one-term law mismatches / pairs: cat 0 0/81,913, cat 1 0/11,136, cat 2 1989/2,388
    lane 13: pairs V1 124,536  V2 106,138  V3 121,366 (no casebook number for lane 13)   forced-zero targets V1 6,118  V2 6,098  V3 6,114 (casebook B-11: 6,114)   one-term law mismatches / pairs: cat 0 0/106,138, cat 1 0/15,228, cat 2 2946/3,170

(b) FROM pairs_run_log.txt (first block of each of the four file rows)
    sq_pairs lane 5 N 30000000 table p5.bin NT 3000000   (0.05 s)
       FIRSTMISM cat 2 A 1127 m 7 n 47 n2 2301 table 0 expected 2
       CAT 0 pairs 573617 zero 58595 comp 16554 largest 5593 checked 57397 mism 0 stepdiff 0
       CAT 1 pairs 52726 zero 2580 comp 2594 largest 5543 checked 5278 mism 0 stepdiff 0
       CAT 2 pairs 6930 zero 149 comp 353 largest 791 checked 690 mism 577 stepdiff 0
       FORCED V1 58533 V2 56162 V3 58419
    sq_pairs lane 7 N 30000000 table p7.bin NT 3000000   (0.07 s)
       FIRSTMISM cat 2 A 575 m 5 n 24 n2 599 table 1 expected 0
       CAT 0 pairs 819246 zero 237110 comp 35972 largest 5591 checked 81913 mism 0 stepdiff 0
       CAT 1 pairs 111354 zero 6524 comp 7480 largest 5543 checked 11136 mism 0 stepdiff 0
       CAT 2 pairs 23899 zero 562 comp 1640 largest 1115 checked 2388 mism 1989 stepdiff 0
       FORCED V1 235604 V2 229542 V3 235150
    sq_pairs lane 13 N 30000000 table p13.bin NT 3000000   (0.07 s)
       FIRSTMISM cat 2 A 1175 m 5 n 49 n2 1224 table 9 expected 6
       CAT 0 pairs 1062762 zero 65272 comp 52986 largest 3911 checked 106138 mism 0 stepdiff 0
       CAT 1 pairs 152604 zero 768 comp 11950 largest 3901 checked 15228 mism 0 stepdiff 0
       CAT 2 pairs 31807 zero 164 comp 2558 largest 775 checked 3170 mism 2946 stepdiff 0
       FORCED V1 61289 V2 61095 V3 61253
    sq_pairs lane 5 N 300000000 table p5.bin NT 3000000   (0.40 s)
       FIRSTMISM cat 2 A 1127 m 7 n 47 n2 2301 table 0 expected 2
       CAT 0 pairs 5735231 zero 585868 comp 165560 largest 17693 checked 57397 mism 0 stepdiff 0
       CAT 1 pairs 527091 zero 25928 comp 25729 largest 17687 checked 5278 mism 0 stepdiff 0
       CAT 2 pairs 69187 zero 1496 comp 3480 largest 2527 checked 690 mism 577 stepdiff 0
       FORCED V1 585286 V2 561577 V3 584160

(c) SHA-256 of the uploaded files
    e5fe85baec88123fa5b3f555294242c5dcc13728c62a578896f0291974939a0b square_law_pairs_checked.csv
    4fc842d05cacbc278672afeda9e738115d0063819816a832a01317d9e52026fb square_law_ladder_lanes_5_7_13.csv

(d) FLOATING-POINT SCAN of the own sources (A1): lines with float tokens outside comments
    sq_baseline_samples.py: 7 line(s)
        line 4 : The judge is baseline_ieee754_hrr: Hardy-Ramanujan-Rademacher p(n) in arbitrary-precision floating point (symp
        line 5 : Every number it produces is labelled "baseline (arbitrary-precision float)". It never feeds the exact side: th
        line 17 : """baseline (arbitrary-precision float): exact-integer-valued p(n) by Hardy-Ramanujan-Rademacher; judge only""
        line 18 : from sympy.functions.combinatorial.numbers import partition
        line 57 : P(f'PART 1  judge against own tables at {len(ns)} values of n in [{min(ns):,}, {max(ns):,}]: {bad} differ ({ti
        line 72 : P(f'PART 2  lane {l}, row n <= {N:,}: {len(samples)} sampled pairs with n2 > {NT:,} (largest n2 {max(s[3] for 
        line 102 : P(f'PART 3  {len(pick)} values of m, largest n2 {max(r[2] for r in rows3):,}: {bad3} differ ({time.time() - t0
    sq_boundary_check.py: 0 line(s)
    sq_complete_law.py: 0 line(s)
    sq_csv_checks.py: 0 line(s)
    sq_ladder.py: 0 line(s)
    sq_pairs.c: 0 line(s)
    sq_pairs_driver.py: 0 line(s)
    sq_ptable.c: 0 line(s)
    sq_report_facts.py: 2 line(s)
        line 34 : print('\n(d) FLOATING-POINT SCAN of the own sources (A1): lines with float tokens outside comments')
        line 35 : pat = re.compile(r'\bfloat\b|\bdouble\b|\*\*\s*0?\.5|math\.(sqrt|log|exp|pow)|np\.(sqrt|log|exp|float)|\bsqrt\
    sq_test_nodes.py: 3 line(s)
        line 17 : '384 hash-sampled pairs against the Hardy-Ramanujan-Rademacher value of p(n2) (sympy partition; baseline (arbi
        line 25 : 'Hardy-Ramanujan-Rademacher p(n) (sympy; baseline (arbitrary-precision float)) reduced mod 5, 7, 13, 455.', 'e
        line 69 : R['T03'] = ('PASS' if not bad else 'FAIL', f'{len(s)} sampled pairs, {len(bad)} differ from the judge (baselin
```

### 7.5 the third term, `sq_complete_law.py`  [complete_law_log.txt]
```
lane 5: single-prime relation (*) on all law-class addresses, primes 5..300 except 5: checks 60,800; checks with q^2 | A 658; mismatches of (*) 0; (of those with q^2 | A: 0); without the third term, mismatches among the q^2 | A checks: 550
lane 5: pairs by the recursion (*) one prime at a time: pairs with some q^2 | A: 690, mismatches 0; pairs of the uploaded files' kind: 62,675, mismatches 0
lane 7: single-prime relation (*) on all law-class addresses, primes 5..300 except 7: checks 90,322; checks with q^2 | A 2,228; mismatches of (*) 0; (of those with q^2 | A: 0); without the third term, mismatches among the q^2 | A checks: 1,855
lane 7: pairs by the recursion (*) one prime at a time: pairs with some q^2 | A: 2,388, mismatches 0; pairs of the uploaded files' kind: 93,049, mismatches 0
lane 13: single-prime relation (*) on all law-class addresses, primes 5..300 except 13: checks 117,325; checks with q^2 | A 2,926; mismatches of (*) 0; (of those with q^2 | A: 0); without the third term, mismatches among the q^2 | A checks: 2,720
lane 13: pairs by the recursion (*) one prime at a time: pairs with some q^2 | A: 3,170, mismatches 0; pairs of the uploaded files' kind: 121,366, mismatches 0
```

### 7.6 outside judge, `sq_baseline_samples.py`  [baseline_samples_log.txt]
```
PART 1  judge against own tables at 60 values of n in [46,578, 3,000,000]: 0 differ (7.7 s)  [baseline (arbitrary-precision float)]
PART 2  lane 5, row n <= 30,000,000: 120 sampled pairs with n2 > 3,000,000 (largest n2 29,849,001); 13 have multiplier 0; mismatches against the judge: 0 (50.5 s)  [baseline (arbitrary-precision float)]
PART 2  lane 7, row n <= 30,000,000: 105 sampled pairs with n2 > 3,000,000 (largest n2 29,632,324); 19 have multiplier 0; mismatches against the judge: 0 (41.8 s)  [baseline (arbitrary-precision float)]
PART 2  lane 13, row n <= 30,000,000: 100 sampled pairs with n2 > 3,000,000 (largest n2 29,904,774); 6 have multiplier 0; mismatches against the judge: 0 (27.5 s)  [baseline (arbitrary-precision float)]
PART 2  lane 5, row n <= 300,000,000: 59 sampled pairs with n2 > 3,000,000 (largest n2 298,488,202); 5 have multiplier 0; mismatches against the judge: 0 (83.3 s)  [baseline (arbitrary-precision float)]
PART 2  total: 384 sampled pairs, 0 mismatches
PART 3  base 527, m =  1171 = 1171         n2 =    30,110,167  law (5,7,13,455) = (4, 6, 10, 244)  judge = (4, 6, 10, 244)  equal
PART 3  base 527, m =  1429 = 1429         n2 =    44,839,817  law (5,7,13,455) = (2, 3, 1, 157)  judge = (2, 3, 1, 157)  equal
PART 3  base 527, m =  1667 = 1667         n2 =    61,019,771  law (5,7,13,455) = (2, 3, 2, 262)  judge = (2, 3, 2, 262)  equal
PART 3  base 527, m =  1921 = 17*113       n2 =    81,031,542  law (5,7,13,455) = (0, 6, 9, 230)  judge = (0, 6, 9, 230)  equal
PART 3  base 527, m =  2173 = 41*53        n2 =   103,685,691  law (5,7,13,455) = (0, 3, 3, 185)  judge = (0, 3, 3, 185)  equal
PART 3  base 527, m =  2437 = 2437         n2 =   130,409,861  law (5,7,13,455) = (2, 3, 6, 227)  judge = (2, 3, 6, 227)  equal
PART 3  base 527, m =  2687 = 2687         n2 =   158,538,486  law (5,7,13,455) = (2, 1, 8, 372)  judge = (2, 1, 8, 372)  equal
PART 3  base 527, m =  2939 = 2939         n2 =   189,669,957  law (5,7,13,455) = (3, 6, 1, 118)  judge = (3, 6, 1, 118)  equal
PART 3  base 527, m =  3191 = 3191         n2 =   223,590,312  law (5,7,13,455) = (2, 6, 11, 167)  judge = (2, 6, 11, 167)  equal
PART 3  base 527, m =  3439 = 19*181       n2 =   259,695,082  law (5,7,13,455) = (2, 3, 11, 297)  judge = (2, 3, 11, 297)  equal
PART 3  base 527, m =  3553 = 11*17*19     n2 =   277,197,806  law (5,7,13,455) = (1, 5, 6, 201)  judge = (1, 5, 6, 201)  equal
PART 3  base 527, m =  3701 = 3701         n2 =   300,772,097  law (5,7,13,455) = (3, 4, 10, 88)  judge = (3, 4, 10, 88)  equal
PART 3  base 527, m =  3953 = 59*67        n2 =   343,125,506  law (5,7,13,455) = (1, 4, 12, 116)  judge = (1, 4, 12, 116)  equal
PART 3  base 527, m =  4213 = 11*383       n2 =   389,746,561  law (5,7,13,455) = (0, 0, 10, 140)  judge = (0, 0, 10, 140)  equal
PART 3  base 527, m =  4451 = 4451         n2 =   435,025,347  law (5,7,13,455) = (1, 1, 6, 71)  judge = (1, 1, 6, 71)  equal
PART 3  base 527, m =  4709 = 17*277       n2 =   486,919,037  law (5,7,13,455) = (3, 3, 5, 213)  judge = (3, 3, 5, 213)  equal
PART 3  base 527, m =  4967 = 4967         n2 =   541,735,996  law (5,7,13,455) = (2, 3, 3, 367)  judge = (2, 3, 3, 367)  equal
PART 3  base 527, m =  5221 = 23*227       n2 =   598,558,717  law (5,7,13,455) = (4, 3, 11, 24)  judge = (4, 3, 11, 24)  equal
PART 3  base 527, m =  5479 = 5479         n2 =   659,176,892  law (5,7,13,455) = (2, 4, 2, 67)  judge = (2, 4, 2, 67)  equal
PART 3  base 527, m =  5731 = 11*521       n2 =   721,207,427  law (5,7,13,455) = (4, 2, 8, 359)  judge = (4, 2, 8, 359)  equal
PART 3  base 527, m =  5983 = 31*193       n2 =   786,026,846  law (5,7,13,455) = (0, 1, 0, 260)  judge = (0, 1, 0, 260)  equal
PART 3  base 527, m =  6239 = 17*367       n2 =   854,730,782  law (5,7,13,455) = (2, 3, 2, 262)  judge = (2, 3, 2, 262)  equal
PART 3  base 527, m =  6493 = 43*151       n2 =   925,742,451  law (5,7,13,455) = (0, 2, 6, 240)  judge = (0, 2, 6, 240)  equal
PART 3  base 527, m =  6743 = 11*613       n2 =   998,402,576  law (5,7,13,455) = (0, 6, 6, 370)  judge = (0, 6, 6, 370)  equal
PART 3  24 values of m, largest n2 998,402,576: 0 differ (111.4 s)  [baseline (arbitrary-precision float)]
```

### 7.7 inclusive against exclusive boundary, copies of the uploaded files, `sq_boundary_check.py`  [boundary_check_stdout.txt]
```
boundary at N: n2 <= N (inclusive) against n2 < N (exclusive); pairs, zero multiplier, m not prime, largest m
  lane  5 N =  30,000,000: inclusive (626343, 61175, 19148, 5593)  exclusive (626343, 61175, 19148, 5593)  identical
  lane  7 N =  30,000,000: inclusive (930600, 243634, 43452, 5591)  exclusive (930600, 243634, 43452, 5591)  identical
  lane 13 N =  30,000,000: inclusive (1215366, 66040, 64936, 3911)  exclusive (1215366, 66040, 64936, 3911)  identical
  lane  5 N = 300,000,000: inclusive (6262322, 611796, 191289, 17693)  exclusive (6262322, 611796, 191289, 17693)  identical
shared copy against uploads_named copy (sha256)
  square_law_pairs_checked.csv copies equal {'_shared': 'e5fe85baec88123fa5b3f555294242c5dcc13728c62a578896f0291974939a0b', 'uploads_named': 'e5fe85baec88123fa5b3f555294242c5dcc13728c62a578896f0291974939a0b'}
  square_law_ladder_lanes_5_7_13.csv copies equal {'_shared': '4fc842d05cacbc278672afeda9e738115d0063819816a832a01317d9e52026fb', 'uploads_named': '4fc842d05cacbc278672afeda9e738115d0063819816a832a01317d9e52026fb'}
```

### 7.8 ladder: file rungs and extension rungs, `sq_ladder.py`  [ladder_run_log.txt]
```
base: A0 = 527  n0 = (A0 + 1)/24 = 22  exact p(22) = 1002  p(22) mod 5, 7, 13, 455 = [2, 1, 1, 92]
base class (-A0/l) on lanes 5, 7, 13 = [-1, -1, -1]  A0 = 17 x 31 (17 and 31 divide the base, squares do not): True
primes 11..199999 except 13: 17979  (casebook B-24: 17,979); largest 199999
good primes (factor not 0 on lanes 5, 7, 13): 14090  (casebook B-24: 14,090); largest 199999
first prime whose factor is 0 on each lane: {5: 43, 7: 89, 13: 89}  (casebook B-24: 43 on lane 5, 89 on lanes 7 and 13)
bad primes per lane: {5: 2283, 7: 1517, 13: 751}  bad on at least one lane: 3889
BAD PRIMES BY SIZE, primes 11..199,999 except 13 (the ladder file's own prime range)
   range of q            primes   zero on 5          zero on 7          zero on 13         zero on at least one lane
   [     11,     100)        20        3  15.00%        1   5.00%        1   5.00%        4  20.00%
   [    100,    1000)       143       22  15.38%       14   9.79%        5   3.50%       36  25.17%
   [   1000,   10000)      1061      128  12.06%       85   8.01%       37   3.49%      219  20.64%
   [  10000,  100000)      8363     1055  12.62%      707   8.45%      359   4.29%     1803  21.56%
   [ 100000,  200000)      8392     1075  12.81%      710   8.46%      349   4.16%     1827  21.77%
   all of them             17979     2283  12.70%     1517   8.44%      751   4.18%     3889  21.63%
   Claude's model (undo: delete this line): a prime is zero on lane l when q = -2 (mod l) and (-527/q) = -1, i.e. 1/(2 phi(l)): 1/8 = 12.50%, 1/12 = 8.33%, 1/24 = 4.17%;
   on at least one lane: (1/2)(1 - (3/4)(5/6)(11/12)) = 41/192 = 21.35% (the three residue conditions and the symbol are independent by the Chinese remainder theorem)
rung         0: largest prime          digits m/A/n 1/3/2  mult 1,1,1  read 2,1,1  sister 92  1-at-a-time same  reversed same  direct exact p(n) equal  vs file: none  (0.0 s)
rung         1: largest prime      11  digits m/A/n 2/5/4  mult 1,2,6  read 2,2,6  sister 422  1-at-a-time same  reversed same  direct exact p(n) equal  vs file: none  (0.0 s)
rung         2: largest prime      17  digits m/A/n 3/8/6  mult 3,3,3  read 1,3,3  sister 276  1-at-a-time same  reversed same  direct lane files equal  vs file: none  (0.0 s)
rung         3: largest prime      19  digits m/A/n 4/10/9  mult 3,5,6  read 1,5,6  sister 201  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung         5: largest prime      29  digits m/A/n 7/16/15  mult 1,1,5  read 2,1,5  sister 57  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung        10: largest prime      59  digits m/A/n 15/32/31  mult 1,1,7  read 2,1,7  sister 267  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung        30: largest prime     191  digits m/A/n 56/115/113  mult 2,3,6  read 4,3,6  sister 409  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung       100: largest prime     797  digits m/A/n 242/487/485  mult 3,6,7  read 1,6,7  sister 111  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung       300: largest prime    2753  digits m/A/n 886/1774/1773  mult 3,2,5  read 1,2,5  sister 226  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.0 s)
rung      1000: largest prime   10433  digits m/A/n 3536/7074/7072  mult 2,6,7  read 4,6,7  sister 384  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.1 s)
rung      3000: largest prime   36013  digits m/A/n 12209/24420/24418  mult 4,3,8  read 3,3,8  sister 73  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (0.4 s)
rung     10000: largest prime  137197  digits m/A/n 46538/93077/93076  mult 4,5,5  read 3,5,5  sister 278  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (4.0 s)
rung     14090: largest prime  199999  digits m/A/n 67903/135808/135807  mult 1,1,3  read 2,1,3  sister 302  1-at-a-time same  reversed same  direct beyond the files   vs file: none  (7.7 s)
rung all 17979: largest prime  199999  digits m/A/n 86647/173296/173295  mult 0,0,0  read 0,0,0  sister 0  1-at-a-time same  reversed same  direct beyond the files   vs file: order_reversed (blank in file, recomputed: same); one_prime_at_a_time (blank in file, recomputed: same)  (11.6 s)
base-527 sub-ladder against the lane files, squarefree m coprime to 6 x 455, m <= 369: (checks, mismatches) per modulus = {5: [74, 0], 7: [74, 0], 13: [74, 0], 455: [74, 0]}
EXTENSION rung 30000: largest prime 456461  digits m/A/n 155448/310899/310897  mult 2,1,1  read 4,1,1  sister 274  sister-vs-lanes 1  1-at-a-time same  reversed same  (30.1 s)
primes 11..1,999,999 except 13: 148928  good: 117098  largest good prime 1999979
BAD PRIMES BY SIZE, primes 11..1,999,999 except 13
   range of q            primes   zero on 5          zero on 7          zero on 13         zero on at least one lane
   [     11,     100)        20        3  15.00%        1   5.00%        1   5.00%        4  20.00%
   [    100,    1000)       143       22  15.38%       14   9.79%        5   3.50%       36  25.17%
   [   1000,   10000)      1061      128  12.06%       85   8.01%       37   3.49%      219  20.64%
   [  10000,  100000)      8363     1055  12.62%      707   8.45%      359   4.29%     1803  21.56%
   [ 100000,  200000)      8392     1075  12.81%      710   8.46%      349   4.16%     1827  21.77%
   [ 200000, 2000000)    130949    16368  12.50%    10942   8.36%     5447   4.16%    27941  21.34%
   all of them            148928    18651  12.52%    12459   8.37%     6198   4.16%    31830  21.37%
   Claude's model (undo: delete this line): a prime is zero on lane l when q = -2 (mod l) and (-527/q) = -1, i.e. 1/(2 phi(l)): 1/8 = 12.50%, 1/12 = 8.33%, 1/24 = 4.17%;
   on at least one lane: (1/2)(1 - (3/4)(5/6)(11/12)) = 41/192 = 21.35% (the three residue conditions and the symbol are independent by the Chinese remainder theorem)
EXTENSION rung all good primes below 2000000 (117098): largest prime 1999979  digits m/A/n 682534/1365070/1365069  mult 4,6,10  read 3,6,10  sister 153  sister-vs-lanes 1  1-at-a-time same  reversed same  (422.8 s)
primes 11..1,999,999 except 13: 148928  good: 117098  largest good prime 1999979
BAD PRIMES BY SIZE, primes 11..1,999,999 except 13
   range of q            primes   zero on 5          zero on 7          zero on 13         zero on at least one lane
   [     11,     100)        20        3  15.00%        1   5.00%        1   5.00%        4  20.00%
   [    100,    1000)       143       22  15.38%       14   9.79%        5   3.50%       36  25.17%
   [   1000,   10000)      1061      128  12.06%       85   8.01%       37   3.49%      219  20.64%
   [  10000,  100000)      8363     1055  12.62%      707   8.45%      359   4.29%     1803  21.56%
   [ 100000,  200000)      8392     1075  12.81%      710   8.46%      349   4.16%     1827  21.77%
   [ 200000, 2000000)    130949    16368  12.50%    10942   8.36%     5447   4.16%    27941  21.34%
   all of them            148928    18651  12.52%    12459   8.37%     6198   4.16%    31830  21.37%
   Claude's model (undo: delete this line): a prime is zero on lane l when q = -2 (mod l) and (-527/q) = -1, i.e. 1/(2 phi(l)): 1/8 = 12.50%, 1/12 = 8.33%, 1/24 = 4.17%;
   on at least one lane: (1/2)(1 - (3/4)(5/6)(11/12)) = 41/192 = 21.35% (the three residue conditions and the symbol are independent by the Chinese remainder theorem)
EXTENSION rung all primes below 2000000 (148928): largest prime 1999993  digits m/A/n 867973/1735948/1735946  mult 0,0,0  read 0,0,0  sister 0  sister-vs-lanes 1  1-at-a-time   reversed   (8.2 s)
total seconds 489.7
```

### 7.9 test nodes T09, T11, T18, T19 (first 14 characters of each node line, then its evidence line, as saved) and the supporting figures, `sq_test_nodes.py post`  [test_nodes_stdout.txt, excerpt: the full node lines are in that file and in `test_nodes.csv`]
```
T09 [PASS] (be ...
      evidence: lane 5: 9.7670% -> 9.7702% (difference 0.0032% points); lane 7: 26.1803% -> 26.1796% (difference -0.0007% points); lane 13: 5.4338% -> 5.4364% (difference 0.0026% points)
T11 [PASS] (be ...
      evidence: observed vs model (lane 5, lane 7, lane 13, any lane): primes below 200,000 (17,979 primes): 12.6981% vs 12.5000%, 8.4376% vs 8.3333%, 4.1771% vs 4.1667%, 21.6308% vs 21.3542%; primes below 2,000,000 (148,928 primes): 12.5235% vs 12.5000%, 8.3658% vs 8.3333%, 4.1617% vs 4.1667%, 21.3727% vs 21.3542%
T18 [PASS] (af ...
      evidence: lane 5, m = 7: pairs 239,900 (B-34: 239,900); lane 7, m = 5: pairs 493,715 (B-34: 493,715); lane 13, m = 5: pairs 531,693 (B-34: 531,693)
T19 [PASS] (af ...
      evidence: lane 5: 9.7670% -> 9.7705% (difference 0.0035% points); lane 7: 26.1803% -> 26.1795% (difference -0.0008% points); lane 13: 5.4338% -> 5.4367% (difference 0.0029% points)

SUPPORTING FIGURE 1: which m carry the zero-multiplier pairs (rows N = 30,000,000, first 64 m only)
  lane 5: m=13: 32,772 of 70,586 pairs; m=23: 10,848 of 22,640 pairs; m=43: 3,168 of 6,486 pairs; m=49: 2,142 of 4,896 pairs; these four m give 48,930 of 61,175 zero pairs = 79.9837%
  lane 7: m=5: 205,714 of 493,715 pairs; m=19: 16,869 of 35,517 pairs; m=13: 5,402 of 75,628 pairs; m=47: 2,849 of 5,817 pairs; these four m give 230,834 of 243,634 zero pairs = 94.7462%
  lane 13: m=11: 52,013 of 113,486 pairs; m=37: 4,916 of 10,106 pairs; m=49: 2,471 of 5,648 pairs; m=55: 1,999 of 4,359 pairs; these four m give 61,399 of 66,040 zero pairs = 92.9724%

SUPPORTING FIGURE 2: pairs per million of N (lane 5) -- linear growth
  N =     30,000,000: pairs      626,343  per million of N: 20878
  N =    300,000,000: pairs    6,262,322  per million of N: 20874
  N =  3,000,000,000: pairs   62,619,522  per million of N: 20873
  N = 30,000,000,000: pairs  626,183,665  per million of N: 20872

SUPPORTING FIGURE 3: ladder rung 3 is itself a pair of the lane-5 row N = 300,000,000
  A = 527 (n = 22), m = 3553 = 11 x 17 x 19: gcd(m, 6 x 5) = 1; (-A/5) = -1; 17^2 divides A: False, 11^2, 19^2 divide A: False; n2 = 277,197,806 <= 300,000,000: True; prime of m dividing A: 17 (category C1)
```

## 8. Files and how to rerun

See `MANIFEST.md`. From the folder `/home/claude/results/` (single process): tables `sq_ptable M N out.bin`; pair rows, prime-m rule, controls and the counting extension `python3 -I squareFiles/sq_pairs_driver.py PAIRS_CSV BIN TAB squareFiles 3000000000 30000000000`; ladder `python3 -I squareFiles/sq_ladder.py LADDER_CSV TAB squareFiles 30000 goodall2M all2M:nostep`; judge `python3 -I squareFiles/sq_baseline_samples.py BIN TAB squareFiles`; nodes `python3 -I squareFiles/sq_test_nodes.py post squareFiles`.
