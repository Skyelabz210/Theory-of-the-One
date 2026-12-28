# D8, the star lattice: where to start

Record date: 26 to 27 December 2026. This folder is the work of agent latticeD8 on the register's node D8 ("coefficient lattice"). The agent wrote a complete report, `REPORT.md` (731 lines), and then ended on the account's five-hour usage limit while it was still tidying; read the report first. This page only says what the folder holds and what was done to it afterwards.

## Result in three lines (the report's section 1)

- **D8 = PASS** by the register's rule, applied as written before the run: 17 series times 6 primes = 102 tests, threshold 0.05/102 = 1/2040 fixed in `D8_prediction.txt` (sha256 `d6263a358d36fb5dbaf2a4bd37421f41e1a096bb53322b1a83e1e57e11b4a7c6`, written 19:18:44 UTC before any residue was counted at a star index). 30 of 102 tests reach the threshold (by prime p = 2, 3, 5, 7, 11, 13: 3, 5, 6, 7, 5, 4); the strongest, Q:f and Q:chi modulo 3, has Pearson X2 = 14985361122507799238/86917919613498225 (1.72408e+2) and exact tail 3.65484e-33. The register's "Fail" reading does not apply.
- **What the footprint is** (sections 6 to 10): the star indices are all 1 mod 12; every prime factor of a star number S_k = 6k(k-1)+1 is 1 or 11 mod 12 (hand proof from the supplementary law for 3, and sieve 816 of 816 up to 4,000,000); the stars also have more divisors than random positions of that kind. Matching on those three features removes the third-order footprint (N12: 0 of 32 triples remain). Two relatives of the star lattice, S_k - 60 and S_k - 84, show the same footprint (N11). What remains is a fifth-order Q:phi1 excess at p = 7, 11, 13 that replicates in a third window (N13: upper tails 3.19e-4, 5.89e-4, 1.119e-3); its cause is open (N14).
- Claude's independent recomputation of the headline test, from scratch with different code, reproduces the statistic and the tail exactly: see `../coordinator-independent-checks/` (`coord_indep_d8_tail.py`: 117,370 splits enumerated, 75,557 with X2 at least the stars', tail 365484 x 10^-38).

## Nodes (the report's section 9; the agent's own gates)

| node | what it asks | status |
|---|---|---|
| D8 | star-index residues carry a footprint at 1.4e6 | PASS, 30 of 102 |
| N1 | the pass is just the class n = 1 mod 12 | PASS: with that class as reference 0 of 102 reach |
| N2, N2b | the machinery behaves under the null | N2 fails its literal criterion on 2 degenerate cases (2 of 102; the one non-dominant position is n = 0 and the sample variance is 0); N2b, the exact check (34 tests by enumeration, 0 differences), PASS |
| N3, N3b | extension lanes 17, 19 | N3 PASS (8 of 34); N3b (class and divisor controls at 17, 19) PENDING, not run |
| N4a, N4b, N4c | second window (stars 484 to 816) | N4a PASS (17 of 102); N4b FAIL (0 of 102 against the class); N4c FAIL (0 of 102 against jitter, smallest 1.79e-3) |
| N5 | shifted index sets S_k + c, c in -12, -1, 1, 12 | PASS (114 of 408) |
| N6, N6b | class-and-size-matched jitter, K = 20,000 and 200,000 | PASS by the literal rule on (psi, 5): 4.4e-4 and 3.84e-4 |
| N7 | pooled stars 1 to 816 against matched jitter | PASS (17 of 102); not a replication |
| N9 | stars in the upper tail of prime-factor-matched jitter | FAIL (0 of 102); its reading line was incomplete and was withdrawn in addendum 6 |
| N10a, N10 | stars differ in either direction (statistic A), more than split-class proportions (B) | PASS (22 triples) and PASS (10 triples) |
| N8 | those triples reach again in a third window (339 stars) | PASS (21 of 22 and 9 of 10) |
| N11 | the relatives S_k - 60, S_k - 84 share the footprint | PASS |
| N12 | divisor-count matching removes it | PASS (0 of 32 triples remain) |
| N13 | the phi1 excess replicates in window 3 | PASS (3 of 3) |
| N14 | what carries the phi1 excess | PENDING (to be written before it is run) |
| N15 | a window beyond 8,000,000 | PENDING, not run (the report estimates 21 minutes of series generation and 1.2 GB of scratch, and counts the job as over its 25-minute rule) |

The preregistration is the file `D8_prediction.txt` with nine addenda (`D8_prediction_addendum1.txt` to `9`); every file has its sha256 in the matching `_sha256.txt`, so each correction is dated and hashed before the run it governs.

## What was done at assembly (full list: `../edits_at_assembly/LEDGER.md`)

- The report names `MANIFEST.md` and `D8_file_inventory.txt`. The agent ended before writing them, so they do not exist; `SHA256SUMS` in this folder lists every file instead. The report's cell numbers refer to a notebook that is not in the repository.
- Five items differ from the agent's own copies (the agent's versions are in `../edits_at_assembly/originals/d8-star-lattice/`, each with a diff and a reverse-patch check): `d8_collect.py` (an exact `round` display instead of a float one: 204 printed entries compared, 0 differ), `d8_report_check.py` (an exact ratio display; the rerun log `D8_report_excerpt_check_log.txt` is the new one: of the seven printed ratios only the G1, p = 2 one changes, in its fourth decimal), `dp_unit_test.py` and `dp_unit_test_highm.py` (the random draw `rng.random() < 0.7` replaced by the equal integer comparison; 3,000,000 draws at two seeds, 0 differ; the recorded logs are kept as run and the reruns equal them line for line apart from the harness trailer). `D8_collect_log.txt` is kept as recorded and lists the old file hashes of those scripts.
- Not committed: `oeis_terms.json` (OEIS term lists are CC BY-NC 4.0; the entry numbers are in the report's section 12; hash in `../NOT_COMMITTED.csv`) and the bulky scratch inputs named in the report's section 15 (`ser17_*.bin`, `lift_rows_int64.npy`); `gen17.c` rebuilds the series (`gcc -O3 -march=native -o gen17 gen17.c`, then `./gen17 MODULUS N OUTFILE 30000`).
- The random-sample nodes (`d8_n2.py`, `d8_n4.py`, `d8_n6.py`, `d8_n6b.py`, `d8_n7.py`, `d8_n8.py`, `d8_n9.py`, `d8_n10.py`, `d8_n11.py`, `d8_n12.py`, `d8_n13.py`) draw positions with `numpy.random.default_rng(seed)`, always integer indices (`integers`, `choice`), with the seed written in the first lines of the script (20261226 for N2 up to 20261238 for N13); the two unit-test scripts use `random.Random(seed)`. The seeds are fixed, so a rerun gives the same samples on the same numpy version. The tails the jitter nodes report are empirical, resolution 1/(K+1), and the report says so.
- The scripts name files by the work machine's paths (`/home/claude/...`); several print wall-clock times with `time.time()` as run.
