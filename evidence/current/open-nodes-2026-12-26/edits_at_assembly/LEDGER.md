# Edits made at assembly, 27 December 2026

**Result.** Of the 536 files copied from the agents' folders into the 16 group folders, 522 are byte-for-byte the agents' own files. Fourteen differ, and every difference is listed on this page: ten files were edited (eight scripts and two text files) and four logs were replaced by reruns of an edited script. Nine further files in those folders are READMEs that Claude wrote at assembly (they have no counterpart in an agent's folder). The edits were made by Claude when it assembled this folder for the repository, not by the agents that wrote the files. Every edit was checked against the old behaviour (section 3), the old file is kept in `originals/`, the change is in `diffs/`, and the checks with their printed output are in `checks/`.

**Why.** The contract file `AGENTS.md` bars floating point variables. In five scripts a float sat in a printed line, in a random draw or in a sieve bound (never in an exact result). Each such line now uses exact integers or rationals, with the printed digits unchanged. Two scripts only had the work machine's file path replaced by an argument. One script had a guard that printed a false "equal: False" (section 1.6, `coord_indep_d14_extended.py`). The last two edits remove the links and identifiers of two of the researcher's chats, which open only in his own account: no chat link and no full chat identifier is anywhere in this repository (the casebook folder refers to those chats by the first eight characters of their identifiers, which opens nothing; in the diffs of the two edits the cut text is masked).

**How to check any row.** `sha256sum` of the file in `originals/` equals the "old sha256" below; `sha256sum` of the committed file equals "new sha256"; `diff -u originals/<group>/<name>.orig ../<group>/<name>` shows the same change as `diffs/<group>__<name>.diff`. At assembly the reverse of each diff was applied to the committed file with `patch -R` and the result matched the old sha256 in 10 of 10 cases. For `t5-companion-sums/REPORT.md` and `casebook-open-nodes/sources.txt` that check used the diffs with the chat link or identifiers in them; the diffs published here have the cut text masked and their originals are not included (the removed text is the link or identifier), so for those two files the reverse patch can not be repeated from the published files; their old sha256 values are in sections 1.7 and 1.8. The other eight reverse patches were repeated on 27 December 2026 from the files in this folder (8 of 8).

## 1. The ten edited files

### 1.1 `d8-star-lattice/d8_collect.py` (agent latticeD8)

```
old sha256  7aa5efa193e6105a53130db1ffb33a83aeb2fbbcf66cd0388c46fd5eb9648403   4261 bytes
new sha256  fc5a6babcd20b622b9349cd8b53d42c5536f5de1c5a41e7499b142b85459cb8d   4465 bytes
```

What changed: the table of empirical tails for the seven series at primes 3, 5, 7, 11, 13 in windows 1 and 2 was printed with `float(x):.4f`. It is now printed with `d4(x)`, which does the same rounding to four decimals on the exact fraction (round half to even; display only). Check: `checks/check_d4_display_baseline_vs_exact.py` compares the two displays on all 204 entries of `D8_N6b_jitter200k_102_tests.csv` and `D8_N4c_window2_jitter_102_tests.csv`: 0 differ. (A first version of the new display cut the digits off instead of rounding and differed on 89 of the 204, so it was changed to round.) The recorded `D8_collect_log.txt` stays as recorded. The script copies files out of, and lists, the work machine's live results folder, so it was not rerun here; the log's own file inventory names the old sha256 above.

### 1.2 `d8-star-lattice/d8_report_check.py` (agent latticeD8)

```
old sha256  ca27690f930301899fb3e28fa50aa33e49e2badb3585c8353988c876c58fe1e3   3727 bytes
new sha256  ee461051f357dc5fe2a9dfb1434c19c4d2e2813048d525de74f54f46f7eff11c   4018 bytes
```

What changed: the last printed line divides the exact tails by the baseline (IEEE 754) values the report quotes, taken from their printed decimals. The old line did the division in floating point; the new line does it as an exact division of the printed decimals (`Fraction` reads `3.65484e-33` exactly) and shows six decimals. One printed number moved: the old float print of the G1 p2 ratio was `603228473968.9213`; the exact ratio is `603228473968.921200427...`, so the old last digit was off by one in the fourth decimal, which is the size of a float rounding error at 6 x 10^11. The other six printed ratios (chi3, psi p2, psi p13 twice, psi p11 twice) agree with the exact ones to the six decimals now shown. Rerun in a plain shell against the original results folder: exit 0, and the new log differs from the as-run log in that one line only (and in the harness's trailing "exit code 0" line, which a plain shell does not add). The main-folder `D8_report_excerpt_check_log.txt` is now the rerun; the as-run log is `originals/d8-star-lattice/D8_report_excerpt_check_log.txt`.

### 1.3 `d8-star-lattice/dp_unit_test.py` and `dp_unit_test_highm.py` (agent latticeD8)

```
dp_unit_test.py        old 14ac96e50631edcd8faba78a74ce17f42ec9d20165004fecd295a2cd1ff4ce96  4620 bytes
                       new 8d8ce6cae6dbe67b10f55dc93206e49c02d203483fe60e9876d20cb2469501a8  4728 bytes
dp_unit_test_highm.py  old a73dc43bbe155b9cae631982aa4f1715b83dcb55974330de69503bd92b5a12b4  4700 bytes
                       new 22c858e1e85f73eee48d12b29ea084894bd50d100ecea48488a3e377328b34f6  4808 bytes
```

What changed (line 55 in both): the test that chooses a "null" or an "extreme" random observation was `rng.random() < 0.7`; it is now `((rng.getrandbits(27) << 26) | rng.getrandbits(26)) < 6305039478318694`. CPython builds `random()` from the top 27 bits and the top 26 bits of two 32-bit outputs as `(a * 2^26 + b) / 2^53`, and the double 0.7 is exactly 6305039478318694 / 2^53, so the two tests are one test. Check: `checks/check_dp_unit_draw_baseline_vs_integer.py` runs both on the same stream for 3,000,000 draws on each of seeds 20261226 and 20261228: 0 differ. Both unit tests were also rerun with the new line (2.2 s and 2.9 s); their printed output equals the recorded logs line for line (11 lines each, apart from the harness's trailing "exit code 0"), so the recorded logs stay and the rerun outputs are in `reruns/`. The recorded `D8_collect_log.txt` inventory names the old sha256 values above for these two files.

### 1.4 `d6-d7-shadows/scan_prefix.py` (agent shadowD6D7)

```
old sha256  2e9e03557683f693600fcffba67ad1b6fb32478c25a62ebd878fb11784d14b37   4854 bytes
new sha256  5c98ef5dae76d908c07d9b5e622863ea9d0498ce29c9b6a0dc56e9be68531466   4872 bytes
```

What changed: the sieve bound `int(m ** 0.5) + 1` became `isqrt(m) + 1` (`from math import isqrt` added). Check: `checks/check_isqrt_primes.py`: the two sieves give the same list of primes for every m from 2 to 20,000, for m = 337 and for m = 1,000,003 (0 differ). The scan takes its primes from `primes_upto(337)` (the primes 5 to 337, line 29), and the two sieves agree there, so `prefix_scan_all.csv` is not changed by the edit. The scan ran inside a Claude Science cell, so there is no separate log for the script; its printed cell output is in `RECORDED_CELL_OUTPUTS.txt`.

### 1.5 `coordinator-independent-checks/coord_indep_t5.py` and `coord_indep_t8.py` (Claude's own checks)

```
coord_indep_t5.py  old c7a1810082673a089cef6fff1fb124c722bda176b2003da9d203aad4e2914918  3936 bytes
                   new 11a4ba68dae505be389eb46346b2bb16bb2a49bb00bfbc4044ba150964dc6424  4037 bytes
coord_indep_t8.py  old 6c8dbbab8fafcd1039fca020ff5043bfcfa4340693e42695b70db8b6e14f8f2f  1909 bytes
                   new 8b9522a3f9c5fcff2edfaba3f6d1911621d984d8ec441057ddb9ab9e352ff2cc  1967 bytes
```

What changed: both scripts read the researcher's uploaded table `square_relation_multipliers_by_lane_and_prime.csv` from a path on the work machine. The path is now the first argument (`python3 -I coord_indep_t5.py PATH_TO_CSV`), because the table is not in this repository. In `coord_indep_t8.py` one printed phrase also changed, from "chance count 61/17 = 61/17" (the same fraction printed twice) to "chance count 61/17", and the `Fraction` import that only that phrase used was dropped. Both were rerun in a plain shell with cypari 2.5.7 (PARI 2.15.4), exit 0. T5: identical to the first run except for one elapsed time (1286 ms in the first run, 1206 ms in the rerun). T8: identical to the first run except for the phrase above (lane 17: q = 11, 149, 191; lane 19: q = 37, 41, 101, 137, 271). The main-folder logs `coord_indep_t5_log.txt` and `coord_indep_t8_log.txt` are now the reruns; the first-run logs are in `originals/coordinator-independent-checks/`.

### 1.6 `coordinator-independent-checks/coord_indep_d14_extended.py` (Claude's own check of ramB's node D14)

```
old sha256  3cbbf5c199ad2b486a82e2df5e63ebd996f0aa44d78469a2f037f58a250cdc56   5125 bytes
new sha256  372328ca4e8761d9ce42b349c39e032405ee9b85c7e9571c6451caa074915132   5355 bytes
```

What was wrong in the first version: for s = 9 (18 squares) the check compares the second-last coefficient with ramB's fitted formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5), and the line that computes the formula was guarded with `if s >= 13 else None`, because 2^(s-13) is 1/16 at s = 9. The log therefore printed `... = None; equal: False` for s = 9, although the formula gives 390656/16 = 24416, which is the coefficient the check had just found. That is a slip in the check (a guard that read "not applicable" as "not equal"), not a disagreement of the formula; the first log alone showed it as false. Fix: the formula is now evaluated as an exact rational (`Fr(2) ** (s - 13)`), for every s. Rerun in a plain shell (exit 0, 5.0 s): the s = 9 line now reads `= 24416; equal: True`; every other line of the log is the same as the first run apart from the elapsed times in milliseconds. So the fitted formula holds on all of s = 9, 13, 17, 21 (the four lines it was fitted on) and on s = 25 and 29 (`-16777216` and `244140625000000389120` at s = 25; `268435456` and `-2441406250000000007274496` at s = 29), found here by a separate code path from ramB's. The main-folder `coord_indep_d14_extended_log.txt` is the rerun; the first-run log is in `originals/coordinator-independent-checks/`.

### 1.7 `t5-companion-sums/REPORT.md` (agent sumT5)

```
old sha256  f11e4f52d7cf828463ef30c99a336f65e854d8b350edde3b468e0f0b0ca03e11   25635 bytes
new sha256  3f018862edc8e32acb38c3980772285b52c350c5afad2ff19d920e4dad7952f1   25636 bytes
```

What changed: line 7 named the researcher's chat "CRAM residue space skill" with a link to it. The link opens only in his account, so it is replaced by the sentence "(updated 2026-12-25; the chat link is private to his account and is left out here)". Nothing else in the file changed (`diffs/t5-companion-sums__REPORT.md.diff`).

### 1.8 `casebook-open-nodes/sources.txt` (agent casebookT)

```
old sha256  58a29b08f76665781a0777a291fd335cb680bba5837b022076d61ff276222a58   5205 bytes
new sha256  e9e20d3454c07665b888d0f202b3349781e84efd2f5914afa7526a4e95a66089   5149 bytes
```

What changed: lines 36 and 37 gave two of the researcher's chats by their full 36-character identifiers. They now give the first eight characters, which is how the rest of the casebook folder names the same chats; the title after each stayed. Nothing else in the file changed (`diffs/casebook-open-nodes__sources.txt.diff`, with the cut text masked). The file is 56 bytes shorter, which is 2 x 28 characters.

## 2. The four logs replaced by reruns

```
d8-star-lattice/D8_report_excerpt_check_log.txt            as run c23b61456cbcc1bd837a14902aff2e039fda1cc06876ee330608a295d05190a4
                                                           rerun  50b6783b73295b9dd4c5a543f4c234df7a31644e942b547659b16ce3fc6dade0
coordinator-independent-checks/coord_indep_t5_log.txt      as run 27665557cf1efe694fe0a78a59977c917d7e6f5833dd57b9d8615fddd00a669f
                                                           rerun  fe7be3986fa7183609d5ee50fa24a7380dd502993c7d7a5ca31686218d1f2bee
coordinator-independent-checks/coord_indep_t8_log.txt      as run d17357b8eaf8cba5778a273ec872d8601086f78d5113733973b5f2cec269a249
                                                           rerun  138bb4a35e6e92d51448b66582f0ce5fe2d1cf3d2afcc2fe38b48a0b3906141f
coordinator-independent-checks/coord_indep_d14_extended_log.txt   as run d8e5c0a57e706470194ecf8c454a3ec3c960561030a1172f8278389069aaa45b
                                                           rerun  8487f6d4cb7ca790eefe00ddfb4a3d0ebf72153c97c15b665f2d7faf1e2b0413
```

The rerun logs are the raw output of a plain shell, so they have no trailing "exit code 0" line; the exit status of each rerun was 0. The as-run logs are kept unchanged in `originals/`.

## 3. The checks (fresh runs at assembly, output in `checks/*_log.txt`)

```
check_d4_display_baseline_vs_exact.py          204 entries, 0 differ
check_dp_unit_draw_baseline_vs_integer.py      seed 20261226: 3000000 draws, 0 differ; seed 20261228: 3000000 draws, 0 differ
check_isqrt_primes.py                          m = 2..20000: 0 differ; m = 337: equal; m = 1000003: equal
```

The three comparator scripts compute the old float behaviour on purpose, in functions whose names start with `baseline_ieee754_` (`baseline_ieee754_old_display`, `baseline_ieee754_old_test` with `baseline_ieee754_threshold()` for the old threshold, and `baseline_ieee754_old_primes_upto`), to compare it with the new exact one. They were renamed after their first runs (the functions were `baseline_old_*`) to follow the naming the README's "Lint notes" describes, which is Claude's own convention; the three reruns then printed exactly the logs above, byte for byte, so the logs stand and only the three script files changed. Beside them are the check tools and the logs of the checks run on the final text: `scan_tree.py` (`scan_tree_log.txt`), `ast_hygiene.py` (`ast_hygiene_log.txt`), `prov_check.py` (`prov_check_log.txt`), the forbidden-word grep (`forbidden_words_grep_log.txt`) and the two runs of the repository's own checks (`check_proofs_lean_run_log.txt`, `check_instance_contract_run_log.txt`). The comparator scripts are the only places in this folder where the comparison with IEEE 754 is the point.

## 4. Five files copied that automatic scans had flagged

`dresden-venus-table/data/horizons_deltaT_vectors.json` (sha256 `8b47546bcdbae5149fc80184b1b882fb1122d616bf804dd07dd15eba316a779b`, 256,496 bytes) contains one of the time-of-day patterns of the scan for the researcher's personal data four times (the scan's patterns are not printed in this repository). All four sit inside JPL Horizons time stamps of the form `A.D. YYYY-Mon-DD HH:MM:SS.ssss` for the years 764, 925, 1073 and 1235; none is a value from any chart. The file was read by hand and copied.

The second scan, which searches for the researcher's own values, held back two more files: `dresden-white-and-front/wf_f6_sigma_step.json` (line 1) and `dresden-white-and-front/wf_f6_sigma_step_log.txt` (line 6). Each prints the same list of 37 residues (the pivots of a matrix modulo 37 for the step on lane 37), and three neighbouring entries of that list equal one of the scan's search strings by coincidence. The script that wrote them, `wf_f6_sigma_step.py`, reads no input but the path of its output file (checked by reading its `open` and `argv` lines), so the list does not depend on any chart. Both files were read by hand and copied.

A third scan, for patterns built from those values (dates and times of day in several written forms), was run on the final text of all four folders and flagged five lines in three files: the horizons file above (one line, the same four time stamps), one line of `ramanujan-solo-checkoff-2026-12-26/ramanujan_solo_on_cram_report.md` and three lines of `dresden-first-pass-2026-12-26/venus_table_against_sky.csv`. Line 446 of the report (277 characters) is a printed list of counts of differing addresses by tray (the printed line of the check-off run that tests 2,000 addresses): an integer in a count, not a date. Lines 271, 741 and 1022 of the CSV hold, in the column `julian_calendar_date`, Julian calendar dates in the years 723, 1014 and 1022 for three rows of the table; the pattern matches each by coincidence. None of the five lines is a value from any chart. Each was read by hand and the two files were copied.

## 5. Not edited, on purpose

- Wall-clock timers: 49 scripts here (and five in the three sibling folders) print elapsed seconds from `time.time()` or `perf_counter()` to the log, and two C programs (`casebook-open-nodes/pgen.c` and `natal-engine-nodes/c/natal_replay.c`) read the clock into a `double`; the value never enters a result. They stay as the agents ran them (the same pattern is in the earlier evidence folder `ramanujan-collected-papers-2026-12-26`), because each script is what produced its log. Converting them to integer nanoseconds is a one-line change per script and waits for his word.
- `natal-engine-nodes/natal_nodes.py` names a path under `hold/` where the researcher keeps his own chart file; the script contains no chart value. The `app_copy/timescale.js` in the same folder is the agent's copy of the app's file as it stood in the agent's runs (18,430 bytes, sha256 `5214c1f612fa9023f1d69622d48d233a6f62d2bf50e6ad4ce26df97f6924f4a7`); the folder's MANIFEST calls it an identical copy, which was true then. Checked at assembly against the file on the branch `claude/true-obliquity-house-cusps` of `astrology_remastered` (commit 853e460, 17,053 bytes, sha256 `d54e73dffd9474ea01e07e6dc14fd1793da6423e5ac250adb7e6fb45d05d35f7`): the program text equals it line for line (187 lines once block comments and whole-line comments are removed, equal), and 48 comment lines differ (the header comment of the file was rewritten afterwards, and the three comment lines inside `gastDeg` here are not on the branch). The file on the app's `main` (sha256 `6d8081368b63bc5a72c7e9a948b84a29f8615714f773e8d1f6d71d1e43541bd1`) is the older two-term version.
- The `d8_n*.py` scripts draw their random subsets with the seeded `numpy` generator and integer arguments; they are listed in the README of `d8-star-lattice`.
- The doc strings of the three sky-side Venus scripts (`dresden-venus-table/venus_lib.py` lines 7 and 8, `venus_t1_de441.py` line 13, `venus_t34_sites_boundary.py` line 5) say that every float is inside a `baseline_ieee754` function. The lint finds 123 leads outside such functions in those three scripts (README, "Lint notes"), so the sentence is not exact. The scripts stay as they ran, and the README written at assembly for `dresden-venus-table` says what is so. The helper `_lam` of `natal-engine-nodes/natal_baseline_ieee754.py` has no `baseline_ieee754` prefix in its name. Both are rulings asked of him (REPORT, section 5, item 10).
- Two scripts of the sibling folders were edited at assembly in the same way as the sieve edit of section 1.4 (`one-series-for-the-seventeen-2026-12-26/scripts/n11_laws_on_the_long_window.py` and `ramanujan-solo-checkoff-2026-12-26/scripts/d2_weight_shell_36_37.py`, a floating-point sieve bound now `isqrt`); each of those folders' READMEs gives the hashes, the diff, the check and the rerun. They are not among the fourteen of this ledger.
