# MANIFEST: squareFiles

Folder `/home/claude/results/squareFiles/`. One line per deliverable: kind, name, size in bytes, what it is. Every file is below 2 MB; names use letters, digits, spaces and `. _ -` only. Single process, `nice -n 10`, exact integers; the only floating point is the labelled judge (baseline, arbitrary-precision float) and wall-clock timings.

| kind | file | bytes | what it is |
|---|---|---|---|
| report | `REPORT.md` | 53,678 | The report: the four words in plain language, results first (pair file, ladder file, the two together, first differing item), test-node table, BLOCKED table with what unblocks each, definitions the casebook leaves open, friction, exact outputs pasted by program (section 7), rerun commands. |
| report | `MANIFEST.md` | 7,535 | This list. |
| source | `sq_baseline_samples.py` | 6,085 | Python: outside judge, Hardy-Ramanujan-Rademacher p(n) through sympy partition, labelled baseline (arbitrary-precision float); pair sample, base-527 points, rung 3, calibration (T03, T07, T15). |
| source | `sq_boundary_check.py` | 1,592 | Python: inclusive against exclusive bound n2 <= N; sha256 of the shared and uploads_named copies of the inputs. |
| source | `sq_complete_law.py` | 6,093 | Python: the third term of B-34 on single-prime relations and on the pairs V3 leaves out (T13). |
| source | `sq_csv_checks.py` | 9,054 | Python: internal consistency checks of both CSV files (T14). |
| source | `sq_ladder.py` | 14,587 | Python: the 14 ladder rows, both stepping orders, the base-527 sub-ladder, the extension rungs, the bad-prime tables (T05-T08, T11). |
| source | `sq_pairs.c` | 9,647 | C: enumerates every pair (law-class address A, multiplier m), computes the multiplier by two routes (divisor-sum form, one-prime recurrence), compares with the p(n) table, counts zero multipliers; categories C0, C1, C2; a counting-only mode needs no table. |
| source | `sq_pairs_driver.py` | 10,804 | Python: the four rows of the pairs file, the prime-m zero rule (T10), the negative controls (T12), the counting extension to N = 3x10^9 and 3x10^10 (T09, T19). |
| source | `sq_ptable.c` | 2,117 | C: own generator of p(n) mod M for any M (Euler pentagonal recurrence, exact integers); writes a uint16 table. |
| source | `sq_report_facts.py` | 3,852 | Python: the three readings of "pair" at N = 3,000,000, the first differing item, sha256 of the inputs, the floating-point scan, the inventory. |
| source | `sq_test_nodes.py` | 18,933 | Python: the 19 test nodes T01-T19; mode pre registers, mode post evaluates them from the saved output files. |
| data | `baseline_mini_ladder.csv` | 1,226 | Judge points on the base-527 ladder (T07) with law and judge on lanes 5, 7, 13 and sister 455. (24 data rows) |
| data | `baseline_pair_samples.csv` | 18,792 | Judge sample (T03): pairs beyond the tables with the judge value of p(n2) mod l (baseline, arbitrary-precision float) beside the law prediction. (384 data rows) |
| data | `complete_law_summary.csv` | 413 | Third term (T13): checks, checks with q^2 dividing A, mismatches of the full form, mismatches without the third term. (6 data rows) |
| data | `ladder_extension_rungs.csv` | 657 | Rungs beyond the file: 30,000 good primes, all good primes below 2,000,000, all primes below 2,000,000. (3 data rows) |
| data | `ladder_recomputed_vs_csv.csv` | 3,018 | The 14 ladder rows: file row beside my recomputed row (digits, multipliers, readings on lanes 5, 7, 13, sister 455, both orders, direct reading, sister reduced mod 5, 7, 13); two lines per rung. (28 data rows) |
| data | `pairs_by_m_first64.csv` | 6,164 | Per multiplier m, first 64 values of m on each of the four rows: pairs and pairs with zero multiplier (V3 counts). (256 data rows) |
| data | `pairs_negative_controls.csv` | 471 | Negative controls (T12): lane 11, the other class on lanes 5, 7, 13, sign of e flipped; pairs, checked, mismatches, percent. (7 data rows) |
| data | `pairs_prime_m_zero_prediction.csv` | 5,369 | Prime-m zero rule (T10): per (lane, prime m) rule, z_q, pairs, zero observed, zero predicted, difference, tolerance q. (139 data rows) |
| data | `pairs_recomputed_vs_csv.csv` | 826 | The four rows of the pairs file: file value (csv_*) beside my recount (new_*), checkable and not checkable pair counts, two-route difference, equality flags. (4 data rows) |
| data | `pairs_zero_share_by_octave.csv` | 6,882 | Per octave of the target n2 (n2 in [2^b, 2^(b+1))) on each of the four rows: pairs and pairs with zero multiplier. (255 data rows) |
| data | `pairs_zero_share_extension.csv` | 1,146 | Zero-multiplier share: the four file rows recomputed, then counting rows at N = 3x10^7, 3x10^8, 3x10^9, 3x10^10 (pairs, zero pairs, share, pairs per million of N, excluded pairs, non-prime m, largest m, seconds). (10 data rows) |
| data | `test_nodes.csv` | 10,949 | The 19 test nodes: id, when registered, claim, test, pass, fail, status, evidence. (19 data rows) |
| data | `test_nodes_before_runs.csv` | 1,629 | Registration snapshot of the four nodes written before their runs (status PENDING at that time). (4 data rows) |
| log | `baseline_samples_log.txt` | 4,176 | Log of sq_baseline_samples.py: judge calibration, pair sample, rung 3, base-527 points. |
| log | `boundary_check_stdout.txt` | 1,062 | What sq_boundary_check.py printed. |
| log | `complete_law_log.txt` | 1,205 | Log of sq_complete_law.py. |
| log | `csv_internal_checks_log.txt` | 4,855 | Log of sq_csv_checks.py: the internal consistency checks of both CSV files. |
| log | `ladder_run_log.txt` | 7,736 | Log of sq_ladder.py: file rungs, base-527 sub-ladder, extension rungs, bad-prime tables (the table prints twice, identical). |
| log | `pairs_driver_stdout.txt` | 5,621 | What sq_pairs_driver.py printed (pasted in REPORT.md 7.3). |
| log | `pairs_run_log.txt` | 42,910 | Log of every sq_pairs run made by the driver, with the category lines C0, C1, C2 behind the three readings of "pair". |
| log | `ptable_check_log.txt` | 1,139 | Table builds and cross-checks: exact integers to n = 40,000, bundle p_mod.c on lanes 5, 7, 13, sister 455 reduced against the lanes. |
| log | `report_facts_stdout.txt` | 6,522 | What sq_report_facts.py printed: three readings of "pair", first differing item, sha256, float scan, inventory. |
| log | `test_nodes_stdout.txt` | 8,751 | What sq_test_nodes.py post printed: node lines and supporting figures. |

