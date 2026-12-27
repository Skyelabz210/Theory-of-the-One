# Ramanujan's solo equations on the CRAM trays: the first round (25 to 26 December 2026)

README added 27 December 2026. The record is `ramanujan_solo_on_cram_report.md` (566 lines; results first in its section 0). This file says what is in the folder, what was rerun at assembly, and what the second round (`../open-nodes-2026-12-26/`) did with the nodes the report left open.

## Results, as the report states them

- Ledger: 2,895 equations from the 30 papers Ramanujan published alone (2,047 displayed, 848 inline), each with its TeX as the web transcription carries it.
- Check-off against the system: 37 already in the system as the same statement (19 found by pattern match, 18 by reading only), 21 more as a step, a depth or in part. On the trays, 37 of the 37 hold.
- Run in this round: 341 ledger equations (284 not in the system before) through 581 tests, 1,870,293 address comparisons, 20 trays. 329 equations hold, 6 hold once a slip in the line is corrected, 3 hold in part, 3 fail; 565 of the 581 tests hold. On every test that holds, the trays and the judge agree at every address (0 mismatches).
- K derived at the read: 186,935 integers read at the shell, 85,907 at the first lift, 0 differing from the judge.
- Second route: 58 of 58 checks pass (plain integers, a separate process, none of the harness code).
- The invariant (stated by Claude from the checked-off set, section 4 of the report): every checked-off equation is a relation between integers held at an address. 36 of the 37 are that as written.

The four controls (T05, T08b, O8, T03f) pass before any data; their exact output is at the top of the report and of `logs/tray_run_log.txt`.

## The nodes of section 7

The status column of section 7 is as the report ends. Nodes D1 to D10, D14 and D16 were still PENDING or BLOCKED in it; the second round (26 to 27 December) took them up. D11, D12, D13 and D15 were already PASS in the report.

| node | what the report left open | where it went, as of 27 December 2026 |
|---|---|---|
| D1 | 590 open rows that are integers at an address | `ramanujan-d1-d4-d9-d10`: 591 rows, 91 run (84 hold, 7 differ from the print, each with a stated reading under which it holds) |
| D2 | the table of highly composite numbers, from the print | `ramanujan-d1-d4-d9-d10`: 103 of 103 rows match on every test |
| D3 | lines that differ from exact data: print or copy | `ramanujan-d1-d4-d9-d10`: 11 read against the page images, 8 in the print, 3 in the web copy |
| D4 | the five open classes | `ramanujan-d1-d4-d9-d10`: 1,734 open rows, 1,464 BLOCKED, every evaluated row holds as written or in its stated corrected form |
| D5 | the lock and the split in Lean | `lean-d5-d16-squares-step`: lock PASS, split PASS |
| D6, D7, D8, D14 | wider windows, thin atlas rows, later lifts, the 42-squares line | `ramanujan-cram-runs-d6-d7-d8-d14`: D6 PASS under the definition of section 6.3 and FAIL on the literal wording of this table ("at least 100 live addresses per lane") for three lane-3 pairs, a ruling is asked for; D7 PASS; D8 PASS; D14 PASS |
| D9 | the Questions and the notebooks | `ramanujan-d1-d4-d9-d10`: the first 8 of 90 question rows run, PARTIAL |
| D10 | 18 check-offs that rested on reading | `ramanujan-d1-d4-d9-d10`: 18 of 18 now have an automatic hit |
| D12 | the squares step as a Lean theorem | PASS in the report (built in a copy of `formal/universal`); `lean-d5-d16-squares-step` rebuilt it inside the package: the file is `formal/universal/SquaresStep.lean` on this branch |
| D16 | d^(r+36) = d^r on lane 37 in Lean | `lean-d5-d16-squares-step`: PASS by exhaustion |
| D13 | the lines for 26 to 34 squares | PASS in the report (orders n, n, s/2 - 2n; the valence bound is at most 8 addresses) |
| D11 | the Fermat-family calls in the handoff bundle's script | PASS for the two replacement functions, in the report; the script run itself is not done (the bundle is not in this repository) |
| D15 | the third digit of the winding in 6.13 | PASS in the report: 21 at weight 1,072,544, written before the run; the run is in `../dresden-first-pass-2026-12-26/follow_the_front_report.md` and followed to lift 7 |

## Files

