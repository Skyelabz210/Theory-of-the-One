# Coordinator's independent checks of four agents' headline numbers

26 to 27 December 2026. After the parallel agents reported, Claude (the coordinator of the session) recomputed five headline results from scratch with its own short scripts, so that a number in an agent's report is also reproduced by code the agent did not write. Exact integers and rationals only, except that the number theory library PARI (through `cypari`) computes the spaces of modular forms in T5 and T8. Nothing here replaces an agent's run; it is a second route to the same number.

## Results first

| check | reproduces | result (exact output is in the log of the same name) |
|---|---|---|
| `coord_indep_d14_extended.py` | ramB node D14 (the sum of 2s squares as Eisenstein part plus a combination of products) | s = 5, 9, 13, 17, 21, 25, 29: 0 of 2,000 addresses fail the identity on every s; last coefficient equals -(-16)^n for n = 1 to 7 (7 of 7); the fitted second-last formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) holds on n = 2 to 7 (6 of 6, s = 9 to 29); his printed lines for s = 5 and s = 9 are reproduced; the s = 21 line is `370371188237525 f_42(q) = ...` as in ramB's report. The first log showed `equal: False` for s = 9 through a guard in the check (fixed, see `../edits_at_assembly/LEDGER.md` section 1.6). |
| `coord_indep_t5.py` | casebookT node T-5 (the closed form of the multipliers) | 14 series, 854 rows of the researcher's CSV, 0 rows with a mismatch; on each of the 14 series the one rational newform of that weight whose coefficients fit all 61 primes q up to 311 is casebookT's form (14 of 14 `MATCHES`). |
| `coord_indep_t8.py` | casebookT node T-8 (coincidence primes) | lane 17: beta_q = tow_q at q = 11, 149, 191 (3 of 61 primes; chance count 61/17); lane 19: q = 37, 41, 101, 137, 271 (5 of 61; chance count 61/19). |
| `coord_indep_t1b_irregular.py` | whiteFront node T1b | p = 253,651 divides the numerator of B_k at k = 122,972 (the sum of j^k over j < p is 0 mod p^2); the four irregular pairs (37,32), (59,44), (67,58), (101,68) read 0 and the regular primes 31, 43, 89, 97 read nothing, as controls. |
| `coord_indep_d8_tail.py` | latticeD8 node D8 (the star lattice) | Pearson X2 of the stars = 14985361122507799238/86917919613498225, equal to the report; 117,370 splits enumerated, 75,557 with X2 at least the stars' value; exact tail 365484 x 10^-38 (3.65484e-33 in the report), below 1/2040; 816 star numbers up to 4,000,000 and 0 violations of "S = 1 mod 12 and every prime factor is 1 or 11 mod 12"; the identity (12k-6)^2 = 24 S_k + 12 for k = 1 to 2000. |

## What these checks do not cover (friction, as tests)

- T5 and T8 work with the rational newforms. Each series has up to three Galois orbits of dimension 2 (coefficients in a quadratic field) that the check does not test (`orbits of dimension 2 not testable here` in the log). Test to close it: compare the coefficients of each such orbit with the multipliers by working in the quadratic field. Status PENDING.
- The T5 and T8 checks read the researcher's upload `square_relation_multipliers_by_lane_and_prime.csv`, which is not in this repository. The path is the first argument of the script.

## Files

| file | what it is |
|---|---|
| `coord_indep_d14_extended.py`, `_log.txt` | D14 check; 5 s |
| `coord_indep_t5.py`, `_log.txt` | T-5 check; needs `cypari` (PARI 2.15.4 with cypari 2.5.7 here) |
| `coord_indep_t8.py`, `_log.txt` | T-8 check; needs `cypari` |
| `coord_indep_t1b_irregular.py`, `_log.txt` | T1b check; 0.5 s |
| `coord_indep_d8_tail.py`, `_log.txt` | D8 tail check; 5 s |

Run, from this folder: `python3 -I coord_indep_d14_extended.py`, `python3 -I coord_indep_d8_tail.py`, `python3 -I coord_indep_t1b_irregular.py`, and `python3 -I coord_indep_t5.py PATH_TO_CSV`, `python3 -I coord_indep_t8.py PATH_TO_CSV` (the last two with the CSV named above).

The logs of D14, T5 and T8 are reruns of the scripts as they stand here; the first-run logs and the scripts as first written are in `../edits_at_assembly/originals/coordinator-independent-checks/`.
