# D6 and D7 (the shadows): scan, lattice checks and recorded outputs of an agent that was stopped

Record date: 26 to 27 December 2026. Agent shadowD6D7 was stopped from the app before it wrote its report, so there is no `REPORT.md` from the agent. This folder holds what it had produced: its test nodes (written before any scan cell ran), its scripts, the full scan table, and the printed output of its seven cells, which the coordinator (Claude) copied verbatim from the session notebook into `RECORDED_CELL_OUTPUTS.txt`. Nothing in that file was edited. The node labels S1 to S8 are Claude's own, not the researcher's; "D6" and "D7" are the register's names for "break index from the shadows" and "one action: the Hecke action gives all the laws".

Plain words used below. "Q:X" is (q;q)inf times the mock theta function X, stored modulo the two primes 2147145001 and 2147024881 (the two lanes). A "pair X to Y at prime l" is the law Q:X(l^2 n + r) = sign times Q:Y(n + t) for every n in the window, with r and t from the register's rule L1. "Holds on the whole window" means that equality has 0 failures for n up to 4,000,000 in both lanes.

## Results first

| item | what ran | exact output | status |
|---|---|---|---|
| phi generator | `gen_phi.c`, checked against the register generator's own phi(-q) routine at N = 300,000 | coefficients that differ: 0 of 300,001, for Q:phi0 and for Q:phi1, in both lanes (4 of 4 row-lane pairs) | PASS |
| phi series to q^4,000,000 | same generator | lane 2147145001 in 213.0 s, lane 2147024881 in 160.0 s; each file 32,000,008 bytes; sha256 d1d6e448ab5ba7678fdf16b2a30ef3e0f4e9781e2a668eb444b2398bcc1e41e1 (lane 2147145001) and 9103ff582327b1cd16bdd2ed9fabffddfd9f57d666d46dbb12b028e67c34bda0 (lane 2147024881) | done (files not committed) |
| closure scan of every lattice-admissible combination | `scan_prefix.py`, primes 5 to 337 (66 primes), both signs, both lanes | 1,885 combinations (prime, source, target, t, r), 3,770 rows, 0 rows where the two lanes disagree; holds on the whole window: 366 rows (family A 140, G 102, B 70, C 54). Of the 3,404 rows that fail, the first failing n is 0 in 2,513, is 1 in 753 and is larger in 138; the largest first failures are n = 54 (l = 53, G0 to G1, sign -), n = 50 (l = 251, G2 to G2, sign +) and n = 21 (l = 179, F1 to F1 and chi1 to chi1) | done; table in `prefix_scan_all.csv` |
| S1: the lattice sums quoted from Zwegers' thesis equal the stored series | `lattice_check.py` | Q:f0, Q:f1 (A = diag(5,-2)) and Q:G0, Q:G1, Q:G2 (A = (3 4; 4 3)): coefficients that differ: 0 of 4,000,001 in every one of the 10 row-lane pairs | PASS |
| S8 support test: which quadratic field D carries each stored row | `lattice_check.py` second part, N up to 200,000, primes 5 to 3,000 | every nonzero coefficient of Q:f0, Q:f1, Q:psi0 is supported on norms with even valuation at the primes inert in Q(sqrt 10) (the D = 10 column has 0 violations in all three rows and in no other row); Q:F0, Q:F1, Q:chi0, Q:chi1 on Q(sqrt 5) (D = 5 column 0); Q:G0, Q:G1, Q:G2 on Q(sqrt 7) (D = 7 column 0); Q:phi0 and Q:phi1 have no zero column among the 14 fields tried | done |
| S8 fit test: is a stored row a signed lattice count on x^2 - D y^2 inside a cone | `fit_lattice.py` | sanity: Q:f0 on x^2 - 10 y^2 = 40 N + 1, cone 5\|y\| < x: rank 4 of 40, residual nonzero at 0 of 6,001 coefficients (exact fit). Q:F0 on x^2 - 5 y^2 = 30 N + 1 (8 fits) and on x^2 - 5 y^2 = 120 N + 4 (20 fits): residual nonzero at 1,335 to 3,093 of 6,001 coefficients, no exact fit; in 17 of the 28 fits the lifted weight stayed at 1073572500 = (P - 1) / 2, the mark of a solve that found no small integer weights | family A fits; families B and C open |
| D7 derivation (first run) | `derive_D7.py`: pair, shift and sign of "multiplication by l" from the lattice data of Zwegers (Lemma 4.8, Lemma 4.11, Prop. 4.5), exact Fractions, Jacobi symbols by reciprocity, no Fermat | A: derived pair and sign equal the register's laws at 66 of 66 primes and equal the whole-window holds at 66 of 66 (presence 35 primes). G: the same, 66 of 66 and 66 of 66 (presence 34 primes). B: presence 35 of 35 equal, but at those 35 primes the derivation lists both orientations (F0 to F1 with F1 to F0, chi0 to chi1 with chi1 to chi0) while the register and the data list one (F0 to F1, chi0 to chi1); the first orientation has the same sign in all 35. C: the script does not derive C (its presence is marked "observed" in the code), so its `0` in the derived column means "not computed"; what the output does show for C is that the register's laws C1 to C4, coded literally, equal the whole-window holds at 66 of 66 primes (27 primes with a pair) | A, G PASS; B partial; C not run through the derivation |

