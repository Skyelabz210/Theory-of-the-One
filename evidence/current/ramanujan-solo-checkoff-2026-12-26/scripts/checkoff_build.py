"""Second half of the check-off: tightened automatic patterns, the reading map, the run results per ledger row,
the form each remaining row takes on the trays, and the table itself.  Loaded after checkoff.py."""

# --- tightened automatic rules (after opening the first pass's hits: BigInt literals such as 7n-121n, loose
#     'Delta =' lines and pairs of small integers were false matches)
NAMED = [
    ('the address key 24n - 1', r'24n-1(?!\d)|24n=1\(?mod', r'24\\?lambda\\?(=|equiv)1'),
    ('n sigma_1(n) as the lane-5 kernel', r'\(2\.1\)nsigma_?1\(n\)|nsigma_?1\(n\)\[his1921paper', r'288\\sum.*nsigma_1\(n\)x\^n\+5J'),
    ('Q^3 - R^2 = 1728 x f(x)^24', r'\(E4\^3-E6\^2\)/1728', r'Q\^\{?3\}?-R\^\{?2\}?=1728x(\\\{\(1-x\)\(1-x\^2\)|\(f\(x\)\)\^\{24\})'),
    ('the integer 2,730', r'(?<![\d.,])2730(?![\d.])', r'(?<!\d)2730(?!\d)'),
]


def match_tight(ledger, files, prog, nmod, lists, ints):
    hits = {}
    line_c = {}
    def lc(fi, li):
        if (fi, li) not in line_c:
            line_c[(fi, li)] = compact(files[fi]['lines'][li])
        return line_c[(fi, li)]
    named_locs = {}
    for name, creg, treg in NAMED:
        cre = re.compile(creg)
        locs = []
        for fi, f in enumerate(files):
            if f['ext'] not in PROSE:
                continue
            for li, line in enumerate(f['lines']):
                if len(line) < 6000 and cre.search(compact(line)):
                    locs.append((fi, li))
        named_locs[name] = locs
    for r in ledger:
        tc = tex_compact(r['tex'])
        found = []
        for m in TEX_PROG.finditer(tc):
            fn, a, sg, b = m.group(1), int(m.group(2)), m.group(4), m.group(5)
            if a < 2:
                continue
            base = fn.split('_')[0]
            if b is None:
                continue
            cls = int(b) % a if sg == '+' else (-int(b)) % a
            for fi, li, cfn in prog.get((a, cls), ()):
                if cfn.startswith(base):
                    found.append((f'progression {fn}({a}n+{cls})', fi, li))
            for fi, li in nmod.get((a, cls), ()):
                c = lc(fi, li)
                if base + '(n)' in c:
                    found.append((f'progression {fn}: n = {cls} mod {a}', fi, li))
        for m in TEX_LIST.finditer(tc):
            key = tuple(int(m.group(i)) for i in (1, 2, 3))
            for fi, li in lists.get(key, ()):
                found.append((f'list p({key[0]}), p({key[1]}), p({key[2]})', fi, li))
        anchors = sorted({int(x) for x in TEX_INT.findall(tc) if not x.startswith('0')} - COMMON)
        big = [v for v in anchors if v >= 1000]
        per_line = defaultdict(set)
        for v in big:
            post = ints.get(v, ())
            if len(post) <= 4000:
                for loc in post:
                    per_line[loc].add(v)
        for loc, vs in per_line.items():
            if len(vs) >= 2 or max(vs) >= 10_000_000:
                found.append(('integers ' + ', '.join(map(str, sorted(vs))), loc[0], loc[1]))
        for name, creg, treg in NAMED:
            if re.search(treg, tc):
                for fi, li in named_locs[name]:
                    found.append(('named form: ' + name, fi, li))
        if found:
            seen, uniq = set(), []
            for k in found:
                if k not in seen:
                    seen.add(k); uniq.append(k)
            hits[r['id']] = uniq
    return hits, named_locs