| file | what it is |
|---|---|
| `ramanujan_solo_on_cram_report.md` | the record |
| `tables/ramanujan_solo_equations_checkoff.csv` | the ledger, one row per equation: mark, where it is in the system, pattern hits, run result, tray form, TeX |
| `tables/checkoff_pattern_hits.csv` | every automatic match, with the file and line it was found on (see the note below) |
| `tables/tray_test_results.csv` | the 581 tests with their exact counts |
| `tables/lock_atlas_ramanujan_sequences.csv`, `tables/lock_atlas_wide_window_20000.csv` | the lock atlas of every sequence on 2,000 addresses, and tau and the named products on 20,000 |
| `tables/ramanujan_solo_papers.csv` | the thirty papers with source address and page hash |
| `tables/all_rows.json`, `tables/core_rows.json` | the rows saved at the end of the first stages (197 and 142 tests), with `logs/all_log.txt` and `logs/core_log.txt`; every line of both logs also appears in the complete log `logs/tray_run_log.txt` (wall-clock seconds ignored), which the report's counts come from |
| `tables/native_summary.json` | the output of the squares step run natively (section 6.12); `scripts/verify_headlines.py` reads it |
| `logs/tray_run_log.txt` | the complete run log: 581 tests, 565 hold, 16 do not |
| `logs/lane37_winding_log.txt` | the exact-integer run of section 6.13, every candidate with its digits |
| `logs/lane37_winding_log_rerun_after_isqrt_edit.txt`, `scripts/d2_weight_shell_36_37.py.assembly.diff`, `scripts/check_isqrt_bounds.py`, `logs/check_isqrt_bounds_log.txt` | the rerun of that script after the one edit made at assembly (see "Rerun at assembly"), the diff, and the check that the old and new sieve bounds are equal |
| `logs/second_route_checks.txt` | the 58 checks by plain integers |
| `logs/squares_step_lean_check.txt` | the build output of the squares step in Lean (toolchain leanprover/lean4:v4.27.0-rc1) |
| `scripts/` | the harness in run order (`scripts/README_harness.txt`) |
| `verify_handoff_bundle_no_fermat.patch` | replacements for the two Fermat-family calls in the handoff bundle's `verify_handoff_bundle.py`, written and checked equal on every a and every odd prime below 400 (the bundle itself is not in this repository) |

## Rerun at assembly

`python3 -I scripts/verify_headlines.py tables` was run on 27 December 2026 from the committed tables (16 seconds, exit 0): 58 of 58 checks pass, and its output is byte-identical to `logs/second_route_checks.txt`. It needs `tables/native_summary.json`; without that file it runs 45 checks, all passing, and skips the 13 squares lines. One script was edited at assembly: `scripts/d2_weight_shell_36_37.py` had a floating-point value in its sieve bound (`int(n ** 0.5) + 1`), which is now `isqrt(n) + 1`. The as-run file has sha256 `687419069e12d7289532fdfb5402f06a02e04b837823362b88ae20d7b0db7901`, the committed file `92bd704277a0656257b4d05cd6f0bfa3c6e7c2c288a102c2be5e14a9ec4045c9`, and `scripts/d2_weight_shell_36_37.py.assembly.diff` applied in reverse gives the as-run hash back (checked). The script calls the sieve once, with n = 1369; `scripts/check_isqrt_bounds.py` (its output is `logs/check_isqrt_bounds_log.txt`) shows the old and the new bound equal on that argument and on every integer from 0 to 3,000,000. The edited script was rerun on 27 December 2026 (66.3 seconds, exit 0): `logs/lane37_winding_log_rerun_after_isqrt_edit.txt` equals `logs/lane37_winding_log.txt` line for line once the printed wall-clock seconds are replaced by a mark (47 lines; the seconds are the only difference).

Nothing else was rerun: the tray harness takes the contract module from the work machine's checkout and its paths are the work machine's. Three scripts of this folder (`run_core.py`, `cram_ramanujan.py` and `d2_weight_shell_36_37.py`) print wall-clock seconds from `time.time()` as run; the readings never enter a result.

## Notes

- `tables/checkoff_pattern_hits.csv` quotes, for each automatic match, the single line of the file where the form was found (a file name, a line number and the line). The files are the session's own documents and the repository; none is included whole. If you want the quoted text cut and only the file and line kept, say so.
- The report names the repository state it read (main `0433d10`) and two branches ahead of it; main is now `7659ab4`. The first round changed nothing in the repository, as the report records.
- Where the report says "mine", it is Claude's reading or choice, and its section 8 gives the undo for each.
