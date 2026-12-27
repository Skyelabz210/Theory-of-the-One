"""ramB_make_manifest.py -- builds ramB/MANIFEST.md: every deliverable in ramB/ with its kind (report | data | source | log), its size in
bytes (os.stat, printed by the cell) and what it holds.  Run inside a Claude Science cell whose working folder is /home/claude/results/ .
The descriptions are typed here.  Every number in them (row counts, totals, the number of cells in the index) is read from the saved files
by this script, printed, and put into the text; the words paragraph is copied from REPORT.md.  The script stops with an error if a file of
ramB/ has no description or a described file is missing, and checks the rules for deliverables (name characters, size below 2 MB).
MANIFEST.md lists itself; its own size is found by writing it until the size written equals the size on disk."""
import os, glob, csv, re, collections

D = 'ramB'
LIMIT = 2 * 1000 * 1000          # each deliverable below 2 MB (the stricter reading of the rule)


def table(name):
    with open(f'{D}/{name}', newline='', encoding='utf-8') as fh:
        rows = list(csv.reader(fh))
    return rows[0], rows[1:]


def commas(n):
    return f'{n:,}'


F = {}
h, r = table('D6_live_counts_1e6.csv')
F['d6_rows'] = len(r)
F['d6_products'] = len({x[h.index('product')] for x in r})
F['d6_lanes'] = len({x[h.index('lane')] for x in r})
h, r = table('D7_thin_rows_1e6.csv')
F['d7t_rows'] = len(r)
dropped = [x for x in r if x[h.index('verdict')].startswith('DROPPED')]
F['d7_dropped'] = len(dropped)
F['d7_first_csv'] = '/'.join(sorted({re.search(r'address (\d+)', x[h.index('first_nonzero')]).group(1) for x in dropped}))
why = open(f'{D}/D7_why_log.txt', encoding='utf-8').read().split('\n')
F['d7_first_why'] = next(re.search(r'together at address (\d+)', ln).group(1) for ln in why if 'in the two classes together at address' in ln)
h, r = table('D7_atlas_rows_1e6.csv')
F['d7a_rows'] = len(r)
c = collections.Counter(x[h.index('row_at_2000_addresses')] for x in r)
F['d7a_status'] = ', '.join(f'{c[k]} {k}' for k in sorted(c))
h, r = table('D8_reads_by_test.csv')
F['d8r_rows'] = len(r)
F['d8r_past'] = commas(sum(int(x[h.index('past')]) for x in r))
F['d8r_read'] = commas(sum(int(x[h.index('read')]) for x in r))
h, r = table('D8_rung_histogram.csv')
F['d8h_rows'] = len(r)
h, r = table('D14_squares_s21_line.csv')
F['d14_rows'] = len(r)
idx = [ln for ln in open(f'{D}/cells_index.txt', encoding='utf-8').read().split('\n') if ln.startswith('run_')]
F['idx_n'] = len(idx)
F['earlier_n'] = sum(1 for ln in open(f'{D}/earlier_cells_outputs.txt', encoding='utf-8').read().split('\n') if ln.startswith('=== Cell '))

rep = open(f'{D}/REPORT.md', encoding='utf-8').read().split('\n')
i = next(k for k, ln in enumerate(rep) if ln.startswith('Words, on first use.'))
j = i
while j < len(rep) and rep[j].strip() != '':
    j += 1
WORDS = ' '.join(ln.strip() for ln in rep[i:j])

