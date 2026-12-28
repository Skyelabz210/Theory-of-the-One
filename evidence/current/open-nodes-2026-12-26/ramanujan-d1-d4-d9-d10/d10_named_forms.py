#!/usr/bin/env python3
"""ramA D10 - the 18 check-offs that rest on reading only: add a named form for each and rerun the matcher.

Usage:  python3 -I d10_named_forms.py <ledger_checkoff.csv> <out_rows.csv> <out_log.txt> --root "<label>=<dir>" [--root ...]
  <ledger_checkoff.csv>  results/ramanujan_solo_equations_checkoff.csv   (read only; the 'tex' column is the equation, 'check_off', 'pattern_hits',
                         'where_by_reading' are the earlier run's columns)
  --root                 one corpus root per option; label 'session file' strips the 8-hex-char upload prefix, a label starting with 'repo' skips .git
                         and files over 1.5 MB (as the earlier matcher did).  Full run used:
                           --root "session file=/mnt/user-data/uploads" --root "handoff bundle=/home/claude/bundle_x" --root "repo, main=/home/claude/skyelabz210/theory-of-the-one"
Needs: python3 (3.9+) only.  No floating point (pattern matching on text).
What it does:
  1. rebuilds the matcher of /home/claude/ram/work/checkoff.py + checkoff_build.py (functions copied below; the only change is that the two git branch
     diffs are NOT loaded: the rule for this run is no git), with the four tightened named forms of checkoff_build.py as the BASELINE;
  2. adds one named form (regex on the compact TeX of the equation + regex on the compact corpus line) for each of the 18 rows marked 'x'
     (in the system before this run: the same statement) that had pattern_hits = 0;
  3. runs the matcher twice on the same corpus (baseline, baseline + new forms) and writes, per row, hits before / after and the first hit lines.
The named forms are hand-written (Claude's): a hit means "a corpus line states the same thing in this pattern"; that it is the same statement is the reading, shown by the line text in the table.
"""
import sys, re, os, csv, collections
from collections import defaultdict

# ----------------------------------------------------------------------------------------------------- args
args = sys.argv[1:]
LEDGER, OUT_CSV, OUT_LOG = args[0:3]
ROOTS = []
i = 3
while i < len(args):
    if args[i] == '--root':
        lab, path = args[i + 1].split('=', 1); ROOTS.append((lab, path)); i += 2
    else:
        raise SystemExit('unknown option ' + args[i])
LOG = []
def log(*a): LOG.append(' '.join(str(x) for x in a))

# ----------------------------------------------------------------------------------------------------- copied from checkoff.py (unchanged except load_corpus)
PROSE = {'.md', '.lean', '.py', '.txt', '.tex', '.c', '.csv', '.toml', '.sh', '.cjs'}
DATA = {'.json', '.jsonl', '.log', '.patch'}
SUBS = str.maketrans('₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹', '01234567890123456789')
COMMON = {100, 200, 300, 400, 500, 600, 800, 1000, 2000, 5000, 10000, 100000, 1000000, 120, 360, 365, 256, 512, 1024}

def norm(s):
    s = s.translate(SUBS)
    for a, b in (('−', '-'), ('–', '-'), ('×', 'x'), ('≡', '='), ('σ', 'sigma'), ('τ', 'tau'), ('λ', 'lambda'), ('δ', 'delta'), ('\\,', ''), ('\\pmod', 'mod'), ('\\equiv', '=')):
        s = s.replace(a, b)
    s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'\b[0-9a-fA-F]{32,}\b', ' ', s)
    return s

def compact(s):
    return re.sub(r'\s+', '', norm(s)).replace('{', '').replace('}', '').replace('$', '').replace('\\', '')

def load_corpus(roots):
    files = []
    def add(label, name, text, ext):
        files.append(dict(label=label, name=name, ext=ext, lines=text.split('\n')))
    for label, root in roots:
        is_repo = label.startswith('repo')
        for d, dirs, fs in os.walk(root):
            if is_repo: dirs[:] = [x for x in dirs if x != '.git']
            for f in sorted(fs):
                ext = os.path.splitext(f)[1].lower()
                if ext not in PROSE | DATA: continue
                p = os.path.join(d, f)
                if is_repo and os.path.getsize(p) >= 1_500_000: continue
                shown = re.sub(r'^[0-9a-f]{8}-', '', f) if label == 'session file' else os.path.relpath(p, root)
                add(label, shown, open(p, encoding='utf-8', errors='replace').read(), ext)
    return files

