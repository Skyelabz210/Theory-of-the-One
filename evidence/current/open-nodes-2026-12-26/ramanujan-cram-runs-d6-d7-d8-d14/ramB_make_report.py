"""ramB_make_report.py -- builds ramB/REPORT.md and ramB/REPORT_build_log.txt from the logs that the ramB cells saved in ramB/.
Run inside a Claude Science cell whose working folder is /home/claude/results/ (paths below are relative to it).
The prose is typed here.  Every excerpt in the report is spliced from a saved file by a start marker and an end marker (or a line
count), so it is verbatim (trailing spaces removed); a gap between two excerpted ranges of one file is marked with the number of
omitted lines.  The numbers that the prose computes itself (counts of classes and rows, sums over tests, hashes) are computed here
from the saved files with integer arithmetic only and printed at the end (also section 14 of the report)."""
import re, ast, csv, os, hashlib

D = 'ramB'
EVD = '/home/claude/theory-of-the-one/evidence/current/ramanujan-collected-papers-2026-12-26'
EV = EVD + '/REPORT.md'
EARLIER = '/home/claude/results/ramanujan_solo_on_cram_report.md'
CONTRACTS = ['/home/claude/theory-of-the-one/AGENTS.md', '/home/claude/skyelabz210/theory-of-the-one/AGENTS.md', EVD + '/scripts/cram_contract.py']


def LP(path):
    t = open(path, encoding='utf-8').read().split('\n')
    return t[:-1] if t and t[-1] == '' else t


def find(lines, start, frm=0):
    return next(k for k in range(frm, len(lines)) if lines[k].lstrip().startswith(start))


def S(fname, start=None, end=None, count=None, path=None):
    """a range of lines of one file: from the first line that starts with `start` to the first line from there that starts with
    `end`, or `count` lines; with no start, the whole file"""
    p = path or f'{D}/{fname}'
    lines = LP(p)
    if start is None:
        return (p, 0, len(lines) - 1)
    i = find(lines, start)
    j = find(lines, end, i) if end is not None else (i + count - 1 if count is not None else i)
    return (p, i, j)


def X(*segs):
    out, prev, pp = [], None, None
    for (p, i, j) in segs:
        lines = LP(p)
        if pp == p and prev is not None and i > prev + 1:
            out.append(f'[... {i - prev - 1} lines of the file omitted ...]')
        out.extend(lines[i:j + 1])
        prev, pp = j, p
    return out


def fence(lines):
    return '```\n' + '\n'.join(ln.rstrip() for ln in lines) + '\n```\n'


RUNS = {}
for ln in LP(f'{D}/cells_index.txt')[1:]:
    m = re.match(r'(run_\w+)\s+(\w+)\s+output\s+(\d+) B\s+(.*)$', ln)
    if m:
        RUNS[m.group(1)] = (m.group(2), m.group(4))


def E(run, fname, lines):
    st, cap = RUNS[run]
    return f'Cell "{cap}" ({run}, {st}), saved in {D}/{fname}:\n\n' + fence(lines) + '\n'


def F(label, lines):
    return f'{label}:\n\n' + fence(lines) + '\n'


CALC = []


def calc(s):
    CALC.append(s)
    print(s)


def tenths(s):
    ip, fp = s.split('.')
    return int(ip) * 10 + int(fp)


def show_tenths(t):
    return f'{t // 10}.{t % 10}'


def is_prime(n):
    if n < 2:
        return False
    k = 2
    while k * k <= n:
        if n % k == 0:
            return False
        k += 1
    return True


# ------------------------------------------------------------------------------------------ numbers computed from the saved files
sha = {c: hashlib.sha256(open(c, 'rb').read()).hexdigest() for c in CONTRACTS}
for k, v in sha.items():
    calc(f'sha256 {v}  {k}')
calc(f'the three contract files are byte-identical: {len(set(sha.values())) == 1}')

vlog = LP(f'{D}/D6_D7_verdicts_log.txt')
nar = []
for ln in vlog:
    m = re.match(r'\s+(\S+\(n\))\s+lane\s+(\d+) mod\s+(\d+) (\[[^\]]*\]) -> \[(\[[^\]]*\])\]', ln)
    if m:
        old, new = ast.literal_eval(m.group(4)), ast.literal_eval(m.group(5))
        nar.append((m.group(1), int(m.group(2)), int(m.group(3)), len(old), len(new), set(new) <= set(old)))
by_mod = {}
for (p, l, mod, a, b, sub) in nar:
    by_mod.setdefault(mod, set()).add((a, b))
NAR_TXT = ', '.join(f'address mod {mod}: {sorted(v)[0][0]} classes to {sorted(v)[0][1]}' for mod, v in sorted(by_mod.items()) if len(v) == 1)
calc(f'D7 narrowed rows read from D6_D7_verdicts_log.txt: {len(nar)}; products {sorted(set(r[0] for r in nar))}; value lane {sorted(set(r[1] for r in nar))}; {NAR_TXT}; every new class set inside its old set: {all(r[5] for r in nar)}')
gone_support = sum(1 for ln in vlog if '| the integer itself is 0 there' in ln)
gone_thin = sum(1 for ln in vlog if ln.strip().endswith('| 13') and '| thin: ' in ln)
calc(f'D7 gone rows read from D6_D7_verdicts_log.txt: support rows (the integer itself is 0 there) {gone_support}; thin rows {gone_thin}; together {gone_support + gone_thin}')

d7 = list(csv.DictReader(open(f'{D}/D7_thin_rows_1e6.csv', encoding='utf-8')))
dist = {}
for r in d7:
    name = 'Psi_6' if r['sequence'].startswith(('Psi_6', 'chi(n)')) else r['sequence'].split('(')[0]
    dist[(name, r['value_lane'], r['class_modulus'], r['classes'])] = r['verdict'][:4]
n_dist, n_lock, n_drop = len(dist), sum(1 for v in dist.values() if v == 'LOCK'), sum(1 for v in dist.values() if v == 'DROP')
calc(f'D7 rows in D7_thin_rows_1e6.csv: {len(d7)}; distinct rows (Psi_6 and its second name chi(n) counted once): {n_dist}; locks {n_lock}; dropped {n_drop}')
calc(f'D7 smallest live count over the lock rows of the CSV: {min(int(r["live_at_1e6"]) for r in d7 if r["verdict"].startswith("LOCK"))}; non-zero readings in the classes of the lock rows: {sum(int(r["nonzero_readings_in_classes"]) for r in d7 if r["verdict"].startswith("LOCK"))}')
calc(f'2029 = 1 + 12 x 169: {2029 == 1 + 12 * 169}; 2029 is prime (trial division): {is_prime(2029)}')

