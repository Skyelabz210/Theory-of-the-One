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

{{T1TABLE}}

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

{{LOG:t3_step1_log.txt}}

### 8.2 Cell "t3T3: write and hash the preregistration (no array read)" (files `T3_prediction_sha256.txt`; `t3_prediction_file.txt` lines 1 to 4, 12 to 24, 30 to 35)

{{LOG:T3_prediction_sha256.txt}}

{{LOGLINES:t3_prediction_file.txt:1-4}}

{{LOGLINES:t3_prediction_file.txt:12-24}}

{{LOGLINES:t3_prediction_file.txt:30-35}}

### 8.3 Cell "t3T3: the preregistered test, both lanes, 4M window, all new primes" (file `t3_test_4M_log.txt`)

{{LOG:t3_test_4M_log.txt}}

### 8.4 Cell "t3T3: second route, independent re-read ..." (file `t3_second_route_log.txt`)

{{LOG:t3_second_route_log.txt}}

### 8.5 Cell "t3T3: old primes on the 4M window, evidence breakdown, comparators, ring class group statement" (file `t3_extras_log.txt`)

{{LOG:t3_extras_log.txt}}

### 8.6 Cell "t3T3: hold-out of the ring-class statement, conductor fitted on old primes, tested on new primes and by lane" (file `t3_holdout_conductor_log.txt`; the rerun cell "t3T3: save the hold-out code as a script from CSV inputs, rerun it, compare with the earlier log, clear the cache folder" printed "lines in earlier log 11 lines in rerun log 11 difference lines: 0")

{{LOG:t3_holdout_conductor_log.txt}}

### 8.7 Cell "t3T3: write report tables (T1 in full, T2/T3 by class) and find where larger conductors first differ from the smallest" (file `t3_tables_and_conductors_log.txt`, from section 2; section 1 is the T1 table of 2.1)

{{LOGFROM:t3_tables_and_conductors_log.txt:2. WHERE}}

### 8.8 Cell "t3T3: rebuild old-prime verdicts from the 1.4M arrays and scan conductors 1 to 60 against every observed verdict" (file `t3_conductor_scan_all_log.txt`)

{{LOG:t3_conductor_scan_all_log.txt}}

### 8.9 Cells "t3T3: defect structure of the failing laws read from the arrays, piece leading terms and coefficient ranges" and, after the label fix, "t3T3: fix the zero-count label in the defect-structure script and rerun it" (file `t3_defect_structure_log.txt`)

{{LOG:t3_defect_structure_log.txt}}

### 8.10 Cells "t3T3: fit first failure of family A laws on tiers T1 and T2, predict which T3 one-term laws fail", "t3T3: print the m = 5 first-failure table, per-cell pattern, prime ranges and lane-by-lane test", "t3T3: check the target-subscript reading of the first failing n of family A laws at the new and old primes" and "t3T3: list the old-prime B and G laws whose first failing n is not 0" (file `t3_first_failure_table_log.txt`, as rewritten by the last of them)

{{LOG:t3_first_failure_table_log.txt}}

### 8.11 Cells "t3T3: totals by tier and family, zero-evidence apart cells, window needed for two terms" and its wording fix "t3T3: correct the wording of the zero-evidence header in the summary counts script and rerun" (file `t3_summary_counts_log.txt`)

{{LOG:t3_summary_counts_log.txt}}

## 9. Files

Every deliverable, with kind, size and purpose, is listed in `MANIFEST.md`; SHA-256 of each file is in `t3_file_hashes.txt`. To rerun: `python3 -I t3_test_4M.py t3_prediction_file.txt <out dir>` (needs `t3_lib.py` and `T3_prediction_sha256.txt` in the out dir) and then the other scripts, each of which carries its own usage line.