PROG_C = re.compile(r'(?:(p|tau|sigma_?\d*|r_?\d*)\()?(?<![\dA-Za-z^_.])(\d{1,4})([a-zA-Z])([+-])(\d{1,4})(?![\d.])')
NMOD_C = re.compile(r'(?<![A-Za-z0-9])n=(\d{1,4})\(?mod(\d{1,4})')
LIST_C = re.compile(r'p\((\d+)\),p\((\d+)\),p\((\d+)\)')
INT_C = re.compile(r'(?<![\d.A-Za-z_])\d{3,}(?![\d.])')

def index_corpus(files):
    prog, nmod, lists, ints = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(set)
    for fi, f in enumerate(files):
        want_ints = f['ext'] in PROSE
        for li, line in enumerate(f['lines']):
            if len(line) > 6000: continue
            c = compact(line)
            if not c: continue
            for m in PROG_C.finditer(c):
                fn, a, var, sg, b = m.group(1), int(m.group(2)), m.group(3), m.group(4), int(m.group(5))
                if a < 2 or var not in 'nmkNMK': continue
                cls = b % a if sg == '+' else (-b) % a
                prog[(a, cls)].append((fi, li, fn or ''))
            for m in NMOD_C.finditer(c):
                nmod[(int(m.group(2)), int(m.group(1)) % int(m.group(2)))].append((fi, li))
            for m in LIST_C.finditer(c):
                lists[tuple(int(m.group(i)) for i in (1, 2, 3))].append((fi, li))
            if want_ints:
                for m in INT_C.finditer(norm(line)):
                    v = int(m.group(0))
                    if v not in COMMON: ints[v].add((fi, li))
    return prog, nmod, lists, ints

def tex_compact(t):
    t = re.sub(r'\\tag\{[^}]*\}|\\label\{[^}]*\}|\\[hv]space\*?\{[^}]*\}|\\begin\{array\}\{[^}]*\}', '', t)
    t = t.replace('\\tau', 'tau').replace('\\sigma', 'sigma').replace('&', '')
    t = re.sub(r'\\(left|right|bigl|bigr|Bigl|Bigr|big|Big|,|:|;|!|quad|qquad)', '', t)
    t = re.sub(r'\s+', '', t)
    t = re.sub(r'_\{(\d+)\}', r'_\1', t)
    return t

TEX_PROG = re.compile(r'(p|tau|sigma_\d+|r_\d+)\((\d{1,4})([a-zA-Z])(?:([+-])(\d{1,4}))?\)')
TEX_LIST = re.compile(r'p\((\d+)\),p\((\d+)\),p\((\d+)\)')
TEX_INT = re.compile(r'(?<![\d.A-Za-z_^])\d{3,}(?![\d.])')

