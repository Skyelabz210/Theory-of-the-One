# postD3 — MANIFEST

Folder `/home/claude/results/postD3/` (saved by cells as `postD3/<name>`; the two `.md` files written with the Write tool as the brief says). 38 files; every file is below 2 MB (largest: `scan_pairs_4M.csv`, 444,000 bytes). The 37 files other than this one total 903,787 bytes. Sizes and sha256 were read from the folder after the last edit of `REPORT.md`. `kind`: source = code that was run or is a library of it; data = inputs of a test or a table a test wrote; log = printed output of a run; report = prose.

| file | kind | bytes | sha256 | what it is |
|---|---|---|---|---|
| REPORT.md | report | 41271 | 365ffebd076d7b9613f4094dae025dcbbcde6c1e17df0820b9e9eae067a02efe | results first, setup, verbatim result blocks, friction tests, register edits, BLOCKED items |
| MANIFEST.md | report | 8478 | (not listed: a file cannot contain its own hash) | this list |
| D3_prediction_sha256.txt | data | 89 | a7f65cf5fee926014dd25114dfb9ec50f448dc0e310b0f451294564cf331cb60 | the sha256 of the prediction file, taken at 12:53:22 local before any array value was read |
| d3_prediction_file.txt | data | 187366 | 2fa2aab231e323ad43b8949c2e6d09c1f07ec0c14c4ffd92946d215e1eb61ccf | the hashed prediction file: D3 text verbatim, readings c1–c8, rules R1–R9, predictions P-a..P-g, the list of the 1985 same-function absent-prime pairs |
| d3_prediction.py | source | 17117 | 2d667f701c93c9b292a062391bde465793b9fc700e5ed35a0f7ea6ba96242b62 | writes the prediction file (reads no array) |
| d3_prediction_log.txt | log | 719 | edbd6ce09848f03b8132c917c53b5dee6d058cf1bcdbdad0a737c610a5d3e6fc | counts printed while writing it (1885 / 921 / 409, 75 discriminants, 1985 pairs) |
| d3_lattice.py | source | 7452 | 4dfbd8731423c555b121a84253057ca1e87616f82482d79f4d8b38b89bcd6ab6 | library: presence rules, d-values, signs, exact hypergeometric and binomial tails, Jacobi symbol, fundamental discriminants (exact integers and fractions) |
| d3_scan.py | source | 5017 | c2c15f1a0818d89d48f5744d097ea2d515f1400833ea00182255b661378fab1a | library: memory maps of the shared and extra arrays, pair gather, first failing n, scan, order-3 clock |
| d3_nodes.py | source | 18743 | 2b3c153e526cd34b3127fb360c17bbf4eb1b37c8c99aa8b9b3f040ba3d261f7e | node runner: A clock, B scan of primes 5..1999, C D3 clauses 2 and 3, D D4, E D5, F P1 on new primes (R9), G closure-law control |
| d3_nodes_log.txt | log | 22853 | 10a3d651453bb98ac692f6cb596aaf4957f006a510fca6bddf494604c82302f1 | printed output of `d3_nodes.py` (run `run_9ep1wyn95gveqh267ak9psmzba`) |
| scan_pairs_4M.csv | data | 444000 | aed2c43d0b6cfe53baa189b12566a25d7449aff32d8c1f18bf1925a4066ca2df | 8700 admissible pairs (ℓ = 5..1999): r, t, K, matched prefix, sign, nonzero terms, break n, differences of both lanes, rule and P3 signs |
| d3_d4_d5_pairs_4M.csv | data | 5352 | bfd44aaaedb59d59a7f62b47c30871522ff56dc4cb3226ea034c8e3e0755e63f | 123 pair rows with a `node_sets` label: the 44 new would-be pairs of D3 clause 2 (D3new*), the 54 new pairs of D4 (D4new*), the 32 order-7 pairs of D5 at nz ≥ 3 (D5, D3new+D5) and 32 more at nz = 2 (D5nz2), with observed and rule signs |
| order3_clock_4M.csv | data | 1829 | ebe78ba8f62a794496a71eb4a8eddfe38df5f94075a717dddc6e20795bc9be64 | order-3 clock table ℓ = 5..337: K, M0, ε, first failure and difference of ψ and f |
| gen_extra.c | source | 9065 | 4adfcfb2d0852fe4faa2c0c952801c137696b8ae13c082ab65440eaddb27ae2d | C program (run with `nice -n 10`): the eight extra rows of step 0 in one lane |
| step0_gen_extra_log.txt | log | 875 | fb197b68825e06180c58e9636dbdce6c3d44cbce3eab9bccdc2522831d1ab098 | its printed output for both lanes (run `run_r6g0982cgsy0h683bb18x2cddf`) |
| d3_step0_check.py | source | 4378 | f076a7ac4d14a2d41685e444127b70d4f12d3a91729f3b78cdbe567a5408ed72 | exact Python-integer series on 0..2000 against all eight extra rows and the whole-window route comparison |
| step0_check_log.txt | log | 3027 | dee2cc9cc8427618a32021c7d20f91253c9bfbf0f8e4cad69d2feee3ecfcbcba | its output (run `run_p6rf127e1a11d8w48cfb4br256`): total differences 0, control 1 |
| d3_t2.py | source | 6320 | 65bad032c4bd44a99be835084ca69aa451ec8546bc88dbdbe12e655fb4368a43 | T2 of my record at q^4,000,000, every ℓ ≤ 1999 with (5/ℓ) = −1, with controls |
| t2_table_log.txt | log | 5433 | c1a2718c20d622b28cffb4ff571153b4fb42e0d3638d70f5b47e550b984ad729 | its printed output (run `run_933ajey8zym14mbaepnseyd6a8`) |
| t2_table.csv | data | 10929 | 009e01bc8f255617e655760ed41f74c82c4ab6de19a56596e800c1244293bc09 | per prime and pair: K, nz and first failing n at 1.4M and 4M |
| d3_repro.py | source | 9780 | 1bb2444ab23ee1772921c307b5d773f729ef99367fb7131bf9826ba3bd76567a | reproduces the register's published numbers at its own windows (my copy, with the two reading fixes of REPORT §3) |
| repro_log.txt | log | 8855 | 7b664c73e6109f0a29e00f70ec0a3d8d4557a3e96ca82ff7238f62f6be9a5970 | run 2 (`run_mf2xnmvx8em9v6md2cxn36xefx`): ALL REPRODUCTION CHECKS EQUAL: True |
| repro_log_run1.txt | log | 7581 | 2863a589ed65fc0fe0e737102a4504ef1eccb227f580de1a65f750c75baa5c4b | run 1: four DIFFERENT lines (three tail digits, one window K); kept as evidence of the reading differences |
| d3_followups.py | source | 9683 | fbb0c9965d92bd762977cce9d498ca4c543d43807991ebf24fb256b3d256b2e1 | next tests after the D5 fail (ℓ mod 7, c, pair type, further moduli), family C signs, defect by function |
| followups_log.txt | log | 10576 | 34f140923198ce7221aee48afad7cc00f74a78786dcdb125c0c0cd4c830d164b | its printed output (NEXT 1–3) |
| followups_classes.csv | data | 3912 | 0ff000ff0ab7aa976f9f003a27f391c41479e13b99169ba901c667c078eade21 | class tables behind NEXT 1 (same / opposite counts per class) |
| d3_followups2.py | source | 4554 | 4c8cd53887d03c8303abdabf3424d6567fa9648a0e7df4e7f37c2eceac217c6a | D4 form at nz = 1 and 2; character scan by pair type (300 candidates per type) |
| followups2_log.txt | log | 8333 | 4d6437c27b774722d6766234ea11224c0152ad41abcf0d2fbf83d16191af101a | its printed output (NEXT 4–5) |
| d3_why_break.py | source | 3966 | f99cf72576d9d3e28fb55d9ba7913ae3b10275dbaeb42e509359fcfde17062db | where the first failing n sits (H1 by function and n; H2 Jacobi symbols of the target index) |
| why_break_log.txt | log | 17520 | d4e8e7530ac87377c6435e19a1f5aafae7ed6d2b2b982a33cacaa3629a1a0ab5 | its printed output |
| d3_defect_form.py | source | 3017 | e932fdbb02693a216494d95f7f42e18e2f7fc4e6e25226e43c66f5c5cee4404b | the difference at a break against the expected value (H3) |
| defect_form_log.txt | log | 4297 | 8f644c1c25d84d33cdb4ec8af25d2157da7dcf7ec6a82a24dcf616e2af722733 | its printed output (H3 fails at 11 of 36 breaks) |
| d3_scope.py | source | 3924 | 2351836b7c462f0458a5cccef1394d63e6d7e66eff9a1675962cdc0da51b04fd | scope of P2 (range by nz threshold), of P3 (pair types, κ = −1 types, (s/ℓ) values) |
| scope_log.txt | log | 2379 | 70b7d0597094e4b1b70b4e1fa598573f22227bfd5dca6019eb02d9d8377d1d4a | its printed output |
| d3_post_checks.py | source | 6647 | d3c6b579e52043b8f0ee7892d9c65a8507f8bc455c4aea8c9ce93338fdbbb107 | κ = −1 pair-type profile; the register's four characters on the D5 sets (independent Jacobi symbol and discriminant list) |
| post_checks_log.txt | log | 2723 | a54f67a7268a2f4fd689f01ea1bc7051091473fabcab0b7ff256881cc1bb2b46 | its printed output (run `run_3kfv769cvzp42dgpn085agy0pw`) |
| d3_report_check.py | source | 3204 | 4023d905b9242647525db3b964f6553024dc2a1fcf2c261a3ecb9523222beabc | checks that every fenced line of `REPORT.md` is a whole line of a saved log and that every file name in it exists (text matching only) |
| report_blocks_check_log.txt | log | 1001 | a80f8c0ede26ca8fa8f4818c4b3ae54e7921e4bb2ddd33f984b38f4a6ac5783e | its output after the last edit of `REPORT.md`: 0 lines not found, 0 missing names (last run `run_bn48nvcbx4fjbxwgvq8am0696y`) |

Kept outside this folder (scratch, too large for it): `/home/claude/agents/postD3/extra_2147145001_4000000.bin` and `/home/claude/agents/postD3/extra_2147024881_4000000.bin` (128,000,032 bytes each = 8 rows × 4,000,001 u32 little-endian; rows 0 Q:φ0 and 1 Q:φ1 by the relations, 2 Q:φ0 and 3 Q:φ1 direct, 4 Q:f and 5 Q:ψ of order 3 direct, 6 Q:f by the closed form, 7 Q:ψ through θ4²), the compiled `gen_extra`, pilot files, and scratch copies of the scripts. The input arrays are not copied: `/home/claude/agents/_shared/arrays/ser_{2147145001,2147024881}_4000000.bin`.