# --- the reading map: what the earlier reading of the repo and the session files found, with the place
SAME, UNITS, STEP, DEPTH, LEAN, PART = ('the same statement', "the same statement, in the system's address units", 'used as a step or a fact',
                                        'analysed: the prime-power depth of a lock', 'proved in Lean', 'in part')
READ_MAP = {
    'R25-0001': (SAME, 'casebook B-05 (lines 1-3: the three locks; lines 5, 7, 8: n = 19 mod 35, 39 mod 55, 61 mod 77); lines 4, 6, 9, 10 are depths, in lock_tower_digits_by_depth.csv'),
    'R25-0002': (DEPTH, 'casebook B-19, lock_tower_digits_by_depth.csv'),
    'R25-0003': (SAME, 'casebook B-06 and choices ledger L-05: the address 24n - 1; "the 24n = 1 statement is Ramanujan\'s"'),
    'R25-0004': (DEPTH, 'casebook B-19: holds on the depths tested for 5 and 11, fails for 7 from the third power'),
    'R25-0005': (SAME, 'casebook B-05; handoff bundle harvested_prime_lane_congruences.csv; branch compendium-audit claim A08a'),
    'R25-0006': (SAME, 'casebook B-05; handoff bundle; branch compendium-audit claim A08a'),
    'R25-0007': (SAME, 'casebook B-05'),
    'R25-0008': (DEPTH, 'lock_tower_digits_by_depth.csv'), 'R25-0009': (DEPTH, 'lock_tower_digits_by_depth.csv'),
    'R25-0010': (UNITS, 'casebook B-17: the lane-5 kernel as a sum of squares in address units'),
    'R25-0023': (UNITS, 'casebook B-17: the lane-7 kernel as a sum of squares in address units'),
    'R25-0018': (STEP, 'choices ledger L-29: the power map of the lane'), 'R25-0019': (STEP, 'choices ledger L-29: the power map of the lane'),
    'R25-0035': (PART, 'casebook B-19: the lane reading of the peeled class (a unit times a series on the lane), not the identity itself'),
    'R25-0036': (PART, 'casebook B-19: the lane reading of the peeled class, not the identity itself'),
    'R28-0001': (SAME, 'casebook B-05; handoff bundle; branch compendium-audit claim A08a'), 'R28-0002': (SAME, 'casebook B-05; handoff bundle; branch claim A08a'),
    'R28-0003': (SAME, 'casebook B-05; handoff bundle; branch claim A08a'),
    'R28-0004': (DEPTH, 'lock_tower_digits_by_depth.csv'), 'R28-0005': (DEPTH, 'lock_tower_digits_by_depth.csv (class 47 only; 19, 33, 40 not there)'),
    'R28-0006': (DEPTH, 'lock_tower_digits_by_depth.csv'),
    'R28-0007': (SAME, 'casebook 7.4: the transfer test builds tau from this product'),
    'R28-0008': (SAME, 'casebook 7.4: forced class of tau on lane 5'), 'R28-0009': (SAME, 'casebook 7.4: forced classes of tau on lane 7'),
    'R28-0010': (SAME, 'casebook 7.4: forced classes of tau on lane 23'), 'R28-0011': (SAME, 'casebook 7.4: the eleven classes'),
    'R30-0005': (LEAN, 'repo main: evidence/current/cram-research-cycle/c01-c02-p01 (P01, the literal Euler pentagonal recurrence, all degrees)'),
    'R30-0006': (SAME, 'casebook 7.4: second route Delta = (E4^3 - E6^2)/1728'), 'R18-0089': (SAME, 'casebook 7.4: second route Delta = (E4^3 - E6^2)/1728'),
    'R30-0026': (STEP, 'choices ledger L-19'), 'R30-0041': (STEP, 'choices ledger L-19'), 'R30-0052': (STEP, 'choices ledger L-19'),
    'R30-0030': (SAME, 'casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 5)'),
    'R30-0046': (SAME, 'casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 7)'),
    'R30-0061': (SAME, 'casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 11)'),
    'R30-0058': (PART, 'casebook B-16: the web copy of this line fails on exact data; the pairing of (4.6) holds'),
    'R30-0031': (STEP, 'choices ledger L-29: the power map of the lane'), 'R30-0032': (STEP, 'choices ledger L-29: the power map of the lane'),
    'R30-0034': (SAME, 'casebook B-22 (p(n) is the base state); the generator of every partition table'),
    'R21-0205': (SAME, 'casebook B-22; the generator of every partition table'),
    'R30-0040': (SAME, 'casebook B-05; handoff bundle'), 'R30-0051': (SAME, 'casebook B-05; handoff bundle'), 'R30-0063': (SAME, 'casebook B-05; handoff bundle'),
    'R30-0076': (SAME, 'casebook B-05; handoff bundle'), 'R30-0077': (SAME, 'casebook B-05; handoff bundle'), 'R30-0078': (SAME, 'casebook B-05; handoff bundle'),
    'R18-0090': (UNITS, 'casebook B-13: (q;q)^3 is non-zero exactly where 8e + 1 is a square'),
    'R18-0128': (LEAN, 'line 1: repo main P01 (pentagonal) and casebook B-13; line 2: casebook B-13; line 3: repo main CrankCompose.all_degree_crank_shadow (c05-all-degree; docs/reviews/c05); line 4: not in the system before this run'),
    'R18-0232': (UNITS, 'casebook B-13: (q;q)^1 on squares 24e + 1'), 'R18-0233': (UNITS, 'casebook B-13: (q;q)^3 on squares 8e + 1'),
    'R18-0190': (SAME, 'casebook 7.4'), 'R18-0201': (SAME, 'casebook 7.4: n a(n) = -24 sum sigma(k) a(n-k), the same recurrence with the index moved by one'),
    'R18-0205': (STEP, 'casebook 7.4: the square step of the transfer test'), 'R18-0209': (STEP, 'casebook 7.4: the square step of the transfer test'),
    'R01-0039': (SAME, 'repo main: AGENTS.md line 26 (SHEET_SHELL, SHEET_ANCHOR = 2730, 11, "the one internal split: 2,730 x 11") and docs/WINDING_ENGINE.md (M/11 = 2730); choices ledger L-21'),
    'R18-0116': (PART, 'line 9 of Table IV carries 2730 n sigma_11(n); the integer 2,730 is the repo contract\'s internal split; the table itself is not in the system'),
    'R01-0030': (PART,'B_12 = 691/2730: the denominator 2,730 = 30,030/11 is the one internal split of the repo contract (AGENTS.md, SHEET_SHELL) and choices ledger L-21; the table itself is not in the system'),
}