WHAT = {
    'MANIFEST.md': 'This file.',
    'REPORT.md': 'The report. Results first (section 1), then setup and contract controls, one section each for D6, D7, D8 and D14 with verbatim excerpts of what the cells printed, cross-checks with the evidence folder, slips of mine, friction in the harness as tests, choices with their undo, rule conflicts, proposed test nodes (PENDING), suggestions for memory, the numbers computed while building it, files.',
    'D6_live_counts_1e6.csv': 'D6 table, {d6_rows} rows = {d6_products} products x {d6_lanes} lanes. Per row: addresses, multiples of the lane and the non-zero readings at them, the forced flag and the live addresses at the multiples (1,000,000 addresses), the same two at 20,000 addresses, whether the class is the same, the lane mod 4 and mod 3.',
    'D7_atlas_rows_1e6.csv': 'Atlas rows of the nine products at 1,000,000 addresses, {d7a_rows} rows (against the 2,000-address atlas: {d7a_status}; the rows that are gone are listed in D6_D7_verdicts_log.txt). One row per product, value lane and class modulus; the last column says whether the row was kept or narrowed.',
    'D7_thin_rows_1e6.csv': 'The thin atlas rows of the 2,000-address atlas, {d7t_rows} rows, each read again at 1,000,000 addresses: live addresses at both sizes, non-zero readings in the classes, the first non-zero reading, the verdict (lock or dropped). For the {d7_dropped} dropped rows the column first_nonzero holds address {d7_first_csv} (class 5 only: my slip); the first over both classes is address {d7_first_why} (D7_why_log.txt).',
    'D8_reads_by_test.csv': 'D8 result per test, {d8r_rows} rows; {d8r_past} integers past the first lift, {d8r_read} read. Per row: integers past the first lift (past), read, reads at lifts 2, 3, 4 and 5 or above, differences from the judge, wrong-lift reads, pending, seconds, error.',
    'D8_rung_histogram.csv': "The judge's count of the integers of each test by the lift that holds them ({d8h_rows} tests; the column names say rung): integers, zero, past the first lift, largest digits, highest rung, counts by rung, the earlier run's counts, agreement, judge seconds.",
    'D14_squares_s21_line.csv': 'The {d14_rows} coefficients of the line for s = 21 (42 squares): the exponents b and a of f^b(-q) f^a(q^2), the coefficient as read by the contract, the lift that read it, the judge integer, the coefficient reduced by the common factor 2, whether the read equals the judge.',
    'ramB_gen_wide.c': 'C generator: the nine named products of paper 18 (R18-0221, R18-0229) on one tray (one modulus M) at addresses 0 to N-1; integers only, one reduction per step on the tray\'s own modulus. Build: gcc -O3 -march=native -o ramB_gen_wide ramB_gen_wide.c. Use: ramB_gen_wide M N OUTDIR.',
    'ramB_d6_d7_analysis.py': 'Analysis code of D6 and D7: reads the tray files that ramB_gen_wide.c wrote (load_product), the phase locks between trays (phase_locks), the reading of a lane (lane_reading), the live addresses (live_other), the D6 rows (d6_rows), the atlas rows (atlas_rows) and their class lock, thin or support (classify).',
    'ramB_bigtray.py': "Trays above the first lift: readings as Python integers in object arrays; a product on a tray is one Kronecker-packed multiplication with every slot reduced on that tray's own modulus; series inverse by Newton steps; star_moduli(t), with_trays(mods), a patched copy of the harness class T, ladder_read and needed_rung.",
    'ramB_d8.py': "Node D8 code: read_at (the admission of one reading at a lift by the contract's State.admit), need_rung (how far the ladder has to go, from the judge) and run_test_ladder (one test, one lift at a time while any reading is refused).",
    'ramB_d14.py': 'Node D14 code: setup_lines, orders_at_cusps and run_d14 (the multiply-add of the squares line on the trays, the coefficients read at the boundary by the contract, a coefficient past the first lift read at the next lift).',
    'ramB_make_report.py': 'Builds REPORT.md and REPORT_build_log.txt from the saved files. The prose of the report is typed in it; the excerpts are spliced from the saved files; the numbers that the prose computes itself are computed in it with integer arithmetic.',
    'ramB_check_report.py': 'Checks REPORT.md against the files that its excerpts and numbers come from: every excerpt line verbatim and every gap marker true, the numbers of the prose, the words that the rules forbid or that hedge, file names and sizes. Writes REPORT_provenance_log.txt.',
    'ramB_make_manifest.py': 'Builds this file. The descriptions are typed in it; the row counts, the number of cells and the sizes are read from the saved files; the words paragraph is copied from REPORT.md.',
    'D6_D7_run_log.txt': 'Printed output of the D6 and D7 cell at 1,000,000 addresses: contract controls, setup, generator times, the phase locks of the nine products, the lanes with their live counts, the D7 rows. Its D6 verdict line says FAIL: my slip (the definition of section 6.3 was not applied), corrected in D6_D7_verdicts_log.txt. Its lines for the dropped D7 rows print address {d7_first_csv} as the first non-zero reading (class 5 only; see D7_why_log.txt).',
    'D6_D7_verdicts_log.txt': 'The D6 verdict under the section 6.3 definition, the D7 verdicts, and the atlas comparison at 2,000 and 1,000,000 addresses (rows gone, rows narrowed), computed from the saved tables. Its lines for the dropped D7 rows print address {d7_first_csv} as the first non-zero reading (class 5 only; the first over both classes is address {d7_first_why}, D7_why_log.txt).',
    'D6_D7_generator_validation_log.txt': 'Validation of ramB_gen_wide.c, second version: its readings against the exact integers reduced on each tray, a control (one reading raised by 1 is caught), and its first 20,000 addresses against the earlier run under rule 1 (raw) and rule 2 (section 6.3). The first version compared under rule 1 only.',
    'D7_why_log.txt': 'Why rows went at 1,000,000 addresses: the Psi_2 support rows (the integer itself is 0 there) and the thin Psi_6 lane-3 row, with the first address in the classes where some tray reads non-zero. Second version (first non-zero reading of each class separately).',
    'D8_step1_log.txt': 'Printed output of D8 step 1 (second version, every registered paper included): the tests found by key, the judge integers past the first lift by the lift that holds them, largest digits.',
    'D8_slice_log.txt': 'Printed output of the timed slice of D8: some tests read at lifts 2, 3, 4 with the seconds per test (the figures behind the node H-estimate of REPORT section 9).',
    'D8_main_log.txt': "Printed output of the D8 main run: contract controls, setup, the test keys that my copy of the harness does not register (mapped to the s = 11 test's left side), one line per test (integers past the first lift, read, pending, differences from the judge, seconds), totals.",
    'D8_lifts_facts_log.txt': "The star tower P_t, the interval each lift holds (the contract's own inside test), the totals by lift and the per-test seconds of the D8 main run.",
    'D8_rung_for_crosscheck_log.txt': "Cross-check of the lifts of the D8 main run against rung_for of the evidence folder (scripts/lanewise_native.py) and against the contract's own rung-binding loop, test by test and integer by integer.",
    'D14_run_log.txt': 'Printed output of the D14 cell (s = 21): contract controls, setup, E_21, the five products by the multiply-add on the trays, the lift that read each coefficient, the line and the check that it holds on every tray, seconds. Holds one wrong sentence (the dimension), corrected in D14_dimension_correction_log.txt.',
    'D14_pattern_check_log.txt': 'Post hoc checks on the s = 21 line (outside the gate): the 2-adic valuations of the five coefficients and the rule tried on them, the formulas for the last and second-last coefficient tested on s = 9, 13, 17, 21, and the prediction for s = 25 (node D14b, PENDING).',
    'D14_dimension_correction_log.txt': 'Correction of one sentence of D14_run_log.txt (my slip: it gave the dimension of the cusp space as (s-1)/4): two counts of the dimension for the odd weights s = 5 to 21, and the number of products.',
    'T03f_totals_log.txt': "Why the T03f control total of my runs differs from the total in the evidence folder's run: one contract file (same sha256), two configurations (the mutants per written state).",
    'REPORT_build_log.txt': 'The numbers that ramB_make_report.py computed from the saved files while building REPORT.md (section 14 of the report), integer arithmetic only.',
    'REPORT_provenance_log.txt': "Output of ramB_check_report.py on REPORT.md: every excerpt line checked verbatim against its source file, the numbers of the prose, the word scan, the file names and sizes. Its own line in its file table shows the size of the previous version of this file.",
    'cells_index.txt': 'The {idx_n} cells that ran before this file was written: run id, status, size of the recorded output, description (the caption of the cell in the run record notebook.ipynb). Not in it: the cells listed under "Cells after the index" below.',
    'earlier_cells_outputs.txt': 'Recorded outputs of {earlier_n} earlier cells that left no log file of their own, extracted read-only from the shared run record: Kronecker timing; compile, first validation and slice timing of the generator; the first recompute of the D6 verdict; the atlas rows gone or narrowed; the D14 judge look; the first D8 step 1; the failed first submission of the D8 main run.',
}
KIND_ORDER = ['report', 'data', 'source', 'log']


