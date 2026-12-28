# MANIFEST for codexD9 (register node D9, observation P9: Dresden Codex numbers modulo 12)

Folder `/home/claude/results/codexD9/`. Kind: source = code, data = table or record, log = printed output of a run, report = prose. Sizes are exact bytes from the directory listing; sha256 from the files as they stand when this manifest was written. `hold/`: none (no birth data in this job).

Preregistration sha256 `0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43`; recomputed when this manifest was written: equal.

| file | kind | bytes | sha256 | what it is |
|---|---|---|---|---|
| `REPORT.md` | report | 51204 | `971926cff39d25386348e35d2379e86f38bceb682491a71b0deea14c6b1f7ead` | Results first (verdict table, failing numbers, D9a-D9e, slip test, BLOCKED B1-B3), verbatim printed output, setup, friction as tests, choices with undo, facts learned. |
| `D9_prediction.md` | report | 18411 | `0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43` | Preregistration written and hashed before any table number was factored: register quote, definitions, tables N1-N3 W1-W6 (core) X1-X7 S1 (reported) M1 M2 (controls), numeral convention, chance models, pass and fail rules for D9 and D9a-D9e, disclosures. |
| `D9_prediction_sha256.txt` | data | 83 | `8938d7802e08966087da593506dd72ddac7b43bdb308460633570df3563f359e` | sha256 of D9_prediction.md, recorded when it was written. |
| `D9_factor_tables.py` | source | 18637 | `9ca2d2a2f47979b94b899e61a04fb3574c08294c1a9008e17879976fa394b115` | Builds every table from the source files by the preregistered rules, factors every number exactly (sieve trial division; above 1e14 trial division to 1e6 with a residual below 1e12; edited 26 Dec 2026, see the fix note), writes the factor CSV, the summary, the primes file and the log. Usage: python3 -I D9_factor_tables.py <outdir>. |
| `D9_factor_table.csv` | data | 171163 | `8f0412f96723ab7bba361c72caaa2852079e04ccfe78fa8611cb72ad33b92831` | Every number of every table: table, tier, provenance, source, source reference, number, exact factorisation, primes above 7 with residue mod 12, offending primes (5 or 7 mod 12), verdict, method. |
| `D9_table_summary.csv` | data | 5761 | `19459bf7ff6d9a59e5e72800fbd5759e3542791ce795c85086d14f53b8e48b16` | Per-table counts: rows, distinct numbers, passes, fails, k primes from 11, chance models. |
| `D9_primes_found.csv` | data | 9125 | `cb8798f82ae611393e8ec034cd82c2f3a371e65fbc454654062074071a173130` | Every prime of 11 or more found in any table with its residue mod 12 (537 primes). |
| `D9_factor_log.txt` | log | 6109 | `43f7668443118df6e68d737ac6b5ec1eed789233cb29a4a44625171ee42fe812` | Printed output of the factoring run (per-table summary, failing numbers by table, methods used). |
| `D9_extensions.py` | source | 18289 | `f130a38088593457ce297b95e0d65ab5ad5159ca192170286683f247bcc1bb0e` | D9a star numbers, D9b Safe Basis lanes, D9c exact chances for the N1 sizes (inclusion-exclusion, unit-tested against enumeration), D9e exact tails against generic integers. Usage: python3 -I D9_extensions.py <outdir>. |
| `D9_lanes.csv` | data | 1086 | `b89573bf4f320a3f5f235efe28db503a9c829f633f0e0402d2cc6fa2163a1702` | Per table: how many numbers each Safe Basis lane 2, 3, 5, 7, 11, 13 divides. |
| `D9_star_check.csv` | data | 32042 | `fa860644dc606796252f4deff3be7b5574e4a8f9eb7314a1029b52357dac3f36` | For every prime of every table: residue mod 12, whether it is a star number S_n, least n with p dividing S_n. |
| `D9_N1_chances.txt` | data | 498 | `0bff84b69b46d77294493fabff276d0fc205fdfc80afc22d449dcbeb04454bdd` | Exact fractions of the D9c chances for the seven N1 sizes. |
| `D9_M3_by_table.csv` | data | 941 | `a259e7a6ff0c986a13692679b7de8ca5ab7cf4fe81ee1b34bf7921fe2b03263d` | D9e per table: observed passes, expected passes under uniform integers, exact upper and lower tails. |
| `D9_M3_exact_tails.txt` | data | 7924 | `e86ca1f9885e8a0ee36379fd64faf2206ec2c37f6d351434500ac9c6ad633bea` | Exact fractions behind the D9e tails. |
| `D9_extensions_log.txt` | log | 9308 | `3ae6bfb246fd9bff43fc66489607c7796ab32de5c6206919ab3ce6724cdc510f` | Printed output of the extension run (lanes, star numbers, unit tests, chances, tails). |
| `D9_slip_test.py` | source | 13133 | `3d7c8ef90ffb6bd8c9aabec896b68bd305e7c6ed663d5f6ca29da83aae5d76a0` | D9d slip test on his station CSV, the W2 lower steps, the W3 chain, N3 as k x 584 - c and the failing W6 numerals; hashes the cited page images. Usage: python3 -I D9_slip_test.py <outdir>. |
| `D9_slip_test_stations.csv` | data | 5777 | `06ad724e15264adc362de297e4c3843e0c5e5780190decf0f792a3ef32a4effd` | All 69 stations: transcribed and corrected upper, forward and backward votes, link values, class. |
| `D9_slip_test_log.txt` | log | 10808 | `c42db60774a6a3858cf8e70652300f682c65498093cf62524c4241d875bd6385` | Printed output of the slip-test run. |
| `D9_image_sha256.txt` | data | 2498 | `370109e5338b62f8d937a6e98cb8cd6f16215d2f16477142883c79d8cfe95981` | sha256 of the source PDF and of the page images extracted unchanged from it (PDF pages 24, 54 to 61, 68), with sizes and scratch paths. |
| `D9_image_readings.py` | source | 8938 | `2ebd6f0d6e3afd680584c05067f3cedac14b2a3bc752638bfe90569addc37dc6` | The by-eye numeral readings (12 test places, 8 calibration places, 2 F64 numerals) as typed observations; checks each page hash, converts to numbers, compares with transcribed and corrected values. Usage: python3 -I D9_image_readings.py <outdir>. |
| `D9_image_readings.csv` | data | 5029 | `1a85011c53d13244a15e28f2ac55864454950499f5e328492db658c30d66fc0a` | The readings with page, pixel box, enlargement, digits read, value, transcribed, corrected, comparisons. |
| `D9_image_readings_log.txt` | log | 3630 | `4df5a18b6438e0503e625f99c4905dcbf6490cbc7791470d55068be9bd8915d2` | Printed output of the readings run. |
| `D9_cofactors.py` | source | 1908 | `82c1ff0c846bde81f7828ebd0cd65e1f1e8e2ac22d298775414445083a635d19` | N1, N2, N3 as cycle number x cofactor with the cofactor factorisation and verdict. Usage: python3 -I D9_cofactors.py <outdir>. |
| `D9_cofactors_log.txt` | log | 2354 | `c9615cca12b06b3d72df199f5cea9716cbd00a66d87d6948e439dae0c3955bb2` | Printed output of the cofactor run. |
| `D9_rules_check.py` | source | 2048 | `18c1a744e8a87954c775fceac1e413bc9b14ec34e6ac05b7a498d1e8965d4a26` | Syntax-tree scan of the five analysis scripts for float literals, true division, float() calls, math or numpy float calls and three-argument pow. Usage: python3 -I D9_rules_check.py <outdir>. |
| `D9_rules_check_log.txt` | log | 739 | `38260b26df6b9a0c4d7c76ab75f8f1190224f42064be5374d7386853d9e0088e` | Printed output of the scan on the edited scripts (three-argument pow calls 0). |
| `D9_factor_log_first_run.txt` | log | 6109 | `42207c6f5754f0b76c82b10c81b06f9717eb49a49a35cc054c6bb3a88e198874` | The agent's first-run printed log of the factoring script (before the 26 Dec 2026 edit; differs from the current log only in the order of the methods line). |
| `D9_rules_check_log_first_run.txt` | log | 759 | `ace7afbb9daaacd8a59e0edaaeb69ffc43cf8c31202d727a936d801aad44e58a` | The agent's first-run scan (one three-argument pow found). |
| `D9_FIX_NOTE_2026-12-26.md` | report | 2746 | `431773209e96a0d23bd90ea4d40e3d4c7364d0c888f7c15b378a167dcf96933c` | Coordinator note: the one pow, why no row reached it, the fix, and the byte-identity check. |
| `MANIFEST.md` | report | 7872 | (this file) | This manifest. |

Files: 30 including this manifest; bytes of the other 29: 417057; largest `D9_factor_table.csv` 171163 bytes; every file is under 2 MB.

Run order (each script: `python3 -I <script> /home/claude/results/codexD9`, single process): `D9_factor_tables.py`, `D9_extensions.py`, `D9_slip_test.py`, `D9_cofactors.py`, `D9_image_readings.py`, `D9_rules_check.py`. The first five stop if the preregistration hash differs from `D9_prediction_sha256.txt` (`D9_cofactors.py` checks without printing); `D9_rules_check.py` only reads the scripts.

Inputs read (not modified): the register text, the dccms station CSV `stations_from_his_halfcycle_zip.csv`, `shell_columns_proposed.csv`, `per_page_reading.csv` and the other files named in section 3 of `D9_prediction.md`; the source PDF `/home/claude/agents/_shared/uploads_named/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf` (sha256 `ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`). Scratch outside the deliverables: `/home/claude/agents/codexD9/pages/` (page images extracted unchanged) and `/home/claude/agents/codexD9/view/` (crops and integer enlargements used only for reading; nothing drawn on them).