FORM_FOR_TRAYS = {
    'congruence': 'as written: one source read on the lane named by the modulus (prime-power moduli: a digit read of the exact integer)',
    'power-series identity': 'as written: two sources, read on every tray at every address',
    'arithmetic identity': 'as written: two sources, read on every tray at every address',
    'finite algebraic': 'as written where both sides are integers; otherwise cleared of denominators first',
    'Dirichlet series': 'the Dirichlet product of the coefficient sequences, read at the address n',
    'radical': 'pairs a + b sqrt(d) on every tray, or the statement squared',
    'transcendental value': 'the rational multiplier of one power of pi on both sides, or an exact integer enclosure of the printed digits',
    'integral': 'term by term with the one declared moment integral, then the rational multipliers (as run for R01-0055, R01-0057, R01-0058)',
    'limit/asymptotic': 'an integer inequality on a stated window; the limit itself is not a tray statement',
    'inequality': 'an integer inequality in squares, magnitude by the K-read',
    'expression without a relation': 'nothing to test: an expression or a definition',
}

ID_RE = re.compile(r'R(\d\d)-(\d{4})(?:\.\.(\d{4}))?')


def run_status(rows):
    per = defaultdict(list)
    ext = []
    for t in rows:
        if t['ids'].startswith('extension of'):
            ext.append(t); continue
        ids = set()
        for m in ID_RE.finditer(t['ids']):
            a, lo, hi = m.group(1), int(m.group(2)), m.group(3)
            for k in range(lo, (int(hi) if hi else lo) + 1):
                ids.add(f'R{a}-{k:04d}')
        for i in list(ids):
            ids.update(ALIAS.get(i, ()))
        for i in ids:
            per[i].append(t)
    return per, ext