# ----------------------------------------------------------------------------------------------------- named forms
# baseline = the four tightened forms of checkoff_build.py (name, regex on a compact corpus line, regex on the compact TeX of the equation)
NAMED_OLD = [
    ('the address key 24n - 1', r'24n-1(?!\d)|24n=1\(?mod', r'24\\?lambda\\?(=|equiv)1'),
    ('n sigma_1(n) as the lane-5 kernel', r'\(2\.1\)nsigma_?1\(n\)|nsigma_?1\(n\)\[his1921paper', r'288\\sum.*nsigma_1\(n\)x\^n\+5J'),
    ('Q^3 - R^2 = 1728 x f(x)^24', r'\(E4\^3-E6\^2\)/1728', r'Q\^\{?3\}?-R\^\{?2\}?=1728x(\\\{\(1-x\)\(1-x\^2\)|\(f\(x\)\)\^\{24\})'),
    ('the integer 2,730', r'(?<![\d.,])2730(?![\d.])', r'(?<!\d)2730(?!\d)'),
]
EULER = r'\(1-x\)\(1-x\^2\)\(1-x\^3\)\\cdots'
# new forms: (name, corpus regex, TeX regex, ids it is written for)
NAMED_NEW = [
    ('Jacobi cube (x;x)^3 = 1 - 3x + 5x^3 - 7x^6 + 9x^10 ..., support on squares 8e + 1', r'\(q;q\)\^3.*8e\+1|\(x;x\)\^3.*8e\+1', r'1-3x\+5x\^3-7x\^6\+9x\^\{10\}', ['R18-0090']),
    ('Jacobi cube as x^(1^2) - 3 x^(3^2) + 5 x^(5^2) ..., support on squares 8e + 1', r'\(q;q\)\^3.*8e\+1|\(x;x\)\^3.*8e\+1', r'x\^\{1\^2\}-3x\^\{3\^2\}\+5x\^\{5\^2\}-7x\^\{7\^2\}', ['R18-0233']),
    ('Euler (x;x)^1 as x^(1^2) - x^(5^2) - x^(7^2) + x^(11^2) ..., support on squares 24e + 1', r'\(q;q\)\^1.*24e\+1|\(x;x\)\^1.*24e\+1', r'x\^\{1\^2\}-x\^\{5\^2\}-x\^\{7\^2\}\+x\^\{11\^2\}', ['R18-0232']),
    ('Euler pentagonal series 1 - x - x^2 + x^5 + x^7 ... (P01, the literal Euler pentagonal recurrence)', r'LiteralEulerpentagonalrecurrence|1-x-x\^2\+x\^5\+x\^7|1-q-q\^2\+q\^5\+q\^7', r'f\(x\)=1-x-x\^2\+x\^5\+x\^7', ['R30-0005']),
    ('f(q) and f^3(q) as sums over squares / crank shadow (Lean CrankCompose.all_degree_crank_shadow)', r'all_degree_crank_shadow|\(q;q\)\^1.*24e\+1|\(q;q\)\^3.*8e\+1', r'f\(q\)=q\^\{\\frac\{1\^2\}\{24\}\}-q\^\{\\frac\{5\^2\}\{24\}\}-q\^\{\\frac\{7\^2\}\{24\}\}', ['R18-0128']),
    ('Delta = q (q;q)^24 as the generating function of tau', r'Delta=q\(q;q\)\^24|Delta=q\(x;x\)\^24', r'tau\(n\)x\^n=x\\\{' + EULER + r'\\\}\^\{24\}', ['R18-0190', 'R28-0007']),
    ('the tau recurrence n a(n) = -24 sum sigma(k) a(n-k)', r'na\(n\)=-24sumsigma\(k\)a\(n-k\)', r'tau\(n\)=\\frac\{24\}\{1-n\}\\\{sigma_1\(1\)tau\(n-1\)', ['R18-0201']),
    ('partition generating function 1/(x;x) = sum p(n) x^n, written with the Euler product', r'partitiongeneratorp\(n\)mod.*Eulerpentagonalrecurrence|pentagonalrecurrencegeneratorforp\(n\)mod', r'\\frac\{1\}\{\(1-x\)\(1-x\^2\)\(1-x\^3\)\\cdots\}=\\sump\(n\)x\^n', ['R21-0205']),
    ('partition generating function 1/f(x) = 1 + p(1) x + p(2) x^2 + ...', r'partitiongeneratorp\(n\)mod.*Eulerpentagonalrecurrence|pentagonalrecurrencegeneratorforp\(n\)mod', r'\\frac\{1\}\{f\(x\)\}=1\+p\(1\)x\+p\(2\)x\^2', ['R30-0034']),
    ('lane-5 kernel (x;x)^4 as the form b^2 + 3a^2 in address units', r'lane5:b\^2\+3a\^2', r'x\\\{' + EULER + r'\\\}\^4', ['R25-0010']),
    ('lane-7 kernel (x;x)^6 as the form 3 a1^2 + 3 a2^2 in address units', r'lane7:3a1\^2\+3a2\^2', r'x\^2\\\{' + EULER + r'\\\}\^6', ['R25-0023']),
    ('tau(5n) = 0 mod 5: forced class [0] on lane 5', r'lane5:\d+of6000valuesread0;forcedclasses\[0\]', r'tau\(5n\)\\equiv0\\pmod\{5\}', ['R28-0008']),
    ('tau on lane 7: forced classes [0, 3, 5, 6]', r'lane7:\d+of6000valuesread0;forcedclasses\[0,3,5,6\]', r'tau\(7n\),tau\(7n\+3\),tau\(7n\+5\),tau\(7n\+6\)\\equiv0\\pmod\{7\}', ['R28-0009']),
    ('tau on lane 23: forced classes of non-residues', r'lane23:\d+of6000valuesread0;forcedclasses\[5,7,10,11,14,15,17,19,20,21,22\]', r'tau\(23n\+\\nu\)\\equiv0\\pmod\{23\}', ['R28-0010']),
    ('the eleven forced classes on lane 23: 5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22', r'lane23:\d+of6000valuesread0;forcedclasses\[5,7,10,11,14,15,17,19,20,21,22\]', r'^5,7,10,11,14,15,17,19,20,21,22\.?$', ['R28-0011']),
    ('(3.1) (Q^3 - R^2)^2 coefficient n^2 sigma_1 - n sigma_3 on lane 7', r'n\^2sigma_1-nsigma_3', r'^\\begin\{equation\*\}\(Q\^3-R\^2\)\^2=\\sum.*n\^2sigma_1\(n\)-nsigma_3\(n\)\)x\^n\+7J', ['R30-0046']),
    ('(4.6) -n^4 sigma_1 + 3 n^3 sigma_3 + 3 n^2 sigma_5 - 5 n sigma_7 on lane 11', r'-n\^4sigma_1\+3n\^3sigma_3\+3n\^2sigma_5-5nsigma_7', r'-n\^4sigma_1\(n\)\+3n\^3sigma_3\(n\)\+3n\^2sigma_5\(n\)', ['R30-0061']),
]

