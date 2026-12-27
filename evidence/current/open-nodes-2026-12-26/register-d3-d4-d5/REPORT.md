# postD3 — nodes T2 (record), D3, D4, D5 on the 4,000,000-term arrays

Sub-agent `postD3`, run for the researcher Anthony Diaz (CRAM / Theory of the One), 2026-12-26.
Register: "Working laws: mock theta closure structure and the star lattice" (19 Dec 2026), Part VI nodes D3, D4, D5.
Arrays: `/home/claude/agents/_shared/arrays/ser_{2147145001,2147024881}_4000000.bin` (sha256 re-checked here: `9d4989c8d0aad010fde54507efa6820de6696d180e75bb0608b34027538e93c0` and `b60b2a8efe6bd7a46cb42d4ff3c93f672e65582d09ac0251e538fa4c0d05072d`, both equal to the D1 log).
Prediction file, hashed before any coefficient of the arrays was read: `d3_prediction_file.txt`, sha256 `2fa2aab231e323ad43b8949c2e6d09c1f07ec0c14c4ffd92946d215e1eb61ccf` (saved in `D3_prediction_sha256.txt`; re-checked at the end of the run: equal).

Plain words used below (mine, defined once):
- **lane**: the residues of a series modulo one of the two primes 2147145001 and 2147024881; a result counts only when both lanes agree.
- **Q:X**: (q;q)∞·X(q) stored mod the two primes. **K**: the number of terms n a pair has inside the 4,000,000 window.
- **absent prime**: a prime at which the register's presence rule says the closure law of the family is absent. **would-be pair** (register P1): a same-function pair at an absent prime that still matches on an initial run of n.
- **nz**: the number of nonzero source terms matched before the first failing n. **break**: the first failing n. **difference**: the centred residue of Q:F(ℓ²n+r) − sign·Q:G(n+t) at the break, per lane.
- **clock**: the order-3 relation Q:ψ(ℓ²M) = (−2/ℓ)·Q:ψ(M), which first fails at M0 = (ℓ²+5)/6.
- **T2**: two different things carry this label. In the register T2 is the clock. In my record `one_series_for_the_seventeen.md` §4, T2 is Q:F1→F0−(q;q) and Q:χ1→χ0−2(q;q) with sign −ε5(ℓ). The brief asked for the record's T2; the register's T2 is D3 clause 1.

## 1. Results

