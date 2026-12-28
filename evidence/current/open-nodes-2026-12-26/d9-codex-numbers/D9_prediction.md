# D9 preregistration: the Dresden Codex numbers modulo 12 (register node D9, observation P9)

Agent codexD9. Written 2026-12-26 before any number of any table below was factored by this agent. The file is hashed as stored; the hash is in `D9_prediction_sha256.txt` and is printed in the run that wrote it. Every later cell checks that hash before it reads a number.

## 0. The node, in the register's own words, and plain definitions

Register (Working laws: mock theta closure structure and the star lattice, Part VI, node table), node D9 "Codex numbers": "Factor every number of the transcription's table; prediction: every prime factor above 7 is = +-1 mod 12". Needs: "the transcription's numbers, from the researcher". Pass: "Holds on all numbers". Fail: "A prime factor = +-5 mod 12 above 7 (17, 19, 29, 31, 41, 43, 53, 67, 79, 89 and so on): the hypothesis is dropped". Status there: PENDING.
Observation P9 (the same register): the numbers 260, 365, 584, 780, 819, 11960 and 18980 factor over the lanes 2, 3, 5, 7 and the primes 13, 23 and 73, all = +-1 mod 12; 13 = S_2, 73 = S_4, 35113 = 13*37*73 = S_77 (star numbers S_n = 6n(n-1)+1).

Plain words used below. D9 = the test node; P9 = the observation it tests. A prime "above 7" is a prime p >= 11. "+-1 mod 12" means p mod 12 is 1 or 11; "+-5 mod 12" means p mod 12 is 5 or 7. By register law S4 a prime p >= 5 divides some star number S_n exactly when p = +-1 mod 12 (the register calls such a prime bright, the others dark). A "table" below is a named set of numbers taken from one source by one rule. A number is counted once per table in the verdict; its rows are kept.

## 1. Prediction (the register's, unchanged)

Every prime factor above 7 of every number of every table in section 3 is = +-1 mod 12.

## 2. The transcription's table was not attached: what Claude did (Claude's choices, each with its undo)