# what kind of statement the corpus line is (Claude's reading of the lines the forms found; filled in after reading the first hit lines in the probe log)
KIND = {
    'R18-0090': 'statement of the support in address units (casebook B-13 and its map row): (q;q)^3 non-zero exactly where 8e + 1 is a square',
    'R18-0233': 'statement of the support in address units (casebook B-13 and its map row)',
    'R18-0232': 'statement of the support in address units (casebook B-13 and its map row): (q;q)^1 non-zero exactly where 24e + 1 is a square',
    'R18-0128': 'lines 1-2: support statements (casebook B-13); line 3: Lean theorem CrankCompose.all_degree_crank_shadow and its documents; line 4 not in the system',
    'R30-0005': 'named theorem in the repo (P01, literal Euler pentagonal recurrence, Lean verified in all degrees)',
    'R18-0190': 'the object Delta = q (q;q)^24 named in the casebook (B-13); tau(n) are its coefficients',
    'R28-0007': 'the object Delta = q (q;q)^24 named in the casebook (B-13); tau(n) are its coefficients',
    'R18-0201': 'statement of the recurrence n a(n) = -24 sum sigma(k) a(n-k) (casebook 7.4 and its step list)',
    'R21-0205': 'generator code and its README (the identity is used by the Euler pentagonal recurrence generator, not stated)',
    'R30-0034': 'generator code and its README (the identity is used by the Euler pentagonal recurrence generator, not stated)',
    'R25-0010': 'statement of the lane-5 form b^2 + 3a^2 (casebook B-17 and its map row)',
    'R25-0023': 'statement of the lane-7 form 3a1^2 + 3a2^2 (casebook B-17 and its map row)',
    'R28-0008': 'table line of the transfer test (casebook 7.4): lane 5 forced classes [0]',
    'R28-0009': 'table line of the transfer test (casebook 7.4): lane 7 forced classes [0, 3, 5, 6]',
    'R28-0010': 'table line of the transfer test (casebook 7.4): lane 23 forced classes, the eleven non-residues',
    'R28-0011': 'table line of the transfer test (casebook 7.4): lane 23 forced classes, the eleven non-residues',
    'R30-0046': "statement of Ramanujan's (3.1) form n^2 sigma_1 - n sigma_3 on lane 7 (casebook B-16 and its map row)",
    'R30-0061': "statement of Ramanujan's (4.6) form on lane 11 (casebook B-16, its map row and ramanujan_squares_kernels_by_lane.csv)",
}