Total of the 35 files: 285,496 bytes; largest 53,678 bytes (REPORT.md).

## Not in the folder (scratch, rebuilt from the sources above)

Folder `/home/claude/agents/squareFiles/`:
- `bin/sq_pairs` (20,600 bytes) and `bin/sq_ptable` (16,232 bytes): compiled from `sq_pairs.c` and `sq_ptable.c`.
- `bin/p_mod_bundle` (16,264 bytes): the bundle's `p_mod.c` compiled; used only as the "bundle function" side of the p(n) cross-check (REPORT.md section 3).
- `tab/p5.bin`, `p7.bin`, `p13.bin`, `p455.bin`, `p11.bin` (6,000,002 bytes each): my tables of p(n) mod 5, 7, 13, 455, 11 for n = 0 to 3,000,000 (the brief's limit), uint16, built by `sq_ptable`; above 2 MB, so not delivered.
- `tab/b5.bin`, `b7.bin`, `b13.bin` (3,000,001 bytes each): p(n) mod 5, 7, 13 as one byte per entry, the output of the bundle program on the same range (by name and size); entries differing from my tables: 0 / 0 / 0.

## Inputs (read only, unchanged)

- `/home/claude/agents/_shared/square_law_pairs_checked.csv`
- `/home/claude/agents/_shared/square_law_ladder_lanes_5_7_13.csv`

sha256 of both and the rerun commands: REPORT.md top and section 8.
