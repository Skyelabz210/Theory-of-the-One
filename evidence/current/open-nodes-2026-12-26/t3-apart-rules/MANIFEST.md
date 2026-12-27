# MANIFEST: node T3 at q^4,000,000 (agent t3T3)

Folder `/home/claude/results/t3T3/`. One line per file: name, kind (source | data | log | report), size in bytes, what it is. SHA-256 of every file except this one and `t3_file_hashes.txt` is in `t3_file_hashes.txt`. No `hold/` folder is used (no birth data in this item). Every file is under 2 MB.

## Reports

- `REPORT.md` · report · 76450 · the report: results first, setup, tables, structure of the failing laws, the ring class statement, friction as tests, Claude's choices with undo, integrity statements, exact printed output. Assembled from `REPORT_template.md` by `t3_assemble_report.py`.
- `REPORT_template.md` · report · 36530 · the text of the report with markers where the logs and the T1 table are copied in by code.
- `MANIFEST.md` · report · this file.

## Preregistration (written and hashed before any array value at the primes above 337 was read)

- `t3_prediction_file.txt` · data · 135043 · the prediction file: words, rules, windows, scoring S1 to S5, 548 cells and 1753 laws with their predictions. Its sha256 is `ef7a6bfc8dae5b3fced48f17db5197ca8e5e0a8975e6f960e19ff3589709b3bd`.
- `T3_prediction_sha256.txt` · data · 216 · that sha256, stored before the test was run.

## Source (every script carries a usage line; exact integers only; run with `python3 -I`)

- `t3_lib.py` · source · 7781 · shared library: array access, laws and windows, Legendre symbol by reciprocity, form representation and reduced forms, the three rules and presence. Pinned in the prediction file by sha256 `91774991e62a351ded0cad5256a32f1caeacc344b2aa159242029e4b9c6a0836`; not modified.
- `t3_test_4M.py` · source · 11280 · the preregistered test: checks the file hash, re-derives the 548 cells, runs the oracle, evaluates the whole series, piece and product part per law and per lane, scores, writes the two CSV files and the test log.
- `t3_second_route.py` · source · 5001 · independent re-implementation (raw seeks, offsets as integers over 840, Legendre from a list of squares) on 126 seeded cells.
- `t3_extras.py` · source · 9206 · post-test extras: old primes on the 4M window, evidence breakdown, comparators, ring class statement. Reads the scratch file `/home/claude/agents/t3T3/step1_cells.json` (51896 bytes, written by the step-1 cell; its 104 verdicts equal `t3_old_primes_1p4M.csv`).
- `t3_tables_and_conductors.py` · source · 4573 · writes `t3_report_tables.md` and finds where larger conductors first differ from the smallest.
- `t3_conductor_scan_all.py` · source · 5834 · rebuilds the old-prime verdicts from the 1.4M arrays (`t3_old_primes_1p4M.csv`) and scans conductors 1 to 60 against every observed verdict.
- `t3_holdout_conductor.py` · source · 3203 · conductor fitted on the old primes, scored on the new primes and lane by lane.
- `t3_defect_structure.py` · source · 5854 · leading terms and coefficient ranges of the pieces, defect structure of the failing laws, values of the laws that hold at n = 0 and 1.
- `t3_first_failure_table.py` · source · 7172 · first failing n of family A laws as a function of the target series; fit on tiers T1 and T2, test on tier T3, old primes on the 1.4M window.
- `t3_summary_counts.py` · source · 3265 · totals by tier and family, predicted-apart cells with a law that cannot fail, windows for two terms.
- `t3_assemble_report.py` · source · 2294 · builds `REPORT.md` from `REPORT_template.md`.

## Data

- `t3_cells_4M.csv` · data · 40944 · one row per cell (548): prime, family, tier, K_min, prediction, observed class, status, laws, laws apart, control, first failing n, evidence columns, preregistered reason.
- `t3_laws_4M.csv` · data · 93747 · one row per law (1753): source, target, sign, r, t, K, whole-series and piece flags per lane, first failing n, defect in each lane, evidence columns.
- `t3_old_primes_1p4M.csv` · data · 1896 · the 104 old-prime cells (5 to 337) on the 1.4M window: laws, laws apart, verdict.
- `t3_report_tables.md` · data · 8327 · the T1 table in full and the T2 and T3 cells grouped by (prediction, observation) with their primes.
- `t3_file_hashes.txt` · data · 2952 · sha256 and size of every deliverable except `MANIFEST.md` and itself.

## Logs (each written by the cell named in `REPORT.md` section 8)

- `t3_step1_log.txt` · log · 3607 · step 1: the rules recomputed on the old primes, 1.4M window.
- `t3_test_4M_log.txt` · log · 5803 · the preregistered test: hash check, oracle, control, headline by family and tier, observed classes, secondary predictions.
- `t3_second_route_log.txt` · log · 315 · the second route.
- `t3_extras_log.txt` · log · 5078 · the extras.
- `t3_holdout_conductor_log.txt` · log · 1367 · the conductor hold-out.
- `t3_tables_and_conductors_log.txt` · log · 7812 · the T1 table as printed and the conductor comparison.
- `t3_conductor_scan_all_log.txt` · log · 2574 · old-prime verdicts and the conductor scan on every observed verdict.
- `t3_defect_structure_log.txt` · log · 4546 · structure of the failing laws.
- `t3_first_failure_table_log.txt` · log · 3658 · first failing n of family A laws.
- `t3_summary_counts_log.txt` · log · 2734 · totals and window sizes.

## Run in cells without a saved script

The step-1 cell ("t3T3: recompute the fitted A, B, G apart rules on the 1.4M window, primes 5 to 337", output in `t3_step1_log.txt`) and the cell that wrote the prediction file ("t3T3: write and hash the preregistration (no array read)") ran their code inline; the code is in the run record of those cells. The preregistration is checked by `t3_test_4M.py`, which re-derives all 548 cells from `t3_lib.py` and compares them with the file (0 of 548 differ), and the step-1 verdicts by `t3_conductor_scan_all.py` (0 of 104 differ).

## Order to rerun

`t3_test_4M.py` (arguments: prediction file, output folder; the output folder holds `t3_lib.py` and `T3_prediction_sha256.txt`), then `t3_second_route.py`, `t3_extras.py`, `t3_tables_and_conductors.py`, `t3_conductor_scan_all.py`, `t3_holdout_conductor.py`, `t3_defect_structure.py`, `t3_first_failure_table.py`, `t3_summary_counts.py`, `t3_assemble_report.py`. Arrays: `/home/claude/agents/_shared/arrays/ser_<prime>_<N>.bin`, N = 1400000 and 4000000, both lanes.