# ----------------------------------------------------------------------------------------------------- the matcher (checkoff_build.match_tight, with the named list as a parameter)
def named_scan(files, named):
    """one pass over the corpus: locations of the corpus regex of every named form (compact line computed once)"""
    cres = [re.compile(n[1]) for n in named]
    locs = [[] for _ in named]
    for fi, f in enumerate(files):
        if f['ext'] not in PROSE: continue
        for li, line in enumerate(f['lines']):
            if len(line) >= 6000: continue
            c = compact(line)
            if not c: continue
            for k, cre in enumerate(cres):
                if cre.search(c): locs[k].append((fi, li))
    return {n[0]: locs[k] for k, n in enumerate(named)}

def match_tight(ledger, files, prog, nmod, lists, ints, named, named_locs):
    hits = {}
    line_c = {}
    def lc(fi, li):
        if (fi, li) not in line_c: line_c[(fi, li)] = compact(files[fi]['lines'][li])
        return line_c[(fi, li)]
    for r in ledger:
        tc = tex_compact(r['tex'])
        found = []
        for m in TEX_PROG.finditer(tc):
            fn, a, sg, b = m.group(1), int(m.group(2)), m.group(4), m.group(5)
            if a < 2: continue
            base = fn.split('_')[0]
            if b is None: continue
            cls = int(b) % a if sg == '+' else (-int(b)) % a
            for fi, li, cfn in prog.get((a, cls), ()):
                if cfn.startswith(base): found.append((f'progression {fn}({a}n+{cls})', fi, li))
            for fi, li in nmod.get((a, cls), ()):
                if base + '(n)' in lc(fi, li): found.append((f'progression {fn}: n = {cls} mod {a}', fi, li))
        for m in TEX_LIST.finditer(tc):
            key = tuple(int(m.group(i)) for i in (1, 2, 3))
            for fi, li in lists.get(key, ()): found.append((f'list p({key[0]}), p({key[1]}), p({key[2]})', fi, li))
        anchors = sorted({int(x) for x in TEX_INT.findall(tc) if not x.startswith('0')} - COMMON)
        big = [v for v in anchors if v >= 1000]
        per_line = defaultdict(set)
        for v in big:
            post = ints.get(v, ())
            if len(post) <= 4000:
                for loc in post: per_line[loc].add(v)
        for loc, vs in per_line.items():
            if len(vs) >= 2 or max(vs) >= 10_000_000: found.append(('integers ' + ', '.join(map(str, sorted(vs))), loc[0], loc[1]))
        for name, creg, treg in [(n[0], n[1], n[2]) for n in named]:
            if re.search(treg, tc):
                for fi, li in named_locs[name]: found.append(('named form: ' + name, fi, li))
        if found:
            seen, uniq = set(), []
            for k in found:
                if k not in seen: seen.add(k); uniq.append(k)
            hits[r['id']] = uniq
    return hits

# ----------------------------------------------------------------------------------------------------- run
ledger = list(csv.DictReader(open(LEDGER, encoding='utf-8')))
BY = {r['id']: r for r in ledger}
targets = [r['id'] for r in ledger if r['in_system_before_this_run'] == 'yes' and r['check_off'][:1] == 'x' and int(r['pattern_hits']) == 0]
log('ledger rows: %d ; rows marked x (same statement) with pattern_hits = 0 in the earlier run (rest on reading only): %d: %s' % (len(ledger), len(targets), targets))
log('rows marked x in all: %d' % sum(1 for r in ledger if r['check_off'][:1] == 'x'))
files = load_corpus(ROOTS)
log('corpus: %d files, %d lines; roots: %s' % (len(files), sum(len(f['lines']) for f in files), ROOTS))
prog, nmod, lists, ints = index_corpus(files)
covered = sorted({t for n in NAMED_NEW for t in n[3]})
log('new named forms: %d, written for %d rows: %s ; targets not covered by a form: %s ; forms naming a row that is not a target: %s' % (len(NAMED_NEW), len(covered), covered, sorted(set(targets) - set(covered)), sorted(set(covered) - set(targets))))
# the TeX side first: which rows does each new TeX regex select (the false-match surface), before any corpus is involved
tcs = {r['id']: tex_compact(r['tex']) for r in ledger}
for nm, creg, treg, ids in NAMED_NEW:
    sel = [rid for rid, tc in tcs.items() if re.search(treg, tc)]
    log('TeX side  %-95s selects rows %s ; written for %s ; %s' % (nm[:95], sel, ids, 'EXACT' if sorted(sel) == sorted(ids) else 'DIFFERENT'))
