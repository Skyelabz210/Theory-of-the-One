# D9: the Codex numbers modulo 12 (agent codexD9)

Record date: 26 to 27 December 2026. Agent codexD9 wrote a complete report, `REPORT.md`, and a manifest, `MANIFEST.md`; both are kept as the agent wrote them. This README restates the result in the wording the researcher asked for on 27 December 2026 for all Dresden Codex work. It adds no number of its own: every number below is in `REPORT.md` (section numbers are given).

## How to read the verdicts in this folder

Register node D9 asks whether the numbers of the Codex tables avoid prime factors above 7 that are 5 or 7 modulo 12 (the register's rule, written before the run: such a prime factor above 7 drops the hypothesis). The agent applied that rule to the number tables it collected (the list is in `REPORT.md` section 1.1). Two limits belong to every line below:

- The reading is of **number rows**. The dots and bars drawn on the pages, the pictures around them and the whole page (what the scene shows, which paint lies over which, its narrative) were not analyzed in this pass, apart from the 20 numeral places of the image test in the last section.
- His transcription table was not among the files of the job (the report's block B1). The agent gathered the number tables that exist in the files it had (the register's own lists, his station CSV, his page-reading notes and the proposed shell columns), and chose which of them make the verdict set ("core", the agent's choice, with its undo in the preregistration, section 2). Another choice of tables is a recount of `D9_factor_table.csv`, whose rows carry a table id.

So where the report says FAIL "on the register's literal rule", this README says: **not supported by this reading of the number rows**. That is not a finding against the Codex, a page or the work, and it drops nothing. What the pictures and the whole page say about those numbers is for him to judge, and where a number is to be discredited the picture has to be shown with what was read and why.

## Results as the report states them (section 1)

| item | result | grade |
|---|---|---|
| the register's rule, every table passing (1.1) | 4 of the 9 core tables carry no such prime and 5 do: N1 7 of 7 numbers, N2 12 of 12, W4 13 of 13, W5 8 of 8 carry none; N3, W1, W2, W3, W6 contain numbers that do (3 of 4, 32 of 68, 1 of 4, 5 of 23, 4 of 18). Over the union of the core tables 45 of 146 distinct numbers carry one; 66 distinct primes of 11 or more occur | ARITHMETIC |
| the register's own numbers (N1) | the primes of 11 or more are exactly 13, 23 and 73 | ARITHMETIC |
| D9a, star numbers | PASS: all 66 core primes of 11 or more tested; of the 65 up to 10,000 the 33 bright ones each divide some star number S_n and the 32 dark ones none (search n = 1 to p, a full period); the one prime above 10,000, 10,039 (7 modulo 12), searched over n = 1 to 10,039, divides none; no exception to "divides some S_n exactly when 1 or 11 modulo 12" | ARITHMETIC |
| D9b, Safe Basis lanes | PASS: lane 11 divides no number of N1 or N2 (the other lanes do) | ARITHMETIC |
| D9c, primes above 13 | PASS on N1 (only 23 and 73 above 13); over the whole core set 64 of the 66 primes are above 13 | ARITHMETIC |
| D9e, pass rate against generic integers | PASS for N2 and W4 only, at the threshold written before the run (1/180) | ARITHMETIC |
| D9d, the slip prediction (1.5) | not supported at the places read: the page shows the transcribed numeral at 12 of 12 test places and the corrected value at 0 of 12; 8 of 8 calibration places read as written | OBSERVED |

What the agent found common to the tables that carry no such prime (1.3; the explanation is HYPOTHESIS_ACTIVE, the counts ARITHMETIC): every number of N1 and N2 is a cycle number (260, 365, 584 or 819) times a cofactor with primes only in {2, 3, 7, 23, 73}; W4 is 2920 times k and W5 is 91 times k. In the comparison with independent uniform integers of the same sizes (D9e, 1.4) only N2 and W4 have a pass count above the generic rate at the threshold; the upper tails for the others are N1 0.015057, N3 0.868563, W1 0.250895, W2 0.643001, W3 0.030042, W5 0.025821 and W6 0.071929. That compares number rows only.

## What is not settled, written as tests (from the report's BLOCKED list, 1.6)

| node | what is needed | test, once it is | gate |
|---|---|---|---|
| B1 | his transcription table, one number per row with page and row | add its table definition to `D9_factor_tables.py` (every row already carries a table id) and rerun | the same counts per table as section 1.1, on his table |
| B2 | a sharper scan or his photograph of page F24 (PDF page 24) with the pixel region of each numeral | read 35620, 68900 and 185120 on the page | the page shows the numeral as written, or another value, at each place |
| B3 | his group-to-numeral map for the three groups behind 380, 1806 and 55339760 | read those three numerals on their pages | same |
| whole-page snapshot | none; not run | for the pages that carry the tables above, first write what the scene shows, its depth and its narrative, then re-read the numbers inside that frame | his judgment of the whole page; this is the step the number rows cannot replace |

## Files

`MANIFEST.md` lists every file with size and sha256. The preregistration `D9_prediction.md` (sha256 `0f9121ecc0f66f6c92b066dde408019e0360dbddc8e1114b0fde11d95c745f43`) was written and hashed before any table number was factored; its hash is recomputed in `MANIFEST.md`. `D9_factor_table.csv` holds every number with its exact factorisation; `D9_image_readings.csv` the 20 numeral places read on the page images; `D9_image_sha256.txt` the sha256 of the source PDF (`ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`) and of each embedded page JPEG the readings used, written out unchanged. The page images are not in this folder (they are the PDF's own pages; the hashes identify them).

`D9_FIX_NOTE_2026-12-26.md` is the coordinator's note on one change made to the agent's script after it returned: the Miller-Rabin and Pollard-Brent helpers, which held a three-argument `pow` and which no row ever called, were removed. The three output tables are byte-identical to the agent's; the log differs only in the order of one "methods used" line. The agent's own log of the first run is kept beside the rerun.