# a test whose text names one row but which runs other rows too (the tau product against tau by recurrence (99))
ALIAS = {'R28-0007': ('R18-0190', 'R18-0201')}
# rows the regex sort put in the wrong class (R30-0005: the exponents n(3n-1)/2 are integers, so it is a power series)
SORT_FIX = {'R30-0005': ('power-series identity', 'yes')}
MARK_SAME = 'x  in the system before this run: the same statement'
MARK_PART = '~  in the system before this run: as a step, as analysis of a depth, or in part'
MARK_NEW = '+  not in the system before: run on the trays in this run'
MARK_OPEN = 'o  form for the trays defined, not yet run'
MARK_EXPR = '-  expression or definition, nothing to test'


def build_table(ledger, hits, files, rows, out_csv, hits_csv):
    per, ext = run_status(rows)
    table = []
    for r in ledger:
        rid = r['id']
        hs = hits.get(rid, [])
        rm = READ_MAP.get(rid)
        in_sys = bool(hs) or rm is not None
        tests = per.get(rid, [])
        nh, nf = sum(1 for t in tests if t['holds']), sum(1 for t in tests if not t['holds'])
        if not tests:
            run = 'not run'
        elif nf == 0:
            run = 'holds'
        elif nh == 0:
            run = 'fails'
        elif any('web copy' in t['ids'] for t in tests if not t['holds']):
            run = 'holds in the corrected form; fails as the web copy prints it'
        else:
            run = 'holds in part: see the tests'
        if rid in SORT_FIX:
            r = dict(r, form_as_written=SORT_FIX[rid][0], integers_at_an_address_as_written=SORT_FIX[rid][1])
        expr = r['form_as_written'] == 'expression without a relation'
        rel = rm[0] if rm else ('the same statement' if hs else '')
        if in_sys:
            mark = MARK_SAME if rel in (SAME, UNITS, LEAN) else MARK_PART
        elif tests:
            mark = MARK_NEW
        elif expr:
            mark = MARK_EXPR
        else:
            mark = MARK_OPEN
        loc = []
        for pat, fi, li in hs[:4]:
            loc.append(f"{files[fi]['label']}: {files[fi]['name']}:{li + 1} [{pat}]")
        table.append(dict(id=rid, paper=r['paper'], section=r['section'], label=r['label'], kind=r['kind'], check_off=mark,
                          in_system_before_this_run='yes' if in_sys else 'no',
                          relation=rel,
                          where_by_reading=(rm[1] if rm else ''),
                          pattern_hits=len(hs), pattern_kinds='; '.join(sorted({h[0] for h in hs}))[:300], first_pattern_hits=' | '.join(loc),
                          run_in_this_run=run, tests_hold=nh, tests_fail=nf,
                          tests='; '.join(t['ids'] for t in tests)[:400],
                          run_note=' '.join(t['note'] for t in tests if t['note'])[:500],
                          form_as_written=r['form_as_written'], integers_at_an_address_as_written=r['integers_at_an_address_as_written'],
                          form_for_the_trays=FORM_FOR_TRAYS.get(r['form_as_written'], ''), tex=r['tex']))
    with open(out_csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0].keys())); w.writeheader(); [w.writerow(t) for t in table]
    with open(hits_csv, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['ledger_id', 'pattern', 'corpus', 'file', 'line', 'text'])
        for rid in sorted(hits):
            for pat, fi, li in hits[rid]:
                w.writerow([rid, pat, files[fi]['label'], files[fi]['name'], li + 1, norm(files[fi]['lines'][li]).strip()[:400]])
    return table, ext