def kind(n):
    if n in ('REPORT.md', 'MANIFEST.md'):
        return 'report'
    if n.endswith(('.py', '.c')):
        return 'source'
    if n.endswith('.csv'):
        return 'data'
    return 'log'


names = sorted(set(os.path.basename(p) for p in glob.glob(f'{D}/*')) | {'MANIFEST.md'})
missing = [n for n in names if n not in WHAT]
absent = [n for n in WHAT if n not in names]
if missing or absent:
    raise SystemExit(f'files without a description: {missing}; described files that are missing: {absent}')
order = sorted(names, key=lambda n: (KIND_ORDER.index(kind(n)), n))
DESC = {n: WHAT[n].format(**F) for n in names}

AFTER = """
Cells after the index (they wrote files after `cells_index.txt` was written; the code of each is in the run record `notebook.ipynb` under its run id):

- run_0rt7jajp68nzv01swwjbq4pedm: `cells_index.txt` and `earlier_cells_outputs.txt` (read-only extraction from the run record).
- run_se4cfna977pgkrx18t854wzeek: `REPORT.md`, `REPORT_build_log.txt` and `ramB_make_report.py` (the latest build of the report).
- run_t0xv1drth4b51c16z5y1ewkbf1: `REPORT_provenance_log.txt` and `ramB_check_report.py` (the latest run of the check, on that build).
- the manifest cell, the last cell of the run record: `MANIFEST.md` and `ramB_make_manifest.py`.
"""
TAIL = """
Not deliverables (scratch under `/home/claude/agents/ramB/`): `h/` the harness copies, unmodified; `src/` copies of the sources and the compiled generator `ramB_gen_wide`; `scratch/d8_judge_past.pkl` the judge's integers of D8 as a pickle; `wide/` the tray files of the generator (`N1e6` is the 1,000,000-address run of D6 and D7, the other folders come from the validation and timing cells; regenerate with `ramB_gen_wide M N OUTDIR`).
"""