The researcher's own transcription table of the codex numbers (asked for on 5 Dec 2026 from the 78-page facsimile) is not among the files given to this job. Claude's choice: gather every Dresden Codex number table that exists in the files here, keep the numbers the files present as written on the pages (his transcription, pixel readings, page reads) apart from the numbers the files name as codex periods and spans, and from numbers computed by our arithmetic, and report each table separately. Undo: the factor CSV carries the table id on every row, so any other choice of tables is a re-count of that CSV.
Verdict set ("core", Claude's choice): tables N1, N2, N3 and W1 to W6 below. Everything else (sections 3.2 and 3.3) is reported and is not in the D9 verdict. Undo: recount the CSV with another set.

## 3. The set of numbers (tables, files, rows; fixed here)

Input files (sha256 of each, as read by this agent):
- register text (Part VI P9, node D9): `/home/claude/agents/_shared/Working_laws_register_pdf_text.txt` sha256 `def3432d3fc68e5fe16fd12fe11c4e7a424d2b970182299696e39db0dddbb442`
- eclipse station transcription CSV (69 stations): `/home/claude/skyelabz210/dccms/research/dresden_theory_of_one_reading/data/stations_from_his_halfcycle_zip.csv` sha256 `b8953c3cd3856178b7101a09b6247c234efb174baba35648590b301e0a1d0182`
- shell_columns_proposed.csv: `/home/claude/skyelabz210/dccms/research/dresden_shell_tool/data/shell_columns_proposed.csv` sha256 `1de57a493be633b819c5c3562bb351d899aba88f0e17fb360e41bc42e52bf5cb`
- black_groups_levels.csv: `/home/claude/skyelabz210/dccms/research/dresden_color_lanes/black_groups_levels.csv` sha256 `d8b5017cacec0db545dccfeecf24bbc4c252f56e59a92340a5c0598b3ac05aa9`
- codex_values.csv: `/home/claude/skyelabz210/dccms/research/dresden_monuments_registers/data/codex_values.csv` sha256 `258f56d16612b98f07463357654a060fc0a43e95cad21889fb31055a2679773b`
- monument_values.csv: `/home/claude/skyelabz210/dccms/research/dresden_monuments_registers/data/monument_values.csv` sha256 `91d2515e00e1eab6512c868895b8bd2bcf89b6b8dd1292a7992b7ed86d1f2322`
- integers_and_periods.csv: `/home/claude/skyelabz210/dccms/research/dresden_monuments_registers/data/integers_and_periods.csv` sha256 `9842b0123e5755d93924685fd6fb7eb912a89fc8034b2d395f7acfc69ccb643b`
- per_page_reading.csv: `/home/claude/skyelabz210/dccms/research/dresden_theory_of_one_reading/per_page_reading.csv` sha256 `935fa97172da1009dd5151158683340ae1d29d055515656475c37b46178c795e`
- READING.md: `/home/claude/skyelabz210/dccms/research/dresden_theory_of_one_reading/READING.md` sha256 `f55381ab34bd53a2becbea437d94b45163d3ae2350b5533fbaf15b2f8bc88643`
- README.md (dccms): `/home/claude/skyelabz210/dccms/README.md` sha256 `49537a0bf40d656edcfffcf15a69f8b021a66171bd54d11420a2fd1c7bdce63c`
- CODEX_PIECES.md: `/home/claude/skyelabz210/dccms/research/dresden_codex_pieces/CODEX_PIECES.md` sha256 `6491031b813a8d8b366cb91a8c6d4b0e8b813d82e4ca5c1eecf654c45125f2b0`
- shell tool FINDINGS.md: `/home/claude/skyelabz210/dccms/research/dresden_shell_tool/FINDINGS.md` sha256 `1c0f82e6cfa070a8a2c2bdb875969f5c88f01f6ad347e65ba563083106567901`
- shell_signs_F24.md: `/home/claude/skyelabz210/dccms/research/dresden_shell_tool/notes/shell_signs_F24.md` sha256 `eff2728b661839ef8ca3bbf1c2f67f178c1d1228b795dc38f2d500c25d411b80`
- follow_the_front_report.md: `/home/claude/results/follow_the_front_report.md` sha256 `4d6c239da0bc5b1babe4e96f4917554ab93981357e841e95d3eaa57af3861e80`
- venus_table_against_sky.csv: `/home/claude/results/venus_table_against_sky.csv` sha256 `32b6f7f3521fbdc744ea96fdee94b9e1c2ed8e1c632168f9bf3c40ba258edf6e`
- dresden_codex/src/lib.rs: `/home/claude/skyelabz210/dccms/dresden_codex/src/lib.rs` sha256 `fde925d39c7cc7f38e283b669396d21a99cfa1460d7835267e46493ba352d315`
- dccms_atlas/src/lunar.rs: `/home/claude/skyelabz210/dccms/dccms_atlas/src/lunar.rs` sha256 `93ff2276289e2fe241535bda455ef514e2ccf1e22e386c861d3e904db825103d`
- dccms_atlas/src/engines/venus_table.rs: `/home/claude/skyelabz210/dccms/dccms_atlas/src/engines/venus_table.rs` sha256 `e9587409b5572ba156bd3c879d112b908672853d423ac5c1b0e7283067a823c5`
- dccms_atlas/src/engines/long_count.rs: `/home/claude/skyelabz210/dccms/dccms_atlas/src/engines/long_count.rs` sha256 `2cb9a668af28f4733bf9e59deed2930b274792bd5c99ff448fc7c62fca0afe9b`
- WDL 11621 facsimile PDF (source of every page image): `/home/claude/agents/_shared/uploads_named/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf` sha256 `ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`

### 3.1 Core tables (the D9 verdict)

N1 "the register's P9 list": 260, 365, 584, 780, 819, 11960, 18980 (register text, Part VI P9). 7 numbers.
N2 "his closing spans and cycles": 260, 365, 584, 780, 819, 1820, 2920, 7280, 11960, 18980, 37960, 58240 (dccms README.md finding 4 "every closing span read (260, 780, 1,820, 2,920, 7,280, 11,960, 18,980, 37,960, 58,240)" with "365 ... 584"; CODEX_PIECES.md section 1 cycles {260, 365, 584, 819}). 12 numbers.
N3 "F24 correction numbers": 33280, 35620 (per_page_reading.csv row PDF 24: "corrections 33,280 = 57x584-8 and 35,620 = 61x584-4"), 68900 and 185120 (follow_the_front_report.md section 2: 4.12.8.0 = 33280, 9.11.7.0 = 68900, 1.5.14.4.0 = 185120; the standard reading, not read from the image). 4 numbers.
W1 "eclipse table, written upper numbers": column `transcribed_upper` of stations_from_his_halfcycle_zip.csv, every row that holds an integer (68 of 69 stations; station 27 is "?"). His transcription of the 69 stations of F51 to F58 (PDF 54 to 61).
W2 "eclipse table, written lower steps": column `transcribed_lower_step` of the same file, every row (69 of 69).
W3 "Venus pages F46 to F50, steps and running totals": the four steps 236, 90, 250, 8 and the twenty totals 236, 326, 576, 584, 820, 910, 1160, 1168, 1404, 1494, 1744, 1752, 1988, 2078, 2328, 2336, 2572, 2662, 2912, 2920 (follow_the_front_report.md section 2 table; the sixteen on F47 to F50 were read by eye from the page images in that run, the four on F46 and the four steps are in per_page_reading.csv). 24 numbers (20 distinct totals and 4 steps; 8 and 236 appear in both).
W4 "F24 right-hand table and ring number": the twelve numbers 2920 x k, k = 1 to 12, as the shell-tool note reads them by eye (shell_signs_F24.md): 8.2.0 = 2920, 16.4.0 = 5840, 1.4.6.0 = 8760, 1.12.8.0 = 11680, 2.0.10.0 = 14600, 2.8.12.0 = 17520, 2.16.14.0 = 20440, 3.4.16.0 = 23360, 3.13.0.0 = 26280, 4.1.2.0 = 29200, 4.9.4.0 = 32120, 4.17.6.0 = 35040; and the ring number 6.2.0 = 2200 (READING.md section 4.2). 13 numbers.
W5 "F63 to F64 lower tables": 91, 182, 273, 364, 455, 546, 637, 728 (shell-tool FINDINGS.md item 3, "[pixel, check]"). 8 numbers.
W6 "positional numerals proposed from the recorded groups": column `value` of shell_columns_proposed.csv, every row with a non-empty value above 0 (22 rows).

### 3.2 Reported beside the verdict, not in it (derived by his audit or ours, or from the literature, or not Dresden)

X1 `corrected_upper` of the station CSV (69 rows; his corrected chronology, the running sum of X2).
X2 `corrected_advance` of the station CSV (69 rows; 177, 148, 178).
X3 `transcribed_upper_advance` of the station CSV (66 numeric rows; differences made by his script; absolute value factored).
X4 Dresden Codex Long Counts: rows with site "Dresden Codex" in codex_values.csv, integer = |n_days_from_creation| (23 rows; scholarly readings from the literature, converted by the file).
X5 codex-related rows of integers_and_periods.csv: DRS_SERP_PRE, "819-day count", "4 x 819 (four stations)", "20 x 819 (Linden and Bricker calendar)", "Venus-Mercury almanac, Dresden 30c-33c", "Calendar Round", "eclipse table total (codex)".
X6 period constants written into the Rust sources: every `pub const NAME: u64 = <integer>;` in dresden_codex/src/lib.rs, dccms_atlas/src/lunar.rs, engines/venus_table.rs, engines/long_count.rs (45 constants; the README says they are written into the source, not read from the pages).
X7 `table_maya_day` of venus_table_against_sky.csv, distinct values (527; sums made from the start 9.9.9.16.0 and the table steps).
S1 digit tier: column `value` of black_groups_levels.csv (1772 bar-and-dot groups). A single place holds 0 to 19, so the only primes above 7 it can carry are 11, 13, 17, 19; 17 and 19 are +-5 mod 12. Reported as counts only: Claude's choice not to put single-place digits in the verdict, because the digit alphabet itself contains 17 and 19, so the table-level prediction cannot be a statement about a digit. Undo: count the 17s and 19s as fails.

### 3.3 Control set (not Codex)

M1 monument intervals from integers_and_periods.csv: XUL_A (Xultun Number A), PAL_LOUNS, TIK_10_DN_grofe, "Palenque lunar unit, 81 months", "lunar unit, 149 months (Wikipedia)", "six lunar months (Coba backward count)", "Tortuguero DN 3.8.3.9.2", "Piedras Negras St. 14 to St. 16 interval", "Piedras Negras St. 25 to St. 26 interval", "Tikal 5.0.0.0.0 to 9.16.15.0.0".
M2 monument Long Count day numbers: `n_days_from_creation` of monument_values.csv with absolute value below 3.317e24 (81 rows; 1 rows at or above the limit are not factored).
Purpose: M1 and M2 are Maya numbers that are not in the Dresden Codex; X4 against M2 shows whether the pass rate of the codex dates differs from other dates. They never enter the Codex verdict.

Not tables: white_field_ledger.csv, white_gradient_follow_out.* (pixel and colour measurements), lock_atlas_*.csv (Ramanujan sequences) hold no codex number; chain_items.csv holds counts of links and bulges (not codex numbers); red_lane_moduli.csv and dot_rings.csv hold test moduli and dot counts. None is factored.

## 4. Convention for positional (bar-and-dot) numerals

A numeral a.b.c.d.e is read with place values 1, 20, 360, 7200, 144000 from the right (the third place is 18 x 20 = 360, every higher place is 20 times the one below). Example: 1.13.4.0 = 1*7200 + 13*360 + 4*20 = 11960; 6.2.0 = 6*360 + 2*20 = 2200; 3.4.8 = 1168. The integers factored are the ones the files give (value, n_days_from_creation) or, for the numerals in N3, W4 and W5, the numeral converted by this rule and checked equal to the decimal printed beside it in the source (the check is asserted in the run). Provenance classes kept apart in every CSV row: WRITTEN (his transcription or his pixel reading of the page), NAMED (a period or span his files name as a codex number), DERIVED (a sum, difference or conversion made by his audit or ours), LITERATURE (a published reading), CONTROL (not Dresden), CODE (constant in his Rust source).

## 5. Chance model (exact; no floating point)

k_T = the number of distinct primes p >= 11 that divide at least one number of table T; K = the same over the union of the core tables. Model M1 (the register's): each such prime is +-1 mod 12 with probability 1/2, independently, so k primes all agree with probability 2^-k. Model M2 (exact density): k distinct primes drawn without replacement from the N primes in [11, P_T] (P_T the largest prime factor found in T), B of which are +-1 mod 12: probability C(B,k)/C(N,k). Model M3 (generic integers, reported for the pass rate): each number n of a table is an independent uniform integer in [1, n]; b(n) = (count of integers m <= n whose prime factors above 7 are all +-1 mod 12)/n; the table's expected passes is the sum of b(n) and the exact upper-tail probability of the observed pass count is computed as an exact rational. k is stated per table and in total after the run; M1, M2 and M3 are reported for every core table.

## 6. Pass and fail (as in the register), verdict rule

Per table: PASS if the prediction "holds on all numbers" of that table; FAIL if any number of the table has a prime factor = +-5 mod 12 above 7 (the failing number, its factorisation and the offending prime are listed). Overall D9: PASS only if every core table passes; FAIL if any core table fails (the register says the hypothesis is then dropped; a failed node "does not close an item: it says what to change and what to run next", so each FAIL is followed by the slip test D9d and the structure test D9e below).

## 7. Extension tests (nodes; prediction written first)

D9a Star numbers. Claim: every prime p >= 11 found in the core tables with p = +-1 mod 12 is a star number S_n or divides some S_n with n <= 10,000; none with p = +-5 mod 12 does. Test: exact S_n = 6n(n-1)+1 for n = 1 to 10,000; for each such prime p <= 10,000 find the least n with p | S_n, and whether p = S_n for some n; for p > 10,000 report the same search and mark it range-limited. Written first: 13 = S_2, 37 = S_3, 73 = S_4 are star numbers; 11 divides S_5 = 121 and 23 divides S_7 = 253 and neither is a star number. Pass: for every found p <= 10,000, (p divides some S_n, n <= 10,000) iff (p mod 12 is 1 or 11), no exception. Fail: any exception.
D9b Safe Basis lanes. Claim: the numbers use the lanes 2, 3, 5, 7 and 13 and not 11 in the register's list and the spans. Test: per table, how many numbers are divisible by each of 2, 3, 5, 7, 11, 13, and which numbers are divisible by 11. Written first: lane 11 divides no number of N1 or N2 (dccms READING.md section 5: "No span is divisible by 11"; the one 11 found sits in 2,200). Pass: lane 11 divides no number of N1 or N2. Fail: it divides one. The lane counts of every table are reported.
D9c Primes above 13. Claim: 13, 23 and 73 are the only primes above 7 in N1 (so 23 and 73 the only ones above 13), and not in the whole core set. Test: the prime sets per table and in the union; exact chances for N1: (a) all seven numbers 13-smooth apart from 23 and 73 (S = {2,3,5,7,11,13,23,73}-smooth), each number an independent uniform integer in [1, n]; (b) the set of distinct primes above 13 over the seven numbers has at most two members (any two primes; exact by inclusion-exclusion over smooth counts); (c) 2^-3 and the exact hypergeometric value of model M2. Pass: the primes of N1 above 7 are exactly {13, 23, 73}. Fail: any other prime appears. The chances are reported, with no threshold.
D9d Slip test for a failing written number (the goal: find out why). For each failing number of W1 and W2: (i) chain test, using only his transcription: the chain says upper(i) - upper(i-1) = lower_step(i); record whether it holds at the station (data-level evidence); (ii) whether the transcribed value differs from his corrected value at that station; (iii) the corrected value's own factorisation (reported, not used to decide). Written first: every failing W1 number that differs from its corrected value sits at a station where the chain is broken (a slip is a one-numeral difference that breaks the chain), and every failing W1 number that equals its corrected value is not a slip. Pass: both hold. Fail: a failing number that differs from its corrected value with an intact chain, or an equal one with a broken chain. Image test, bounded by time: only the unaltered embedded JPEG of the facsimile page (extracted from the PDF above by pdfimages -j; sha256 recorded; no drawing, no overlay); stations are placed on pages by his leaf code with PDF = F + 3 for F29 to F60 (README page key); pass if the numerals read at the place give the corrected value and not the transcribed one; BLOCKED if they cannot be read at 684 x 1350 px, with what would unblock it (his own photographs of the strip).
D9e Pass rate against generic integers. Claim: a core table whose numbers are structured has a pass count above what independent uniform integers of the same sizes give (model M3). Pass for a table: exact upper-tail probability below 0.05/9 (Bonferroni over the nine core tables). Fail: not below. Reported for every table with its observed and expected passes.

## 8. Disclosures made before the run

While surveying the files (reading, not factoring) Claude noticed by mental arithmetic that 178 = 2 x 89 (89 = 5 mod 12), that CODEX_PIECES.md prints 6,586 = 2 x 37 x 89 and 6,585 = 3 x 5 x 439, and that 35,620 = 260 x 137 (137 = 5 mod 12). So Claude expects the literal verdict FAIL if W2, W1 or N3 are in the set. No table was chosen or dropped because of these numbers; the tables are fixed above by source and column. The run may contradict any of this.
No float is used on any path that produces a result. Factoring is by trial division with a sieve of primes to 10^7 (exact), with Pollard rho and a deterministic Miller-Rabin base set only for cofactors above 10^14 (proven for n < 3.317e24); the method is a column in the CSV. Claude's choice; undo: drop the rows marked rho.
