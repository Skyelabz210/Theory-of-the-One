# Node T3 at q^4,000,000: the fitted "apart" rules on every prime above 337

Agent t3T3 · 26 December 2026 · folder `/home/claude/results/t3T3/`

Open item: the record `one_series_for_the_seventeen.md`, section 3.6 and the row T3 of its friction table (section 4), whose last words are "Next: both fitted rules on primes above 337 (needs q^4,000,000)". Node T2 and nodes D3 to D5 belong to agent postD3 and were not run here.

This file is assembled by `t3_assemble_report.py` from `REPORT_template.md`: every excerpt in section 8 and the table in section 2.1 is copied by code from the log and table files, not retyped.

## 0. Result

**All 548 preregistered cells pass at q^4,000,000, in both lanes: 0 misses and 0 control failures.** A *cell* is one prime l above 337 together with one family (A, B or G) of series; it holds every law of that family at l (1753 laws in all). The rules are the ones the record already has, unchanged since they were written:

- Family A (Claude's corrected rule, fitted after the data on primes 5 to 337): the parts close apart unless l = x^2 + 2y^2 with 5 dividing neither x nor y.
- Family B (fitted after the data on primes 5 to 337): the parts close apart unless l = 7x^2 + 6xy + 12y^2.
- Family G (Claude's reading, made from l <= 17; it passed 30 of 30 primes above 17 in the record): apart when l = 3 mod 4, together when l = 1 mod 4.

The prediction file was written and hashed before any array value at the positions of these primes was read: sha256 `ef7a6bfc8dae5b3fced48f17db5197ca8e5e0a8975e6f960e19ff3589709b3bd` (section 7).

Cells that pass, by family and by tier. A tier is a band of the shortest window in a cell (K_min = the fewest terms in any law of the cell): T1 has K_min >= 12, T2 has K_min from 2 to 11, T3 has K_min = 1 (one term). Strict scoring is used for T1 and T2; for T3 the preregistered weak form is used (section 1). [MEASURED; `t3_test_4M_log.txt` section B and `t3_summary_counts_log.txt` section 1]

| family | T1 | T2 | T1 + T2 (strict) | T3 (one term, weak form) | every cell |
|---|---|---|---|---|---|
| A | 21 of 21 | 85 of 85 | 106 of 106 | 157 of 157 | 263 of 263 |
| B | 18 of 18 | 70 of 70 | 88 of 88 | 66 of 66 | 154 of 154 |
| G | 20 of 20 | 66 of 66 | 86 of 86 | 45 of 45 | 131 of 131 |
| all | 59 of 59 | 221 of 221 | 280 of 280 | 268 of 268 | 548 of 548 |

What stands behind the headline:

1. **Out of sample, strict:** 280 of 280 cells in which every law has at least two window terms (A 106 on primes 349 to 1789, B 88 on primes 347 to 1553, G 86 on primes 347 to 1451). 59 of 59 cells in which every law has at least 12 terms (tier T1, primes up to 593 for A and 577 for B and G). [MEASURED]
2. **Control:** the whole series obeys all 1052 (A), 308 (B) and 393 (G) register laws on every window term, in both lanes. The piece alone and the product part alone fail on exactly the same terms at 1753 of 1753 laws, and the two lanes give the same verdict at 1753 of 1753 laws. [MEASURED; `t3_test_4M_log.txt` A and lines 6 and 7]
3. **The primes that tell the corrected A rule from Claude's first reading** ("apart iff l = 5 or 7 mod 8", 26 of 32 in the record): 43 cells, tiers T1 4, T2 11, T3 28; all 43 are observed apart, as the corrected rule says. The 15 at tiers T1 and T2 are 353, 491, 499, 571, 617, 619, 673, 739, 811, 1193, 1259, 1291, 1297, 1571, 1777. On the 106 strict A cells the first reading scores 91 and the corrected rule 106. [MEASURED; `t3_test_4M_log.txt` E(c), `t3_extras_log.txt` 3]
4. **The rules are not a single quadratic character:** the best single character (75 fundamental discriminants with |d| <= 120, "together iff (d/l) = s") scores 91 of 106 for A (d = -8, s = +1; also d = -20, s = -1) and 73 of 88 for B (d = -3, s = +1). For G the rule is itself a character, d = -4, which scores 86 of 86 (d = -7, s = -1 also scores 86 of 86; on primes where (7/l) = -1 the two characters coincide). [MEASURED; `t3_extras_log.txt` 3]
5. **The old primes hold on the longer window:** the 66 primes 5 to 337 (104 cells), re-run on the 4,000,000 window: 0 of 104 verdicts change, and the rules agree at 35 of 35 (A), 35 of 35 (B), 34 of 34 (G). [MEASURED; `t3_extras_log.txt` 1]
6. **A second route** (a separate program with raw file seeks, offsets as integers over 840, Legendre symbols from a list of squares) re-derived laws, signs, r, t, K and re-read the arrays for a seeded random sample of 126 cells (14 per family and tier, seed 20261226): 378 of 378 laws agree on laws, whole-series flags, piece flags and first failing n. [MEASURED; `t3_second_route_log.txt`]
7. **What a failure looks like:** in all 539 failing laws the first failing n is 0 or 1, and the defect at that term is +-c, c being the leading coefficient of the series' piece (A: f 2, psi 1; B: F 1, chi 3; G 2), the same number in both lanes (539 of 539 each). In family A the first failing n is the subscript of the target series (f0, psi0 -> 0; f1, psi1 -> 1) at 136 of 136 laws on tiers T1 and T2 and at 228 of 228 laws on tier T3; this is why the 57 predicted-together A cells of tier T3 read "mixed" (two laws of four fail at n = 0, two only from n = 1) while B and G read "together". [OBSERVED then MEASURED out of sample; section 3]
8. **One statement for the three rules (Claude's observation):** "together iff l splits in the CM field and its prime ideal has a class of order at least 3 in the ring class group of conductor f" with D = -8 f^2, f = 5 (A); D = -3 f^2, f = 10 (B); D = -4 f^2, f = 7 (G). It equals the fitted rules at 393 of 393 (A), 396 of 396 (B), 396 of 396 (G) present primes below 6000 [ARITHMETIC]. Conductors chosen from the old primes alone (smallest that fits) predict the new primes 106 of 106 (A, f = 5), 88 of 88 (B, f = 10), 86 of 86 (G, f = 7) [MEASURED, hold-out]. Section 4.
9. **Where the passes are thin:** in 94 of the 100 predicted-apart A cells of tier T3, at least one law has the product part zero at its source and its target on the single window term, so that law holds whatever the rule says. Every other group of predicted-apart cells has at least one possible failing term in every law (section 2.4). The predicted-together passes are not thin: every one needs a failing law and found one.

Step 4 of the brief (fit a corrected rule and run a hold-out after a miss) is **not applicable: there was no miss.** The hold-out of section 4 was run on the one new statement made here (the ring class statement), not on a repair.

Status text offered for the record's T3 row (the record is not edited here): "PASS at q^4,000,000 on 548 of 548 preregistered cells (prediction file sha256 ef7a6bfc...b3bd): cells with at least two terms per law 280 of 280 (A 106, B 88, G 86), one-term cells 268 of 268, whole-series control 1753 of 1753 laws; no rule changed. Next: windows of 8,929,538 (G), 12,530,018 (B) and 35,465,042 (A) terms give every law of the largest cell two terms."

## 1. Words and setup

**Words, in plain terms.**

- *The record*: `one_series_for_the_seventeen.md`. *Node T3* is its friction-table row T3 ("when the piece and the product part close apart"). *Tier T1, T2, T3* (cells grouped by their shortest window) are a different thing that happens to share the letters; this report writes "node T3" for the record's row and "tier T3" for one-term cells every time.
- *Q:X* is (q;q)_inf times the series X(q), stored as residues modulo two primes, the *lanes* 2147145001 and 2147024881. A lane is read on its own; the two lanes are never combined into one integer.
- Each series X is a constant + a *piece* c q^s g(q^a; q^m) + one infinite product whose exponents repeat (record 3.2). *The piece with the constant of its form* means Q:piece + const x (q;q) with const = 1 for F0, 2 for chi0, 2 for G0, 0 for the rest (record 3.6, "piece with its constant"). The *product part* is Q:X minus that. The leading terms c q^s of the eleven pieces, read from the arrays, are f0 -2q^2, f1 -2q^3, psi0 q^2, psi1 q^3, F0 q, F1 q, chi0 3q, chi1 3q, G0 2q, G1 2q^2, G2 2q^2 (equal to the record's table at 11 of 11, both lanes).
- A *law* is one relation Q:F(l^2 n + r) = sign x Q:G(n + t) between a source series F and a target series G, with r, t and sign from register laws L1 and L5 to L8. Its *window* is n = 0 .. K-1 with K = floor((4,000,000 - r)/l^2) + 1, so the largest source position is at most 4,000,000. A family is *present* at l when its Legendre symbol is -1: A iff (10/l) = -1 (laws on f0, f1, psi0, psi1; 4 per prime), B iff (5/l) = -1 (F0 -> F1 and chi0 -> chi1; 2 per prime), G iff (7/l) = -1 (3 per prime).
- At a prime l the parts *close apart* when the law holds on the piece alone on every window term, in both lanes, for every law of the family (it then holds on the product part too, because the sum obeys it); they *close together* when the law fails on the piece for every law of the family; *mixed* is neither. The *defect* of a law at a term is (piece at the source) minus sign x (piece at the target).
- *nvR* of a law is the number of window terms at which the product part is nonzero at the source or at the target, the only terms at which the law could fail on the piece.
- Evidence grades as used here: MEASURED = exact integer computation on the stored arrays in both lanes (the headline also by a second route); OBSERVED = a pattern read off printed output; ARITHMETIC = an identity checked by exact integer arithmetic over a stated range of primes; HYPOTHESIS_ACTIVE = a statement with a written test that has not failed; SPECULATIVE = no test yet; REJECTED_BY_GATE = failed a preregistered test.

**Arrays and code.** Read-only arrays `ser_2147145001_4000000.bin` and `ser_2147024881_4000000.bin` (sha256 in `D1_generation_log.txt`: `9d4989c8...93c0` and `b60b2a8e...5072d`, written in full in the prediction file, section 8.2). Each is 23 rows by 4,000,001 little-endian uint32 residues: row 0 = (q;q); rows 1 to 11 = Q:f0 f1 psi0 psi1 F0 F1 chi0 chi1 G0 G1 G2; rows 12 to 22 = Q:piece for the same eleven (made by `gen_q_series.c`). Shared exact-integer library `t3_lib.py` (sha256 `91774991e62a351ded0cad5256a32f1caeacc344b2aa159242029e4b9c6a0836`, pinned in the prediction file and unchanged at the end). Both Q:f0 and Q:f1 equal the double sums of record 3.7 on all 4,000,001 coefficients in both lanes (`t3_test_4M_log.txt` lines 4 and 5).

**What was preregistered** (copied verbatim in section 8.2): the rules above; every prime l > 337 at which some family is present and every law of the family has K >= 1 (the largest are A 4211, B 2503, G 2113: 374 primes from 347 to 4211, 548 cells, 1753 laws); the tiers; and scoring S1 to S5. S3 in short: a cell passes iff the observed verdict (apart / together / mixed, from the piece alone) equals the rule's prediction, strict for T1 and T2; for tier T3 (one term) a cell predicted apart passes iff no law fails and a cell predicted together passes iff at least one law fails. S5 gave three secondary predictions: (a) in every together cell with K_min >= 2 every law first fails at n = 0 or 1; (b) the whole-series control passes in every cell; (c) the primes where the corrected A rule differs from the first reading are all apart.

**Order of work.** (1) Read the record, its logs, the register, `n11_laws_on_the_long_window.py`, `gen_q_series.c`, the shared rules. (2) Step 1: recompute the rules on the old primes 5 to 337 on the 1.4M window (section 8.1: A 35 of 35, B 35 of 35, G 34 of 34, as in the record). (3) Write the prediction file from code, print and store its sha256 (no array value at the new primes read). (4) Run the test (`t3_test_4M.py`): it first checks the file hash, re-derives all 548 cells from `t3_lib.py` and compares them with the file (0 of 548 differ), then reads the arrays. (5) After the verdicts were on file, the post-test work of sections 2.4 to 4: evidence breakdown, comparators, old primes on 4M, ring class statement, conductor hold-out and scan, structure of the failing laws.

## 2. Results in detail

### 2.1 The tier T1 cells in full (every law has at least 12 terms; 59 cells)

Columns: prime l, family, K_min, what the rule predicts, what the piece alone showed (both lanes), status, the preregistered reason. The same columns for all 548 cells are in `t3_cells_4M.csv`; the per-law rows (first failing n, defect in each lane) are in `t3_laws_4M.csv`.

| l | family | K_min | rule predicts | observed | status | why the rule says so (preregistered) |
|---|---|---|---|---|---|---|
| 349 | A | 33 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 353 | A | 32 | apart | apart | PASS | l = 15^2 + 2*8^2, 5 divides x |
| 367 | A | 30 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 379 | A | 28 | together | together | PASS | l = 19^2 + 2*3^2, 5 divides neither x nor y |
| 383 | A | 28 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 389 | A | 27 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 419 | A | 23 | together | together | PASS | l = 9^2 + 2*13^2, 5 divides neither x nor y |
| 421 | A | 23 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 433 | A | 22 | together | together | PASS | l = 19^2 + 2*6^2, 5 divides neither x nor y |
| 457 | A | 19 | together | together | PASS | l = 13^2 + 2*12^2, 5 divides neither x nor y |
| 461 | A | 19 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 463 | A | 19 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 487 | A | 17 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 491 | A | 17 | apart | apart | PASS | l = 21^2 + 2*5^2, 5 divides y |
| 499 | A | 16 | apart | apart | PASS | l = 7^2 + 2*15^2, 5 divides y |
| 503 | A | 16 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 509 | A | 16 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 541 | A | 14 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 571 | A | 13 | apart | apart | PASS | l = 11^2 + 2*15^2, 5 divides y |
| 577 | A | 12 | together | together | PASS | l = 17^2 + 2*12^2, 5 divides neither x nor y |
| 593 | A | 12 | together | together | PASS | l = 9^2 + 2*16^2, 5 divides neither x nor y |
| 347 | B | 33 | apart | apart | PASS | l = 2 mod 3 |
| 353 | B | 32 | apart | apart | PASS | l = 2 mod 3 |
| 367 | B | 30 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(4) + 12*(4)^2 |
| 373 | B | 29 | together | together | PASS | l = 7*(-5)^2 + 6*(-5)*(-3) + 12*(-3)^2 |
| 383 | B | 27 | apart | apart | PASS | l = 2 mod 3 |
| 397 | B | 25 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(-1) + 12*(-1)^2 |
| 433 | B | 21 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(5) + 12*(5)^2 |
| 443 | B | 20 | apart | apart | PASS | l = 2 mod 3 |
| 457 | B | 19 | apart | apart | PASS | l = 3*12^2 + 25*1^2 |
| 463 | B | 19 | apart | apart | PASS | l = 3*11^2 + 25*2^2 |
| 467 | B | 18 | apart | apart | PASS | l = 2 mod 3 |
| 487 | B | 17 | together | together | PASS | l = 7*(-5)^2 + 6*(-5)*(-4) + 12*(-4)^2 |
| 503 | B | 16 | apart | apart | PASS | l = 2 mod 3 |
| 523 | B | 14 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(6) + 12*(6)^2 |
| 547 | B | 13 | apart | apart | PASS | l = 3*7^2 + 25*4^2 |
| 557 | B | 13 | apart | apart | PASS | l = 2 mod 3 |
| 563 | B | 12 | apart | apart | PASS | l = 2 mod 3 |
| 577 | B | 12 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(-3) + 12*(-3)^2 |
| 347 | G | 33 | apart | apart | PASS | l = 3 mod 4 |
| 349 | G | 32 | together | together | PASS | l = 1 mod 4 |
| 353 | G | 32 | together | together | PASS | l = 1 mod 4 |
| 359 | G | 31 | apart | apart | PASS | l = 3 mod 4 |
| 379 | G | 27 | apart | apart | PASS | l = 3 mod 4 |
| 397 | G | 25 | together | together | PASS | l = 1 mod 4 |
| 409 | G | 24 | together | together | PASS | l = 1 mod 4 |
| 431 | G | 21 | apart | apart | PASS | l = 3 mod 4 |
| 433 | G | 21 | together | together | PASS | l = 1 mod 4 |
| 443 | G | 20 | apart | apart | PASS | l = 3 mod 4 |
| 461 | G | 18 | together | together | PASS | l = 1 mod 4 |
| 463 | G | 18 | apart | apart | PASS | l = 3 mod 4 |
| 487 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 491 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 499 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 509 | G | 15 | together | together | PASS | l = 1 mod 4 |
| 521 | G | 14 | together | together | PASS | l = 1 mod 4 |
| 547 | G | 13 | apart | apart | PASS | l = 3 mod 4 |
| 571 | G | 12 | apart | apart | PASS | l = 3 mod 4 |
| 577 | G | 12 | together | together | PASS | l = 1 mod 4 |

### 2.2 Tiers T2 and T3 by class

The primes of every T1 + T2 cell by observed class are in section 8.3 (C); the T2 and T3 cells grouped by (prediction, observation) with their primes are in `t3_report_tables.md`. Counts:

- T1 + T2, observed strict: A apart 72, together 34; B apart 60, together 28; G apart 43, together 43; mixed 0 in every family.
- Tier T3 (prediction, observation): A (apart, apart) 100, (together, mixed) 57; B (apart, apart) 47, (together, together) 19; G (apart, apart) 23, (together, together) 22.
- Largest prime with a cell of each kind: A K_min >= 12 up to 593, K_min >= 2 up to 1789, any window up to 4211; B 577, 1553, 2503; G 577, 1451, 2113.

### 2.3 Secondary predictions (preregistered S5)

(a) 105 of 105 together-predicted cells with K_min >= 2 have every law first failing at n = 0 or 1. (b) The whole-series control passes in 548 of 548 cells. (c) 43 cells where the corrected A rule differs from the first reading: 43 observed apart. [MEASURED; `t3_test_4M_log.txt` E]

### 2.4 How much evidence each pass carries

A pass of a predicted-apart cell can only be wrong at a window term where the product part is nonzero at the source or the target (nvR), because at any other term the law holds on the piece whatever the rule says (the piece and the product part fail on the same terms). The table gives, for each family and tier, how many predicted-apart cells have their weakest law with at least 1, 2, 3, 6 such terms, and for predicted-together cells in how many a failure was seen in every law / in at least one law. [MEASURED; `t3_extras_log.txt` 2; `t3_summary_counts_log.txt` 4]

| family, tier | predicted apart (cells) | weakest law has nvR >= 1 / 2 / 3 / 6 | cells with a law that cannot fail | predicted together (cells) | failure in every law / in at least one |
|---|---|---|---|---|---|
| A T1 | 15 | 15 / 15 / 15 / 15 | 0 | 6 | 6 / 6 |
| A T2 | 57 | 57 / 37 / 19 / 7 | 0 | 28 | 28 / 28 |
| A T3 | 100 | 6 / 0 / 0 / 0 | 94 | 57 | 0 / 57 |
| B T1 | 11 | 11 / 11 / 11 / 11 | 0 | 7 | 7 / 7 |
| B T2 | 49 | 49 / 49 / 27 / 11 | 0 | 21 | 21 / 21 |
| B T3 | 47 | 47 / 0 / 0 / 0 | 0 | 19 | 19 / 19 |
| G T1 | 11 | 11 / 11 / 11 / 11 | 0 | 9 | 9 / 9 |
| G T2 | 32 | 32 / 22 / 15 / 1 | 0 | 34 | 34 / 34 |
| G T3 | 23 | 23 / 0 / 0 / 0 | 0 | 22 | 22 / 22 |

Reading it: every predicted-apart cell of tiers T1 and T2 has at least one failing term available in every law (A T1 at least 6 in every law of every cell). The one place where predicted-apart passes are mostly empty is A tier T3: 94 of 100 cells contain a law with nothing to fail on. The four A laws of a cell are not equally empty, so the cell-level count of 94 says "at least one law", not "all four".

### 2.5 The old primes on the longer window, and the second route

The 66 primes 5 to 337 (104 cells: A 35, B 35, G 34) on the 4,000,000 window: whole series 140 of 140 (A), 70 of 70 (B), 102 of 102 (G) laws hold on every term; 0 of 104 cell verdicts differ from the 1.4M window; the rules agree at 35 of 35, 35 of 35, 34 of 34; terms per law from 35 to 160000. [MEASURED; `t3_extras_log.txt` 1.] The old-prime verdicts were also rebuilt from the 1.4M arrays by `t3_conductor_scan_all.py` and equal the step-1 table at 104 of 104 cells (0 differ) [`t3_conductor_scan_all_log.txt` 1; file `t3_old_primes_1p4M.csv`].

## 3. What a failing law looks like

All of section 3 is read from the arrays (both lanes) and from `t3_laws_4M.csv`; the evidence is MEASURED counts, the patterns are OBSERVED (no mechanism is derived here). Full output in sections 8.9 and 8.10.

**3.1 The defect is the piece's leading coefficient.** 539 of 1753 laws fail on the piece (A 250, B 94, G 195); 1214 hold. At the first failing term of each of the 539, the defect recomputed from the arrays equals the table column in both lanes (539 of 539), its absolute value equals |c| of the series (539 of 539), and lane 1 equals lane 2 (539 of 539). The first failing n is 0 or 1 in 539 of 539 laws, and the largest first failing n is 1. In every failing law of every family the target position n + t lies below the target piece's first term s (A 250 of 250, B 94 of 94, G 195 of 195).

**3.2 Which side carries it.**

- Family A, all 250 failing laws: the source value is +-c (f +-2, psi +-1) and sign x target is 0; first failing n is 0 at 182 laws and 1 at 68.
- Family B, all 94: source +-c (F +-1, chi +-3), sign x target 0, first failing n 0.
- Family G, all 195 at n = 0: either source +-2 and sign x target 0 (89 + 41 = 130 laws), or source 0 and sign x target +-2 (24 + 41 = 65 laws, the laws whose target is G0, which carries the constant 2).
- The piece coefficients are not confined to {0, +-c} over the window: over 0..4,000,000 (lane 1, the piece alone) they range, at the widest of each pair, over -12..12 (f), -6..6 (psi), -7..7 (F), -21..21 (chi), -16..16 (G). So the confinement at the first two terms of a law is a property of those positions, not of the series.

**3.3 The laws that hold (apart cells), values at n = 0 and n = 1** (piece with its constant, common value of both sides): A n = 0: 802 laws, all 0; A n = 1: 300 laws, all 0. B n = 0: 214 laws, all 0; B n = 1: 120 laws with value -3 at 32, -1 at 32, 1 at 28, 3 at 28 (that is +-c: for B the target position 1 is the piece's first term). G n = 0: 198 laws with -2 at 45, 0 at 132, 2 at 21; G n = 1: 154 laws with -2 at 15, 0 at 111, 2 at 28.

*Correction of my own working note:* an earlier note of mine said "in apart cells the source piece is 0 at the first positions (A, B)". The saved log shows that this holds for A at n = 0 and 1 and for B at n = 0 only; at B n = 1 the common value is +-c. This section uses the log.

**3.4 Family A: the first failing n is the target's subscript.** Fit on the 136 laws of the 34 A together cells of tiers T1 and T2 (primes 379 to 1753): the first failing n is a function of (source, target, l mod m) for every m tried (5, 8, 10, 16, 20, 40, 80, 120, 240) with 0 conflicts, and the smallest m = 5 already gives 16 keys, listed in section 8.10. In every one of the 34 cells the four laws first fail at n = (0, 0, 1, 1). Every key is explained by one rule: n = 0 when the target is f0 or psi0, n = 1 when the target is f1 or psi1 (136 of 136 laws). Out of sample, on the 57 predicted-together A cells of tier T3 (primes 1811 to 4211, none below the largest training prime, 228 laws), the table of m = 5 predicts whether each law fails in the one-term window: right at 228 of 228 laws, and at 228 of 228 in lane 1 alone and in lane 2 alone. At the old primes 5..337 (1.4M window, recomputed from the arrays) the same reading holds at 52 of 52 failing A laws (first failing n 0 at 26, 1 at 26). [MEASURED, post-test, out of sample.]

So in an A together cell two of the four laws have their first failure at n = 1, outside a one-term window, and "mixed" is what one-term A cells show: the 57 tier-T3 A cells read mixed, with exactly 2 failing laws in each of the 57 cells; family B (first failing n 0 at all 94 failing laws on the new primes and all 28 on the old) and G (195 of 195 at n = 0 on the new primes) read together. The preregistered weak form for tier T3 was set for this reason in outline (the prediction file said one term separates the classes at about 80% of laws); the exact split was not known then.

One exception exists at the old primes: family G, l = 5, G2 -> G1 (K = 56000) first fails at n = 1. It is the only B or G failing law whose first failing n is not 0 among the old primes on the 1.4M window and the new primes on the 4M window.

## 4. The three rules as one statement (Claude's observation)

**4.1 The statement.** Take the imaginary quadratic field K with discriminant d_K = -8 (family A, Q(sqrt(-2))), -3 (family B, Q(sqrt(-3))), -4 (family G, Q(i)), and the ring class group of conductor f, i.e. the classes of positive definite binary quadratic forms (a, b, c) of discriminant D = d_K f^2. A prime l not dividing D *splits* if some form of discriminant D represents it; the class of that form is the class of l. A class is *ambiguous* if it is its own inverse, i.e. its reduced form has b = 0, a = b or a = c. The statement: **at a prime where the family is present, the parts close together iff l splits and its class is not ambiguous.** With f = 5 (D = -200), f = 10 (D = -300), f = 7 (D = -196):

- A: reduced forms (1,0,50), (2,0,25) ambiguous; (3,+-2,17), (6,+-4,9) not. The record's own words for the same rule: together iff l = 3x^2 + 2xy + 17y^2 or 6x^2 + 4xy + 9y^2.
- B: (1,0,75), (3,0,25) ambiguous; (4,+-2,19), (7,+-6,12) not. The record's rule is the (7,+-6,12) class; that no B-present prime below 6000 has the class (4,+-2,19) is part of the agreement counted below.
- G: (1,0,49), (2,2,25) ambiguous; (5,+-2,10) not.

This equals the fitted rule at every present prime below 6000: 393 of 393 (A), 396 of 396 (B), 396 of 396 (G). [ARITHMETIC; `t3_extras_log.txt` 4]. The statement says in one language what the record says in three, and it is Claude's formulation, not a result of the record. For G the conductor carries content: with f = 1 (D = -4, one class (1,0,1), which is ambiguous) the statement would call every prime apart, and f = 1 is not among the conductors that fit (section 4.3); at conductor 7 every split prime where G is present has a non-ambiguous class (396 of 396 with the rule).

**4.2 Hold-out (the conductor is the only fitted number).** Choose f from 1 to 60 using the 35, 35, 34 old primes only (1.4M window), then score the new T1 + T2 primes (4M window); the two lanes give the same law verdicts at all 1753 laws (0 of 1753 differ).

| family | conductors f <= 60 that fit every old prime | smallest | its score on the new strict primes | other fitting conductors that miss on the new primes |
|---|---|---|---|---|
| A | 5, 10, 15, 30 | 5 | 106 of 106 | none (all four score 106 of 106) |
| B | 10, 20, 40 | 10 | 88 of 88 | none |
| G | 7, 14, 21, 27, 28, 29, 31, 35, 37, 38, 41, 42, 43, 46, 47, 49, 50, 53, 54, 56, 58, 59 | 7 | 86 of 86 | 27: 81, 29: 77, 31: 79, 37: 80, 38: 82, 41: 81, 43: 82, 46: 82, 47: 83, 50: 81, 54: 84, 58: 83 (of 86); also 86 of 86: 14, 21, 28, 35, 42, 49, 53, 56, 59 |

[MEASURED; `t3_holdout_conductor_log.txt`; the first run, from the scratch table, and the rerun from `t3_old_primes_1p4M.csv` give the same 11 lines (0 difference lines).]

**4.3 Scan on every observed verdict, tier T3 included** (old primes + T1 + T2 + T3; a cell is met when the statement says apart and no law failed, or says together and at least one law failed). Cells: A 298, B 189, G 165. Conductors that meet every cell: A 5, 10, 15, 30; B 10, 20, 40; G 7, 14, 21, 28, 35, 42, 49, 56. Conductor 53 for G meets all cells of old + T1 + T2 but misses the four tier-T3 cells l = 1489, 1669, 1949, 2089; conductor 59 misses l = 1741, 1753. Those are the first primes at which the 53 and 59 statements differ from the 7 statement (G: 53 first differs at 1489, 59 at 1741, among 396 present primes below 6000, 13 and 16 differ); the larger conductors that remain (A 10, 15, 30; B 20, 40; G multiples of 7) give the same statement as the smallest at every present prime below 6000 (0 differ), so the data below 6000 cannot separate them. The best conductors that miss somewhere: A f = 20 and f = 60 (272 of 298), B f = 30 and f = 60 (169 of 189), G f = 59 (163 of 165). [MEASURED; `t3_conductor_scan_all_log.txt`, `t3_tables_and_conductors_log.txt` 2.] This is where tier T3 earns its place: one-term cells at l = 1489 to 2089 remove conductors 53 and 59 that the strict cells could not.

**4.4 The conductors against the record's periods.** The record's table 3.2 gives the exponent patterns of the product parts: period 10 for f, psi, F; period 5 for chi; period 7 for G. The smallest conductors that fit are 5 (A), 10 (B), 7 (G), and the sets above contain the period of each family's pattern (10 for A and B, 7 for G). **HYPOTHESIS_ACTIVE (Claude's):** the conductor of a family is the period of its product part's exponent pattern, up to the multiples the data allow. Test, written before it is run: node T3-C in section 5 (family C, phi0 and phi1, period 10). No mechanism (for example a Hecke action on theta series of K with ring class characters) is derived here, and none is claimed.

## 5. Friction, as tests

Node names: T3 is the record's row. T3-1 to T3-10 are tests of this report; T3-C and T3-W are tests still to run. Statuses are PASS, FAIL, PENDING, BLOCKED.

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| T3 | The fitted rules (A corrected, B, G reading) call apart / together right at primes above 337 | Preregistered (sha256 ef7a6bfc...b3bd): every prime above 337 with a window, both lanes, q^4,000,000 | every cell's observed class = prediction (strict at K_min >= 2, weak at K_min = 1) | any cell differs: analyse, refit as HYPOTHESIS_ACTIVE, hold-out | **PASS** 548 of 548; strict 280 of 280 |
| T3-1 | The whole series obeys the register laws at the new primes | all 1753 laws, every term, both lanes | holds on every term | a first failing n | **PASS** 1753 of 1753 |
| T3-2 | S5(a): together cells with K_min >= 2 fail first at n <= 1 in every law | 105 cells | 105 of 105 | one law surviving two terms | **PASS** 105 of 105 (and 539 of 539 failing laws) |
| T3-3 | S5(c): where the corrected A rule differs from the first reading, the cell is apart | 43 cells | all apart | any not apart | **PASS** 43 of 43 |
| T3-4 | The old primes keep their verdicts on the 4M window | 104 cells re-run | 0 changes | a change | **PASS** 0 of 104 |
| T3-5 | The second route re-reads the same laws and arrays | 126 cells, 378 laws | laws, flags, first n equal | any difference | **PASS** 378 of 378 |
| T3-6 | The ring class statement is the fitted rule in other words | present primes below 6000 | equal | any prime where they differ | **PASS** (ARITHMETIC) 393 of 393 (A), 396 of 396 (B), 396 of 396 (G) |
| T3-7 | A conductor chosen from the old primes alone predicts the new primes | old 5..337 (1.4M) -> new T1 + T2 (4M), both lanes | all new cells | a miss | **PASS** A 106 of 106 (f = 5), B 88 of 88 (f = 10), G 86 of 86 (f = 7) |
| T3-8 | The conductors that fit the strict cells also fit tier T3 | scan f = 1..60 on old + T1 + T2 + T3 | still fit | conductor dropped | **PASS** for 5, 10, 15, 30 (A), 10, 20, 40 (B), multiples of 7 up to 56 (G); 53 dropped by 4 cells (1489, 1669, 1949, 2089), 59 by 2 (1741, 1753) |
| T3-9 | A first failing n depends only on (law, l mod 5) and equals the target's subscript | fit on T1 + T2 (136 laws), predict tier T3 (228 laws), each lane; old primes | right at every law | a wrong law | **PASS** 228 of 228 (each lane 228 of 228), 136 of 136, old primes 52 of 52 |
| T3-10 | The defect at a failing law is +-c, the same in both lanes | 539 failing laws | all | any other value | **PASS** 539 of 539 |
| T3-C | Family C (phi0, phi1) has an apart / together rule fitted on l <= 337 by the record's discriminant scan, it predicts the primes above 337, and (HYPOTHESIS_ACTIVE of 4.4) the ring class conductor that fits is 10, 5 or a multiple | the register's family-C laws (`n11_laws_on_the_long_window.py`, section D); fit on l <= 337, write the prediction file and its hash, then test above 337 at 4M as in node T3 | every prime above 337 as predicted, conductor in the stated set | a miss, or a conductor outside the set | PENDING (not run; the stored arrays hold the eleven series f0 .. G2, not phi0 and phi1) |
| T3-W | One-term cells become strict cells | arrays at windows of 8,929,538 (G), 12,530,018 (B), 35,465,042 (A) terms (2 l^2 for the largest prime of each family) | the same verdicts as the rules | a miss | PENDING (needs arrays at those windows; not timed) |

Slips found and fixed while working: the first step-1 cell failed with a NameError (numpy imported after its first use); fixed and re-run. A label in my defect-structure script printed only a count of zeros under a longer heading; the label was corrected and the script re-run (section 8.9 is the corrected log). An earlier working note about apart cells at the first positions was too broad (section 3.3). None of these touched a preregistered result.

Naming collision noticed: the tier labels T1, T2, T3 of the preregistration (window bands) share letters with the record's nodes T1 to T8. Both appear in the CSV files as `tier`; the record's nodes do not appear there.

## 6. Claude's choices, and how to undo each

1. **Window of a law**: n = 0 to K-1 with K = floor((N - r)/l^2) + 1, using the law's own r (the register's K = floor(N/l^2) + 1 is the same with r = 0). It is the largest window that fits inside q^4,000,000. Undo: change `window` in `t3_lib.py` (the prediction file pins K for every law).
2. **A cell is a (prime, family) pair, and it needs every law of the family to have K >= 1**: the largest primes with a cell are A 4211, B 2503, G 2113. Undo: score single laws instead (`t3_laws_4M.csv` has one row per law).
3. **Tiers** cut at K_min = 12 and 2, with the weak form for one term. Undo: read only T1 and T2 rows for the strict result; the T3 rows are separate in every table.
4. **The piece with the constant of its form** (const 1, 2, 2 for F0, chi0, G0) as the object that is tested, following record 3.6. Undo: use Q:piece alone (rows 12 to 22) in `vals`; the verdict changes only for laws that have F0, chi0 or G0 at source or target.
5. **Post-test work** (old primes on 4M, evidence breakdown, comparators, ring class statement, conductor hold-out and scan, failing-law structure) was done after the verdicts were on file and is labelled as post-test. Undo: ignore sections 2.4 to 4; the preregistered scoring does not use them.
6. **The ring class statement's wording** ("class of order at least 3", conductor f) and the naming of D = -200, -300, -196 are Claude's. Undo: the record's three statements stand as written and are equal to it at the primes below 6000.
7. **Tier T3 is included in the pass count** although for A apart cells it is thin (94 of 100 cells hold a law that cannot fail). Undo: the strict totals (280 of 280) leave it out; section 2.4 shows the thinness.

## 7. Integrity, rules, and what did not apply

- **Preregistration.** The prediction file `t3_prediction_file.txt` states in its second line "Written and hashed BEFORE any array value at the positions of these primes was read." Its hash is stored in `T3_prediction_sha256.txt`. The test script's first line (section 8.3) prints the hash of the stored file next to the hash stored before the run: equal. What was read from arrays before the hash: step 1 only, that is the old primes 5 to 337 on the 1.4M window, including the two whole-array comparisons of Q:f0 and Q:f1 with their double sums at 1.4M (counts of differing coefficients only; no value printed). No array position of a law at a prime above 337 was read before the hash. The test cell reads the prediction cells from the file and re-derives them from `t3_lib.py`; the windows come from the file, not from the data.
- **No change of rules after the data.** No rule was changed, so there is no refit, no HYPOTHESIS_ACTIVE rule and no repair hold-out: step 4 of the brief did not apply.
- **A1** (no floating point on any result path): every script uses integers and `Fraction` only (the scripts and `t3_lib.py` contain no float, no `pow` with a modulus, no square root other than `isqrt`); no `baseline_ieee754_*` function was needed or used, and no number here is a baseline (IEEE 754).
- **A2**: no Garner, mixed radix or DynCRT; the two lanes are tested one at a time and the verdicts combined by "either lane differs".
- **No Fermat inverses or Euler powers**: Legendre and Jacobi symbols by reciprocity (`leg` in `t3_lib.py`); the second route uses a list of squares.
- **CRAM configuration**: none was run. The four negative controls (T05, T08b, O8, T03f) therefore do not apply and were not run; no tray, sister or K-read appears in this item. The Safe Basis is not touched.
- **Machine**: every number comes from `mcp__plugin_claude-science_code__submit` cells (fresh kernels, single process, nice 10); the shell was used only to list, read, search and hash files. No git command was run, no package was added, nothing was written outside `/home/claude/results/t3T3/` and `/home/claude/agents/t3T3/` (one scratch file, `step1_cells.json`, read by `t3_extras.py`; `t3_conductor_scan_all_log.txt` shows its 104 verdicts equal `t3_old_primes_1p4M.csv`). The user was not messaged.
- **Attribution.** The G reading and the first A reading are Claude's, as the record says; the corrected A rule and the B rule were fitted by Claude in the record after the data on primes 5 to 337. The ring class statement and the conductor-period hypothesis in section 4 are Claude's, written here.

## 8. Exact printed output

Each block is copied by `t3_assemble_report.py` from the file that the named cell wrote, byte for byte.

### 8.1 Cell "t3T3: recompute the fitted A, B, G apart rules on the 1.4M window, primes 5 to 337" (file `t3_step1_log.txt`)

```text
oracle: Q:f0 from the stored array against the double sum, 1400001 coefficients, lanes that differ anywhere: 0 of 2
oracle: Q:f1 from the stored array against the double sum, 1400001 coefficients, lanes that differ anywhere: 0 of 2
window q^1400000, lanes 2147145001 and 2147024881, primes 5 to 337: 66 primes

1. WHOLE SERIES, THE LAWS THE REGISTER PREDICTS (control)
   family A: 140 of 140 hold on every term in both lanes;  family B: 70 of 70 hold on every term in both lanes;  family G: 102 of 102 hold on every term in both lanes
   laws that fail somewhere: none
   piece law and product-part law fail on exactly the same terms (the sum obeys the law): 312 of 312 laws

2. THE PIECE ALONE (with the constant of its form) AGAINST THE SAME LAWS, by family
   family A: 35 primes carry it;  every law closes apart (22): [7, 23, 29, 47, 59, 61, 97, 101, 103, 109, 127, 131, 149, 167, 181, 223, 229, 233, 257, 263, 269, 313]
      no law closes apart (13): [11, 17, 19, 73, 113, 137, 139, 179, 193, 211, 251, 331, 337];  some do (0): []
   family B: 35 primes carry it;  every law closes apart (21): [17, 23, 37, 47, 53, 73, 83, 103, 107, 113, 127, 137, 167, 173, 197, 227, 233, 257, 263, 293, 317]
      no law closes apart (14): [7, 13, 43, 67, 97, 157, 163, 193, 223, 277, 283, 307, 313, 337];  some do (0): []
   family G: 34 primes carry it;  every law closes apart (16): [11, 23, 43, 67, 71, 79, 107, 127, 151, 163, 179, 191, 211, 239, 263, 331]
      no law closes apart (18): [5, 13, 17, 41, 61, 73, 89, 97, 101, 157, 173, 181, 229, 241, 257, 269, 293, 313];  some do (0): []

3. THE RECORD'S RULES (T3 row), RECOMPUTED ON THIS WINDOW
   A corrected: apart unless l = x^2 + 2y^2 with 5 dividing neither x nor y: agrees at 35 of 35 primes (apart 22 of 22, together 13 of 13); misses []
   B: apart unless l = 7x^2 + 6xy + 12y^2: agrees at 35 of 35 primes (apart 21 of 21, together 14 of 14); misses []
   G (Claude's reading): apart when l = 3 mod 4: agrees at 34 of 34 primes (apart 16 of 16, together 18 of 18); misses []
   G above 17: agrees at 30 of 30
   A original reading (l = 5 or 7 mod 8), primes above 17: agrees at 26 of 32; misses [59, 97, 131, 233, 257, 313]

4. THE TWO WAYS OF STATING EACH RULE AGREE (exact forms; every prime present in the family, 5 < l < 6000)
   A: 'x^2+2y^2 with 5 not dividing x or y' against 'disc -200 class (3,+-2,17) or (6,+-4,9)': 393 of 393 primes the same
   B: '7x^2+6xy+12y^2' against 'not (l = 2 mod 3 or l = 3x^2 + 25y^2)': 396 of 396 primes the same
   reduced forms: disc -200 [(1, 0, 50), (2, 0, 25), (3, -2, 17), (3, 2, 17), (6, -4, 9), (6, 4, 9)]; disc -300 [(1, 0, 75), (3, 0, 25), (4, -2, 19), (4, 2, 19), (7, -6, 12), (7, 6, 12)]

5. HOW SOON A TOGETHER PRIME SHOWS IT, AND HOW MANY TERMS AN APART PRIME OFFERS (this window, primes to 337)
   together prime, law by law: first failing n over 134 laws: {0: 107, 1: 27}
      a window of K = 1 term(s) still passes the law at 27 of 134 together laws
      a window of K = 2 term(s) still passes the law at 0 of 134 together laws
      a window of K = 3 term(s) still passes the law at 0 of 134 together laws
      a window of K = 4 term(s) still passes the law at 0 of 134 together laws
      a window of K = 5 term(s) still passes the law at 0 of 134 together laws
      a window of K = 6 term(s) still passes the law at 0 of 134 together laws
      a window of K = 7 term(s) still passes the law at 0 of 134 together laws
   apart prime, law by law: terms where the product part is nonzero at the source or the target: min 6, laws with fewer than 3: 0 of 178
   fewest terms in any law: 12
```

### 8.2 Cell "t3T3: write and hash the preregistration (no array read)" (files `T3_prediction_sha256.txt`; `t3_prediction_file.txt` lines 1 to 4, 12 to 24, 30 to 35)

```text
ef7a6bfc8dae5b3fced48f17db5197ca8e5e0a8975e6f960e19ff3589709b3bd  t3_prediction_file.txt  (sha256 of the file as stored, final newline included; 135043 bytes; written before any array value at these primes was read)
```

```text
T3 PREREGISTRATION: the fitted "apart" rules for families A, B and G at the primes above 337, window q^4,000,000
agent t3T3, 26 December 2026. Written and hashed BEFORE any array value at the positions of these primes was read.
Arrays (read-only): ser_2147145001_4000000.bin and ser_2147024881_4000000.bin (sha256 in D1_generation_log.txt: 9d4989c8d0aad010fde54507efa6820de6696d180e75bb0608b34027538e93c0 and b60b2a8efe6bd7a46cb42d4ff3c93f672e65582d09ac0251e538fa4c0d05072d).
Code that built this file: t3_lib.py, sha256 91774991e62a351ded0cad5256a32f1caeacc344b2aa159242029e4b9c6a0836.
```

```text
1. THE RULES TESTED (the record one_series_for_the_seventeen.md, section 3.6 and the T3 row of section 4; found on the 1.4M window, primes 5 to 337)
RULE A (corrected, found after the data): "the parts close apart unless l = x^2 + 2y^2 with 5 dividing neither x nor y". Recomputed here on q^1,400,000 before this file: agrees at 35 of 35 primes (apart 22 of 22, together 13 of 13). Same rule in classes of discriminant -200: together iff l is represented by 3x^2+2xy+17y^2 or 6x^2+4xy+9y^2 (the two statements agree at every A prime below 6000).
RULE B (found after the data): "the parts close apart unless l = 7x^2 + 6xy + 12y^2 (discriminant -300); apart when l = 2 mod 3 or l = 3x^2 + 25y^2". Recomputed: 35 of 35 (apart 21 of 21, together 14 of 14); the two statements agree at every B prime below 6000.
RULE G (Claude's reading, made from l <= 17 before the larger primes were run; passed 30 of 30 above 17): "apart when l = 3 mod 4", together when l = 1 mod 4. Recomputed: 34 of 34.
(Claude's first reading for A, "apart when l = 5 or 7 mod 8", scored 26 of 32 above 17 and is not tested here; the corrected rule differs from it exactly at the primes l = 1 or 3 mod 8 whose x^2 + 2y^2 form has 5 dividing x or y: there it says APART.)

2. TEST WINDOWS AND WHICH PRIMES
- Window of a law at a prime l: n = 0, 1, ..., K-1 with K = floor((N - r)/l^2) + 1, N = 4000000, so the largest source position is l^2 (K-1) + r <= N; target positions n + t. (This is the register's K = floor(N/l^2) + 1 with the law's own r.)
- Primes tested: every prime l > 337 at which some family is present and EVERY law of that family has K >= 1 (r <= N). A cell is one (prime, family).
- Largest prime with a cell: A 4211, B 2503, G 2113. Beyond these a law has r > N and no term fits inside q^4,000,000 (family A: 9 l^2/40 > N; family B: 19 l^2/30 > N; family G: 25 l^2/28 > N).
- Cells: 548 in all, 1753 laws. By family and tier (tier by the shortest window of the cell, K_min): A T1 21, T2 85, T3 157; B T1 18, T2 70, T3 66; G T1 20, T2 66, T3 45.
  T1: K_min >= 12 (as long as the shortest window of the 1.4M fit, which had 12 terms); T2: 2 <= K_min <= 11; T3: K_min = 1 (the single term n = 0).
- Predictions by family: A: apart 172, together 91; B: apart 107, together 47; G: apart 66, together 65.
```

```text
4. SCORING (fixed here)
S1. Control first: the whole series obeys every predicted law of the cell on every window term (register L2 to L8, out of sample at these primes). A cell where a whole-series law fails is CONTROL-FAIL: listed with its first failing n, not scored.
S2. Verdict of a cell from the piece alone: APART (every law holds on every term, both lanes), TOGETHER (every law fails somewhere), MIXED (otherwise).
S3. PASS iff the verdict equals the rule's prediction (strict). For T3 cells (one term) the weak form is used: a cell predicted apart passes iff no law fails; a cell predicted together passes iff at least one law fails.
S4. Headline: strict PASS counts per family over T1 + T2, then T1 alone; T3 reported separately. Any MISS is analysed (step: why, refit as HYPOTHESIS_ACTIVE only after the verdicts are on file, then a hold-out test).
S5. Secondary predictions (not part of PASS): (a) in every TOGETHER cell with K_min >= 2 every law first fails at n = 0 or n = 1; (b) the whole-series control passes in every cell; (c) the primes where Rule A differs from Claude's first reading (5 or 7 mod 8) are all APART.
```

### 8.3 Cell "t3T3: the preregistered test, both lanes, 4M window, all new primes" (file `t3_test_4M_log.txt`)

```text
prediction file sha256 now ef7a6bfc8dae5b3fced48f17db5197ca8e5e0a8975e6f960e19ff3589709b3bd; hash stored before the run ef7a6bfc8dae5b3fced48f17db5197ca8e5e0a8975e6f960e19ff3589709b3bd; equal: True
cells parsed from the file: 548; laws: 1753
cells whose laws, windows or prediction differ from a fresh derivation: 0 of 548
oracle: Q:f0 from the stored array against the double sum, 4000001 coefficients, lanes that differ anywhere: 0 of 2
oracle: Q:f1 from the stored array against the double sum, 4000001 coefficients, lanes that differ anywhere: 0 of 2
laws evaluated: 1753; piece law and product-part law fail on exactly the same terms: 1753 of 1753
laws where the two lanes give different piece verdicts: 0 of 1753

A. CONTROL: the whole series obeys the register laws at the new primes (law by law, both lanes, every window term)
   family A: 1052 of 1052 laws hold on every term
   family B: 308 of 308 laws hold on every term
   family G: 393 of 393 laws hold on every term
   laws that fail somewhere (l, source, target, first failing n, K): none

B. HEADLINE: verdict of the piece alone against the rule, by family and tier
   family A T1             : cells  21  PASS  21  MISS   0  CONTROL-FAIL   0
   family A T2             : cells  85  PASS  85  MISS   0  CONTROL-FAIL   0
   family A T1+T2          : cells 106  PASS 106  MISS   0  CONTROL-FAIL   0
   family A T3 (weak form) : cells 157  PASS 157  MISS   0  CONTROL-FAIL   0
   family B T1             : cells  18  PASS  18  MISS   0  CONTROL-FAIL   0
   family B T2             : cells  70  PASS  70  MISS   0  CONTROL-FAIL   0
   family B T1+T2          : cells  88  PASS  88  MISS   0  CONTROL-FAIL   0
   family B T3 (weak form) : cells  66  PASS  66  MISS   0  CONTROL-FAIL   0
   family G T1             : cells  20  PASS  20  MISS   0  CONTROL-FAIL   0
   family G T2             : cells  66  PASS  66  MISS   0  CONTROL-FAIL   0
   family G T1+T2          : cells  86  PASS  86  MISS   0  CONTROL-FAIL   0
   family G T3 (weak form) : cells  45  PASS  45  MISS   0  CONTROL-FAIL   0
   all families T1+T2: cells 280  PASS 280  MISS 0  CONTROL-FAIL 0
   every cell (T1+T2+T3): cells 548  PASS 548  MISS 0  CONTROL-FAIL 0

C. OBSERVED CLASSES BY FAMILY (strict verdict of the piece alone; tier in brackets)
   family A apart    (T1+T2, 72): ['349', '353', '367', '383', '389', '421', '461', '463', '487', '491', '499', '503', '509', '541', '571', '607', '617', '619', '647', '661', '673', '701', '709', '727', '739', '743', '811', '821', '823', '829', '863', '887', '941', '967', '983', '1021', '1061', '1063', '1069', '1087', '1103', '1109', '1181', '1193', '1223', '1229', '1259', '1291', '1297', '1301', '1303', '1327', '1367', '1381', '1423', '1429', '1447', '1487', '1543', '1549', '1567', '1571', '1583', '1607', '1621', '1663', '1669', '1709', '1741', '1777', '1783', '1789']
   family A together (T1+T2, 34): ['379', '419', '433', '457', '577', '593', '659', '691', '857', '859', '937', '953', '971', '977', '1019', '1033', '1051', '1091', '1097', '1153', '1171', '1217', '1433', '1451', '1459', '1499', '1531', '1553', '1579', '1619', '1657', '1697', '1699', '1753']
   family A mixed    (T1+T2, 0): []
   family A T3 cells, (predicted, observed) counts: {('apart', 'apart'): 100, ('together', 'mixed'): 57}
   family B apart    (T1+T2, 60): ['347', '353', '383', '443', '457', '463', '467', '503', '547', '557', '563', '587', '593', '607', '613', '617', '643', '647', '653', '673', '677', '683', '733', '743', '773', '797', '827', '857', '863', '887', '907', '947', '953', '967', '977', '983', '997', '1013', '1097', '1103', '1163', '1187', '1193', '1213', '1217', '1223', '1237', '1277', '1283', '1307', '1367', '1373', '1423', '1427', '1433', '1483', '1487', '1493', '1523', '1553']
   family B together (T1+T2, 28): ['367', '373', '397', '433', '487', '523', '577', '727', '757', '787', '823', '853', '877', '883', '937', '1033', '1063', '1087', '1093', '1117', '1123', '1153', '1297', '1303', '1327', '1447', '1453', '1543']
   family B mixed    (T1+T2, 0): []
   family B T3 cells, (predicted, observed) counts: {('apart', 'apart'): 47, ('together', 'together'): 19}
   family G apart    (T1+T2, 43): ['347', '359', '379', '431', '443', '463', '487', '491', '499', '547', '571', '599', '631', '659', '683', '739', '743', '751', '823', '827', '863', '883', '907', '911', '919', '947', '967', '991', '1019', '1031', '1051', '1087', '1103', '1163', '1171', '1187', '1283', '1303', '1327', '1367', '1423', '1439', '1451']
   family G together (T1+T2, 43): ['349', '353', '397', '409', '433', '461', '509', '521', '577', '593', '601', '661', '677', '733', '761', '769', '773', '797', '829', '853', '857', '881', '929', '937', '941', '997', '1013', '1021', '1049', '1069', '1097', '1109', '1153', '1181', '1193', '1217', '1237', '1249', '1277', '1301', '1321', '1361', '1433']
   family G mixed    (T1+T2, 0): []
   family G T3 cells, (predicted, observed) counts: {('apart', 'apart'): 23, ('together', 'together'): 22}

D. THE MISSES (every tier)
   none

E. SECONDARY PREDICTIONS (S5)
   (a) together-predicted cells with K_min >= 2 in which every law first fails at n = 0 or 1: 105 of 105
   (b) cells in which the whole-series control passes on every law: 548 of 548
   (c) A primes where Rule A differs from the first reading (apart although l = 1 or 3 mod 8): 43 cells; observed apart in 43 (strict) ; tiers {'T1': 4, 'T2': 11, 'T3': 28}; primes [353, 491, 499, 571, 617, 619, 673, 739, 811, 1193, 1259, 1291, 1297, 1571, 1777] (T1+T2), 28 more at T3
       strict verdicts at those T1+T2 primes: {'apart': 15}
   evidence columns: fewest terms where the product part is nonzero (nvR_min) over apart-predicted PASS cells in T1+T2: 1; fewest nonzero source terms of the whole series (nzQ_min) over all T1+T2 cells: 1
```

### 8.4 Cell "t3T3: second route, independent re-read ..." (file `t3_second_route_log.txt`)

```text
second route: 126 cells (14 per family and tier, seed 20261226), 378 laws read again with raw seeks
   laws, signs, r, t, K derived again equal the table: 378 of 378
   whole-series law holds / fails the same way: 378 of 378
   piece law holds / fails the same way: 378 of 378; first failing n the same: 378 of 378
```

### 8.5 Cell "t3T3: old primes on the 4M window, evidence breakdown, comparators, ring class group statement" (file `t3_extras_log.txt`)

```text
1. THE OLD PRIMES 5..337 ON THE 4,000,000 WINDOW (same code as the 1.4M run; lanes both)
   whole series, every term of the 4M window: family A: 140 of 140 laws hold;  family B: 70 of 70 laws hold;  family G: 102 of 102 laws hold
   whole-series laws that fail somewhere (l, source, target, first failing n, K): none
   cells whose verdict on the 4M window differs from the verdict on the 1.4M window: 0 of 104  
   family A rule on the 4M window at the old primes: agrees at 35 of 35
   family B rule on the 4M window at the old primes: agrees at 35 of 35
   family G rule on the 4M window at the old primes: agrees at 34 of 34
   terms per law: fewest 35, most 160000 (1.4M window: fewest 12)

2. HOW MUCH EVIDENCE EACH PASS CARRIES (new primes; nvR = terms where the product part is nonzero at the source or the target, the terms at which a failure could have shown)
   family A T1: predicted apart 15 (nvR_min >= 1: 15, >= 2: 15, >= 3: 15, >= 6: 15);  predicted together 6, of which a failure was seen in every law: 6, in at least one law: 6
   family A T2: predicted apart 57 (nvR_min >= 1: 57, >= 2: 37, >= 3: 19, >= 6: 7);  predicted together 28, of which a failure was seen in every law: 28, in at least one law: 28
   family A T3: predicted apart 100 (nvR_min >= 1: 6, >= 2: 0, >= 3: 0, >= 6: 0);  predicted together 57, of which a failure was seen in every law: 0, in at least one law: 57
   family B T1: predicted apart 11 (nvR_min >= 1: 11, >= 2: 11, >= 3: 11, >= 6: 11);  predicted together 7, of which a failure was seen in every law: 7, in at least one law: 7
   family B T2: predicted apart 49 (nvR_min >= 1: 49, >= 2: 49, >= 3: 27, >= 6: 11);  predicted together 21, of which a failure was seen in every law: 21, in at least one law: 21
   family B T3: predicted apart 47 (nvR_min >= 1: 47, >= 2: 0, >= 3: 0, >= 6: 0);  predicted together 19, of which a failure was seen in every law: 19, in at least one law: 19
   family G T1: predicted apart 11 (nvR_min >= 1: 11, >= 2: 11, >= 3: 11, >= 6: 11);  predicted together 9, of which a failure was seen in every law: 9, in at least one law: 9
   family G T2: predicted apart 32 (nvR_min >= 1: 32, >= 2: 22, >= 3: 15, >= 6: 1);  predicted together 34, of which a failure was seen in every law: 34, in at least one law: 34
   family G T3: predicted apart 23 (nvR_min >= 1: 23, >= 2: 0, >= 3: 0, >= 6: 0);  predicted together 22, of which a failure was seen in every law: 22, in at least one law: 22
   largest prime with a cell: A: K_min >= 2 up to 1789, K_min >= 12 up to 593, any window up to 4211; B: K_min >= 2 up to 1553, K_min >= 12 up to 577, any window up to 2503; G: K_min >= 2 up to 1451, K_min >= 12 up to 577, any window up to 2113

3. COMPARATORS ON THE NEW PRIMES (strict verdicts, tiers T1 + T2)
   family A: 106 cells; the rule agrees at 106; best single quadratic character of 75 fundamental discriminants |d| <= 120 (together iff (d/l) = s): d=-8 s=+1 91, d=-20 s=-1 91, d=40 s=+1 72
   family B: 88 cells; the rule agrees at 88; best single quadratic character of 75 fundamental discriminants |d| <= 120 (together iff (d/l) = s): d=-3 s=+1 73, d=-15 s=-1 73, d=5 s=+1 60
   family G: 86 cells; the rule agrees at 86; best single quadratic character of 75 fundamental discriminants |d| <= 120 (together iff (d/l) = s): d=-4 s=+1 86, d=-7 s=-1 86, d=93 s=+1 52
   family A, Claude's first reading (apart when l = 5 or 7 mod 8): agrees at 91 of 106; the corrected rule at 106 of 106
   family A, T3 cells (one term, weak form): first reading would call together at 28 cells where the corrected rule says apart and the data show apart (no law fails)

4. THE THREE RULES AS ONE STATEMENT: "together iff l splits in the CM field K and its prime ideal has a non-ambiguous class in the ring class group of conductor f" (conductors 5, 10, 7)
   family A: discriminant -200 (reduced forms [(1, 0, 50), (2, 0, 25), (3, -2, 17), (3, 2, 17), (6, -4, 9), (6, 4, 9)]; ambiguous ones [(1, 0, 50), (2, 0, 25)]); class statement equals the fitted rule at 393 of 393 present primes below 6000
   family B: discriminant -300 (reduced forms [(1, 0, 75), (3, 0, 25), (4, -2, 19), (4, 2, 19), (7, -6, 12), (7, 6, 12)]; ambiguous ones [(1, 0, 75), (3, 0, 25)]); class statement equals the fitted rule at 396 of 396 present primes below 6000
   family G: discriminant -196 (reduced forms [(1, 0, 49), (2, 2, 25), (5, -2, 10), (5, 2, 10)]; ambiguous ones [(1, 0, 49), (2, 2, 25)]); class statement equals the fitted rule at 396 of 396 present primes below 6000
   which conductors f fit every observed verdict? (old primes 5..337 from the 1.4M run, new primes tiers T1 + T2 from the 4M run; primes dividing f left out)
   family A (D = -8 f^2), 141 observed primes: conductors f = 1..30 that agree at every prime: [5, 10, 15, 30]; others best: 
   family B (D = -3 f^2), 123 observed primes: conductors f = 1..30 that agree at every prime: [10, 20]; others best: f=30: 110 of 123, f=18: 103 of 123
   family G (D = -4 f^2), 120 observed primes: conductors f = 1..30 that agree at every prime: [7, 14, 21, 28]; others best: 
```

### 8.6 Cell "t3T3: hold-out of the ring-class statement, conductor fitted on old primes, tested on new primes and by lane" (file `t3_holdout_conductor_log.txt`; the rerun cell "t3T3: save the hold-out code as a script from CSV inputs, rerun it, compare with the earlier log, clear the cache folder" printed "lines in earlier log 11 lines in rerun log 11 difference lines: 0")

```text
HOLD-OUT OF THE RING-CLASS STATEMENT: choose the conductor f (1..60) from the OLD primes only (5..337, 1.4M window), then predict the NEW primes (338..; tiers T1+T2, 4M window), verdicts lane by lane
   law verdicts that differ between the two lanes (new primes): 0 of 1753
   family A: conductors f <= 60 that fit all 35 old primes: [5, 10, 15, 30]
      their score on the 106 new primes (T1+T2): f=5: 106 of 106, f=10: 106 of 106, f=15: 106 of 106, f=30: 106 of 106
      smallest conductor chosen from old primes alone: f = 5
   family B: conductors f <= 60 that fit all 35 old primes: [10, 20, 40]
      their score on the 88 new primes (T1+T2): f=10: 88 of 88, f=20: 88 of 88, f=40: 88 of 88
      smallest conductor chosen from old primes alone: f = 10
   family G: conductors f <= 60 that fit all 34 old primes: [7, 14, 21, 27, 28, 29, 31, 35, 37, 38, 41, 42, 43, 46, 47, 49, 50, 53, 54, 56, 58, 59]
      their score on the 86 new primes (T1+T2): f=7: 86 of 86, f=14: 86 of 86, f=21: 86 of 86, f=27: 81 of 86, f=28: 86 of 86, f=29: 77 of 86, f=31: 79 of 86, f=35: 86 of 86, f=37: 80 of 86, f=38: 82 of 86, f=41: 81 of 86, f=42: 86 of 86, f=43: 82 of 86, f=46: 82 of 86, f=47: 83 of 86, f=49: 86 of 86, f=50: 81 of 86, f=53: 86 of 86, f=54: 84 of 86, f=56: 86 of 86, f=58: 83 of 86, f=59: 86 of 86
      smallest conductor chosen from old primes alone: f = 7
```

### 8.7 Cell "t3T3: write report tables (T1 in full, T2/T3 by class) and find where larger conductors first differ from the smallest" (file `t3_tables_and_conductors_log.txt`, from section 2; section 1 is the T1 table of 2.1)

```text
2. WHERE THE LARGER CONDUCTORS THAT ALSO FIT THE OLD PRIMES FIRST DIFFER FROM THE SMALLEST ONE (present primes 5 <= l < 6000; primes dividing either conductor left out)
   family A: smallest conductor f0 = 5 (D = -200); fitted simple rule against f0 statement: 0 disagreements
      conductor f =  10 against f0 = 5: 393 present primes compared, 0 differ; first differing primes []
      conductor f =  15 against f0 = 5: 393 present primes compared, 0 differ; first differing primes []
      conductor f =  30 against f0 = 5: 393 present primes compared, 0 differ; first differing primes []
   family B: smallest conductor f0 = 10 (D = -300); fitted simple rule against f0 statement: 0 disagreements
      conductor f =  20 against f0 = 10: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  40 against f0 = 10: 396 present primes compared, 0 differ; first differing primes []
   family G: smallest conductor f0 = 7 (D = -196); fitted simple rule against f0 statement: 0 disagreements
      conductor f =  14 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  21 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  28 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  35 against f0 = 7: 395 present primes compared, 0 differ; first differing primes []
      conductor f =  42 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  49 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  56 against f0 = 7: 396 present primes compared, 0 differ; first differing primes []
      conductor f =  53 against f0 = 7: 396 present primes compared, 13 differ; first differing primes [1489, 1669, 1949, 2089, 2917, 2953]
      conductor f =  59 against f0 = 7: 396 present primes compared, 16 differ; first differing primes [1741, 1753, 2161, 3041, 3253, 3517]
```

### 8.8 Cell "t3T3: rebuild old-prime verdicts from the 1.4M arrays and scan conductors 1 to 60 against every observed verdict" (file `t3_conductor_scan_all_log.txt`)

```text
1. OLD PRIMES 5..337 ON THE 1,400,000 WINDOW, from the arrays
   cells 104: A 35, B 35, G 34;  whole-series laws that hold on every term: A 140, B 70, G 102
   family A apart    (22): [7, 23, 29, 47, 59, 61, 97, 101, 103, 109, 127, 131, 149, 167, 181, 223, 229, 233, 257, 263, 269, 313]
   family A together (13): [11, 17, 19, 73, 113, 137, 139, 179, 193, 211, 251, 331, 337]
   family A mixed    (0): []
   family B apart    (21): [17, 23, 37, 47, 53, 73, 83, 103, 107, 113, 127, 137, 167, 173, 197, 227, 233, 257, 263, 293, 317]
   family B together (14): [7, 13, 43, 67, 97, 157, 163, 193, 223, 277, 283, 307, 313, 337]
   family B mixed    (0): []
   family G apart    (16): [11, 23, 43, 67, 71, 79, 107, 127, 151, 163, 179, 191, 211, 239, 263, 331]
   family G together (18): [5, 13, 17, 41, 61, 73, 89, 97, 101, 157, 173, 181, 229, 241, 257, 269, 293, 313]
   family G mixed    (0): []
   against the step-1 table (scratch file): verdicts that differ 0 of 104

2. WHICH CONDUCTORS f = 1..60 REPRODUCE EVERY OBSERVED VERDICT (statement: together iff l splits in the CM field and its prime ideal class is non-ambiguous in the ring class group of conductor f; primes dividing f left out)
   a cell counts as met when the statement says apart and no law failed (observed apart), or says together and at least one law failed (observed together or mixed)
   family A (D = -8 f^2): observed cells 298 (old 35, new T1+T2 106, new T3 157)
      conductors that meet every cell of old + T1 + T2 : [5, 10, 15, 30]
      conductors that meet every cell of old + T1 + T2 + T3: [5, 10, 15, 30]
      best conductors that miss somewhere: f=20: 272 of 298, f=60: 272 of 298, f=35: 263 of 297
   family B (D = -3 f^2): observed cells 189 (old 35, new T1+T2 88, new T3 66)
      conductors that meet every cell of old + T1 + T2 : [10, 20, 40]
      conductors that meet every cell of old + T1 + T2 + T3: [10, 20, 40]
      best conductors that miss somewhere: f=30: 169 of 189, f=60: 169 of 189, f=50: 162 of 189
   family G (D = -4 f^2): observed cells 165 (old 34, new T1+T2 86, new T3 45)
      conductors that meet every cell of old + T1 + T2 : [7, 14, 21, 28, 35, 42, 49, 53, 56, 59]
      conductors that meet every cell of old + T1 + T2 + T3: [7, 14, 21, 28, 35, 42, 49, 56]
      conductor 53 meets old + T1 + T2 but misses 4 cell(s) once T3 is added: primes [1489, 1669, 1949, 2089]
      conductor 59 meets old + T1 + T2 but misses 2 cell(s) once T3 is added: primes [1741, 1753]
      best conductors that miss somewhere: f=59: 163 of 165, f=54: 162 of 165, f=47: 161 of 165
```

### 8.9 Cells "t3T3: defect structure of the failing laws read from the arrays, piece leading terms and coefficient ranges" and, after the label fix, "t3T3: fix the zero-count label in the defect-structure script and rerun it" (file `t3_defect_structure_log.txt`)

```text
1. LEADING TERM OF EACH PIECE, read from the arrays (row 12 + series number), both lanes, against the record table 3.2: (c, s) with c q^s the first nonzero term
   f0    lane 1 (c, s) = (-2, 2), lane 2 = (-2, 2), record (-2, 2): equal
   f1    lane 1 (c, s) = (-2, 3), lane 2 = (-2, 3), record (-2, 3): equal
   psi0  lane 1 (c, s) = (1, 2), lane 2 = (1, 2), record (1, 2): equal
   psi1  lane 1 (c, s) = (1, 3), lane 2 = (1, 3), record (1, 3): equal
   F0    lane 1 (c, s) = (1, 1), lane 2 = (1, 1), record (1, 1): equal
   F1    lane 1 (c, s) = (1, 1), lane 2 = (1, 1), record (1, 1): equal
   chi0  lane 1 (c, s) = (3, 1), lane 2 = (3, 1), record (3, 1): equal
   chi1  lane 1 (c, s) = (3, 1), lane 2 = (3, 1), record (3, 1): equal
   G0    lane 1 (c, s) = (2, 1), lane 2 = (2, 1), record (2, 1): equal
   G1    lane 1 (c, s) = (2, 2), lane 2 = (2, 2), record (2, 2): equal
   G2    lane 1 (c, s) = (2, 2), lane 2 = (2, 2), record (2, 2): equal
   equal at 11 of 11 series

2. RANGE OF THE PIECE COEFFICIENTS OVER THE WHOLE WINDOW 0..4,000,000 (lane 1, centered residues; the piece alone, without the constant of its form)
   f0    smallest  -12, largest   12; distinct values 13; positions (of 4000001) where the coefficient is 0: 2758537
   f1    smallest  -12, largest   12; distinct values 13; positions (of 4000001) where the coefficient is 0: 2758127
   psi0  smallest   -6, largest    6; distinct values 13; positions (of 4000001) where the coefficient is 0: 2758537
   psi1  smallest   -6, largest    6; distinct values 13; positions (of 4000001) where the coefficient is 0: 2758127
   F0    smallest   -7, largest    6; distinct values 14; positions (of 4000001) where the coefficient is 0: 2563997
   F1    smallest   -7, largest    7; distinct values 15; positions (of 4000001) where the coefficient is 0: 2564175
   chi0  smallest  -21, largest   18; distinct values 14; positions (of 4000001) where the coefficient is 0: 2563997
   chi1  smallest  -21, largest   21; distinct values 15; positions (of 4000001) where the coefficient is 0: 2564175
   G0    smallest  -16, largest   16; distinct values 16; positions (of 4000001) where the coefficient is 0: 2411544
   G1    smallest  -16, largest   16; distinct values 17; positions (of 4000001) where the coefficient is 0: 2411141
   G2    smallest  -16, largest   16; distinct values 17; positions (of 4000001) where the coefficient is 0: 2411717

3. THE FAILING LAWS (piece with its constant): 539 of 1753 laws; passing laws 1214
   defect recomputed from the arrays equals the defect column of the table (both lanes): 539 of 539
   |defect| equals |c| of the series (A: f 2, psi 1; B: F 1, chi 3; G 2), both lanes: 539 of 539
   defect the same in lane 1 and lane 2: 539 of 539
   family A: failing laws 250; first failing n {0: 182, 1: 68}; target position below the target piece's first term s: 250 of 250
      defect by source series: f0: -2 x 32, f0: +2 x 32, f1: -2 x 29, f1: +2 x 32, psi0: -1 x 32, psi0: +1 x 32, psi1: -1 x 32, psi1: +1 x 29
      (first failing n, source value, sign x target value) -> laws: (0, -2, +0) -> 45; (0, -1, +0) -> 46; (0, +1, +0) -> 45; (0, +2, +0) -> 46; (1, -2, +0) -> 16; (1, -1, +0) -> 18; (1, +1, +0) -> 16; (1, +2, +0) -> 18
   family B: failing laws 94; first failing n {0: 94}; target position below the target piece's first term s: 94 of 94
      defect by source series: F0: -1 x 26, F0: +1 x 21, chi0: -3 x 26, chi0: +3 x 21
      (first failing n, source value, sign x target value) -> laws: (0, -3, +0) -> 26; (0, -1, +0) -> 26; (0, +1, +0) -> 21; (0, +3, +0) -> 21
   family G: failing laws 195; first failing n {0: 195}; target position below the target piece's first term s: 195 of 195
      defect by source series: G0: +2 x 65, G1: -2 x 65, G2: -2 x 65
      (first failing n, source value, sign x target value) -> laws: (0, -2, +0) -> 89; (0, +0, -2) -> 24; (0, +0, +2) -> 41; (0, +2, +0) -> 41
   first failing n is 0 or 1 in 539 of 539 failing laws; largest first failing n 1

4. THE LAWS THAT HOLD (apart cells): the common value of the two sides at n = 0 and n = 1 (piece with its constant, lane 1)
   family A, n = 0: laws 802; common value -> laws: {0: 802}
   family A, n = 1: laws 300; common value -> laws: {0: 300}
   family B, n = 0: laws 214; common value -> laws: {0: 214}
   family B, n = 1: laws 120; common value -> laws: {-3: 32, -1: 32, 1: 28, 3: 28}
   family G, n = 0: laws 198; common value -> laws: {-2: 45, 0: 132, 2: 21}
   family G, n = 1: laws 154; common value -> laws: {-2: 15, 0: 111, 2: 28}
```

### 8.10 Cells "t3T3: fit first failure of family A laws on tiers T1 and T2, predict which T3 one-term laws fail", "t3T3: print the m = 5 first-failure table, per-cell pattern, prime ranges and lane-by-lane test", "t3T3: check the target-subscript reading of the first failing n of family A laws at the new and old primes" and "t3T3: list the old-prime B and G laws whose first failing n is not 0" (file `t3_first_failure_table_log.txt`, as rewritten by the last of them)

```text
training laws (family A, tiers T1 and T2, together cells): 136 in 34 primes; first failing n: {0: 68, 1: 68}
test laws (family A, tier T3, predicted-together cells): 228 in 57 primes; observed in the one-term window: fail 114, hold 114
test cells: 57; observed laws failing per cell: {2: 57}  (cells by number of failing laws among 4)

fit: first failing n as a function of (source, target, l mod m); conflicts = keys that carry both 0 and 1
   m =   5: keys  16, conflicts  0; on the 228 test laws: {'right': 228}
   m =   8: keys   8, conflicts  0; on the 228 test laws: {'right': 228}
   m =  10: keys  16, conflicts  0; on the 228 test laws: {'right': 228}
   m =  16: keys  16, conflicts  0; on the 228 test laws: {'right': 228}
   m =  20: keys  16, conflicts  0; on the 228 test laws: {'right': 228}
   m =  40: keys  16, conflicts  0; on the 228 test laws: {'right': 228}
   m =  80: keys  32, conflicts  0; on the 228 test laws: {'right': 228}
   m = 120: keys  32, conflicts  0; on the 228 test laws: {'right': 228}
   m = 240: keys  64, conflicts  0; on the 228 test laws: {'right': 228}

smallest m with no conflict in the fit: 5

the fit at m = 5, in full: (source series -> target series, l mod 5) -> first failing n, with the number of training laws behind each entry
   l = 1 mod 5:   f0 -> f0  : first failing n = 0  (7 laws)
   l = 1 mod 5:   f1 -> f1  : first failing n = 1  (7 laws)
   l = 1 mod 5: psi0 -> psi0: first failing n = 0  (7 laws)
   l = 1 mod 5: psi1 -> psi1: first failing n = 1  (7 laws)
   l = 2 mod 5:   f0 -> f1  : first failing n = 1  (9 laws)
   l = 2 mod 5:   f1 -> f0  : first failing n = 0  (9 laws)
   l = 2 mod 5: psi0 -> psi1: first failing n = 1  (9 laws)
   l = 2 mod 5: psi1 -> psi0: first failing n = 0  (9 laws)
   l = 3 mod 5:   f0 -> f1  : first failing n = 1  (8 laws)
   l = 3 mod 5:   f1 -> f0  : first failing n = 0  (8 laws)
   l = 3 mod 5: psi0 -> psi1: first failing n = 1  (8 laws)
   l = 3 mod 5: psi1 -> psi0: first failing n = 0  (8 laws)
   l = 4 mod 5:   f0 -> f0  : first failing n = 0  (10 laws)
   l = 4 mod 5:   f1 -> f1  : first failing n = 1  (10 laws)
   l = 4 mod 5: psi0 -> psi0: first failing n = 0  (10 laws)
   l = 4 mod 5: psi1 -> psi1: first failing n = 1  (10 laws)
training cells: 34; per cell, the first failing n of its four laws: {(0, 0, 1, 1): 34}
training primes 379 to 1753; test primes 1811 to 4211; test primes below the largest training prime: 0
lane 1 alone (does the law fail in the one-term window in this lane?), table of m = 5: right at 228 of 228 test laws
lane 2 alone (does the law fail in the one-term window in this lane?), table of m = 5: right at 228 of 228 test laws

2. THE SUBSCRIPT READING, family A, 4M window: first failing n = subscript of the target series (f0, psi0 -> 0; f1, psi1 -> 1)
   tiers T1 and T2, together cells: first failing n equals the target subscript at 136 of 136 laws
   tier T3, predicted-together cells (one term): the law fails in the window exactly when the target subscript is 0, at 228 of 228 laws

3. THE SAME AT THE OLD PRIMES 5..337 ON THE 1,400,000 WINDOW (piece with its constant, first failing n of every failing law, recomputed from the arrays)
   family A: laws 140, failing laws 52; first failing n -> laws: {0: 26, 1: 26}
   family B: laws 70, failing laws 28; first failing n -> laws: {0: 28}
   family G: laws 102, failing laws 54; first failing n -> laws: {0: 53, 1: 1}
   family A failing laws whose first failing n differs from the target subscript: 0 of 52  
   family B or G failing laws whose first failing n is not 0 (prime, family, source, target, first failing n, K): [(5, 'G', 'G2', 'G1', 1, 56000)]
```

### 8.11 Cells "t3T3: totals by tier and family, zero-evidence apart cells, window needed for two terms" and its wording fix "t3T3: correct the wording of the zero-evidence header in the summary counts script and rerun" (file `t3_summary_counts_log.txt`)

```text
1. CELLS AND PASSES BY TIER (all three families), and by family
   T1              : cells  59, PASS  59   by family: A 21, B 18, G 20
   T2              : cells 221, PASS 221   by family: A 85, B 70, G 66
   T3 (weak form)  : cells 268, PASS 268   by family: A 157, B 66, G 45
   T1+T2 (strict)  : cells 280, PASS 280   by family: A 106, B 88, G 86
   every cell      : cells 548, PASS 548   by family: A 263, B 154, G 131
   primes with at least one cell: 374; smallest 347, largest 4211

2. LAWS
   family A: laws 1052; piece law fails somewhere in 250, holds on every term in 802; whole series holds on every term in 1052
   family B: laws 308; piece law fails somewhere in 94, holds on every term in 214; whole series holds on every term in 308
   family G: laws 393; piece law fails somewhere in 195, holds on every term in 198; whole series holds on every term in 393
   all families: laws 1753; piece law fails in 539; holds in 1214; whole series holds in 1753

3. SHORTEST WINDOW OF A CELL (K_min) BY FAMILY AND TIER
   family A T1: K_min from 12 to 33; primes 349 to 593
   family A T2: K_min from 2 to 11; primes 607 to 1789
   family A T3: K_min from 1 to 1; primes 1811 to 4211
   family B T1: K_min from 12 to 33; primes 347 to 577
   family B T2: K_min from 2 to 11; primes 587 to 1553
   family B T3: K_min from 1 to 1; primes 1567 to 2503
   family G T1: K_min from 12 to 33; primes 347 to 577
   family G T2: K_min from 2 to 11; primes 593 to 1451
   family G T3: K_min from 1 to 1; primes 1471 to 2113

4. PREDICTED-APART CELLS WITH A LAW THAT CANNOT FAIL (nvR_min = 0: in at least one law of the cell the product part is zero at the source and at the target on every window term, so that law holds whatever the rule says)
   family A T1: predicted apart  15; nvR_min = 0 at   0; nvR_min >= 1 at  15
   family A T2: predicted apart  57; nvR_min = 0 at   0; nvR_min >= 1 at  57
   family A T3: predicted apart 100; nvR_min = 0 at  94; nvR_min >= 1 at   6
   family B T1: predicted apart  11; nvR_min = 0 at   0; nvR_min >= 1 at  11
   family B T2: predicted apart  49; nvR_min = 0 at   0; nvR_min >= 1 at  49
   family B T3: predicted apart  47; nvR_min = 0 at   0; nvR_min >= 1 at  47
   family G T1: predicted apart  11; nvR_min = 0 at   0; nvR_min >= 1 at  11
   family G T2: predicted apart  32; nvR_min = 0 at   0; nvR_min >= 1 at  32
   family G T3: predicted apart  23; nvR_min = 0 at   0; nvR_min >= 1 at  23

5. WINDOW THAT WOULD GIVE EVERY LAW OF THE LARGEST CELL TWO TERMS (r < l^2 in every law, so N = 2 l^2 is enough)
   family A: largest prime with a cell 4211; 2 l^2 = 35465042
   family B: largest prime with a cell 2503; 2 l^2 = 12530018
   family G: largest prime with a cell 2113; 2 l^2 = 8929538
```

## 9. Files

Every deliverable, with kind, size and purpose, is listed in `MANIFEST.md`; SHA-256 of each file is in `t3_file_hashes.txt`. To rerun: `python3 -I t3_test_4M.py t3_prediction_file.txt <out dir>` (needs `t3_lib.py` and `T3_prediction_sha256.txt` in the out dir) and then the other scripts, each of which carries its own usage line.