nl_old = named_scan(files, NAMED_OLD)
nl_new = named_scan(files, [(n[0], n[1], n[2]) for n in NAMED_NEW])
base = match_tight(ledger, files, prog, nmod, lists, ints, NAMED_OLD, nl_old)
ext = match_tight(ledger, files, prog, nmod, lists, ints, NAMED_OLD + [(n[0], n[1], n[2]) for n in NAMED_NEW], {**nl_old, **nl_new})
for nm, creg, treg, ids in NAMED_NEW:
    ls = nl_new[nm]
    log('corpus side %-95s matches %d corpus lines' % (nm[:95], len(ls)))
    for fi, li in ls[:3]:
        log('      %s: %s:%d | %s' % (files[fi]['label'], files[fi]['name'], li + 1, norm(files[fi]['lines'][li]).strip()[:230]))
n_base = sum(1 for r in ledger if base.get(r['id'])); n_ext = sum(1 for r in ledger if ext.get(r['id']))
log('rows with at least one pattern hit: earlier run (recorded in the ledger) %d ; baseline on this corpus (no branch diffs) %d ; baseline + new forms %d' % (sum(1 for r in ledger if int(r['pattern_hits']) > 0), n_base, n_ext))
# rows that changed besides the targets
changed = [(rid, len(base.get(rid, [])), len(ext.get(rid, []))) for rid in BY if len(base.get(rid, [])) != len(ext.get(rid, []))]
log('rows whose number of hits changes with the new forms: %d ; of them targets: %d ; others: %s' % (len(changed), sum(1 for c in changed if c[0] in targets), [c for c in changed if c[0] not in targets]))
rows = []
moved = 0
for rid in targets:
    r = BY[rid]; hb = base.get(rid, []); he = ext.get(rid, [])
    forms = [n for n in NAMED_NEW if rid in n[3]]
    new_hits = [h for h in he if h not in hb]
    first = ' || '.join('%s: %s:%d | %s' % (files[fi]['label'], files[fi]['name'], li + 1, norm(files[fi]['lines'][li]).strip()[:170]) for pat, fi, li in new_hits[:3])
    ok = bool(new_hits)
    moved += ok
    rows.append(dict(id=rid, paper=r['paper'], label=r['label'], earlier_check_off=r['check_off'][:1], relation_earlier=r['relation'], where_by_reading_earlier=r['where_by_reading'][:240],
                     hits_recorded_earlier=r['pattern_hits'], hits_baseline_now=len(hb), hits_with_new_form=len(he), new_hits=len(new_hits),
                     named_form=forms[0][0] if forms else '', tex_regex=forms[0][2] if forms else '', corpus_regex=forms[0][1] if forms else '',
                     corpus_lines_matched_by_form=len(nl_new[forms[0][0]]) if forms else 0, kind_of_hit=KIND.get(rid, ''),
                     outcome='moves: a corpus line now matches by pattern' if ok else 'does not move: no corpus line matches the form',
                     first_new_hits=first, tex=' '.join(r['tex'].split())[:200]))
log('RESULT: of %d rows that rested on reading only, %d now also have an automatic pattern hit, %d do not' % (len(targets), moved, len(targets) - moved))
for x in rows: log('  %-9s %-20s hits now %2d -> %2d (new %2d) | %s' % (x['id'], x['outcome'][:7], x['hits_baseline_now'], x['hits_with_new_form'], x['new_hits'], x['named_form'][:80]))
cols = list(rows[0].keys())
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow(x) for x in rows]
open(OUT_LOG, 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
print('\n'.join(LOG))