rows8 = list(csv.DictReader(open(f'{D}/D8_reads_by_test.csv', encoding='utf-8')))
sq = [r for r in rows8 if r['ids'].startswith('R18-0299 [f_') or r['ids'].startswith('R18-0281 (135) [s = 10]')]
sq_past = sum(int(r['past']) for r in sq)
sq_l2 = all(int(r['lift3']) == 0 and int(r['lift4']) == 0 and int(r['lift5plus']) == 0 for r in sq)
tot_past = sum(int(r['past']) for r in rows8)
papers = sorted(set(int(x) for r in rows8 for x in re.findall(r'R(\d\d)-', r['ids'])))
calc(f'D8 papers named in the ids of the 152 tests: {papers}')
s2, s3, s4, s5 = (sum(int(r[k]) for r in rows8) for k in ('lift2', 'lift3', 'lift4', 'lift5plus'))
calc(f'D8 rows of D8_reads_by_test.csv: {len(rows8)}; integers past the first lift {tot_past}; read at lift 2 / 3 / 4 / 5 and above: {s2} / {s3} / {s4} / {s5}; sum {s2 + s3 + s4 + s5}')
calc(f'D8 squares-table tests: {len(sq)}; their integers past the first lift {sq_past}; all read at lift 2: {sq_l2}; {tot_past} - 256044 = {tot_past - 256044}')
calc(f'D8 tests with differ > 0: {sum(1 for r in rows8 if int(r["differ"]) > 0)}; with wrong_lift > 0: {sum(1 for r in rows8 if int(r["wrong_lift"]) > 0)}; with pending > 0: {sum(1 for r in rows8 if int(r["pending"]) > 0)}; with an error: {sum(1 for r in rows8 if r["error"])}')