def build(own_size):
    rows = []
    for n in order:
        sz = own_size if n == 'MANIFEST.md' else os.stat(f'{D}/{n}').st_size
        rows.append(f'| `{n}` | {kind(n)} | {sz} | {DESC[n]} |')
    head = ('# ramB: MANIFEST\n\n'
            'Every deliverable of agent ramB in `/home/claude/results/ramB/`: kind (report, data, source, log), size in bytes (os.stat, printed by the manifest cell) and what it holds. '
            'The logs are the printed output of the cells that REPORT.md names, written to files by those cells; `cells_index.txt` and `earlier_cells_outputs.txt` were extracted from the run record afterwards.\n\n'
            + WORDS + '\n\n'
            '| File | Kind | Bytes | What |\n|---|---|---|---|\n')
    return head + '\n'.join(rows) + '\n' + AFTER + TAIL


size = 0
for _ in range(8):
    text = build(size)
    open(f'{D}/MANIFEST.md', 'w', encoding='utf-8').write(text)
    actual = os.stat(f'{D}/MANIFEST.md').st_size
    if actual == size:
        break
    size = actual
print('facts read from the saved files:')
for k in F:
    print(f'  {k} = {F[k]}')
print(f'words paragraph copied from REPORT.md lines {i + 1} to {j}')
print(f'MANIFEST.md written: {actual} B on disk, {size} B listed; {len(names)} files listed')
tot = 0
bad = 0
for n in order:
    sz = actual if n == 'MANIFEST.md' else os.stat(f'{D}/{n}').st_size
    tot += sz
    ok = re.fullmatch(r'[A-Za-z0-9 ._-]+', n) is not None and sz < LIMIT
    bad += 0 if ok else 1
    print(f'  {n:40s} {kind(n):7s} {sz:9d} B  {"ok" if ok else "PROBLEM"}')
print(f'{len(order)} files, {tot} B in all; problems with name or size: {bad}; largest file {max(actual if n == "MANIFEST.md" else os.stat(f"{D}/{n}").st_size for n in order)} B')
