# PREREG R27: regenerate the 1.4M-term series and replay the closure laws (written before the run)

Date (UTC): 2026-12-30. Source: evidence/current/one-series-for-the-seventeen-2026-12-26 at commit 4f1ea6198712233ea602472cf4925887bbb9adc7,
run from a scratch clone. gen_q_series.c compiled with `gcc -O3 -march=native`; run for the two register primes
2147145001 and 2147024881 with N = 1400000; then `python3 -I scripts/n11_laws_on_the_long_window.py DIR 1400000` (numpy, integers only).

Predictions (each pass/fail, none a claim of truth):
- R27.1  Both generated files exist with size 23 * 1400001 * 4 bytes.
- R27.2  The sha256 of the two generated files are among the hashes in evidence/current/open-nodes-2026-12-26/shared-series-arrays-sha256.txt
         (the file lists four hashes; which of them match is recorded, not predicted).
- R27.3  For the rows Q:F0, Q:F1, Q:G0, Q:G1, Q:G2 (and every other stored row that exists), the regenerated row equals the stored array
         evidence/current/working-laws-2026-12-22/agents/gen/data1400k/<name>.P1.u32 / .P2.u32 term by term (mapping recorded in the output).
- R27.4  n11 exits 0 and its printed output equals logs/laws_long_window_log.txt line for line, except lines that print a time.
A mismatch is reported per row / per line with the first difference and is not read as a refutation of any law.