| Node | Verdict | Exact numbers (source file) |
|---|---|---|
| Step 0: Q:φ0, Q:φ1 and order-3 Q:f, Q:ψ to q^4,000,000, both lanes | PASS | 8 rows × 4,000,001 per lane; relation route vs direct route differ at 0 coefficients (φ0, φ1); 0 differences against exact direct series on 0..2000 in all 8 rows × 2 lanes (`step0_gen_extra_log.txt`, `step0_check_log.txt`) |
| T2 (record) at 4M | PASS | 154 primes ℓ ≥ 7, ℓ ≤ 1999 with (5/ℓ) = −1; 308 of 308 (prime, pair) cases hold on every available term in both lanes; 128 of 128 evidence cases (≥ 8 terms and ≥ 6 nonzero) hold; the three controls hold at 0 of 128 each; first failing n: none at any prime (`t2_table_log.txt`, `t2_table.csv`) |
| D3 clause 1 (clock) | MET | ψ first fails at M = 581, 621, 749 for ℓ = 59, 61, 67 with ε = +, −, + and difference +1 in both lanes; f at ℓ = 61 fails at M = 621; opposite-sign controls fail at M = 1 (`d3_nodes_log.txt` A) |
| D3 clause 2 (new would-be-pair breaks) | MET | 44 new would-be pairs (nz ≥ 4, not among the register's 17); 20 break, 24 hold to the end of their window; differences at the 20 breaks: {−3: 3, −2: 3, −1: 3, 1: 4, 2: 3, 3: 4}; none above 3 in absolute value; lanes equal at 20 of 20 (`d3_nodes_log.txt` C) |
| D3 clause 3 (G2→G2 at ℓ = 251) | MET | K = 64 terms (n = 0..63); matched prefix 50, nz 16, breaks at n = 50 with difference +2, +2. It does not hold to n = 63, so it does not become a law |
| **D3** | **PASS** | all three clauses |
| **D4** | **PASS** | 54 new qualifying pairs at 27 new primes; 27 of 27 primes agree; 0 disagreeing pairs; chance 1/134,217,728; the register's own 14 pairs: 14 of 14 still agree |
| **D5** | **FAIL** | nz ≥ 3: 19 pure primes (11 same as L8, 8 opposite, 0 mixed); none of the 75 characters separates them; best agreement 15 of 19 (d = −88). nz ≥ 2: 41 pure primes, none separates, best 28 of 41 (d = −116) |
| P1 on primes not yet seen (my supplement R9) | PASS | 337 < ℓ ≤ 1999, K ≥ 4: population 1752 pairs, 766 same-function; nz ≥ 3: 96 matched, 81 same-function, exact tail 3.3678e-17 |
| Closure laws of the register, 4M window, all primes 5..1999 (control) | holds | A 608 of 608, B 308 of 308, C 226 of 226, G 465 of 465 (1607 of 1607); evidence subsets 247, 121, 99, 158 all hold |
| Reproduction of the register's published numbers at its own windows (control) | PASS after two readings were fixed | counts 1885 / 921 / 409, histograms, 6 tails, the 17 combinations, sign tables, 75-character scan [−104, 12, 21, 88], clock table ℓ = 5..53: all EQUAL (`repro_log.txt`; first run `repro_log_run1.txt` showed 4 DIFFERENT lines, §3) |

Status of the predictions written beforehand (`d3_prediction_file.txt`, section 5): P-a MET, P-b MET, P-c MET, P-d PASS, **P-e FAIL**, P-f PASS, P-g PASS.

Register edits that follow from these numbers (for the coordinator; each is stated with its source below):
1. D5 FAIL, the register's Fail column: "P4 closes as no character law; ℓ mod 7, the pair type and c are tried next." P4 closes: none of the 75 characters separates the 19 pure primes (nz ≥ 3) or the 41 (nz ≥ 2), and the next tests also fail (§7). The four characters that fitted the register's five primes (d = −104, 12, 21, 88) agree with the 14 new primes at 7, 7, 7, 8 (§7).
2. P2 (defect range): −3..+3, not −3..+2, at nz ≥ 2 (§5); at nz = 1 the f-type pairs reach ±4 (10 of 722 breaks).
3. P3 (sign at absent primes): holds at 27 new primes (D4) on the six pair types with target the 1-component; its κ = −1 clause has no pair to test on this window (§6); at an absent prime (s/ℓ) is +1 on every pair of the family, so D4 tests "reverse of L7"; F0→F0 pairs with nz = 2 follow ε5(ℓ)(−3/ℓ) instead (§8c).
4. D3 clause 2 needs an nz threshold for "new would-be pair" (§5; I used the register's P1 threshold, nz ≥ 4).
5. The register's tail digits are cut off, not rounded (§3).

## 2. What was run, in order, and by what cell

All number-producing work ran in `mcp__plugin_claude-science_code__submit` cells (fresh kernel, `previewTopK` 0; every cell description starts `postD3:`); the C job ran with `nice -n 10`, one process at a time. The compute record holds the cells with their descriptions; the run ids I have are listed here, in order:

1. step 0, `gen_extra.c`: run `run_r6g0982cgsy0h683bb18x2cddf`, 1132.3 s (the program's own clock 217,193 ms for lane 1 and 258,921 ms for lane 2; wall 383,860 and 748,392 ms; the machine is shared with other agents)
2. step 0 check, `d3_step0_check.py`: run `run_p6rf127e1a11d8w48cfb4br256`
3. T2 at 4M, `d3_t2.py`: run `run_933ajey8zym14mbaepnseyd6a8`
4. reproduction control, `d3_repro.py`: run 1 (log kept as `repro_log_run1.txt`) and run 2, `run_mf2xnmvx8em9v6md2cxn36xefx` (`repro_log.txt`)
5. nodes D3, D4, D5, the scan of primes 5..1999, the closure-law control and R9, `d3_nodes.py`: run `run_9ep1wyn95gveqh267ak9psmzba`
6. follow-ups after the D5 fail and beside D3/D4: `d3_followups.py`, `d3_followups2.py`, `d3_why_break.py`, `d3_defect_form.py`, `d3_scope.py` (logs `followups_log.txt`, `followups2_log.txt`, `why_break_log.txt`, `defect_form_log.txt`, `scope_log.txt`; run ids not kept)
7. while writing this report: `d3_post_checks.py`, run `run_3kfv769cvzp42dgpn085agy0pw` (log `post_checks_log.txt`): the κ = −1 pair-type profile of §6 and the four register characters on the D5 sets of §7. Before the last edit, a check of this report's fenced blocks against the saved logs found two lines that were not exact (a stray line in the step-0 block and a cut-off summary line in the clause-2 block); both are corrected. `d3_report_check.py` repeats that check on this file after the last edit and writes `report_blocks_check_log.txt`.

Order of events (Claude's choice, stricter than the brief's step order): the prediction file was written and hashed at 12:53:22 local (18:53:22 UTC) before any array value was read; the first read of the arrays by this agent was the pilot of `gen_extra` at 12:54:12 (file times: `d3_prediction_file.txt` 12:53:22.875, `pilot_2147145001_200000.bin` 12:54:12.050).

### Step 0 (verbatim lines of `step0_gen_extra_log.txt`; its five "done … ms" timing lines per lane are left out)
```
2147145001 rc 0 wall ms 383860
prime 2147145001 N 4000000: rows differing  relation vs direct phi0: 0, phi1: 0;  f direct vs Watson: 0;  psi direct vs theta4^2 identity: 0;  coefficients with theta4^2 - Q:f not divisible by 4: 0
prime 2147145001: 8 rows of 4000001 written, 217193 ms
2147024881 rc 0 wall ms 748392
prime 2147024881 N 4000000: rows differing  relation vs direct phi0: 0, phi1: 0;  f direct vs Watson: 0;  psi direct vs theta4^2 identity: 0;  coefficients with theta4^2 - Q:f not divisible by 4: 0
prime 2147024881: 8 rows of 4000001 written, 258921 ms
```
The two extra files are 128,000,032 bytes each (`stat` of `extra_2147145001_4000000.bin` and `extra_2147024881_4000000.bin`). From `step0_check_log.txt` (cell 2): `prime 2147145001  whole window 0..4000000: relation vs direct phi0 0, phi1 0; f direct vs Watson 0; psi direct vs theta4^2 route 0 coefficients differ` (same line for 2147024881); `control, one coefficient of the direct phi0 row raised by 1: 1 differ from the relation row` (both lanes); `TOTAL differences over all checks (controls excluded): 0`.

What was built (extra rows, scratch only, `/home/claude/agents/postD3/extra_{P}_4000000.bin`, 128,000,032 bytes each = 8 × 4,000,001 × 4):
row 0 Q:φ0 and row 1 Q:φ1 by the brief's relations φ0(−q) = 2F0 − χ0 and φ1(−q) = q(χ1 − 2F1) (divide by (q;q) with the pentagonal recurrence, add/subtract only; q → −q; multiply by (q;q)); rows 2, 3 the same two series straight from φ0(q) = Σ q^{n²}(−q;q²)_n and φ1(q) = Σ q^{(n+1)²}(−q;q²)_n; rows 4, 5 the third-order Q:f (Σ q^{n²}/(−q;q)_n²) and Q:ψ (Σ_{n≥1} q^{n²}/(q;q²)_n); rows 6, 7 the same two by closed forms.
**Not in the brief:** the generator has no order-3 rows at all, and D3 clause 1 needs Q:ψ and Q:f of order 3; I built them (Claude's choice; undo: ignore rows 4..7). The closed forms are checks, not inputs: Q:f = 1 + 4Σ_{m≥1}(−1)^m q^{m(3m+1)/2}/(1+q^m) (OEIS A000025, "G.f.", https://oeis.org/A000025, where Watson, "The final problem: an account of the mock theta functions", J. London Math. Soc. 11 (1936) 55–80, is a listed reference; I did not open Watson's paper) and my record's identity f(q) + 4ψ(−q) = θ4(q)²/(q;q)∞ (checked by the 0 differences above, not cited).
Two checks stand behind these rows: the exact Python-integer series on coefficients 0..2000 (all 8 rows, both lanes, 0 differ) and the agreement over the whole window of two computing routes (relation vs direct for φ; direct vs closed form for the order-3 pair), also 0 differences. Read the second one as code against code: the generator `gen_q_series.c` builds its χ rows from the relation (its header, line 3: "chi0, chi1 by the relation chi0 = 2 F0 - phi0(-q), chi1 = 2 F1 + phi1(-q)/q (checked against the direct series to 480,000 in both lanes)") using its own direct series of φ(−q), so my relation route returns that same series and the whole-window agreement tests my direct φ code against the generator's. The independent check of φ is the exact series on 0..2000.

## 3. Control: the register's published numbers reproduced at its windows

Run 1 (`repro_log_run1.txt`) showed 4 DIFFERENT lines; both were reading differences, not data differences:
1. Three of six published tails differ from mine in the fifth digit: exact values `nz >= 3 1.5360716e-3`, `nz >= 4 1.9476549e-5`, `nz >= 5 3.8694700e-3` (8 digits, printed by run 2); the register prints 1.5360e-3, 1.9476e-5, 3.8694e-3, i.e. the digits are cut off, not rounded (rounded: 1.5361e-3, 1.9477e-5, 3.8695e-3). A minor slip in a given file (display only); fixed in my copy by printing both.
2. F1→χ1 at ℓ = 29: the register has K = 571; my K was 1665. The register counts a pair on the shorter of its two series' windows (here χ, 480,000) applied to the source index. Adopted for the reproduction only; at 4M every series has the full window.
Run 2 (`repro_log.txt`) ends `ALL REPRODUCTION CHECKS EQUAL: True` (counts 1885 / 921 / 409; whole-window holds A 140, B 70 + 1 absent, C 54, G 102 + 1 absent (the register's own wording); histograms; all six tails with the digits cut off; the 17 combinations with signs, breaks, K, nz and differences; the sign tables for nz ≥ 2, 3, 4 of both orders; 14 of 14 for the unified order-5 form; the discriminants [−104, 12, 21, 88]; agreement [8, 8, 8, 9] on 13 primes; the clock table ℓ = 5..53).

## 4. T2 (record) at q^4,000,000 (verbatim result block, `t2_table_log.txt`)
```
primes l >= 7, l <= 1999 with (5/l) = -1: 154
control: the earlier log's lines for l = 7 .. 337 (q^1,400,000): reproduced by this script from the 4,000,000 arrays: 35 of 35 (terms, nonzero terms and holds)
   window q^1.4M, l <= 337        : cases (prime, pair) 70; hold on every available term in both lanes 70; with at least 8 terms and 6 nonzero (evidence) 70, of which hold 70; failures none
   window q^  4M, l <= 337        : cases (prime, pair) 70; hold on every available term in both lanes 70; with at least 8 terms and 6 nonzero (evidence) 70, of which hold 70; failures none
   window q^1.4M, 337 < l <= 1999 : cases (prime, pair) 238; hold on every available term in both lanes 238; with at least 8 terms and 6 nonzero (evidence) 13, of which hold 13; failures none
   window q^  4M, 337 < l <= 1999 : cases (prime, pair) 238; hold on every available term in both lanes 238; with at least 8 terms and 6 nonzero (evidence) 58, of which hold 58; failures none
   window q^1.4M, all l <= 1999   : cases (prime, pair) 308; hold on every available term in both lanes 308; with at least 8 terms and 6 nonzero (evidence) 83, of which hold 83; failures none
   window q^  4M, all l <= 1999   : cases (prime, pair) 308; hold on every available term in both lanes 308; with at least 8 terms and 6 nonzero (evidence) 128, of which hold 128; failures none
   controls on the evidence cases at q^4M (other sign; constant left on the target; both): cases that hold other sign 0 of 128; constant left on 0 of 128; both 0 of 128
   largest prime with at least 8 terms: 743; largest prime with a hold on at least 6 nonzero terms: 743
```
The per-prime table (first failing n per prime, K, nz) is `t2_table.csv`; no prime has a failing n. MEASURED.

## 5. D3 (verbatim, `d3_nodes_log.txt`)

Clause 1, the clock (K = ⌊4,000,000/ℓ²⌋ + 1 terms; the full table ℓ = 5..337 is `order3_clock_4M.csv`):
```
   psi at l = 59: eps +1 (registered +1), first failure M = 581 (registered 581), l^2 M = 2,022,461, difference 1, 1 (registered +1): AS REGISTERED
   psi at l = 61: eps -1 (registered -1), first failure M = 621 (registered 621), l^2 M = 2,310,741, difference 1, 1 (registered +1): AS REGISTERED
   psi at l = 67: eps +1 (registered +1), first failure M = 749 (registered 749), l^2 M = 3,362,261, difference 1, 1 (registered +1): AS REGISTERED
   f at l = 61 (1 mod 4): first failure M = 621 (registered 621), difference 4, 4: AS REGISTERED
   (T3, scored separately) f at l = 59 (3 mod 4): first failure M = 2 (T3: 2), difference 8, 8
   (T3, scored separately) f at l = 67 (3 mod 4): first failure M = 2 (T3: 2), difference 8, 8
   psi at the 14 clock primes 5 .. 53 and the three new ones: every first failure equals M0 = (l^2 + 5)/6 except l = 5 (T2 of the register: off by one there): [(5, 6, 5)]
   primes 71 .. 337 at which the psi relation holds on every available term (no failure inside the window): 49 of 49; first failures at l >= 71: []
   f relation at l = 1 mod 4, 59 <= l <= 337: holds on every available term at 24 of 25 primes
   control, l = 59: the relation with the opposite sign (-) first fails at M = 1 (difference 2, 2); it must fail well before M = 581
   control, l = 61: the relation with the opposite sign (+) first fails at M = 1 (difference -2, -2); it must fail well before M = 621
   control, l = 67: the relation with the opposite sign (-) first fails at M = 1 (difference 2, 2); it must fail well before M = 749
   CLAUSE 1 (clock): MET
```
Clause 2 (all 44 new would-be pairs as printed; "K" = terms in the window, "prefix" = matched run):
```
    359 f1->f1  A  K=31     prefix=31     nz=16   sign +  no break  difference none (holds on all 31 terms)   [new]
    359 ψ1->ψ1  A  K=31     prefix=31     nz=16   sign +  no break  difference none (holds on all 31 terms)   [new]
    373 G2->G1  G  K=28     prefix=23     nz=9    sign +  break n = 23  difference +2, +2   [new]
    389 χ1->χ1  B  K=26     prefix=4      nz=4    sign +  break n = 4  difference +3, +3   [new]
    389 φ1->φ1  C  K=26     prefix=4      nz=4    sign -  break n = 4  difference -1, -1   [new]
    397 f0->f1  A  K=26     prefix=11     nz=7    sign -  break n = 11  difference -2, -2   [new]
    397 ψ0->ψ1  A  K=26     prefix=11     nz=7    sign -  break n = 11  difference +1, +1   [new]
    401 F1->F1  B  K=25     prefix=11     nz=6    sign -  break n = 11  difference +1, +1   [new]
    401 G2->G1  G  K=24     prefix=9      nz=4    sign +  break n = 9  difference -2, -2   [new]
    401 χ1->χ1  B  K=25     prefix=11     nz=10   sign -  break n = 11  difference +3, +3   [new]
    421 φ1->φ1  C  K=22     prefix=4      nz=4    sign +  break n = 4  difference +1, +1   [new]
    431 f1->f1  A  K=22     prefix=11     nz=7    sign -  break n = 11  difference -2, -2   [new]
    431 ψ1->ψ1  A  K=22     prefix=11     nz=7    sign -  break n = 11  difference +1, +1   [new]
    439 G0->G2  G  K=21     prefix=11     nz=5    sign -  break n = 11  difference +2, +2   [new]
    479 F1->F1  B  K=17     prefix=11     nz=6    sign +  break n = 11  difference -1, -1   [new]
    479 χ1->χ1  B  K=17     prefix=11     nz=10   sign +  break n = 11  difference -3, -3   [new]
    491 χ1->χ1  B  K=16     prefix=6      nz=6    sign -  break n = 6  difference -3, -3   [new]
    509 χ1->χ1  B  K=15     prefix=4      nz=4    sign +  break n = 4  difference +3, +3   [new]
    523 G1->G0  G  K=15     prefix=14     nz=5    sign +  break n = 14  difference +2, +2   [new]
    523 G2->G1  G  K=14     prefix=14     nz=6    sign -  no break  difference none (holds on all 14 terms)   [new]
    541 G0->G2  G  K=14     prefix=14     nz=6    sign +  no break  difference none (holds on all 14 terms)   [new]
    557 G0->G1  G  K=13     prefix=13     nz=6    sign -  no break  difference none (holds on all 13 terms)   [new]
    557 G2->G0  G  K=13     prefix=13     nz=5    sign -  no break  difference none (holds on all 13 terms)   [new]
    563 G1->G2  G  K=13     prefix=13     nz=6    sign +  no break  difference none (holds on all 13 terms)   [new]
    631 f1->f1  A  K=10     prefix=10     nz=7    sign -  no break  difference none (holds on all 10 terms)   [new]
    631 ψ1->ψ1  A  K=10     prefix=10     nz=6    sign -  no break  difference none (holds on all 10 terms)   [new]
    641 G0->G1  G  K=9      prefix=9      nz=4    sign -  no break  difference none (holds on all 9 terms)   [new]
    647 G0->G1  G  K=9      prefix=9      nz=4    sign +  no break  difference none (holds on all 9 terms)   [new]
    647 G1->G2  G  K=10     prefix=10     nz=4    sign -  no break  difference none (holds on all 10 terms)   [new]
    647 G2->G0  G  K=10     prefix=10     nz=5    sign +  no break  difference none (holds on all 10 terms)   [new]
    709 φ1->φ1  C  K=8      prefix=4      nz=4    sign -  break n = 4  difference -1, -1   [new]
    719 F1->F1  B  K=8      prefix=8      nz=5    sign +  no break  difference none (holds on all 8 terms)   [new]
    719 χ1->χ1  B  K=8      prefix=8      nz=8    sign +  no break  difference none (holds on all 8 terms)   [new]
    719 f1->f1  A  K=8      prefix=8      nz=6    sign +  no break  difference none (holds on all 8 terms)   [new]
    719 φ1->φ1  C  K=8      prefix=8      nz=7    sign +  no break  difference none (holds on all 8 terms)   [new]
    719 ψ1->ψ1  A  K=8      prefix=8      nz=5    sign +  no break  difference none (holds on all 8 terms)   [new]
    809 χ1->χ1  B  K=6      prefix=4      nz=4    sign +  break n = 4  difference +3, +3   [new]
    821 χ1->χ1  B  K=6      prefix=4      nz=4    sign -  break n = 4  difference -3, -3   [new]
    877 f0->f1  A  K=5      prefix=5      nz=4    sign -  no break  difference none (holds on all 5 terms)   [new]
    877 ψ0->ψ1  A  K=5      prefix=5      nz=4    sign -  no break  difference none (holds on all 5 terms)   [new]
    941 χ1->χ1  B  K=4      prefix=4      nz=4    sign -  no break  difference none (holds on all 4 terms)   [new]
    971 χ1->χ1  B  K=4      prefix=4      nz=4    sign -  no break  difference none (holds on all 4 terms)   [new]
   1019 χ1->χ1  B  K=4      prefix=4      nz=4    sign +  no break  difference none (holds on all 4 terms)   [new]
   1019 φ1->φ1  C  K=4      prefix=4      nz=4    sign -  no break  difference none (holds on all 4 terms)   [new]
   new would-be pairs: 44; with a break: 20; without a break in their window: 24 [(359, 'f1', 'f1', 31), (359, 'psi1', 'psi1', 31), (523, 'G2', 'G1', 14), (541, 'G0', 'G2', 14), (557, 'G0', 'G1', 13), (557, 'G2', 'G0', 13), (563, 'G1', 'G2', 13), (631, 'f1', 'f1', 10), (631, 'psi1', 'psi1', 10), (641, 'G0', 'G1', 9), (647, 'G0', 'G1', 9), (647, 'G1', 'G2', 10), (647, 'G2', 'G0', 10), (719, 'F1', 'F1', 8), (719, 'chi1', 'chi1', 8), (719, 'f1', 'f1', 8), (719, 'phi1', 'phi1', 8), (719, 'psi1', 'psi1', 8), (877, 'f0', 'f1', 5), (877, 'psi0', 'psi1', 5), (941, 'chi1', 'chi1', 4), (971, 'chi1', 'chi1', 4), (1019, 'chi1', 'chi1', 4), (1019, 'phi1', 'phi1', 4)]
   differences at the new breaks (lane 1): {-3: 3, -2: 3, -1: 3, 1: 4, 2: 3, 3: 4}; |difference| > 3 in either lane: []; lanes differ: []
   CLAUSE 2 (defect range of new would-be-pair breaks, |difference| <= 3 in both lanes): MET  [20 new breaks tested]
   all same-function absent-prime breaks with at least 4 nonzero terms, old and new (P2 on the 4M window): difference range
   36 breaks; difference counts {-3: 6, -2: 7, -1: 5, 1: 6, 2: 7, 3: 5}; lanes equal at 36 of 36
```
Clause 3:
```
   l = 251 G2->G2: r = 20250, t = 0, K = 64 terms (n = 0 .. 63), matched prefix 50, sign +, nonzero terms in the prefix 16; breaks at n = 50 with difference +2, +2: MET
   l = 179 χ1->χ1: r = 20292, t = 0, K = 125 terms (n = 0 .. 124), matched prefix 21, sign +, nonzero terms in the prefix 18; breaks at n = 21 with difference +3, +3: MET
   CLAUSE 3 (G2->G2 at 251): MET
   D3 as a whole (all three clauses): PASS   [clause 1 True, clause 2 True, clause 3 True]
```
Two things to read with this PASS (both MEASURED):
- The register's P2 states the observed range −3..+2. On this window the signed range is −3..+3: +3 occurs at four new χ1→χ1 breaks (ℓ = 389, 401, 509, 809). It is inside D3's stated bound |difference| ≤ 3, which is met; the P2 sentence should read −3..+3. The register's Fail column ("the defect range (P2) widens") would need |difference| ≥ 4.
- "New would-be pair" has no stated nz threshold in D3. I used P1's (nz ≥ 4, Claude's reading c1 in the prediction file). Over the same-function absent-prime breaks (`scope_log.txt`): nz ≥ 4: 36 breaks, signed range −3..3; nz ≥ 3: 63 breaks, −3..3; nz ≥ 2: 109 breaks, −3..3; nz ≥ 1: 722 breaks, −4..4, with 10 breaks of |difference| 4, all f0→f0 or f1→f0 with nz = 1 and break n = 2 (ℓ = 41, 53, 79, 191, 317, 547, 599, 613, 797, 1187). Lanes are equal at all 722. Under a reading with nz ≥ 1 clause 2 would be MISSED by those 10; under every reading with nz ≥ 2 it is MET.

## 6. D4 (verbatim, `d3_nodes_log.txt` D; the 54 pair lines are in the log and in `d3_d4_d5_pairs_4M.csv`)
```
   new pairs 54; at 27 primes; new primes (outside [71, 151, 157, 179, 191, 251, 311]): 27 [359, 373, 389, 397, 401, 431, 479, 491, 509, 631, 677, 719, 751, 773, 809, 821, 877, 919, 941, 971, 991, 997, 1013, 1019, 1093, 1109, 1151]; new primes all agreeing: 27; disagreeing pairs: none
   the register's own 14 order-5 pairs re-scanned on the 4M window: nz >= 3 still at 14; agree with the P3 form at 14 of 14
   chance that 27 new primes all agree under a fair coin: 1/134217728
   D4: PASS  (27 new primes, 27 agreeing, 0 disagreeing pairs; pass needs at least 6 new primes all agreeing)
```
What D4 does and does not test (MEASURED, `scope_log.txt`):
- At an absent prime (s/ℓ) = +1 for every pair (family A: s = 10, 592 pairs; family B: s = 5, 584 pairs). The tested form is therefore "the observed sign is the reverse of L7's κ·ε5(ℓ)"; the factor (s/ℓ) is never −1 inside D4's population.
- The register's 14 and the 54 new pairs have the same six pair types: F1→F1, χ1→χ1, f0→f1, f1→f1, ψ0→ψ1, ψ1→ψ1 (new counts 11, 13, 8, 7, 8, 7). The κ = −1 types f1→f0 and ψ1→ψ0 appear in neither set: of the 156 such pairs at absent primes (78 of each type) none has nz ≥ 2 (nz histogram {0: 92, 1: 64}; matched prefix at most 2 terms, histogram {0: 62, 1: 83, 2: 11}; 7 of them hold on their whole window, which has at most 2 terms; the 66 with K ≥ 8 have nz 0 (41) or 1 (25); `post_checks_log.txt` (1) and `scope_log.txt` (2)). The κ clause of P3 has no support or contradiction at nz ≥ 2; at nz = 1 the form with κ = −1 agrees at 17 of 64 and its negative at 47 of 64 (one term each, weak).
- Pair types that reach nz ≥ 2 and follow the form: F1→F1 15/15 (nz ≥ 3), 2/2 (nz = 2); χ1→χ1 17/17, 2/2; f0→f1 9/9, 5/5; f1→f1 9/9, 5/5; ψ0→ψ1 9/9, 1/1; ψ1→ψ1 9/9, 2/2. F0→F0 reaches nz = 2 (42 pairs) and does not follow it: 24 of 42 agree (§8).
- Family C (not part of D4): the 9 same-function C pairs with nz ≥ 3 are all φ1→φ1 (§8).

## 7. D5 (verbatim, `d3_nodes_log.txt` E) and the next tests the register names
```
   nz >= 3: 19 primes; same as L8 at 11 [19, 53, 199, 373, 401, 523, 557, 641, 647, 719, 877]; opposite at 8 [109, 251, 439, 541, 563, 691, 757, 809]; mixed []
   nz >= 3: discriminants of the 75 that separate the 19 pure primes exactly: none; chance of at least one by a fair coin among 75: 2.861e-4 (75 x 2/2^19)
   nz >= 3: best three characters by agreement over the pure primes: [(-88, 15), (61, 14), (29, 14)] of 19
   nz >= 2: 41 primes; same as L8 at 22 [19, 47, 53, 193, 199, 311, 373, 401, 523, 557, 641, 647, 709, 719, 821, 859, 877, 953, 1033, 1063, 1091, 1123]; opposite at 19 [37, 59, 103, 109, 227, 251, 281, 389, 439, 449, 541, 563, 653, 691, 757, 809, 811, 983, 1009]; mixed []
   nz >= 2: discriminants of the 75 that separate the 41 pure primes exactly: none; chance of at least one by a fair coin among 75: 6.821e-11 (75 x 2/2^41)
   nz >= 2: best three characters by agreement over the pure primes: [(-116, 28), (-55, 27), (85, 26)] of 41
   D5 (set with at least 3 nonzero terms): FAIL   (19 pure primes, 0 separating discriminants [], mixed primes []; pass needs one character separating at least 12 primes exactly)
   D5 under reading a of rule c6 (FAIL only when the set holds no mixed prime): FAIL
```
What the register's Fail column names: "P4 closes as no character law, and ℓ mod 7, the pair type and c are tried next." The next tests were run (`d3_followups.py`, `followups_log.txt`, `followups_classes.csv`). Claim: the verdict (same as L8 / opposite) is a function of ℓ mod 7, of c = min(ℓ mod 7, 7 − ℓ mod 7), or of the pair type. Test: group the pairs by the feature; the feature separates when no class holds both verdicts. Result (nz ≥ 3: 32 pairs at 19 primes, same 20, opposite 12; nz ≥ 2: 64 pairs at 41 primes, same 39, opposite 25; the block shows the nz ≥ 3 class tables, the nz ≥ 2 ones are lines 16–24 of `followups_log.txt` and have mixed classes at ℓ mod 7 (6 of 6), c (3 of 3) and pair type (5 of 9)):
```
      l mod 7                           : 6 classes, mixed classes 4: 1: same 0 opp 2 (1 primes); 2: same 4 opp 2 (4 primes); 3: same 4 opp 2 (3 primes); 4: same 7 opp 2 (5 primes); 5: same 5 opp 2 (5 primes); 6: same 0 opp 2 (1 primes)
      c = min(l mod 7, 7 - l mod 7)     : 3 classes, mixed classes 2: 1: same 0 opp 4 (2 primes); 2: same 9 opp 4 (9 primes); 3: same 11 opp 4 (8 primes)
      pair type (source->target)        : 8 classes, mixed classes 4: G0->G1: same 5 opp 1 (6 primes); G0->G2: same 2 opp 3 (5 primes); G1->G0: same 1 opp 0 (1 primes); G1->G1: same 0 opp 2 (2 primes); G1->G2: same 3 opp 3 (6 primes); G2->G0: same 3 opp 0 (3 primes); G2->G1: same 6 opp 1 (7 primes); G2->G2: same 0 opp 2 (2 primes)
   nz >= 3: features that separate (no mixed class): none
   nz >= 2: features that separate (no mixed class): none
   NEXT 1 status: FAIL: none of l mod 7, c, pair type separates the verdict
```
(Also tried beyond the register's list, nz ≥ 3 and nz ≥ 2: ℓ mod 3, 4, 8, 28, c with pair type — none separates; `followups_log.txt` lines 10–14 and 20–24.) The pure classes at nz ≥ 3 hold one to three primes each. The one observation that grows with the threshold is the identity pairs (source = target, c = 1; G1→G1 and G2→G2 at nz ≥ 3): opposite to L8 at 4 of 4 (primes 251, 757) at nz ≥ 3, 9 of 14 at nz ≥ 2 and 29 of 100 at nz ≥ 1 (`followups_log.txt` lines 27–29), so it is not a law.

How the four discriminants that separated the register's own order-7 primes fare (`post_checks_log.txt` (2); my recomputation reproduces the best-three lists of the run above, equal: True):
```
      register character d = -104: agreement over the 19 pure primes: 12
      register character d =   12: agreement over the 19 pure primes: 12
      register character d =   21: agreement over the 19 pure primes: 12
      register character d =   88: agreement over the 19 pure primes: 11
      register character d = -104: agreement over the 41 pure primes: 22
      register character d =   12: agreement over the 41 pure primes: 22
      register character d =   21: agreement over the 41 pure primes: 22
      register character d =   88: agreement over the 41 pure primes: 21
   nz >= 3 primes beyond the register's five: same 8 [373, 401, 523, 557, 641, 647, 719, 877]; opposite 6 [439, 541, 563, 691, 757, 809]
      d = -104 on those 14 new primes: agreement (best orientation) 7
      d =   12 on those 14 new primes: agreement (best orientation) 7
      d =   21 on those 14 new primes: agreement (best orientation) 7
      d =   88 on those 14 new primes: agreement (best orientation) 8
```
All four separate the register's five nz ≥ 3 primes (symbol −1 at 19, 53, 199 and +1 at 109, 251: `separates them: True` for each) and agree with the 14 new primes at 7, 7, 7 and 8, which is the coin-toss level. Claude's reading (ARITHMETIC): with 75 characters and 5 primes the expected number of exactly separating characters under fair coins is 75·2/2^5 = 75/16, and the register found four.

Also, with the sign read from one or more nonzero terms (nz ≥ 1, one pair per prime and type, `followups2_log.txt` NEXT 5): none of the nine order-7 pair types has an exact fit among 300 candidates ν·ε7^a·(d/ℓ); best fits 33/39, 36/43, 24/31, 37/43, 33/39, 22/30, 36/43, 37/43, 17/22 (G0→G0, G0→G1, G0→G2, G1→G0, G1→G1, G1→G2, G2→G0, G2→G1, G2→G2).
**What to change (register):** P4 becomes "no character law among the 75 at 19 primes (nz ≥ 3), none among ℓ mod 7, c, pair type; the L8 sign holds at 11 of 19 and is reversed at 8 of 19". D5 closes as FAIL; the order-7 sign is open. Proposed next test nodes (PENDING, not run): D5-N2 sign as a function of the pair together with (ℓ mod 28, ℓ mod 3) jointly on a longer window; D5-N3 (SPECULATIVE, Claude's; no source behind it) claim: the order-7 verdict is a function of an invariant of ℓ that is not a quadratic character, for example a cubic-residue-type symbol of ℓ; test: scan such invariants against the 19 (and 41) verdicts; pass: exact separation of ≥ 12 primes; fail: none.

## 8. Observed beside the nodes (Claude's, post hoc; sizes marked)

(a) **First-term sign laws by pair type** (OBSERVED; `followups2_log.txt` NEXT 5; chance by fair coins for some one of 300 candidates ν·ε^a·(d/ℓ), 75 fundamental discriminants |d| ≤ 120). At absent primes the sign of the pairs with nz ≥ 1 (one pair per prime and type) fits exactly: F0→F0 101 of 101 (ε5(ℓ)(−3/ℓ), chance 1.183e-28); χ0→χ0 24 of 24 (−ε5(ℓ)(−3/ℓ), 1.788e-5); χ1→χ1 41 of 41 (−ε5(ℓ), 1.364e-10); f0→f1 29/29 and ψ0→ψ1 29/29 (−ε5(ℓ), 5.588e-7); f1→f1 28/28 and ψ1→ψ1 28/28 (−ε5(ℓ), 1.118e-6); φ1→φ1 80 of 80 (printed best: d = 40, ν = −1, chance 2.482e-22; a second printed fit, d = 8 with ε5, ν = −1, agrees at 80 too, which needs (5/ℓ) = +1 at all 80 primes, so on these pairs the form is −ε5(ℓ)(2/ℓ), the one `followups_log.txt` NEXT 2 tests); φ1→φ0 41 of 41 (printed best: d = 60, ν = −1, and d = 40 with ε5, ν = +1, both at 41; NEXT 2 reads the same 41 pairs as −ε5(ℓ)(2/ℓ); chance 1.364e-10). No exact fit: F1→F1 (56 of 67), f0→f0 (43 of 59), f1→f0 (47 of 63), φ0→φ0 (30 of 43), and all nine order-7 types. The "next best" form that NEXT 5 prints beside each best one is a second character that agrees with it on the pairs of that type.
(b) **φ1→φ1 and φ1→φ0 at C-absent primes** (OBSERVED): sign −ε5(ℓ)(2/ℓ) on 80 of 80 and 41 of 41 pairs. The candidate was formed after the nz ≥ 3 signs (9 of 9) were printed, so those 9 carry little weight: `followups_log.txt` prints the chance that some one of 150 candidates (75 characters × 2 signs) fits 9 of 9 as 2.930e-1. It is the sign factor of the register's own C laws. Not in its formation: 1 pair with nz = 2 and 70 with nz = 1 for φ1→φ1, all agree; for φ1→φ0 that file's candidate is +ε5(ℓ)(2/ℓ) (the negative of the φ1→φ1 form) and 0 of the 41 pairs (nz = 1) agree, i.e. all 41 have −ε5(ℓ)(2/ℓ). (φ0→φ0 at nz = 1 agrees with −ε5(ℓ)(2/ℓ) at 13 of 43.) Test node N-C below.
(c) **P3 scope** (MEASURED): F0→F0 pairs with nz = 2 follow ε5(ℓ)(−3/ℓ), not −ε5(ℓ): 24 of 42 agree with the P3 form (the disagreeing primes that `followups2_log.txt` prints, 19, 31, 109, 229, 271, 439, 541, 631, 739, 859, 1009, 1171, are all ≡ 1 mod 3, as the exact fit ε5(ℓ)(−3/ℓ) of NEXT 5 implies). Among the A and B types the six of §6 (target is the 1-component) are the only ones that reach nz ≥ 3 (`scope_log.txt` (4): the other six A/B types have 0 pairs at nz ≥ 3).
(d) **Size of the difference at a break by function** (OBSERVED, nz ≥ 4, 36 breaks, lanes equal 36 of 36): one |difference| per function: f 2 (3 breaks), ψ 1 (3), F 1 (3), χ 3 (11), φ 1 (5), G 2 (11) (`followups_log.txt` NEXT 3). Over nz ≥ 1 (722 breaks) the values are f {2, 4}, ψ {1}, F {1, 2}, χ {1, 2, 3}, φ {1, 2}, G {2}. At nz ≥ 4 the value 3 belongs to χ alone (11 of the 11 χ breaks), so P2's range −3..+2 becomes −3..+3 there.
(e) **Why the break is where it is** (explorations; Claude's H3 is REJECTED_BY_GATE as stated). Claude's H3: the source value v at the break equals e − c·sgn(e), where e = sign·Q:G(n*+t) is the expected value and c the function's |difference| of (d). It fails at 11 of the 36 breaks with nz ≥ 4 (`defect_form_log.txt`, last line). Read off its table: H3 holds at the 3 F breaks and the 11 χ breaks and fails at nine breaks with e = 0 (G 3, f 2, φ 4; v = ±c), at one G break (ℓ = 523: e = 2, v = 4) and at one ψ break (ℓ = 157: e = −1, v = −2). Claude's H2: "the first failing n is where the Jacobi symbol (M/ℓ) of the target norm index M = 30(n+t)+19 changes" is not supported: at n* = 4 (M = 139) the symbol is −1 at ℓ = 191 and +1 at ℓ = 311 (`why_break_log.txt`, H2 lines). The first failing n over all 722 breaks with nz ≥ 1 takes, for f, ψ, F, χ, φ together, the values {1, 2, 4, 6, 11, 21} and for G {1, 2, 3, 4, 5, 6, 9, 11, 12, 14, 16, 17, 23, 50, 54} (`followups_log.txt` NEXT 3); at nz ≥ 4 they are {4, 6, 11, 21} and {9, 11, 12, 14, 16, 17, 23, 50, 54}. Open.

## 9. Friction as tests (node, claim, test, pass, fail, status)

| node | claim | test | pass | fail | status |
|---|---|---|---|---|---|
| N-D5a (register Fail column) | the verdict is a function of ℓ mod 7, c or the pair type | class tables, nz ≥ 3 and ≥ 2 | a feature with no mixed class | none | **FAIL** |
| N-D5b | an order-7 pair type has an exact sign law ν·ε7^a·(d/ℓ) at nz ≥ 1 | 300 candidates per type, 9 types | an exact fit on a type with ≥ 12 pairs | none | **FAIL** (best 36/43) |
| N-D5c | D5-N2 / D5-N3 of §7 | not run | exact separation of ≥ 12 primes | none | PENDING |
| N-P3scope | P3's form holds for every same-function pair type that reaches nz ≥ 2 | §6 by type | all agree | any disagree | **FAIL** for F0→F0 (24/42), PASS for six types |
| N-κ | P3's κ = −1 clause (f1→f0, ψ1→ψ0) | pairs of those types with nz ≥ 2 | all agree | any disagree | **BLOCKED**: 0 of the 156 pairs reach nz = 2 at ℓ ≤ 1999 on this window (matched prefix at most 2 terms, `post_checks_log.txt` (1)); what would unblock it is a pair of these types with at least 2 nonzero matched terms, which this array does not contain: the 66 pairs with K ≥ 8 have nz 0 or 1 |
| N-P2pop | |difference| ≤ 3 at every would-be-pair break | thresholds nz ≥ 1..4 | max ≤ 3 | max ≥ 4 | PASS for nz ≥ 2; 10 breaks of 4 at nz = 1 |
| N-C | φ1→φ1 at C-absent primes has sign −ε5(ℓ)(2/ℓ) | the next array (N > 4,000,000) and further primes | all agree | any disagree | PENDING (80 of 80 so far, post hoc) |
| N-defect | |difference| at a break depends on the function only (f 2, ψ 1, F 1, χ 3, φ 1, G 2 at nz ≥ 4) | every break of the next array | all equal their value | any other | PENDING (36 of 36 so far, post hoc) |
| N-H3 | difference = −c·sgn(expected) | 36 breaks | all | any | **FAIL** (11 of 36 fail) |
| N-first-term | the first-term laws of §8(a) | next array / more primes | all agree | any disagree | PENDING |
| N-label | "T2" names one test | read both documents | one meaning | two | resolved by the brief (record's T2); D3 clause 1 is the register's T2 |
| N-order3 | the generator holds order-3 rows | look in `gen_q_series.c` | rows present | absent | **FAIL**: absent; built here (§2) |
| N-window | a pair counts on the shorter of its two series' windows | reproduce K = 571 for F1→χ1 at ℓ = 29 | equal | differ | PASS (adopted for the reproduction only) |
| N-round1-3 | the hashes of rounds 1–3 re-check | the zip `Preregistered predictions rounds 1 to 3.zip` | equal | differ | **BLOCKED**: the zip is not in `/home/claude/agents/_shared/uploads_named/` (23 entries, none is it; its one zip is `cram_prime_lane_handoff_bundle.zip`) nor in `/mnt/user-data/uploads/`; a search of `/home/claude` and `/mnt/user-data` (depth 4) for `*redicted*`, `prereg*` and `*.zip` found only other agents' files (`casebookT/prereg.txt`, `venus_prereg_t3_t4.txt`, `whiteFront/PREREG.md`, `ramanujan_cram_harness.zip`, one zip in `agents/ramA/src`); unblock: put the zip (prereg_outofsample.txt, prereg2_, prereg3_, prereg4_ files) in `uploads_named/` |

## 10. Claude's choices (undo)
- Prediction file before step 0 and before T2 (stricter than the brief). Undo: none needed.
- Readings c1–c8 of the prediction file (hashed): new would-be pair = nz ≥ 4 not among the 17; D4 new = nz ≥ 3 not among the 24, A and B only; D4/D5 scored per prime; D5 mixed primes excluded from the scan; difference scored in both lanes. Undo: `scan_pairs_4M.csv` keeps every pair, any threshold can be read from it.
- D5 FAIL reading b (fail when ≥ 12 pure primes and none separates); reading a gives FAIL too (no mixed prime), so the readings agree.
- Order-3 rows built (§2). Extra tests of §7–§8 were my additions; none changes a verdict.
- Python cells were not niced (each ≤ 5 s); the C job was (`nice -n 10`).

## 11. Minor slips in given files and rule notes
- Register's tails: last digit cut off, not rounded (3 of 6 differ) — §3. Display only.
- The brief mentions Q:φ0/φ1 only; the order-3 series are also missing (§2).
- Rules kept: no floating point on any result path (exact integers and Fractions; Jacobi symbols by reciprocity; no Fermat inverse, no Euler criterion, no Garner / mixed radix); the system is CRAM, residue lanes; no novelty checks; doubts written as test nodes (§9).

## 12. BLOCKED
Only N-round1-3 (zip missing; searched in `uploads_named/` (23 entries) and under `/home/claude/results/`, not found) and N-κ (no pair of the κ = −1 types reaches nz = 2 at ℓ ≤ 1999 on 4,000,000 terms).

## 13. Items for the main session to consider saving (from this run)
- D3 PASS, D4 PASS, D5 FAIL, T2 (record) PASS at q^4,000,000; prediction hash `2fa2aab2…1ccf`.
- Extra rows (Q:φ0, Q:φ1, order-3 Q:f, Q:ψ) to q^4,000,000 in both lanes exist at `/home/claude/agents/postD3/extra_{2147145001,2147024881}_4000000.bin` (8 × 4,000,001 u32 each) with `gen_extra.c`; the generator itself has no order-3 rows.
- P3 holds on the six target-1 pair types; the κ clause is untested; F0→F0 and the other target-0 identity pairs follow other exact first-term laws (§8a).