slog = LP(f'{D}/D8_slice_log.txt')
m = re.search(r'reads by lift \{2: (\d+), 3: (\d+), 4: (\d+)\}.*total ([\d.]+) s', slog[-1])
sl_ints = int(m.group(1)) + int(m.group(2)) + int(m.group(3))
sl_t = tenths(m.group(4))
mlog = LP(f'{D}/D8_main_log.txt')
mm = re.search(r'total ([\d.]+) s', mlog[-1])
main_t = tenths(mm.group(1))
lin = (152 // 8) * sl_t
calc(f'D8 slice: integers read {sl_ints}; slice time {show_tenths(sl_t)} s for 8 tests; 152 / 8 = {152 // 8}; linear scaling {152 // 8} x {show_tenths(sl_t)} s = {show_tenths(lin)} s = {lin // 600} min {show_tenths(lin % 600)} s')
calc(f'D8 main run {show_tenths(main_t)} s; linear scaling of the slice over the main run: {(lin * 10) // main_t // 10}.{((lin * 10) // main_t) % 10} times')

# ------------------------------------------------------------------------------------------ the report
R = []
A = R.append

A("""# ramB: nodes D6, D7, D8 and D14 of the friction table (Ramanujan's solo papers on the CRAM trays)

Agent ramB, 2026-12-26. The files read are the earlier report `ramanujan_solo_on_cram_report.md` (friction table in its section 7, the products of
paper 18 in 6.3, the lock atlas in 6.6) and its harness, copied unmodified to /home/claude/agents/ramB/h/. Contract: the repository's `AGENTS.md`, sha256
`8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea`; the three copies I hashed are byte-identical (section 14).

Every number in this report sits behind a verbatim excerpt of what a cell printed (trailing spaces removed). Each excerpt names the cell by its
description and run id and the saved file it comes from. `cells_index.txt` lists the 23 cells that ran before it was written;
`earlier_cells_outputs.txt` holds the recorded outputs of the earlier cells that left no log file of their own; section 14 holds the numbers that the
building of this report computed from the saved files.

Words, on first use. **Lift t** is the star P_t of the contract: P_0 = M = 30,030 and P_t = P_(t-1) (P_(t-1) + 1); the three trays of lift t are P_t,
P_t + 1 and P_t - 1, each running on its own modulus (the code says "rung"; "the first lift" is t = 1). **Judge**: the exact integer, computed outside the
tray path and used only to compare afterwards. **Address** n: the index of a coefficient. **Live address**: an address where a lane reads 0 while another
tray reads non-zero there, so the integer is certified non-zero (no judge is used on the 1,000,000-address window). **Forced pair** (section 6.3 of the
earlier report): a (product, lane) pair whose lane reads 0 at every one of its own multiples and has at least one live address. **Atlas row** (6.6): a
sequence, a value lane, an address modulus and a set of classes of the address on which that lane reads 0; **lock**: at least 15 live addresses in the
2,000-address atlas; **thin**: 1 to 14; **support row**: none, the integer itself is 0 there. Grades: OBSERVED, MEASURED, ARITHMETIC, HYPOTHESIS_ACTIVE,
REJECTED_BY_GATE.
""")

A("""## 1. Results

The four friction-table rows, quoted from section 7 of the earlier report (the pass line is its Gate column, written before any run):
""")
A(F(f'{EARLIER} (table rows D6, D7, D8, D14)', [ln for k in ('| D6 |', '| D7 |', '| D8 |', '| D14 |') for ln in X(S(None, k, count=1, path=EARLIER))]))
A("""| Node | Result | Status |
|---|---|---|
| D6 | 30 forced pairs of section 6.3 (9 products x the 11 lanes 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) at the 1,000,000 addresses 0 to 999,999: 0 non-zero readings at multiples; smallest live count 146 (Psi_4, lane 29); 0 pairs under 100 live; the forced set equals the 20,000-address set. Live counts on lanes 23 to 31: 4 to 19 at 20,000 addresses, 146 to 589 at 1,000,000. | PASS (MEASURED). The first verdict line printed FAIL: my coding slip, section 8. |
| D7 | 23 of the 25 thin rows LOCK (live at least 100, smallest 146, 0 non-zero readings in their classes); 2 rows DROPPED (one series listed under two names, Psi_6 and chi: lane 3, classes 5 and 31 modulo 37; 1,546 non-zero readings in the classes, the first at address 2029). The dropped row is one of 12 rows of the nine products that were in the 2,000-address atlas and are gone at 1,000,000 addresses; the other 11 are the Psi_2 support rows of the same two classes. All 12 are window artifacts (section 4). | PASS (MEASURED) |
| D8 | 266,666 of 266,666 integers past the first lift read by the contract at lifts 2, 3, 4: 143,664 / 110,359 / 12,643 (largest 107 digits); 152 of 152 tests; 0 reads differ from the judge; 0 reads at a lift other than the contract's interval test names; 272.2 s, one process. | PASS (MEASURED) |
| D14 | equal: the left side is E_21 = 370371188237525 and the last coefficient is 1048576; the line holds on 23 trays x 2,000 addresses with 0 non-zero residues; the two coefficients past the first lift (addresses 2 and 3) were read at lift 2. | PASS (MEASURED) |

The D14 line, as read: `370371188237525 f_42(q) = 15555589903878896 f^60(-q) f^-18(q^2) - 295558407110971264 f^36(-q) f^6(q^2) + 760175956054921216 f^12(-q) f^30(q^2) - 24414062500020224 f^-12(-q) f^54(q^2) + 1048576 f^-36(-q) f^78(q^2)`.

Nothing is BLOCKED. Open items: a ruling on the D6 pass line (section 3, last paragraph), two harness keys missing (section 9), and the PENDING nodes of section 12.
""")

A("""## 2. Setup and contract controls

Every cell that forms contract states printed the four controls before any data, with the same result:
`{"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true,
"T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}`. The cells that only read saved files (verdicts, validation, why,
facts, cross-check, corrections) form no state and print no controls; the T03f cell of section 7 ran the contract's own `run_controls` on two configurations.

D6 and D7 setup as printed (primary, each sister with d = gcd(M, A) and the lane it guards, starting offset and source, declared dependent registers, K reads
and transductions, trays):
""")
A(E('run_5wt0j514mv039963jm8a4c87j0', 'D6_D7_run_log.txt', X(S('D6_D7_run_log.txt', 'contract file', end='trays of this run'))))
A("""D8 setup as printed (the D14 tray cell printed the same sister lines; section 6):
""")
A(E('run_8p3cp9wk00sn1szf6ks1qhedqt', 'D8_main_log.txt', X(S('D8_main_log.txt', 'contract file', end='judge integers past the first lift per test equal'))))
A("""K reads and transductions. D6 and D7: none (classes are read on lanes; no integer is formed). D8: K is derived at each read inside `State.boundary_X()`,
none stored or carried, no transductions. D14: 5 coefficient reads and 10 multiplier reads at the shell and the first lift, 2 coefficient reads at lift 2,
K derived at each read, none stored, no transductions (D14 excerpt, section 6).

""")

A("""## 3. D6: the live counts of section 6.3 at 1,000,000 addresses

Pass line, written before the run (the Gate column of the friction table): no non-zero reading at a multiple, and at least 100 live addresses per lane.

Test. A compiled generator (`ramB_gen_wide.c`, integers only, `gcc -O3`) reads the nine named products of paper 18 (R18-0221, R18-0229): tau,
Psi_2, Psi_4, Psi_6 (= chi), Psi_8, Psi_12 (= Omega), P, chi_4, Theta, at the addresses 0 to 999,999 on 15 trays, each on its own modulus: 2, 3, 5, 7, 11,
13, 17, 19, 34, 57, 115, 203, 341, 481, 30031. A tray multiplies its series by Euler's pentagonal series and Jacobi's series for f^3 and reduces once per
step on its own modulus: no Garner, no mixed radix, no CRT, no Fermat inverse. Lane l (the primes 3 to 37) is read on the tray that carries it, reduced
modulo l: 3 to 13 on their primary trays, 17 and 19 on the extension trays, 23 on 115, 29 on 203, 31 on 341, 37 on 481. The 8 pairs of trays with gcd above 1
are checked for the phase lock of T05 (agreement modulo the gcd) over the whole window, on whole arrays and not one State per address (choice 2, section 10).
A reader control, one lane-7 reading raised by 1, is caught.
""")
A(E('run_5wt0j514mv039963jm8a4c87j0', 'D6_D7_run_log.txt', X(S('D6_D7_run_log.txt', 'gcc rc', count=1), S('D6_D7_run_log.txt', 'generator total', end='analysis done'))))
A("""The lanes of every product at 1,000,000 addresses, with the live counts (first line of each product: the lanes that read 0 at each of their own multiples;
second line: the lanes that do not):
""")
A(E('run_5wt0j514mv039963jm8a4c87j0', 'D6_D7_run_log.txt', X(S('D6_D7_run_log.txt', 'tau(n): x f(x)^24', count=27))))
A("""Verdict under the definition of section 6.3 (forced = zero at every own multiple and at least one live address), recomputed from the saved tables by a later
cell of this session:
""")
A(E('run_kecyzt53pay4464fdfz8vmncpg', 'D6_D7_verdicts_log.txt', X(S('D6_D7_verdicts_log.txt', 'D6 table rows', end='D6 verdict'))))
A("""Instrument check, before and after the runs. Against exact integers: 405,000 readings (9 products x 15 trays x 3,000 addresses), 0 mismatches against the
harness's exact judge (first excerpt) and again 0 against an independent exact judge (second excerpt: Miller's recurrence for the powers of f and
schoolbook products, each reduced modulo the tray), with a control (one reading raised by 1) caught. Against the earlier wide-window route (numpy) at 20,000
addresses on trays 2, 481 and 30031: 0 mismatches of 180,000 each. Against the earlier 20,000-address run: 99 of 99 forced flags and 30 of 30 live counts
equal under the section 6.3 rule (second excerpt, rule 2). The first version of that last comparison used the raw flags and printed 96 and 33: my slip, section 8.
""")
A(E('run_a5abn4hx91qhty6p7ehj0nyy4t', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', 'gcc rc 0', end='earlier wide-window route (numpy) vs C generator: N = 20000 tray 30031'))))
A(E('run_8mhddvjswcqv6cnc5jq96dw3bv', 'D6_D7_generator_validation_log.txt', X(S('D6_D7_generator_validation_log.txt'))))
A("""Why the first verdict line of the D6 and D7 cell says FAIL. Its verdict code counted lane 3 of Psi_2, Psi_4 and Psi_8 as forced pairs (33 forced pairs
instead of 30) and added a criterion that is not in the pass line (forced set equal to the 20,000-address run). Those three pairs read 0 at every multiple of
3 because the integer itself is 0 there: the series skip the multiples of 3 and no tray reads non-zero (0 live addresses). Section 6.3 of the earlier report
already leaves them out ("Lane 3 has no live multiple for the second pair"; its table lists them among the lanes that do not). Off by one: a missing case
inside a correct application, not a wrong technique. The printed line stays in the log:
""")
A(E('run_5wt0j514mv039963jm8a4c87j0', 'D6_D7_run_log.txt', X(S('D6_D7_run_log.txt', 'structure statements', end='D6 verdict'))))
A("""Reading. MEASURED. Axis: the 9 products of paper 18, the 11 lanes 3 to 37, the addresses 0 to 999,999 of each series. Comparator: the readings of 15 trays,
each on its own modulus (no judge on the 1,000,000 window; a live address needs another tray to read non-zero); the generator is checked against exact
integers at 3,000 addresses and against the earlier route at 20,000. Psi_6 (= chi) and chi_4 are forced on exactly the lanes 3 mod 4 among 3 to 37 (3, 7, 11,
19, 23, 31) and Psi_4 and Psi_8 on exactly the lanes 2 mod 3 among 3 to 37 (5, 11, 17, 23, 29): the same lane sets as at 20,000 addresses. Section 6.3 of the earlier
report reads them as the lanes that do not split as a^2 + b^2 (3 mod 4) and as a^2 + ab + b^2 (2 mod 3), and section 6.8 as the shape of his Euler-product formulas for the
coefficients. The window is a choice of time, not a limit: the statements say nothing about addresses from 1,000,000 on or lanes above 37.

Status: D6 PASS under the section 6.3 definition (the 30 pairs of its table). Under the literal wording of the pass line, "at least 100 live addresses per
lane" read over every lane that reads 0 at its multiples, the three lane-3 pairs of Psi_2, Psi_4 and Psi_8 have 0 live addresses and read FAIL by
construction (the integer is 0 there). I applied the section 6.3 table and ask for a ruling (section 11).
""")

A(f"""## 4. D7: the 25 thin atlas rows at 1,000,000 addresses

Pass line, written before the run: each thin row becomes a lock or is dropped. Rule used, written before the run: a thin row is a LOCK when its live count at
1,000,000 addresses is at least 100 (it is then also at least 15, the atlas's own bound) and no reading in its classes is non-zero; it is DROPPED when a
non-zero reading appears in its classes. All 25 thin rows of the atlas belong to the nine products. The per-row listing as printed by the D6 and D7 cell,
then the summary of the saved table:
""")
A(E('run_5wt0j514mv039963jm8a4c87j0', 'D6_D7_run_log.txt', X(S('D6_D7_run_log.txt', 'D7: 25 thin rows', end='D7 verdicts'))))
A(E('run_kecyzt53pay4464fdfz8vmncpg', 'D6_D7_verdicts_log.txt', X(S('D6_D7_verdicts_log.txt', 'atlas file lock_atlas', end='D7 verdict'))))
A(f"""Counted by distinct row (Psi_6 and chi(n): f^6(x^4) are one series listed under two names): {n_dist} distinct rows, {n_lock} locks, {n_drop} dropped (section 14).
Two printing slips of mine in the dropped rows: the line says "first at address address 2521 reads 2", a doubled word, and 2521 is the first non-zero reading
of class 5 only; the earliest over both classes is address 2029 (class 31, reads 1), see the why excerpt below. The verdict does not change; the printed lines and
the CSV keep 2521.

Why the rows of the nine products that went are window artifacts. The atlas of the nine products at 2,000 and at 1,000,000 addresses, the rows that went and
the rows that narrowed:
""")
A(E('run_kecyzt53pay4464fdfz8vmncpg', 'D6_D7_verdicts_log.txt', X(S('D6_D7_verdicts_log.txt', 'atlas rows of the nine products', end='done'))))
A(E('run_an8p9f8v1je1qpjwk8ecawrgv3', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', 'distinct (product, value lane, class modulus) rows', count=4), S('earlier_cells_outputs.txt', 'narrowed (class set differs)', count=10))))
A(f"""{gone_support} of the {gone_support + gone_thin} gone rows are support rows of Psi_2 ("the integer itself is 0 there": classes 5 and 31 modulo 37, one row for each lane 3 to 37)
and {gone_thin} is the thin Psi_6 lane-3 row, the row that the D7 test dropped (section 14). The 9 narrowed rows are value lane 2 at the address moduli 29, 31 and 37, for Psi_2,
Psi_4 and Psi_8 ({NAR_TXT}); each new class set lies inside the old one (section 14). Why they went:
""")
A(E('run_xk3r29aerfwmysztpqy1px4v2z', 'D7_why_log.txt', X(S('D7_why_log.txt'))))
A("""So the 2,000-address window held 8 addresses of the two classes where Psi_2 can be non-zero at all (n = 1 mod 12), all 8 carry the integer 0, and the first address of
the classes that carries a non-zero integer, 2029 = 1 + 12 x 169 (a prime, section 14), lies outside the window; every tray that reads non-zero there reads its modulus
minus 2, as the integer -2 does (section 6.8 of the earlier report: Psi_2(p) = 2 or -2 at the primes 1 mod 12). The thin Psi_6 lane-3 row had 13 live addresses in a window
that held 108 addresses of its classes; its first non-zero lane-3 reading is the same address 2029. Both are artifacts of the window, found by the wider run, and not rows of the
series.

Reading. MEASURED; the same axes and comparator as D6 (nine products, 1,000,000 addresses; the atlas rows use the value lanes 2 to 37). Status: D7 PASS. The 23 lock rows are
single-lane isolations of the kind that M1 of the evidence folder describes, on series that M1 does not touch (section 7).
""")

A("""## 5. D8: the 266,666 integers past the first lift, read at the next lifts

Pass line (the gate), written before the run: 0 reads differing from the judge; the judge is the exact-integer comparator and stays outside the tray path. Compute rule
of the brief: a job that needs more than about 25 minutes on one core is not run; a slice is timed and the estimate written.

**Which lifts.** Lift 1 is in the harness (P_1 = 901,830,930, 30 bits). The integers past it are read at lift 2, then 3, 4, ... in turn, each lift's trays being P_t, P_t + 1,
P_t - 1 on their own moduli. The interval each lift holds and the sizes (exact integers):
""")
A(E('run_zb4bp5xd29n15ynk8adh28vavk', 'D8_lifts_facts_log.txt', X(S('D8_lifts_facts_log.txt'))))
A("""**The exact admission test.** For the reading of one test series at one address, `State(cfg, lanes, g, sis, adj, low, source, event, star).admit()` of the repository's
`AGENTS.md`, where the star is the three trays of lift t read at that address. `admit()` refuses at O8 (every reading of the state has the same source and event: source = the
test's ledger id, event = the address), at T05 (the primary lanes agree with the shell reading; every sister is in lock modulo gcd(M, A) with the shell and pairwise; a lifted shell is
locked to (M, M + 1)) and at T03f (the defect D_a = 0 for the sisters, the extension lanes, the witness P - 1 and the extra star readings, for the kappa of the star pair). A T03f refusal
sends the reading to the next lift; a refusal at any other gate is raised (none occurred; the ladder code is `ramB_d8.py`, function `read_at`). When `admit()` passes, the integer is
`State.boundary_X()` = G.val + G.mod x K_signed(), with K_signed the signed class of (G - A) mod A.mod over the star pair, derived at that read and stored nowhere. The lift that holds an
integer x is the contract's own interval test, the least t with -P_t // 2 < x // P_t < P_t // 2 (the loop in `State.ingest`). The judge (the exact integers of the same test, by packed
big-integer multiplication, outside the tray path) decides which addresses are tried past lift 1 and how far the ladder goes for a test; the trays do the reading, lift by lift. Above
lift 1 the harness tray class (int64) is replaced by Python-int object arrays (`ramB_bigtray.py`): a product of two series on a tray is one Kronecker-packed multiplication of
residues, each slot reduced on that tray's own modulus; the inverse is Newton's, not Fermat's; the harness files are unmodified.

**Judge pass (step 1)**: the judge's integers per test against the earlier run's counts, and the lift that holds them (the second step-1 cell; the first step-1 cell, section 9, found 101
of the 152 tests):
""")
A(E('run_mwyf4nz9qz3n5xh0tpd2nty6e3', 'D8_step1_log.txt', X(S('D8_step1_log.txt'))))
A("""The judge's histogram per test (146 tests; the code calls the lifts "rung") is `D8_rung_histogram.csv`: integers, zero, rung0, rung1, past, max_digits, max_rung, by_rung, the earlier run's counts,
agreement, judge seconds. The six tests without a judge entry here are the squares tables; the main run computed their judges (section 2 excerpt).
""")
A("""**Timed slice before the main run** (8 tests; `big` is the time at that lift, which includes the build of the lift's namespace when the lift is first used, `ramB_d8.py` function
`run_test_ladder`; `refused` counts the readings sent on to the next lift):
""")
A(E('run_b8r6jbmcdggerm97rs1d2qr9wa', 'D8_slice_log.txt', X(S('D8_slice_log.txt'))))
A(f"""The slice read {sl_ints} integers of 8 tests in {show_tenths(sl_t)} s (last line; section 14); the main run reuses each lift's namespace across the tests. My estimate before the main run was
written in my notes as about 20 minutes, below the 25-minute line; it is my arithmetic and not the output of a cell, so it carries no weight here (section 11); the run took 272.2 s.

**Main run** (the first submission, which stopped on a missing harness key, is in section 9). The setup lines are in section 2. The first tests, the first tests that need lift 3, the ten tests
that reach lift 4, and the totals:
""")
A(E('run_8p3cp9wk00sn1szf6ks1qhedqt', 'D8_main_log.txt', X(S('D8_main_log.txt', '0 R21-0205', count=4))))
A(E('run_8p3cp9wk00sn1szf6ks1qhedqt', 'D8_main_log.txt', X(S('D8_main_log.txt', '71 R25-0038', count=5))))
A(E('run_8p3cp9wk00sn1szf6ks1qhedqt', 'D8_main_log.txt', X(S('D8_main_log.txt', '142 R29-0003', end='151 R18-0055 line 16'))))
A(E('run_8p3cp9wk00sn1szf6ks1qhedqt', 'D8_main_log.txt', X(S('D8_main_log.txt', 'D8 totals', end='total 272.2 s'))))
A(f"""The six tests of the squares tables (R18-0299 f_18, f_20, f_22 in two variants, f_24, and R18-0281 s = 10) hold {sq_past} of the 266,666 integers, and all {len(sq)} read at lift 2
(section 14). The two f_22 variants are one series on the left side (1,972 integers past the first lift each; the judge's count for that series is 1,972, in the setup excerpt of
section 2); my copy of the harness registers only one test with that left side, the s = 11 test, and I read its left side for both keys (section 9, choice 8 of section 10). Per-test
results are in `D8_reads_by_test.csv` (152 rows: integers past the first lift, read, reads at lifts 2, 3, 4, 5 and above, differ, wrong-lift, pending, seconds, error).

**Cross-check against the evidence folder's `rung_for` and the contract's own rung-binding loop.** The evidence run (`scripts/lanewise_native.py`) picks the star rung of a series from
a declared public bound with `rung_for(bound)`; the contract's `State.ingest` binds the rung by a loop on the integer itself; my ladder climbs from a T03f refusal. The three name the
same lift, test by test and integer by integer:
""")
A(E('run_9sxa43wkwd7ye8yvk98dw0v9dw', 'D8_rung_for_crosscheck_log.txt', X(S('D8_rung_for_crosscheck_log.txt'))))
A(f"""The route by a declared bound needs no refusals; the route by T03f refusal needs no declared bound and reads the lift from the star itself. The climb through lifts 2 and 3 of the heaviest
test of the slice (R30-0079, 107 digits) cost 0.66 s + 2.03 s of its 34.8 s; the rest is lift 4's namespace, built once per run (slice excerpt above).

Reading. MEASURED. Axis: 152 tests of papers {', '.join(str(p) for p in papers)} (the tests of the earlier run that have integers past the first lift; section 14), 266,666 integers, the largest of 107
digits; lifts 2, 3, 4 (none needed lift 5 or above; lift 4 holds up to 143 digits and lift 5 up to 287). Comparator: the exact integers of the same series from the judge, outside the
tray path; every read passed `State.admit()` at its lift. The tower is open-ended by the contract (P_t raises itself before X can pass it); these integers needed three lifts.
Status: D8 PASS; the gate holds (0 reads differ from the judge).
""")

A("""## 6. D14: the 42 squares (s = 21), five products

Pre-registration (the friction-table row of section 1): with E_21 = 370371188237525 on the left, the last coefficient is 1048576. Pass line: equal, and the line holds on every tray;
a coefficient past the first lift is read at the next lift.

Test. The judge (exact integers, outside the tray path) takes the five terms off the left side and returns the five raw coefficients; the trays run the multiply-add
k_n = V(n) - (sum over i < n of m_ni k_i), where V is the left side and m_ni is the value of product i at address n (the multipliers printed in the excerpts), on the 20 trays of the
harness and, for a coefficient past the first lift, on the three trays of lift 2 (P_2, P_2 + 1, P_2 - 1, 60 bits); every coefficient is read by the contract at the boundary. The judge cell:
""")
A(E('run_vcjn2zcp61ee48njtfc488ckct', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', 'harness files loaded', end='total 466.2 s'))))
A("""The tray cell, as printed (setup with each sister, then the node):
""")
A(E('run_a4krq72m8cdhrsp74r9fsgvtk6', 'D14_run_log.txt', X(S('D14_run_log.txt', 'contract file', end='K reads: 5 coefficient reads'))))
A("""The five coefficients as read (`D14_squares_s21_line.csv`; the judge's integer sits beside each read):
""")
A(F(f'{D}/D14_squares_s21_line.csv', X(S('D14_squares_s21_line.csv'))))
A("""Result: equal. The pre-registered left side and last coefficient both hold ("E_21 on the left: True; last coefficient 1048576: True"); there is no first difference. The line holds on 23 trays
(the 20 of the shell run and the 3 above the first lift) at 2,000 addresses each, 0 non-zero residues. The raw coefficients have 17, 18, 19, 17 and 7 digits (judge cell). Lift 1 holds the
integers from -406649512250501520 to 406649513152332449 (section 5); the coefficients at addresses 2 and 3, -591116814221942528 and 1520351912109842432, are outside it, were not admitted at lift 1
(None in the printed list) and were read at lift 2; the lifts that read the five coefficients are [1, 2, 2, 1, 0] and equal the lifts that the contract's interval test names for the judge's integers.

Why equal, part 1 (ARITHMETIC, orders computed by the formula for eta quotients, field knowledge, mine). The five products are the eta quotients eta(t)^(-b) eta(2t)^(3b + a) eta(4t)^(-b) of weight
21; at the cusps infinity, 0 and 1/2 their orders are (n, n, 21/2 - 2n) for n = 1 to 5, each total 21/2 = s/2. The orders 1, 2, 3, 4, 5 at infinity make the five products linearly independent (a triangular
system), and the last product (n = 5) is the only one of order 1/2 at the cusp 1/2. As printed (the same excerpt holds part 2 and the factorizations of the coefficients):
""")
A(E('run_a4krq72m8cdhrsp74r9fsgvtk6', 'D14_run_log.txt', X(S('D14_run_log.txt', 'why, part 1', end='K_5   1048576'))))
A("""Correction of my own sentence in that excerpt. The line "dimension of the cusp forms of weight 21 on Gamma_0(4) with this character is (s-1)/4 = 5 = the number of products" is wrong as
worded: the cusp space has dimension 9, by two counts (field knowledge, mine; integer arithmetic only); 5 is the number of products, and why E_21 f_42 lies in their span is not decided by a
dimension count of that space. HYPOTHESIS_ACTIVE: the five products span the part of the cusp space with equal orders at infinity and at 0, of dimension (s - 1)/4, and f_(2s) lies in it (node D14c,
section 12). What the run establishes (MEASURED): the line holds on 23 trays at 2,000 addresses each with five free coefficients, and its five coefficients equal the judge's.
""")
A(E('run_xrfgjse48v0ebbsphxyrpzs401', 'D14_dimension_correction_log.txt', X(S('D14_dimension_correction_log.txt'))))
A("""Why equal, part 2 (OBSERVED on four lines, the forms fitted after the fact): the last coefficient of the lines s = 4n + 1, n = 2 to 5, is -(-16)^n = +/- 2^(s-1), and the second-last is
(-1)^n 2^(s-13) (5^(s-1) + 4s - 5) (part 2 lines of the excerpt above, and the post hoc check below). The 2-adic valuations of the five coefficients at s = 21 are 4, 7, 12, 15, 20, which fits "4n for odd n,
4n - 1 for even n" on that line; the same rule fails on the line s = 9, whose last coefficient -256 has valuation 8 where the rule says 7, so it is REJECTED_BY_GATE as a general rule and stays an
observation on one line. The prediction for s = 25 (n = 6, 50 squares) is node D14b (section 12).
""")
A(E('run_4bhv8gmxgde7z8ak5by15r7a2a', 'D14_pattern_check_log.txt', X(S('D14_pattern_check_log.txt'))))
A("""Reading. MEASURED. Axis: s = 21, the five products of the squares table, 2,000 addresses on 23 trays, five coefficients each read at the boundary by `State.admit()` and `State.boundary_X()`.
Comparator: the judge's exact integers. Status: D14 PASS (equal to the pre-registered line). The lane criterion printed by the tray cell: 800,000 shifted cases on 20 trays, 800,000 agree
with d = 0 mod b / gcd(m, b), and the coefficient stayed right in 121,227 of them (line 28 of the tray excerpt).
""")

A("""## 7. Cross-checks with the evidence folder `evidence/current/ramanujan-collected-papers-2026-12-26/`

The statements of its REPORT.md that bear on my nodes, quoted from that file:
""")
A(F('evidence REPORT.md, section 2, configuration and controls', X(S(None, 'Configuration:', count=4, path=EV))))
A(F('evidence REPORT.md, section 2, residue-native run', X(S(None, '- Residue-native run', count=4, path=EV))))
A(F('evidence REPORT.md, section 3, M1', X(S(None, 'M1.', count=4, path=EV))))
A(F('evidence REPORT.md, section 3, M6', X(S(None, 'M6.', count=5, path=EV))))
A("""D6, D7 and M1. M1 is the single-lane isolation of the partition congruences: p(5n+4), p(7n+5), p(11n+6) each pin one Safe Basis lane at 0 while the other five run free; the lanes that carry
a congruence are exactly 5, 7 and 11 and lanes 2, 3, 13 carry none. The 23 lock rows of D7 and the 30 forced pairs of D6 are statements of the same kind (a lane's modulus carries a zero on a class
of addresses while the other lanes run free) on other series: the nine products of paper 18 read at the classes of the address, not p(n) at the classes 4, 5, 6. The two scans share no series and no
number, so they cannot disagree, and nothing of theirs is reused. The shared structure is that the lanes that carry the zero are named by a rule on the lane: theirs by the primes l with a
congruence p(l n + c) = 0 mod l, mine by the lanes 3 mod 4 (Psi_6, chi_4) and 2 mod 3 (Psi_4, Psi_8). Their range (n < 600 per sequence, residue-native to 12,000) is much shorter than the
1,000,000 addresses here; neither range is a limit.

D8 and the residue-native run. Their tray-by-tray run (each tray on its own modulus, the integer never formed, each coefficient's readings admitted as one contract State; 28,600 + 1,000 reads all equal
to the exact value) is the same method as D8 on other series. Their star rung comes from a declared bound by `rung_for`, mine from the T03f refusal; the cross-check excerpt of section 5 shows that
the two rules and the contract's `ingest` loop name the same lift for each of the 256,044 integers of the 146 tests with judge integers in hand, and for each of those tests. Nothing disagrees.

M6 (star adjacency in the Bernoulli theorem) does not bear on D6, D7, D8 or D14: it concerns the shell reading X = +1 mod 30030 at m = 2, 6, 26, 42 mod 60 for X(m) = 2(2^m - 1) B_m / (m/2), and none of
my nodes reads that quantity.

The one place where my run and theirs print different numbers is the T03f control: 8486/8486 here and 4294/4294 there. The contract file is the same (same sha256); the configurations differ: my
two extension lanes 17 and 19 add two mutants per written state to the four that the star pair and the coprime sisters already give; theirs has ten sisters and no extension lane. The cell ran the
contract's `run_controls` on both configurations:
""")
A(E('run_3j0crrpx9yvtmwhwf9hk5bjpzh', 'T03f_totals_log.txt', X(S('T03f_totals_log.txt'))))
A("""Both configurations pass T05, T08b and O8 and catch every T03f mutant; the totals differ by configuration, and each equals its predicted count (2062 x 4 + 34 x 7 and 2062 x 2 + 34 x 5). Not a disagreement.
""")

A("""## 8. Slips of mine, found and fixed in my copy

Off by one = something missing inside a correct application; wrong = the statement itself is incorrect.

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| D6-verdict | the verdict code of the D6 and D7 cell applies the section 6.3 definition | compare its forced-pair count with the table | 30 pairs, no extra criterion | 33 pairs (3 lane-3 support rows) and an extra criterion | FAIL (off by one, mine); fixed by the verdict cell of section 3; PASS after the fix. The FAIL line stays in `D6_D7_run_log.txt`. |
| D6-validation | the first version of the comparison of the generator against the earlier 20,000-address run compares like with like | compare flags and live counts on the 99 rows | 99 and 99 | 96 flags and 33 live counts | FAIL (off by one, mine: raw flags and live counts on pairs that the earlier file leaves at 0); the second version applies the section 6.3 rule: 99 of 99 flags, 30 of 30 live counts; PASS. Both rules are printed in section 3. |
| D7-first | the first non-zero reading printed for a dropped row is the earliest over its classes | recompute per class | 2029 | printed 2521 (class 5 only) | FAIL (off by one, mine); the correct value is in `D7_why_log.txt`; the printed lines and the CSV keep 2521; the verdict is unchanged. |
| D14-dimension | the cusp space of weight 21 on Gamma_0(4) with this character has dimension (s-1)/4 = 5 | count it two ways | 5 | 9 | FAIL (wrong, mine: field knowledge stated without a count); corrected in section 6; the five products are not the whole space. |
| D14-2adic | the 2-adic valuations of the coefficients follow "4n for odd n, 4n - 1 for even n" | check on s = 9, 13, 17, 21 | all four lines | s = 9: the last coefficient has valuation 8, the rule says 7 | REJECTED_BY_GATE as a general rule (holds on the s = 21 coefficients only). |
| D8-registry | `register_core` and `register_wide` return tests when called | count the tests each adds in the first step-1 cell | more than 0 | + 0 and + 0 | FAIL (mine): they return registries of functions that must be called; the second step-1 cell calls them and the `run_part*` functions and finds 146 of the 152 tests by key. |
""")

A("""## 9. Friction in the harness, as tests

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| H-keys | the harness files on disk register every test key of `tray_test_results.csv` that has integers past the first lift | look the 152 keys up in the registry built by running the harness (347 tests) | 152 of 152 | any key missing | FAIL: 2 keys missing, both R18-0299 [f_22] variants (shown below: the first main submission stopped on the first of them). I mapped both to the left side of the registered s = 11 test (choice 8, section 10). Closing test: repeat the lookup after the two variants are added to the harness files; PENDING. |
| H-int64 | the harness tray class carries trays above lift 1 unchanged | run the unpatched class on the lift-2 trays | residues equal | overflow | PENDING: not run as a failure test (P_2 squared exceeds 2^63 by the sizes of section 5); `ramB_bigtray.py` replaces the class with Python-int arrays, and the patched class is checked by D14 (0 non-zero residues on the 3 lift-2 trays) and by D8 (0 reads differ). |
| H-estimate | a slice scaled linearly to the full job estimates its time | compare the linear scaling of the slice with the main run (section 14) | within a factor of 2 | outside | FAIL: the linear figure is 11.6 times the main run. The slice carries each lift's one-time namespace build (the `big` times 4.41 s, 12.47 s, 30.2 s) and 2 of the 10 tests that reach lift 4 (R30-0079 took 34.8 s in the slice and 3.6 s in the main run). Estimate such a job as setup plus per-test time times the count, by class of test. |
| T03f-totals | the T03f totals of the two runs agree | compare 8486 with 4294 | equal | differ | the totals differ for an exact reason (configuration, section 7): PASS as explained. |

The first step-1 cell found 101 of the 152 tests and added 0 tests from `register_core` and `register_wide`; the second found 146 (the 6 not found are the squares tables, which the main run's own
registry found, except the two f_22 variants):
""")
A(E('run_yvdc6nv8hepbcbyw1qxjny32td', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', 'registered register_core', count=2), S('earlier_cells_outputs.txt', 'tests with integers past the first lift in the earlier run', count=2))))
A("""The first main submission (status failed) stopped on the first missing key:
""")
A(E('run_mpgs04w41h7bt90g1bdw3dcsgv', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', 'registered 347 tests (35.4 s)', count=1), S('earlier_cells_outputs.txt', 'ERROR KeyError', count=1))))
A("""Timing of the big trays (a Kronecker-packed product of two length-2000 series on one tray; coefficient 777 checked), recorded before the D14 and D8 runs:
""")
A(E('run_t8cvj4jfa38pjx8sxt3ehcymfp', 'earlier_cells_outputs.txt', X(S('earlier_cells_outputs.txt', '30 bits modulus', count=5))))

A("""## 10. Choices of mine, each with its undo

1. The contract is loaded by the harness's own `load_contract()` from the repository's `AGENTS.md`. Undo: none needed; the file is byte-identical to the evidence folder's copy.
2. D6 and D7 use a compiled C generator and apply the pairwise T05 lock to whole arrays (8 pairs with gcd above 1, 1,000,000 addresses, 9 products), not `State.admit()` at every address: 9 x 15 x 1,000,000 Python states do not fit the node's time. Undo: run `State.admit()` on slices of the arrays, as D8 and D14 do.
3. D6 uses the section 6.3 definition of a forced pair (section 3). Undo: the literal wording reads FAIL on the three lane-3 support rows.
4. D7 rule: LOCK when live at least 100 (also at least 15) with 0 non-zero readings in the classes; DROPPED on any non-zero reading. Undo: change the live bound to 15; all 23 lock rows stay locks (smallest live count 146).
5. D8 and D14 above lift 1: the harness class `T` is patched for Python-int arrays in `ramB_bigtray.py`; the harness files stay unmodified. Undo: use the harness class (int64) and accept overflow above lift 1.
6. D14: the judge's raw coefficients were typed into the tray cell as `JUDGE_RAW` from the judge cell's printed output, for comparison only; the tray residual check does not use them. Undo: read the judge's integers from a file.
7. D8: the judge decides which addresses are tried past lift 1 and how far the ladder goes; the trays do the reading, one lift at a time. Undo: read at the lift that `rung_for(bound)` names (section 5 cross-check: the same lifts).
8. D8: the two R18-0299 [f_22] variants of the earlier run, which the on-disk harness does not register, were read as the left side of the registered s = 11 test (same series; ids and text of the earlier key kept). Undo: add the variants to the harness and rerun those two tests.
9. D8: per test, the judge's count of integers past lift 1 was compared with the earlier run's `past_rung1`: 152 of 152 equal, total 266,666 (D8 main log, section 2 excerpt).
10. REPORT.md and MANIFEST.md are written by cells (`ramB_make_report.py`, `ramB_make_manifest.py`), so the recorded run holds them; Undo: write them by hand.
""")

A("""## 11. Rule conflicts noticed

- The pass line of D6 ("at least 100 live addresses per lane") and section 6.3 (the lanes of its table; "Lane 3 has no live multiple for the second pair"; Psi_2: none) differ on lane 3 of Psi_2, Psi_4, Psi_8, which read 0 at every multiple with 0 live addresses. I applied the section 6.3 table. A ruling on the pass line is asked for.
- The brief's budget of about 90 minutes was exceeded (D8 needed three passes: registration, slice, main run; the generator and the analysis of D6 and D7 took one run each). No compute rule fired: the largest job, the D8 main run, took 272.2 s.
- The brief asks that every number in the report come from a cell's printed output. Three kinds of statement are not computed from the series by a cell: the formulas of the field behind the eta-quotient orders and the dimension counts (their results are printed by the cells of section 6; the formulas are mine, marked), the cusp-form reading of D14c (HYPOTHESIS_ACTIVE, marked), and my pre-run estimate of about 20 minutes for the D8 main run (section 5; not printed by any cell).
- The post hoc cells read saved files and form no contract State, so they print no four controls; the setup and controls of the node runs are in section 2.
- The system note for subagents says not to write report files; the brief names REPORT.md and MANIFEST.md as deliverables, so I wrote them (by cells) and put the findings in my final message as well.
""")

A("""## 12. Test nodes proposed, written before any run (PENDING, not run)

- **D14b** (s = 25, n = 6, 50 squares). Claim: the last coefficient is -(-16)^6 = -16777216 and the second-last is 2^12 (5^24 + 95) = 244140625000000389120 (post hoc check of section 6: the formulas fitted on s = 9, 13, 17, 21). Test: run the s = 25 line (judge, then trays and the contract). Pass: both equal. Fail: either differs; record the first difference and find why. Cost: the s = 21 judge cell took 466.2 s; the s = 25 judge has not been timed. Status PENDING.
- **D14c** (why the line exists). Claim: the five products of s = 21 span the part of S_21(Gamma_0(4), chi_-4) with equal orders at infinity and at 0, of dimension (s - 1)/4 = 5, and f_42 lies in it. Test: exact q-expansion linear algebra on a basis of the cusp space for s = 9, 13, 17, 21 (dimensions 3, 5, 7, 9, section 6), the part with equal orders at infinity and 0, and the membership of E_s f_(2s). Pass: dimensions 2, 3, 4, 5 and membership. Fail: any other dimension or a non-member. Status PENDING.
- **D7b** (window artifacts elsewhere). Claim: the support rows of the 2,000-address atlas that belong to the 21 sequences outside the nine products (30 - 9) include window artifacts of the kind found for Psi_2. Test: the same run at 1,000,000 addresses for those sequences with the same classification. Pass: each such row is a support row at the wider window or is listed as gone with its first non-zero address. Fail: not applicable (a count). Status PENDING.
- **H-keys closing test**: lookup of the 152 keys after the two f_22 variants are added to the harness files; pass 152 of 152. Status PENDING.
""")

A("""## 13. For memory (suggested; the main session decides)

- D14 line for the 42 squares equals the pre-registration (D14_run_log.txt, section 6). The last coefficient is -(-16)^n on four lines (s = 9, 13, 17, 21), the second-last (-1)^n 2^(s-13) (5^(s-1) + 4s - 5): OBSERVED, fitted after the fact, D14b PENDING (D14_pattern_check_log.txt). The 2-adic rule is REJECTED_BY_GATE as a general rule. The sentence "dimension (s-1)/4" was wrong; the cusp space has dimension (s-3)/2.
- D8: the 266,666 integers past the first lift need lifts 2, 3, 4 (largest 107 digits); the evidence folder's `rung_for`, the contract's loop and my T03f ladder name the same lift for each of the 256,044 integers checked (D8_rung_for_crosscheck_log.txt, section 5).
- D6 and D7: the forced sets of section 6.3 hold unchanged at 1,000,000 addresses; lane 3 of Psi_2, Psi_4, Psi_8 is a support row, not a lock; 2,000-address atlas rows can be window artifacts (Psi_2 classes 5 and 31 mod 37: first non-zero address 2029).
- The T03f control total depends on the configuration: 8486 with the six sisters and the extension lanes 17, 19; 4294 with the evidence folder's ten sisters and no extension lane; same contract sha256 (T03f_totals_log.txt).
- The compiled generator `ramB_gen_wide.c` does 9 products x 15 trays x 1,000,000 addresses in 93.6 s (D6_D7_run_log.txt).
- Memory files read: `/preferences.md` and `/areas/cram-terms.md`. They shaped wording and rules (hedges, internal labels, grades); no result of this report comes from memory.
""")

A("""## 14. Numbers computed while building this report

Printed by the report-building cell from the saved files, integer arithmetic only (also saved as `REPORT_build_log.txt`):
""")
A('@@CALC@@')

A("""## 15. Files

`MANIFEST.md` lists every deliverable with its kind, size and content. `ramB_check_report.py` checks this report against the saved files that its excerpts and numbers come from (every excerpt line verbatim, the numbers of the prose, the words that the rules forbid or that hedge, file names and sizes); its output for this report is `REPORT_provenance_log.txt`. `cells_index.txt` and `earlier_cells_outputs.txt` were written by run_0rt7jajp68nzv01swwjbq4pedm (a read-only extraction from the shared run record); that cell, the report-building cell, the provenance cell and the manifest cell are not in the index. The code of each cell is in the run record `notebook.ipynb` under the run id of the excerpt; the sources that the cells ran are saved here (`ramB_gen_wide.c`, `ramB_d6_d7_analysis.py`, `ramB_bigtray.py`, `ramB_d8.py`, `ramB_d14.py`, `ramB_make_report.py`, `ramB_check_report.py`, `ramB_make_manifest.py`).
""")

calc_text = '\n'.join(CALC)
report = '\n'.join(R).replace('@@CALC@@', fence(CALC))
open(f'{D}/REPORT.md', 'w', encoding='utf-8').write(report)
open(f'{D}/REPORT_build_log.txt', 'w', encoding='utf-8').write(calc_text + '\n')
print(f'REPORT.md written: {len(report)} characters, {report.count(chr(10)) + 1} lines; REPORT_build_log.txt {len(CALC)} lines')
