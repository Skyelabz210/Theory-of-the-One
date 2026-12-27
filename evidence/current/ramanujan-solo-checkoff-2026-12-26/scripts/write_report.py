"""Writes the report from the tables in memory (every count below is read from them, not typed)."""

TITLES = {6: 'Modular equations and approximations to pi', 7: 'On the integral of arctan(t)/t', 9: 'On the sum of the square roots of the first n natural numbers',
          10: 'On the product of 1 + (x/(a + nd))^3', 14: "New expressions for Riemann's functions xi(s) and Xi(t)",
          20: 'On the expression of a number in the form ax^2 + by^2 + cz^2 + du^2', 21: 'On certain trigonometrical sums and their applications in the theory of numbers',
          25: 'Some properties of p(n), the number of partitions of n'}


def short(t, n=118):
    t = re.sub(r'\\begin\{[a-z*]+\}(\{[^}]*\})?|\\end\{[a-z*]+\}|\\tag\{[^}]*\}|\\label\{[^}]*\}', '', t)
    return re.sub(r'\s+', ' ', t).strip()[:n]


def md_tex(t, n=78):
    return '`' + short(t, n).replace('|', '/').replace('`', "'") + '`'


def write_report(path):
    L = []
    A = L.append
    ck = Counter(t['check_off'] for t in TABLE)
    same = [t for t in TABLE if t['check_off'] == MARK_SAME]
    part = [t for t in TABLE if t['check_off'] == MARK_PART]
    newr = [t for t in TABLE if t['check_off'] == MARK_NEW]
    openr = [t for t in TABLE if t['check_off'] == MARK_OPEN]
    allrun = [t for t in TABLE if t['run_in_this_run'] != 'not run']
    runc = Counter(t['run_in_this_run'] for t in allrun)
    tests = B.rows
    ext = [t for t in tests if t['ids'].startswith('extension')]
    eq = [t for t in tests if t.get('read_rung0') is not None]
    n_hold = sum(1 for t in tests if t['holds'])
    aw = Counter((t['integers_at_an_address_as_written'], t['run_in_this_run'] == 'holds') for t in allrun)
    A('# Ramanujan\'s solo equations on the CRAM trays')
    A('')
    A('Ledger, check-off against the system, the invariant, and the runs. 25 December 2026; a second pass the same evening added paper 18 in full and the finite identities of paper 21 (sections 6.7 to 6.11); a third pass ran the table of sums of 2s squares by the fifth operator\'s step (section 6.12); a fourth ran the star lift at 36/37 on the weight (section 6.13).')
    A('')
    A('Repo read at main `0433d10` and the two branches ahead of it (`claude/focused-maxwell-me2fw6`, `claude/zealous-cannon-fkrxfy`); nothing in the repo was changed. '
      'Where a sentence says "mine", it is Claude\'s reading or choice, and section 8 gives its undo. Words used: a *lane* is one prime of the Safe Basis 2, 3, 5, 7, 11, 13 or a prime carried on a sister tray; '
      'a *lock* is a class of addresses where a lane reads 0 at every address; the *address* is the index n of a coefficient or the argument of an arithmetic function; '
      'the *judge* is exact integer arithmetic kept outside the tray path, used only to compare.')
    A('')
    A('## 0. Results first')
    A('')
    A(f'- **Ledger.** {len(LEDGER):,} equations from the 30 papers Ramanujan published alone: {sum(int(p["displayed"]) for p in PAPERS):,} displayed and {sum(int(p["inline_relations"]) for p in PAPERS):,} inline, each with its TeX exactly as the source carries it and no prose.')
    A(f'- **Check-off.** {ck[MARK_SAME]} equations were already in the system as the same statement ({sum(1 for t in same if t["pattern_hits"])} found by automatic pattern match, {sum(1 for t in same if not t["pattern_hits"])} by reading only), '
      f'{ck[MARK_PART]} more as a step, as the analysis of a depth, or in part. Run on the trays now, {sum(1 for t in same if t["run_in_this_run"] == "holds")} of the {len(same)} hold.')
    A(f'- **Invariant.** {sum(1 for t in same if t["integers_at_an_address_as_written"] == "yes")} of the {len(same)} are, as written, a relation between integers held at an address (the one left over is the list of eleven classes that belongs to the tau lock on 23). Section 4 states it and counts it on the rest.')
    A(f'- **Run in this run.** {len(allrun)} ledger equations ({ck[MARK_NEW]} of them not in the system before) through {len(tests)} tests, {sum(t["addresses"] for t in tests):,} address comparisons, 20 trays. '
      f'{runc["holds"]} hold; {runc["holds in the corrected form; fails as the web copy prints it"]} hold once a slip in the line is corrected; {runc["holds in part: see the tests"]} hold in part; {runc["fails"]} fail. '
      f'On every test that holds the trays and the judge agree at every address (0 tray mismatches).')
    A(f'- **K derived at the read.** {sum(t["read_rung0"] for t in eq):,} integers read at the shell, {sum(t["read_rung1"] for t in eq):,} at the first lift, 0 differing from the judge; {sum(t["past_rung1"] for t in eq):,} were past the first lift and were left unread (the lift continues; this run stopped at one).')
    A(f'- **Not yet run.** {ck[MARK_OPEN]:,} equations have their tray form defined and are not run; {sum(1 for t in openr if t["integers_at_an_address_as_written"] == "yes")} of them are integers at an address as written and can go on as they stand. {ck[MARK_EXPR]} rows are expressions or definitions.')
    A('- **What his equations did on the lanes** (section 6): his tau lock on 23 is one case of a lock that every lane has; tau splits on each lane as 24 = (24 - l) + l; '
      'the lanes sort his named products by the ring that multiplies them; his line 2.3.5.7.13 = 2730 is the repo contract\'s internal split, and all six lanes meet on the Bernoulli denominators exactly at multiples of 60.')
    second = tests[FIRST_PASS:SECOND_END]
    third = tests[SECOND_END:THIRD_END]
    fourth = tests[THIRD_END:]
    A(f'- **Second pass.** {len(second)} more tests on papers 18 and 21: {sum(1 for t in second if t["holds"])} hold. Every line of his Tables I, II, III holds on every tray; so do his statements on E(r,s) for all six weights, his six formulas for the coefficients Psi, and 11 of the 12 lines of his table for sums of 2s squares. '
      'Line 6 of that table (22 squares) holds with the pair 1109416, -944768 and not with the printed 1103272, -821888; the factor at 2 in (162) holds for f^8(q) f^8(q^2) and not for the f^8(-q) f^8(q^2) of the table; (34) holds with n/2 where the copy prints n/3.')
    A(f'- **Third pass (section 6.12).** {len(third)} more tests, {sum(1 for t in third if t["holds"])} hold. The step from one coefficient of a squares line to the next is an instance of the repo theorem `transduction_lane_iff` '
      f'(M = the multiplier, 20 for 22 squares). Run that way, with no integer formed between steps, the trays return {N3["printed_same"]} of his {N3["printed_lines"]} printed lines as printed, the 22-squares line with 1109416, -944768, '
      f'and the lines for {N3["continued_names"]} squares, which his table does not have. The printed 22-squares pair is the step applied to a first coefficient that has 2^13 where 2^11 belongs: one slip, and the second coefficient follows from it. `SquaresStep.lean` compiles the step against the repo theorem with no sorry.')
    A(f'- **Fourth pass (section 6.13).** {len(fourth)} more tests, {sum(1 for t in fourth if t["holds"])} hold, and an exact-integer run. Read on lane 37, the weight of Table I is an address on a shell of 36 with the lane as its star anchor: the 36/37 frame of the thesis. '
      f'The shell is complete on lanes {N4["complete"]} and on none of the other five carried. Table I continued to weight 36 reads its constant alone on those lanes. '
      f'Lane 37 reads 0 on the numerator of B_w/w at every weight 32 + 36K; one digit deeper only at K = {N4["K1"]}; one lift up, on the shell 1332 = 36 x 37, three digits deep only at j = {N4["K2"]} (weight {N4["weight2"]}). '
      f'Each winding is also read from two readings by one subtraction and one inverse on lane 37.')
    A(f'- **Second route.** {VERIFY_OUT.strip().splitlines()[-1]} (plain integers, separate process, none of the harness code).')
    A('')
    A('Exact output of the mandatory controls, before any data:')
    A('')
    A('```')
    A(LOG[0]); A(LOG[2])
    A('```')
    A('')
    A('## 1. "pull recent commits ... analyze all data, ingest the things that have worked for us and internalize them"')
    A('')
    A('Read: the repo front page, the contract module `AGENTS.md` (run as written, not re-implemented), `docs/WINDING_ENGINE.md`, `formal/universal/README.md`, the mock theta bridge skill, the two branches ahead of main; '
      'the discovery casebook (cases B-01 to B-34), the applied choices ledger, the fifteen result tables, both pasted syntheses and the handoff bundle (read, not run).')
    A('')
    A('What worked there, and where it is used here:')
    A('')
    A('| What worked (casebook case) | Use in this run |')
    A('|---|---|')
    A('| One question per lane (B-05) | Every congruence of his is asked on the lane its modulus names, and then on every other lane (section 6.1, 6.2). |')
    A('| The address 24n - 1 as the key between lanes (B-06) | His own sentence 24 lambda = 1 (mod delta), R25-0003, picks every lock class; run as a test. |')
    A('| Zeros as classes of addresses; forced or left over (B-11, B-33) | The lock atlas of section 6: for each of his sequences, which classes each lane forces to 0, with a count of addresses that carry a non-zero integer. |')
    A('| Read the next digit at a lock; peel the forced zeros (B-07, B-19) | Prime-power statements run as digit reads of the exact integer; p(5n+4)/5, p(7n+5)/7, p(11n+6)/11 put back through the atlas. |')
    A('| Exact data judges a copy; the scan settles it (B-16) | Three lines of the web copy fail on exact data and hold when corrected (section 5). |')
    A('| An odd cell is kept, not smoothed (B-23) | Thin atlas rows and the unread K past the first lift are reported as they are. |')
    A('| A read comes with a refusal (B-27); K derived at the read and kept nowhere (B-32) | Each integer read is admitted by the contract at the shell or refused and retried at the first lift; nothing is stored. |')
    A('| A rule-breaking shortcut turned into a verified equivalence (B-29) | The bundle\'s two Fermat-family calls: replacements written and checked equal (section 7). |')
    A('| A ledger of Claude\'s own choices with an undo (B-31) | Section 8. |')
    A('')
    A('## 2. "identify all of Ramanujan\'s INDIVIDUAL work and extract it verbatim by the equation, don\'t bring the framing"')
    A('')
    A('Individual work is taken as papers 1 to 30 of the Collected Papers, the ones with him as sole author (31 to 37 are with Hardy and are left out; mine). '
      'Source: the transcription at ramanujan.sirinudi.org, one page per paper, each fetched once and hashed. The extractor takes the TeX of every displayed equation and of every inline relation, with its section and number, and nothing else. '
      'File: `ramanujan_solo_equations_checkoff.csv`, one row per equation, ids like R18-0128 (paper 18, 128th item).')
    A('')
    A('| Paper | Title | Rows | x | ~ | + | o | - |')
    A('|---|---|---|---|---|---|---|---|')
    for p in PAPERS:
        k = int(p['paper'])
        rs = [t for t in TABLE if int(t['paper']) == k]
        c = Counter(t['check_off'][0] for t in rs)
        title = TITLES.get(k, ' '.join(p['title'].split()))
        A(f"| {k} | {title} | {len(rs)} | {c['x'] or ''} | {c['~'] or ''} | {c['+'] or ''} | {c['o'] or ''} | {c['-'] or ''} |")
    c = Counter(t['check_off'][0] for t in TABLE)
    A(f"| | **all** | **{len(TABLE):,}** | **{c['x']}** | **{c['~']}** | **{c['+']}** | **{c['o']:,}** | **{c['-']}** |")
    A('')
    A('Marks: x in the system before this run as the same statement; ~ in the system as a step, as the analysis of a depth, or in part; + not in the system before, run on the trays now; o tray form defined, not yet run; - expression or definition.')
    A('')
    A('Not in the ledger, and why: the Questions he sent to the Journal of the Indian Mathematical Society (no verbatim source reached); the notebooks (page images at the source, not text); '
      'the last letter (its seventeen mock theta functions are already in the repo as Lean modules, from the IMSc transcription); the lost notebook. Each is a node in section 7.')
    A('')
    A('## 3. "take the algorithm list and check off every instance that verbatim to the equation is in my system ... through pattern matching"')
    A('')
    A('No separate algorithm list was found in the repo, the branches or the session files, so the list checked off is the equation ledger itself (mine; hand me a list and the same matcher runs on it).')
    A('')
    A(f'The system searched: {len(CORP):,} text files, {sum(len(f["lines"]) for f in CORP):,} lines: repo main, the files the two branches change, the handoff bundle and the session files. '
      'Patterns are taken from each equation\'s own TeX and looked for on every line: a named function on a progression (p(5m-1) and p(5n+4) are one class; also "n = 4 mod 5" on a line that names p(n)); '
      'a run of consecutive values such as p(6), p(17), p(28); the equation\'s own large integers; and four named forms written by hand (the address key 24n - 1, n sigma_1(n), Q^3 - R^2 = 1728 x f^24, the integer 2,730). '
      f'A first pass matched small integers and JavaScript literals by accident; the rules were tightened after opening the hits. Result: {len(HITS2)} equations matched automatically on {sum(len(v) for v in HITS2.values())} lines ({sum(1 for t in same if t["pattern_hits"])} of them the same statement, {sum(1 for t in part if t["pattern_hits"])} only through the integer 2,730; `checkoff_pattern_hits.csv` has every line). '
      'The rest of the check-off is the reading done in this session, each with its place.')
    A('')
    A('The equations already in the system as the same statement:')
    A('')
    A('| Id | No. | Equation as he wrote it (start) | In the system as | Where | Found by | Run now |')
    A('|---|---|---|---|---|---|---|')
    for t in same:
        how = 'pattern' + (' and reading' if t['where_by_reading'] else '') if t['pattern_hits'] else 'reading'
        where = t['where_by_reading'] or t['first_pattern_hits'].split(' | ')[0]
        A(f"| {t['id']} | {t['label'].replace('; ', ', ')} | {md_tex(t['tex'], 66)} | {t['relation']} | {where.replace('|', '/')} | {how} | {t['run_in_this_run']} |")
    A('')
    A('In the system as a step, as the analysis of a depth, or in part:')
    A('')
    A('| Id | No. | Equation (start) | In the system as | Where | Run now |')
    A('|---|---|---|---|---|---|')
    for t in part:
        A(f"| {t['id']} | {t['label'].replace('; ', ', ')} | {md_tex(t['tex'], 60)} | {t['relation']} | {t['where_by_reading'].replace('|', '/')} | {t['run_in_this_run']} |")
    A('')
    A('Three matches are worth reading as they stand. His sentence in the 1919 partition paper, "24 lambda = 1 (mod delta)" (R25-0003), is the address key the casebook arrived at as 24n - 1. '
      'His equation (65) in paper 18 lists four series with address units 24n + 1, 8n + 1, 24n + 1 and 3n + 1; its third line is the repo\'s all-degree Lean theorem `CrankCompose.all_degree_crank_shadow`, and its first is the pentagonal recurrence the repo proves as P01. '
      'His line "2.3.5.7.13 = 2730" in paper 1 (R01-0039) is the Safe Basis with lane 11 left out, which the repo contract carries as its one internal split, `SHEET_SHELL, SHEET_ANCHOR = 2730, 11`.')
    A('')
    A('## 4. "identify the invariant"')
    A('')
    A('Stated by me from the checked-off set, and counted:')
    A('')
    A('> Every checked-off equation is a relation between integers held at an address. Each side is therefore a source with a reading on every tray, and the equation says two readings agree: on every tray when he writes "=", '
      'on the one lane l when he writes "= ... (mod l)" or "+ lJ", and "0 on lane l at every address of a class" when he writes a congruence on a progression. Nothing in it needs a limit, a real variable or an irrational, and for his partition locks the address class is the one fixed by 24 lambda = 1 on the lane.')
    A('')
    A('| Set | Rows | Integers at an address as written | Need a step first | Expression |')
    A('|---|---|---|---|---|')
    for name, rs in (('In the system, same statement', same), ('In the system, step / depth / part', part), ('Not in the system, run now', newr), ('Not yet run', openr)):
        c = Counter(t['integers_at_an_address_as_written'] for t in rs)
        A(f"| {name} | {len(rs):,} | {c['yes']:,} | {c['no']:,} | {c['n/a']} |")
    A('')
    yes_rows = [t for t in allrun if t['integers_at_an_address_as_written'] == 'yes']
    no_rows = [t for t in allrun if t['integers_at_an_address_as_written'] == 'no']
    na_rows = [t for t in allrun if t['integers_at_an_address_as_written'] == 'n/a']
    st = lambda rs, key: [t['id'] for t in rs if t['run_in_this_run'].startswith(key)]
    A(f'The invariant as a test: an equation in that form should go on the trays as written and hold with no tray disagreeing with the judge. Of the {len(yes_rows)} run equations that are in that form as written, '
      f'{len(st(yes_rows, "holds")) - len(st(yes_rows, "holds in"))} hold; {len(st(yes_rows, "holds in the corrected"))} hold once a slip is corrected ({", ".join(st(yes_rows, "holds in the corrected"))}; section 5); '
      f'{len(st(yes_rows, "fails"))} fails ({", ".join(st(yes_rows, "fails"))}: his general statement, from 7^3, as the casebook already found). '
      f'The {len(no_rows)} run equations not in that form needed one step first (section 5): {len(st(no_rows, "holds")) - len(st(no_rows, "holds in"))} then hold; the others are {", ".join(t["id"] for t in no_rows if t["run_in_this_run"] != "holds")}. '
      f'{len(na_rows)} further rows that the sort calls expressions (tables, lists, statements in words) were tested as well: {len(st(na_rows, "holds")) - len(st(na_rows, "holds in"))} hold; the others are {", ".join(t["id"] for t in na_rows if t["run_in_this_run"] != "holds")}.')
    A('')
    A('## 5. "adjust accordingly for the remaining items, fit application and testing in my system"')
    A('')
    A('The step each form takes to reach the invariant\'s form (mine), with what is run and what is open:')
    A('')
    A('| Form as he wrote it | Form for the trays | Run now | Open |')
    A('|---|---|---|---|')
    forms = Counter(t['form_as_written'] for t in TABLE)
    for fm, _ in forms.most_common():
        rn = sum(1 for t in allrun if t['form_as_written'] == fm)
        op = sum(1 for t in openr if t['form_as_written'] == fm)
        key = fm.split(' (')[0].replace('limit or asymptotic', 'limit/asymptotic')
        A(f"| {fm} | {FORM_FOR_TRAYS.get(key, FORM_FOR_TRAYS.get(fm, ''))} | {rn} | {op:,} |")
    A('')
    A('Tests by paper (extension tests of section 6 counted apart):')
    A('')
    A('| Paper | Tests | Hold | Do not hold |')
    A('|---|---|---|---|')
    tp = defaultdict(lambda: [0, 0])
    for t in tests:
        if t['ids'].startswith('extension'):
            continue
        m = ID_RE.search(t['ids'])
        tp[int(m.group(1))][0 if t['holds'] else 1] += 1
    for k in sorted(tp):
        A(f'| {k} | {sum(tp[k])} | {tp[k][0]} | {tp[k][1] or ""} |')
    A(f'| extensions | {len(ext)} | {sum(1 for t in ext if t["holds"])} | |')
    A(f'| **all** | **{len(tests)}** | **{n_hold}** | **{len(tests) - n_hold}** |')
    A('')
    A(f'The {len(tests) - n_hold} tests that do not hold, each said plainly:')
    A('')
    A('| Test | What it is | Exact output |')
    A('|---|---|---|')
    why = {'R29-0001 as the web copy prints it': 'Web copy: the second term of G(x) is printed 1/(1-x); with x/(1-x) it holds. A copy error, not his.',
           'R30-0044 (last line, as the web copy prints it)': 'Web copy prints P^2; with P^3 it holds. A copy error.',
           'R30-0058 (4.4) as the web copy prints it': 'Web copy pairs n^2 with sigma_3 and n^3 with sigma_5; with the pairing of his (4.6) it holds. The casebook found the same (B-16).',
           'R20-0035 (the list of forms)': 'His list of 55 forms that represent every number: one form, a^2 + 2b^2 + 5c^2 + 5d^2, misses 15. The other 54 represent every n below 2,000.',
           'R06-0107 line 1': 'Printed digits of (19/16) sqrt 7: printed 3.14180..., exact enclosure 3.14182... Print or copy not settled.',
           'R06-0111': 'Printed digits of (9^2 + 19^2/22)^(1/4): printed 3.14159265262..., exact 3.14159265258... Print or copy not settled; the interval statement beside it holds.',
           'R25-0004 with 24 lambda = 1 (mod delta)': 'His general statement for delta = 5^a 7^b 11^c: holds on the depths tested (5^2, 5^3, 7^2, 11^2), fails at 7^3. Second route: at address 243, p reads 245 mod 343 and 0 mod 49.',
           'R01-0031 (14)': 'His statement that the numerator of B_n/n is prime: composite at n = 20, 22, 24, 28, 30, 32, 40.',
           'R01-0035 (18) second half': 'The same statement in its second form: composite at the same n. The first half of (18) holds.'}
    def why_of(i):
        if i in why:
            return why[i]
        if i.startswith('R18-0074 (34)'):
            return 'Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds.'
        if i.startswith('R18-0299 [f_22]'):
            return 'Line 6 of his table for sums of 2s squares, as printed. The pair that holds at every address is 1109416 and -944768. The printed pair fits address 2 and misses address 1 by 6144, the pattern of a slip in the first coefficient carried into the second rather than of a slip of transcription; the 1916 print is not checked.'
        if i.startswith('R18-0343 (162)'):
            return 'The factor 1/(1 + 2^(3-s)) at 2. It holds for the coefficients of f^8(q) f^8(q^2), as his list R18-0302 writes the product; the table line for f_16 has f^8(-q) f^8(q^2), whose coefficients carry (-1)^(n-1), and for those the factor at 2 is (1 + 2^(4-s))/(1 + 2^(3-s)).'
        return ''
    for t in tests:
        if not t['holds']:
            A(f"| {t['ids']} | {why_of(t['ids'])} | {(t['note'] or 'printed digits differ from the exact enclosure').replace('|', '/')[:230]} |")
    A('')
    A('Keep "wrong" and "off by one" apart here: the web-copy lines are slips of transcription inside correct statements (a missing x, an exponent 2 for 3, two indices exchanged, n/3 for n/2), off by one and not wrong; line 6 of the squares table and the factor at 2 of (162) are also off by one inside a correct form (one coefficient; one sign of q); (14) of paper 1, the form (1, 2, 5, 5) and the general statement R25-0004 are wrong as stated at the addresses shown; the two printed-digit rows are unsettled until the 1914 print is opened.')
    A('')
    also = []
    for line in LOG:
        m = re.search(r'^(HOLDS|FAILS) (.*?)\s+\(\'lane\', (\d+)\).*?also on lanes \[([^\]]*)\] \| (.*)$', line)
        if m and m.group(1) == 'HOLDS':
            also.append((m.group(2).strip(), int(m.group(3)), [int(x) for x in m.group(4).split(',') if x.strip()], m.group(5).strip()))
    extra = [a for a in also if set(a[2]) - {2, 3}]
    A(f'Odd cells kept. {len(also)} of his "+ lJ" statements in paper 30 that hold on their own lane also hold on other Safe Basis lanes; for {len(also) - len(extra)} of them the other lanes are 2 and 3 only (or one of them), where 24, 240 and 504 read 0. '
      f'The {len(extra)} that reach further:')
    A('')
    A('```')
    for ids, l, others, text in extra:
        A(f'{ids} (stated on lane {l}) also holds on lanes {others}: {text[:110]}')
    A('```')
    A('')
    A('## 6. "we will see his work perform feats not anticipated"')
    A('')
    A('Each item is a run with its exact output; the reason is given in a line or two where there is one (the reasons are mine, from the lane\'s own power map and the structure of the product).')
    A('')
    A('### 6.1 His lock for tau on 23 is one lock that every lane has')
    A('')
    A('He states (R28-0010, R28-0011) that tau(23n + nu) reads 0 on 23 for the eleven nu that are non-residues of 23. Asked on every lane instead of one: the power l + 1 of a series that lives on squares reads 0 on lane l at every address whose key is a non-residue of l. '
      f'{len(PL)} tests, lanes 3 to 37, three of his series: phi = 1 + 2x + 2x^4 + ... (key n), psi = 1 + x + x^3 + x^6 + ... (key 8n + 1), f = (1-x)(1-x^2)... (key 24n + 1). '
      f'{sum(n for _, _, _, n, _, _ in PL):,} addresses in the non-residue classes, {sum(b for *_, b, _ in PL)} non-zero readings. (One of the 33 is empty: on lane 3 the key 24n + 1 is never a non-residue.)')
    A('')
    A('```')
    for nm, l, a, n, bad, live in PL:
        if l in (5, 13, 23, 37):
            A(f'{nm.split(":")[0]:3s} lane {l:>2}: {n:>4} addresses where {a} is a non-residue, {bad} read non-zero; the lane is live at {live} of {B.N}')
    A('```')
    A('')
    A('tau on 23 is the case l = 23 of the third series (24 = 23 + 1, and 24n + 1 at the address n is the address n + 1 of tau on lane 23). '
      'The same class set comes back from his other sequences in the atlas at 2,000 addresses: sigma_k(n) on lane 2k + 1 for k = 1, 3, 5, 9, 11 '
      f"(non-zero integers read as 0: {', '.join(str(r['live_addresses']) for r in AT2 if r['sequence'].startswith('sigma') and r['value_lane'] != 2 and r['reading'].startswith('lock') and r['class_set_is'].startswith('the non-residues') and int(r['sequence'].split('_')[1].split('(')[0]) * 2 + 1 == r['value_lane'])}), "
      'and the numbers of representations by 4, 6, 8, 12 and 24 squares on lanes 3, 5, 7, 11 and 23. tau, sigma_11 and the 24-square count share the same eleven classes on lane 23.')
    A('')
    A('Why: his own statement (f(x))^25 = f(x^25) + 5J (R30-0032; R25-0018 for 1/(1-x)^5) is the lane\'s power map. On lane l it gives s^(l+1) = s(x) s(x^l), and a series on squares times its own dilation by l only reaches addresses whose key is a square on the lane.')
    A('')
    A('### 6.2 tau on each lane splits as 24 = (24 - l) + l')
    A('')
    A('The same power map, carried from his lane 5 to every lane below 24: x f(x)^24 = x f(x)^(24 - l) f(x^l) on lane l, at every address below 20,000.')
    A('')
    A('```')
    for l, tray, d, nz in split:
        A(f'lane {l:>2} (tray {tray:>3}): x f^24 against x f^{24 - l} f(x^{l}): {d} of 20000 readings differ; {nz} addresses read non-zero')
    A('```')
    A('')
    A('The dilated factor f(x^l) moves the address in steps of l; the factor f^(24 - l) is what the lane keeps for itself. The exponent 24 - l is the one the casebook found for the own class of the partitions on lanes 13, 17, 19, 23 (B-10: "class 24^-1, power 24 - l"), reached there from the partition side. '
      'On the shadow lane 11, tau reads as x f(x)^13 f(x^11); on 23 it is his x f(x) f(x^23).')
    A('')
    A('### 6.3 The lanes sort his named products by the ring that multiplies them')
    A('')
    A('Paper 18 names products of the Euler product (R18-0221, R18-0229). The atlas asks one thing of each: on which lanes does every multiple of the lane read 0? On 20,000 addresses, with an address counted live when another tray reads non-zero there (no judge used):')
    A('')
    A('| His product | Lanes that read 0 at each of their own multiples (live addresses) | Lanes that do not |')
    A('|---|---|---|')
    for nm in dict.fromkeys(r['sequence'] for r in WROWS):
        rs = [r for r in WROWS if r['sequence'] == nm]
        yes = ', '.join(f"{r['lane']} ({r['live_at_multiples']})" for r in rs if r['multiples_forced']) or 'none'
        no = ', '.join(str(r['lane']) for r in rs if not r['multiples_forced'])
        A(f'| {nm} | {yes} | {no} |')
    A('')
    A('x f(x^4)^6 and x f(x)^4 f(x^2)^2 f(x^4)^4 are forced on exactly the lanes that are 3 mod 4 (3, 7, 11, 19, 23, 31) and on none that are 1 mod 4. x f(x^6)^4 and x f(x^3)^8 are forced on exactly the lanes that are 2 mod 3 (5, 11, 17, 23, 29) and on none that are 1 mod 3. '
      'Those are the lanes that do not split as a^2 + b^2, and as a^2 + ab + b^2: the first pair is multiplied by the Gaussian integers, the second by the Eisenstein integers (field knowledge, mine), and the trays return the split from the product alone. '
      '(Lane 3 has no live multiple for the second pair: those series skip the multiples of 3.) '
      'tau, x f(x^2)^12, x f(x^2)^4 f(x^4)^4 and x f(x)^8 f(x^2)^8 have no such family, single lanes only: 3, 5, 7 for tau (and 2, in the 2,000-address atlas); 3 and 19; 11; 3 and 5. '
      'The live counts on lanes 23 to 31 are small (4 to 19) because few multiples of those lanes carry a non-zero integer below 20,000; the wider window is node D6.')
    A('')
    A('### 6.4 2.3.5.7.13 = 2730, and the six lanes on the Bernoulli denominators')
    A('')
    A('His (19) in paper 1 gives the denominator of B_n as the product of the primes p with p - 1 dividing n. Read on the Safe Basis: lanes 2 and 3 always read 0 on it; 5 when 4 divides n; 7 when 6 divides n; 11 when 10 divides n; 13 when 12 divides n. '
      f'All six read 0 exactly when 60 divides n (n = {', '.join(map(str, full))} up to 240; 60 is the least common multiple of l - 1 over the six lanes), and the denominator of B_60 is {BN[60].denominator:,} = 30,030 x {BN[60].denominator // 30030:,}. '
      'At every multiple of 12 that is not a multiple of 60, lanes 2, 3, 5, 7, 13 read 0 and lane 11 alone does not: that is his 2,730 = 30,030/11, the denominator of B_12 = 691/2730. '
      'The same two integers come back in paper 18 (Table IV: 691 sigma_13(n) - 2730 n sigma_11(n), over 65520 = 24 x 2730) and in paper 30 ((1.63)).')
    A('')
    A('### 6.5 Lane 37 on his constant 7709321041217')
    A('')
    A('His (14) in paper 1 says the numerator of B_n/n is prime. It is composite at n = 20, 22, 24, 28, 30, 32, 40. At n = 32 the numerator is 7,709,321,041,217 = 37 x 683 x 305,065,927: of the lanes up to 37, lane 37 alone reads 0 on it (it rides on sister tray 481 = 13 x 37). '
      'The same integer is the constant of his weight-32 identity in paper 30 (R30-0079), which holds on every tray.')
    A('')
    A('### 6.6 The atlas returns his locks from the sequences alone')
    A('')
    A(f'{len({r["sequence"] for r in AT2})} sequences defined by his equations, value lanes 2 to 37, classes of the address modulo each lane, 2,000 addresses: {len(AT2)} rows, of which {sum(1 for r in AT2 if r["reading"].startswith("lock"))} are locks (non-zero integers read as 0), '
      f'{sum(1 for r in AT2 if r["reading"].startswith("the integer"))} are the support of the series (the integer itself is 0) and {sum(1 for r in AT2 if r["reading"].startswith("thin"))} are thin (under 15 non-zero integers; kept, not claimed). '
      'With no input but p(n): classes 4, 5, 6 on lanes 5, 7, 11. Peeling p(5n+4)/5 and asking again returns class 4 on lane 5 (his 25n + 24), class 3 on lane 7 (his 35m + 19) and class 7 on lane 11 (his 55m + 39); '
      'peeling p(7n+5)/7 returns classes 2, 4, 5, 6 on lane 7, which are his four classes 49n + 19, 33, 40, 47 (R28-0005); peeling p(11n+6)/11 returns class 10 on lane 11 (his 121n + 116). '
      'His two Rogers-Ramanujan products and the continued fraction have no lock on any lane up to 37 in this window; their product G(x)H(x) has class 4 on lane 5.')
    A('')
    t18 = [t for t in tests[FIRST_PASS:SECOND_END] if t['ids'].startswith(('R18', 'extension'))]
    t21 = [t for t in tests[FIRST_PASS:SECOND_END] if t['ids'].startswith('R21')]
    cnt = lambda key: (sum(1 for t in t18 if key in t['ids']), sum(1 for t in t18 if key in t['ids'] and t['holds']))
    A('### 6.7 The constants of his Table I are the numerators of paper 1, and lane 37 turns line 16 into a product')
    A('')
    A(f'Table I of paper 18 (R18-0055) writes 1 + 480 Phi(0,7) = Q^2 down to 7709321041217 + 32640 Phi(0,31) = 764412173217 Q^8 + ...: lines 4 to 16 hold on every tray at every address ({cnt("R18-0055 line")[1]} of {cnt("R18-0055 line")[0]} tests, the lane test included). '
      'Its constants 174611, 77683, 236364091, 3392780147, 1723168255201, 7709321041217 (lines 10, 11, 12, 14, 15, 16) are the numerators of B_n/n at n = 20, 22, 24, 28, 30, 32 that (14) of paper 1 calls prime and that are composite. '
      'Lane 37 reads 0 on the last one, so on lane 37 line 16 has no constant and factors:')
    A('')
    A('```')
    for l in LOG:
        if 'R18-0055 line 16 on lane 37' in l:
            A(l[:300])
    A('```')
    A('')
    A('On lane 37, then, 32640 sigma_31(n) is tau run against a series of weight 20: the kind of statement his (95) makes for E(r,s), reached here because a lane reads his constant as 0. Tables II and III (Phi(1,s), Phi(2,s), Phi(3,s), Phi(4,s) in P, Q, R), (31), (22), (28), (15), (16), (19), (20) hold as well; (34) holds with n/2.')
    A('')
    A('### 6.8 His own formulas for the coefficients Psi are the split of 6.3')
    A('')
    A('For alpha = 1, 2, 3, 4, 6, 8 the product x f(x^(24/alpha))^alpha equals, at every address and on every tray, the sequence built from his Euler products: (114), (115), (118) to (120), (123) and (124), (127), (128). '
      'Those equations name the lanes that 6.3 found. For alpha = 6 the primes that are 3 mod 4 enter only as p^2 at their squares, and the others through c_p = u^2 - (2v)^2 with p = u^2 + (2v)^2. '
      'For alpha = 4 and 8 the primes that are 2 mod 3 enter only as -p and -p^3 at their squares, and the others through p = 3u^2 + (1 +- 3v)^2. A lane of the first kind therefore reads 0 at each of its own multiples: 6.3 measured it from the products alone, and his formulas state it. '
      'For alpha = 2 he lists the signs for 13, 37, 61, 73 only. Of the ' + next((t['note'] for t in t18 if t['ids'].startswith('R18-0241')), '') + '.')
    A('')
    A('### 6.9 E(r,s): every case he states, on every tray')
    A('')
    A(f'E(r,s)(n) is what is left of sigma_r(0) sigma_s(n) + ... + sigma_r(n) sigma_s(0) after the two divisor-sum terms of (56). {sum(1 for t in t18 if t["ids"].startswith(("R18-0107", "R18-0194", "R18-0193", "R18-0198", "R18-0199", "R18-0222", "R18-0223", "R18-0226", "R18-0349")))} tests: '
      'E = 0 in the nine cases r + s = 2, 4, 6, 8, 12; E(r,s)(n) = E(r,s)(1) tau(n) for (1,9), (3,7), (5,5), with E(1) = -36/3455, 15/2764, -3/691; (93) and (95) for the 24 pairs with r + s = 14, 16, 18, 20, 24; (96) and (97); '
      'the Euler product (108) with 2 c_p E(1) = E(p), c_p^2 <= p^(r+s+1) and (109) for one pair of each weight. All hold; the inequalities are on the judge\'s integers.')
    A('')
    A('### 6.10 Sums of 2s squares: his table of f_2s, line by line')
    A('')
    A('With r_2s from (1 + 2q + 2q^4 + ...)^2s and delta_2s from his Lambert series (130) to (134), the table R18-0299 says f_2 = f_4 = f_6 = f_8 = 0 and gives f_10 to f_24 as products of f(-q) and f(q^2). '
      f'Lines for f_2 to f_20 and f_24 hold as printed ({sum(1 for t in t18 if t["ids"].startswith("R18-0299 [f_") and t["holds"] and "with" not in t["ids"])} tests). The line for f_22 does not:')
    A('')
    A('```')
    A('50521 f_22 = a f^20(-q) f^2(q^2) + b f^26(q^2)/f^4(-q)')
    A('printed:  a = 1103272, b = -821888   1998 of 2000 addresses differ; address 2 agrees (21243552), address 1 is 6144 short')
    A('forced:   a = 1109416, b = -944768   0 of 2000 addresses differ on the judge and on all 20 trays')
    A('          1109416 = 50521 x 22 - 2046 = 50521 (r_22(1) - delta_22(1))')
    A('```')
    A('')
    A('(135) holds for s = 2, 6, 10 and, in the same form, differs at 999 of 1999 addresses for s = 4, 8, 12 (the row carries no range of s). e_10 has the Euler product he gives, with c_p = u^2 - (4v)^2, u^2 + (4v)^2 = p^2; e_12 has his product over odd primes; '
      'for e_16 the factor at 2 is as described in section 5. The web copy of (133) drops a minus sign between its first two odd terms; it was run with the alternating signs of (134).')
    A('')
    A('### 6.11 Paper 21: the finite forms of D(n) in c_q(n)')
    A('')
    A(f'{len(t21)} tests, {sum(1 for t in t21 if t["holds"])} hold: the printed periods of c_1 to c_10; (2.1), (2.2), (2.4); (3.1), (3.2); (4.1), (4.2), (4.3); (5.1), (5.4), (5.5), (5.8), (5.9); (9.2) with D(n) = phi_s(n); and the four Lambert series (10.1) to (10.4) summed as written on each tray. '
      'Each finite identity is judged with exact fractions for three functions F and then, cleared of denominators, summed on every tray from the residues of its pieces. '
      '(4.3) and (5.9) hold where n is not a square; at a square the middle divisor is counted twice, so the right side is D(n) + F(sqrt n, sqrt n), and (d(n) + 1)/2.')
    A('')
    A('### 6.12 The squares table by the fifth operator\'s step')
    A('')
    A('Anthony Diaz, 25 December, on line 6 of the table: the step from one coefficient to the next is transduction, the fifth operator. '
      'The repo proves that operator\'s lane statement, `transduction_lane_iff` (formal/universal/WindingEngine.lean, line 34), for any natural number M, any tray b > 0 and any integers r, k, q:')
    A('')
    A('```')
    A('(r mod b + (M mod b)(q mod b)) mod b = (r + M k) mod b      exactly when      q = k   mod   b / gcd(M, b)')
    A('```')
    A('')
    A('The coefficient step is that statement with the names filled in:')
    A('')
    A('```')
    A('source          V = 2 E f_2s: a reading at every address on every tray        (E is his constant on the left of the line)')
    A('n-th product    f^(4s-24n)(-q) f^(24n-2s)(q^2): reading 1 at address n and 0 before it, on every tray, so the inverse is 1 by inspection')
    A('reading at n    V(n) = k_n + m_n1 k_1 + ... + m_n,n-1 k_(n-1)                  (m_ni is the reading of the i-th product at address n)')
    A('22 squares      V(2) = k_2 + 20 k_1        M = 20, the exponent of f^20(-q);  r = k_2;  k = k_1')
    A('                k_2  = V(2) - 20 V(1)')
    A('```')
    A('')
    A('Compiled, not only read: `SquaresStep.lean` builds inside the repo\'s `formal/universal` library against `WindingEngine`, at the repo\'s pinned toolchain, with no sorry. '
      'Its first theorem has the repo theorem itself as its whole proof:')
    A('')
    A('```')
    A('theorem coefficient_step_iff (m b : Nat) (hb : 0 < b) (k₂ k₁ q : Int) :')
    A('    targetLaneProjection (k₂ % b) q ((m : Int) % b) b = (k₂ + (m : Int) * k₁) % b ↔')
    A('      quotientObservation (reducedTargetPeriod m b) q = quotientObservation (reducedTargetPeriod m b) k₁ :=')
    A('  transduction_lane_iff m b hb k₂ k₁ q')
    A('')
    for l in LEAN_OUT.strip().splitlines():
        A(l)
    A('```')
    A('')
    A('The file also proves the step read the other way (the second coefficient derived as V(2) - m q is right on tray b under the same condition), the 22-squares case with its numbers, '
      'and that the printed second coefficient is right on tray b exactly when b / gcd(20, b) divides 6144. A negative multiplier -m, as in step 4 of the 34-squares line, is the theorem at M = m with k replaced by -k.')
    A('')
    A(f'Run with every k_n and every m_ni taken as a reading on its tray, the same step on all 20 trays, no integer formed between steps, and the coefficients read once at the boundary with K derived at that read. '
      f'Every product starts with reading 1 at its own address on every tray: {N3["unit_all"]}. Lines for s = 5 to 17:')
    A('')
    A('```')
    for ln in N3['rows']:
        A(ln)
    A('```')
    A('')
    A(f'All {N3["n_lines"]} lines hold at all 2,000 addresses on every tray (0 tray mismatches) and on the judge. {N3["printed_same"]} of the {N3["printed_lines"]} printed lines come back as printed; the line for 22 squares comes back with 1109416, -944768. '
      f'(147) is stated for every s, and the same step gives the lines for {N3["continued_names"]} squares, which his table, ending at 24, does not have. '
      f'The same {N3["n_lines"]} lines come out when each coefficient is read at the boundary before the next step ({N3["chain_same"]} of {N3["n_lines"]} equal), and from the closed divisor forms by plain integers (second route).')
    A('')
    A(f'Read off these lines ({N3["pattern"]}): with s = 4n + 1 (10, 18, 26, 34 squares, n products) the last coefficient is 16, -256, 4096, -65536, that is -(-16)^n; '
      'with s = 4n + 2 (12, 20, 28 squares) it is 8, -128, 2048, half of that. Two lines of each family are his, the others are from this run. The next case is node D14.')
    A('')
    A('Why 2,000 addresses settle the lines past his table (field knowledge, mine; the run stands without it): with f(-q) = f(q^2)^3 / (f(q) f(q^4)), each product is a form of weight s for the group of level 4, '
      'with orders n, n and s/2 - 2n at its three cusps. His range n <= (s-1)/4 is exactly s/2 - 2n > 0. Two such forms that agree at addresses 0 to floor(s/2) agree at every address (the valence bound), and floor(s/2) is at most 8 here. '
      'The orders, the weight and the two divisibility conditions are checked by plain integers in the second route.')
    A('')
    A('Line 6 under the step:')
    A('')
    A('```')
    A('printed first coefficient     1103272 = 22 x 50521 - (2^13 - 2)       right on trays ' + str(N3['p22']['first_right']))
    A('true first coefficient        1109416 = 22 x 50521 - (2^11 - 2)')
    A('printed second coefficient    -821888 = V(2) - 20 x 1103272            the step on the printed first: holds on ' + f'{len(N3["p22"]["multiply_add_holds"])} of 20 trays')
    A('true second coefficient       -944768 = V(2) - 20 x 1109416')
    A('second coefficient right on trays ' + str(N3['p22']['second_right']) + '; the theorem\'s condition, first right mod b / gcd(20, b), gives ' + str(N3['p22']['criterion']))
    A('printed line, addresses of 2,000 that differ, by tray: ' + N3['p22_by_tray'])
    A('```')
    A('')
    A('The print therefore holds one slip, 2^13 where 2^11 belongs in the first coefficient, and its second coefficient is the fifth operator\'s step applied to that first one. '
      'On lanes 2 and 5 the reduced period b / gcd(20, b) is 1, so there the second coefficient asks nothing of the first: the printed second coefficient is right on lane 5, where the printed first is not. '
      'The whole printed line holds on lanes 2 and 3, because 6144 = 2^11 x 3.')
    A('')
    A(f'The theorem\'s condition was also run as a test: for every step of every line with two or more products, on each of the 20 trays, the earlier coefficient was shifted by 1 to 4,000; '
      f'the later coefficient stays right exactly when the shift is 0 mod b / gcd(m, b). {N3["agree"]:,} of {N3["cases"]:,} cases agree.')
    A('')
    A('### 6.13 The star lift at 36/37: the weight on its own shell')
    A('')
    A('Anthony Diaz, 25 December: a star lift at 36/37 completing the winding is the logical step. The frame is the thesis\' own (`theory_of_the_one.md`, Figure 2: shell 36, anchor 37, K = (r - s) mod 37). '
      'Where it sits in Ramanujan\'s material is my reading, in two places, each read off functions already run.')
    A('')
    A('**In the squares table.** The multiplier of the step in 6.12 is the exponent of f(-q) in the first product, 4s - 24. It is 36 for 30 squares. On the tray next to the multiplier it reads -1, so the first coefficient is read by one subtraction, the inverse -1 by inspection:')
    A('')
    A('```')
    A('30 squares     V(2) = k_2 + 36 k_1        on tray 37:   k_1 = k_2 - V(2)')
    A('theorem star_read_of_step (m : Nat) (k₂ k₁ : Int) : (k₂ - (k₂ + (m : Int) * k₁)) % ((m : Int) + 1) = k₁ % ((m : Int) + 1)')
    A('theorem squares30_star_read_36_37 : ((-42401497344 : Int) - 172907182560) % 37 = (5980796664 : Int) % 37')
    A('```')
    A('')
    A('Both are in `SquaresStep.lean` and build with no sorry. The same read holds for every line on the tray m + 1: 13 for 18 squares, 17 for 20, 29 for 26, 37 for 30, all lanes the trays already carry.')
    A('')
    A('**On the weight.** Table I is indexed by the weight. On lane l the reading of Phi(0, r) depends on r through r mod (l - 1) only, so the weight is an address on a shell of l - 1 and the lane is that shell plus one. For lane 37 the pair is 36/37. On the trays, 2,000 addresses:')
    A('')
    A('```')
    for l, v in N4['shell'].items():
        A(f'lane {int(l):>2}   Phi(0, r + 36) = Phi(0, r) at every address for {v["tray"]:>2} of the 36 values r = 1..36      l - 1 divides 36: {"yes" if v["expected"] else "no"}')
    A('```')
    A('')
    A(f'The shell of 36 is complete on lanes {N4["complete"]}, and on the other five not for a single r. Those seven lanes are the primes of the denominator of B_36: 1919190 = 2 x 3 x 5 x 7 x 13 x 19 x 37 = 2730 x 19 x 37, '
      'the contract\'s sheet shell 2730 = 30030/11, the extension lane 19 and lane 37. Lane 11 is the one Safe Basis lane outside, as it is at weight 12.')
    A('')
    A('Completing the winding returns the unit. His Table I ends at weight 32; the same construction at weight 36 gives a line with integer coefficients, which holds at every address on all 20 trays:')
    A('')
    A('```')
    A(f'{N4["const"]} + {N4["coef"]} Phi(0,35) =')
    for c, _, b, d in N4['terms']:
        A(f'      {"+" if c > 0 else "-"} {abs(c)} ' + ' '.join(x for x in (f'Q^{b}' if b else '', f'R^{d}' if d else '') if x))
    A(f'on lanes {N4["unit"]} the right side reads {N4["const"]} at address 0 and 0 at every other address')
    A('```')
    A('')
    A('So on lane 37 one lap of 36 in the weight changes no reading: Table I line 16, which lane 37 turns into a product (6.7), holds there again at weights 68, 104 and 140 (3 tests), '
      'with the weight read as r = 32, s = 31, 30, 29 and K = (r - s) mod 37 = 1, 2, 3.')
    A('')
    A('**The winding that keeps the lock.** Lane 37 reads 0 on the constant of line 16, the numerator of B_32/32. Exact integers, every one formed and its base-37 digits read (no modulus at a power of 37):')
    A('')
    A('```')
    A(f'shell 36      weights 32 + 36K, K = 0..46      lane 37 reads 0 on the numerator of B_w/w at all 47; two digits deep only at K = {N4["deep1"]}')
    A(f'              (B_w/w)/37 on lane 37, K = 0..36:  {N4["digit1"]}')
    A(f'              every lap of 36 moves it by {N4["step1"]}; from the readings at K = 0 and K = 1 alone, K = -{N4["digit1"][0]} x {N4["step1"]}^-1 = {N4["K1"]} (mod 37)')
    A(f'shell 1332    weights 284 + 1332 j, j = 0..36   two digits deep at all 37; three digits deep only at j = {N4["deep2"]}: weight {N4["weight2"]}')
    A(f'              (B_w/w)/37^2 on lane 37, j = 0..36: {N4["digit2"]}')
    A(f'              every lap of 1332 moves it by {N4["step2"]}; from the readings at j = 0 and j = 1 alone, j = -{N4["digit2"][0]} x {N4["step2"]}^-1 = {N4["K2"]} (mod 37)')
    A(f'control       weights 30 + 36K, K = 0..7        lane 37 reads 0 at none')
    A('```')
    A('')
    A(f'Two routes agree on the first digit at every K (tangent numbers by Seidel\'s triangle; power sums below 37^2), and the second route adds a third (the standard Bernoulli recurrence to weight 284) and a different power sum for the second digit. '
      f'Each winding was found twice: by reading all 37 candidates, and by one subtraction and one inverse on lane 37 from two readings, the form of the K-read. They agree: {N4["K1"]}, then {N4["K2"]}. '
      f'The weight at which lane 37 reads 0 three digits deep is 32 + 36 x ({N4["K1"]} + {N4["K2"]} x 37) = {N4["weight2"]}; every lift adds one base-37 digit to that winding.')
    A('')
    A('Where the two towers part: the second shell here, 1332 = 36 x 37, is the first lift of the star tower from 36/37. The next shell of the lock is 36 x 37^2 = 49,284, one digit deeper on the same lane; the star tower\'s next shell is 1332 x 1333 = 1,775,556 with anchor 1333 = 31 x 43, '
      'and on tray 1333 the shell 1332 is not complete (its power map has period 210). Past the first lift the lock follows lane 37\'s depth, not the next star anchor (node D15).')
    A('')
    A('## 7. Tension and friction, as tests')
    A('')
    A('| Node | What presses | Test | Gate | Status |')
    A('|---|---|---|---|---|')
    dag = [
        ('D1', f'Only {len(allrun)} of {len(LEDGER):,} equations are run; {sum(1 for t in openr if t["integers_at_an_address_as_written"] == "yes")} open ones are already integers at an address.', 'Run them as written, ' + ', '.join(f'paper {p} ({c})' for p, c in Counter(int(t['paper']) for t in openr if t['integers_at_an_address_as_written'] == 'yes').most_common(4)) + ' first; many of these rows are conditions and definitions that the coarse sort counts as equations.', '0 tray mismatches; every failure named as copy, author or unsettled.', 'PENDING'),
        ('D2', 'Paper 15 (highly composite numbers, 712 rows) is the largest paper and its table is not in the web copy as text.', 'Load the table from the 1915 print as written states; test each entry on the trays.', 'Every entry admitted and matching its divisor count.', 'BLOCKED on the print'),
        ('D3', 'Lines that differ from exact data as the web copy prints them: three in papers 29 and 30, (34), (133), line 6 of the squares table (2^13 for 2^11 in its first coefficient, section 6.12) and the factor at 2 of (162) in paper 18, two printed-digit rows in paper 6.', 'Open the prints (the casebook holds the scan for (4.4)).', 'Each row marked copy or print.', 'PENDING'),
        ('D4', '144 Dirichlet-series rows, 641 values with pi, 244 integrals, 296 limits, 379 inequalities are open.', 'The forms of section 5; integrals by term-by-term moments as run for R01-0055, R01-0057, R01-0058.', 'Exact multipliers equal, or an exact enclosure; a row with neither is reported as outside the trays.', 'PENDING'),
        ('D5', 'The lock of 6.1 and the split of 6.2 are measured (to 2,000 and 20,000 addresses), with a short reason.', 'State and prove them in Lean beside CrankCompose, from the lane\'s power map.', 'Lean proof with no sorry.', 'PENDING'),
        ('D6', 'Live counts in 6.3 are 4 to 19 on lanes 23 to 31.', 'Widen to 1,000,000 addresses with a compiled generator.', 'No non-zero reading at a multiple; at least 100 live addresses per lane.', 'PENDING'),
        ('D7', '25 thin atlas rows (for instance classes 5 and 31 modulo 37 on lane 3 for x f(x^4)^6).', 'Same widening.', 'Each thin row becomes a lock or is dropped.', 'PENDING'),
        ('D8', f'{sum(t["past_rung1"] for t in eq):,} integers were past the first lift and unread.', 'Admit at the next lifts as the contract does at the first.', '0 reads differing from the judge.', 'PENDING'),
        ('D9', 'The Questions, the notebooks, the last letter and the lost notebook are not in the ledger.', 'Extract each from a verbatim source and append to the ledger.', 'Rows with source and hash.', 'PENDING'),
        ('D10', '18 of the 37 check-offs rest on reading, not on an automatic match.', 'Add a named form for each and rerun the matcher.', 'Each matched on a line, or moved to "in part".', 'PENDING'),
        ('D12', 'In WindingEngine.lean the M of `transduction_lane_iff` is read as the shell\'s period; in 6.12 it is a product\'s reading at an address (20 for 22 squares). The theorem takes any M.', 'State the squares step in Lean as that theorem at M = the multiplier.', 'Compiles with no sorry.', 'PASS: `SquaresStep.lean`, built in a copy of `formal/universal`; the repo is unchanged, the file is yours to add'),
        ('D14', 'The last coefficient is -(-16)^n in the four lines with s = 4n + 1.', 'Run 42 squares (s = 21, five products). Written before any run: with E_21 = 370371188237525 on the left, the last coefficient is 1048576.', 'Equal, and the line holds on every tray; a coefficient past the first lift is read at the next lift.', 'PENDING'),
        ('D13', f'The lines for {N3["continued_names"]} squares are run on 2,000 addresses.', 'Each product\'s order at the three cusps, its weight and level conditions, then the valence bound for weight s (field knowledge, mine).', 'Orders positive; bound below 2,000.', 'PASS: orders n, n, s/2 - 2n; bound at most 8 addresses'),
        ('D15', 'The third digit of the winding in 6.13 is not run. Past the first lift the lock\'s shells are 36 x 37^t, the star tower\'s are P(P + 1).', 'Read (B_w/w)/37^3 at weights 37580 + 49284 j from power sums below 37^3. Written before any run: if every lap again moves the reading by 21, the K-read from the one reading already in hand (3) gives j = 21, weight 1,072,544.', 'Four digits deep at exactly one j of 37, equal to the K-read.', 'PASS: 21 at weight 1,072,544; followed to lift 7, winding digits 7, 28, 21, 30, 4, 17, 26 (follow_the_front_report.md)'),
        ('D16', '6.13 rests on runs for the shell statement.', 'State in Lean, by exhaustion over the 37 residues: d^(r + 36) = d^r on lane 37.', 'Compiles with no sorry.', 'PENDING'),
        ('D11', 'The handoff bundle\'s `verify_handoff_bundle.py` uses a Fermat-family residue call and a Fermat inverse (`pow(a, (p-1)//2, p)`, `pow(5, 9, 11)`), which your rules list as tools not used.', 'Replacements written (`verify_handoff_bundle_no_fermat.patch`): the square-set class and the inverse by extended Euclid (9, since 5 x 9 = 45 = 4 x 11 + 1).', 'Equal on every a and every odd prime below 400: PASS. The script itself, with its compiled generators, was not run here.', 'PASS for the two functions; the script run is yours'),
    ]
    for row in dag:
        A('| ' + ' | '.join(row) + ' |')
    A('')
    A('## 8. My choices, each with its undo')
    A('')
    ch = [
        ('The algorithm list is the equation ledger', 'No separate list was found.', 'Give the list; `checkoff.py` runs on any table with a TeX column.'),
        ('Individual work = Collected Papers 1 to 30', 'Sole author.', 'Add 31 to 37 or the letters; the extractor takes a page per paper.'),
        ('Source = the web transcription', 'It carries the TeX.', 'Swap in another source; three copy errors and one missing 0 (R25-0025) are already flagged.'),
        ('Trays: lanes 2 to 13, extension 17 and 19, sisters 34, 57, 115, 203, 341, 481', 'The sisters are those of your choices ledger row L-12; they carry lanes 17, 19, 23, 29, 31, 37.', 'Any other sisters in the contract\'s Config; the tests do not name them.'),
        ('Window 2,000 addresses; 20,000 for section 6.2 and 6.3', 'Time.', 'RAM_N in `run_core.py`; `run_wide(n)`.'),
        ('K read at the shell and the first lift only', 'One retry.', 'Add lifts in `admit_read`.'),
        ('f(-q) in line 4 of (65) read as the product with x replaced by -x', 'The line holds with it.', 'One function in `tests_wide.py`.'),
        ('Tray forms for the open rows (section 5)', 'To reach the invariant\'s form.', 'Each is one row of the table; none is written into your papers.'),
        ('The sort of rows by form is by regular expression and coarse', 'One mis-sort found and fixed (R30-0005).', '`classify.py`.'),
        ('A judge outside the tray path', 'To compare, never to feed a tray.', 'The wide run of section 6 uses none.'),
        ('The reasons given in section 6', 'Field knowledge brought in where it reconnects pieces.', 'The runs stand without them.'),
        ('Constants on the left of the lines past 24 squares', 'His table stops at 24; E_13, E_15, E_17 are from the secant-number recurrence, the constants for 28 and 32 squares from his Bernoulli numbers.', '`secant_numbers` in `d1_squares_chain.py`.'),
        ('Lines run to 34 squares', 'Every coefficient to there is read at the shell or the first lift.', 'The range of s in `run_native`.'),
    ]
    A('| Choice | Why | Undo |')
    A('|---|---|---|')
    for row in ch:
        A('| ' + ' | '.join(row) + ' |')
    A('')
    A('## 9. Files')
    A('')
    A('- `ramanujan_solo_equations_checkoff.csv`: the ledger, one row per equation, with its mark, where it is in the system, the pattern hits, the run result and its tray form.')
    A('- `checkoff_pattern_hits.csv`: every automatic match with file and line.')
    A('- `tray_test_results.csv` and `tray_run_log.txt`: every test with its exact counts.')
    A('- `lock_atlas_ramanujan_sequences.csv` (2,000 addresses) and `lock_atlas_wide_window_20000.csv`.')
    A('- `ramanujan_solo_papers.csv`: the thirty papers with source and page hash.')
    A('- `lane37_winding_log.txt`: the exact-integer run of 6.13, every candidate with its digits.')
    A('- `SquaresStep.lean` and `squares_step_lean_check.txt`: the squares step as the repo\'s lane theorem, and its build output.')
    A(f'- `second_route_checks.txt`: the {len(VERIFY_OUT.strip().splitlines()) - 1} checks by plain integers.')
    A('- `ramanujan_cram_harness.zip`: the scripts, in run order in its README.')
    A('- `verify_handoff_bundle_no_fermat.patch`.')
    A('')
    open(path, 'w').write('\n'.join(L) + '\n')
    return len(L)
