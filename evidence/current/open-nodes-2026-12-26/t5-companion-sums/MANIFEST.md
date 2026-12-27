# MANIFEST — sumT5 (node T5), all files in /home/claude/results/sumT5/
kind | file | size (bytes) | what it is

report | REPORT.md | 25635 | statements for the fourteen, derivation, exact outputs verbatim, resisting rows, test nodes, setup, choices with undo
report | MANIFEST.md | this file | one line per deliverable
data | t5_verification_table_final.csv | 42517 | 182 rows (14 series × 13 roots): case, exact L_X, errors against exact L at 2–3 values of s, product-term sizes, verdict, verdict after the next tests
data | t5_verification_table.csv | 40835 | the same table with the main-run verdicts only (6 FAIL at K = 13 and 3 BLOCKED w = 1 before the next tests)
log | t5_verify_log.txt | 38162 | main run: 14-of-14 form check (exact integers, q^0 .. q^120), one line per row, tally; error columns and product-term trends are baseline (IEEE 754), L lists are exact
log | t5_orders_5_7_summary.txt | 9575 | T5-e (w = 1 at 100 digits) and the tables read back from the CSV: orders 5 and 7 with exact L_X, by-order counts, resisting rows, stopping-term rule 78 of 78
log | t5_gaussian_factor_log.txt | 3806 | T5-b: the factor |q|^(a²/m), 8 pairs (a,m), 3 values of s, exact L from the field of the root, baseline errors
log | t5_resist_next_log.txt | 1321 | T5-c: growth constant of the three resisting rows against the Li₂ value; w = 1 rows at 40 digits
log | t5_k13_next_log.txt | 1029 | T5-d: the six K = 13 rows at s = 2^-10, -11, -12
log | t5_xtrend_log.txt | 2739 | T5-h: |X| at orders 5 and 7 (h = 1), bounded or growing, with exact L_X where the case is SETTLE
source | t5_verify.py | 19419 | main script: exact forms check, classification, exact U and L_X in the cyclotomic field, baseline rows, CSV (26 Dec: numeric steps of main() moved into baseline_ieee754_* functions; see T5_FIX_NOTE_2026-12-26.md)
source | t5_base.py | 3800 | baseline helpers (all functions baseline_ieee754_*; mpmath), FOR phase (sign fixed in this copy)
source | mt_fields.py | 4275 | his exact cyclotomic field code, copied unmodified
source | t5_gaussian_factor.py | 3156 | T5-b script (entry point baseline_ieee754_main)
source | t5_resist_next.py | 3884 | T5-c script (entry point baseline_ieee754_main)
source | t5_k13_next.py | 2064 | T5-d script (entry point baseline_ieee754_main)
source | t5_tables.py | 3684 | T5-e script and the summary tables from the CSV (entry point baseline_ieee754_main)
source | t5_xtrend.py | 2690 | T5-h script (entry point baseline_ieee754_main)
source | t5_finalize_table.py | 2210 | writes the final CSV with the verdicts after the next tests
doc | T5_FIX_NOTE_2026-12-26.md | 4096 | coordinator fix note: numeric steps moved into baseline_ieee754_* functions; byte-identity of the rerun (table, log, five follow-up logs); hashes