## Test nodes and where each stands

Preregistered in `TEST_NODES_before_runs.md` (written before the scan cells ran). Status as of the stop.

| node | claim (short) | status |
|---|---|---|
| S1 | the quoted double sums equal the stored rows | PASS (above) |
| S2, S3 | pair and sign of every closure follow from the shadow classes with no fitted constant | PASS for A and G; B partial (orientation, test F1 below); C PENDING (test F2) |
| S4 | presence for A and G is inertness of l in the lattice's field | PASS: (10/l) = -1 for A and (7/l) = -1 with l not 7 for G equal the data at 66 of 66 primes each. The criterion is also the register's own L2 and L4, so the equality of presence with the register is by construction; the equality with the data is the test |
| S5 | families B and C follow from the same rule | PENDING (tests F1, F2) |
| S6 | at an absent prime the defect D(n) equals the signed count of extras, n by n | PENDING (extras formula not yet run; the first-failing-n table it needs is in `prefix_scan_all.csv`) |
| S7 | the first failing n equals the smallest n with nonzero signed extras (12 of the register's 13, and every new one) | PENDING |
| S8 | families B and C need a lattice for the stored normalisation (q;q)inf F(q); Zwegers' lattices are for (q^2;q^2)inf F(q) | open: 28 fits, none exact (test F3) |
| D7 | L5 to L8 and C1 to C4 at all 66 primes with no fitted constant | PARTIAL: A and G done, B orientation open, C open |
| D6 | break index from the shadows | PARTIAL (scan done; S6, S7 pending) |

## Friction, as tests (nothing here is a verdict on the researcher's laws)

- F1, family B orientation. The derivation lists the reverse orientation (F1 to F0, chi1 to chi0) that the data do not show. `derive_pairs` does not use the offset condition of the register's rule L1 (r = l^2 (t + d_Y) - d_X must be an integer with 0 <= r < l^2, t in {0, 1}); `scan_prefix.py` does. Claude's guess is that this condition is what removes the reverse orientation. Test: put the condition into `derive_pairs` and rerun `derive_D7.py`. Pass: derived equals register equals data at 66 of 66 primes for B. Fail: the pairs that remain are listed and checked against the lattice weights one by one.
- F2, family C. Test: compare the lattice-derived pairs and signs for phi0, phi1 (they are already computed and stored under the keys `('lat', X, Y)`) with the register's C2 to C4 and the data, then test the presence law C1 and the exclusion l = 7, 13 mod 24 against the character phases (the factor (-1)^k and the 24th roots of unity in the rows for phi(+-q^(1/2))). Pass: equal at 66 of 66 primes.
- F3, S8 in the stored normalisation. The 17 fits that ended at weight 1073572500 had no small-integer solution. Test: fit with a class modulus that covers the (q;q)inf versus (q^2;q^2)inf change (x mod 40 or 60 instead of 10, 20 or 30) and with the cones that the Zwegers weights give for Lemma 4.8, rather than the cones tried (all of the form den|y| < num x). Pass: a form with residual 0 on the whole range tested. The support test already says which field to use for F0.
- F4, S6 and S7 (first-failure formula). Test: run the extras count on the 13 first failures of the register's item P5 and on every new first failure in the table; the formula must be fixed in the script before the run.

## Files

| file | what it is |
|---|---|
| `TEST_NODES_before_runs.md` | the nodes, tests, pass and fail lines, written before the runs |
| `RECORDED_CELL_OUTPUTS.txt` | verbatim printed output of the agent's seven cells (added by the coordinator) |
| `gen_phi.c` | C generator of Q:phi0 and Q:phi1 modulo one prime (integers only); helper routines are those of `gen_q_series.c` |
| `scan_prefix.py` | the closure scan; writes `prefix_scan_all.csv`; reads the shared arrays and the phi arrays by the work machine's paths |
| `prefix_scan_all.csv` | 3,770 rows: l, group, source, target, t, r, sign, K_terms, first failing n (-1 = holds on the whole window), nonzero terms before the first failure, defect in each lane, lanes agree |
| `lattice_check.py` | S1 lattice sums and the S8 support test |
| `fit_lattice.py` | S8 fit by Gaussian elimination modulo the prime, lifted to small integers; accepted only if every coefficient is reproduced exactly |
| `derive_D7.py` | the derivation of pair, shift and sign from the lattice data, compared with the register's laws and with the scan |

Arrays and paths. The arrays the scripts read (23 rows of 4,000,001 coefficients per lane, 368,000,092 bytes each) and the two phi files are not committed. The 23-row arrays are made by `gen_q_series.c` (in `evidence/current/one-series-for-the-seventeen-2026-12-26/scripts/`; compile with `gcc -O3 -march=native`, run `./gen_q PRIME N OUTFILE`); their sha256 are in `../shared-series-arrays-sha256.txt` (the four arrays were regenerated from the committed generator on 27 December 2026 and all four hashes are equal; the log is `../shared-series-arrays-regeneration-log.txt`, and the top-level `README.md` describes the check). The scripts name files by the work machine's paths (`/home/claude/agents/...`, `/home/claude/results/...`); change those to run them elsewhere. `scan_prefix.py` and the other scripts print wall-clock times with `time.time()`, as run.
