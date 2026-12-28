"""Check-off of Ramanujan's solo equations against the system, by pattern matching.

The system corpus is: the repo at main, the files that two branches change against main, the handoff bundle and
the session files attached to the request.  Three kinds of pattern are taken from each equation's own TeX and
looked for in the corpus (all automatic):
  1. a named function on a progression, e.g. p(5n+4), tau(7n+3)  (the variable letter and spacing are free;
     p(5m-1) and p(5n+4) are the same class), also written as  n = 4 mod 5  on a line that names the function;
  2. a list of consecutive values, e.g. p(6), p(17), p(28);
  3. the equation's own large integers (three digits or more): two of them on one corpus line, or one of six
     digits or more.
A fourth kind is a short hand-written list of named forms (mine), and a fifth is the reading done earlier in
this session (file and section named).  Every hit is written out with file and line so it can be opened.
Reads only; writes the check-off table."""
import re, os, csv, json, subprocess
from collections import defaultdict, Counter

REPO = '/home/claude/skyelabz210/theory-of-the-one'
UPLOADS = '/path/to/uploads'  # the researcher's uploaded files; not part of this repository
BUNDLE = '/home/claude/bundle_x'
BRANCHES = ('origin/claude/focused-maxwell-me2fw6', 'origin/claude/zealous-cannon-fkrxfy')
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


def load_corpus():
    files = []
    def add(label, name, text, ext):
        files.append(dict(label=label, name=name, ext=ext, lines=text.split('\n')))
    for root, label in ((UPLOADS, 'session file'), (BUNDLE, 'handoff bundle')):
        for d, _, fs in os.walk(root):
            for f in sorted(fs):
                ext = os.path.splitext(f)[1].lower()
                if ext not in PROSE | DATA:
                    continue
                p = os.path.join(d, f)
                shown = re.sub(r'^[0-9a-f]{8}-', '', f) if root == UPLOADS else os.path.relpath(p, BUNDLE)
                add(label, shown, open(p, encoding='utf-8', errors='replace').read(), ext)
    for d, dirs, fs in os.walk(REPO):
        dirs[:] = [x for x in dirs if x != '.git']
        for f in sorted(fs):
            ext = os.path.splitext(f)[1].lower()
            p = os.path.join(d, f)
            if ext in PROSE | DATA and os.path.getsize(p) < 1_500_000:
                add('repo, main', os.path.relpath(p, REPO), open(p, encoding='utf-8', errors='replace').read(), ext)
    for br in BRANCHES:
        names = subprocess.run(['git', '-C', REPO, 'diff', '--name-only', 'main', br], capture_output=True, text=True).stdout.split('\n')
        for nm in names:
            ext = os.path.splitext(nm)[1].lower()
            if not nm or ext not in PROSE | DATA:
                continue
            r = subprocess.run(['git', '-C', REPO, 'show', f'{br}:{nm}'], capture_output=True)
            if r.returncode == 0 and len(r.stdout) < 1_500_000:
                add('repo, branch ' + br.split('/')[-1], nm, r.stdout.decode('utf-8', errors='replace'), ext)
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
            if len(line) > 6000:
                continue
            c = compact(line)
            if not c:
                continue
            for m in PROG_C.finditer(c):
                fn, a, var, sg, b = m.group(1), int(m.group(2)), m.group(3), m.group(4), int(m.group(5))
                if a < 2 or var not in 'nmkNMK':
                    continue
                cls = b % a if sg == '+' else (-b) % a
                prog[(a, cls)].append((fi, li, fn or ''))
            for m in NMOD_C.finditer(c):
                nmod[(int(m.group(2)), int(m.group(1)) % int(m.group(2)))].append((fi, li))
            for m in LIST_C.finditer(c):
                lists[tuple(int(m.group(i)) for i in (1, 2, 3))].append((fi, li))
            if want_ints:
                for m in INT_C.finditer(norm(line)):
                    v = int(m.group(0))
                    if v not in COMMON:
                        ints[v].add((fi, li))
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

# named forms: (name, regex on a compact corpus line, regex on the compact TeX of the equation)   [hand-written, mine]
NAMED = [
    ('the address key 24n - 1', r'24n-1|24n=1\(?mod', r'24lambda(=|\\equiv)1|24n-1'),
    ('n sigma_1(n) as the lane-5 kernel', r'nsigma_?1\(n\)', r'nsigma_1\(n\)'),
    ('the Euler product to the power 24', r'\(q;q\)\^?24|f\(x\)\^24|eta\^?24|Delta=', r'\(1-x\)\(1-x\^2\)\(1-x\^3\)\\cdots\\?\}\^\{?24'),
]


def match_all(ledger, files, prog, nmod, lists, ints):
    hits = {}
    for r in ledger:
        tc = tex_compact(r['tex'])
        found = []
        for m in TEX_PROG.finditer(tc):
            fn, a, sg, b = m.group(1), int(m.group(2)), m.group(4), m.group(5)
            if a < 2:
                continue
            cls = 0 if b is None else (int(b) % a if sg == '+' else (-int(b)) % a)
            if b is None:
                pat = re.compile(re.escape(fn.replace('_', '')) .replace('sigma', 'sigma_?') + r'\(' + str(a) + r'[nmk]\)')
                for fi, f in enumerate(files):
                    for li, line in enumerate(f['lines']):
                        if len(line) < 6000 and str(a) in line and pat.search(compact(line)):
                            found.append(('progression ' + f'{fn}({a}n)', fi, li))
                continue
            base = fn.split('_')[0]
            for fi, li, cfn in prog.get((a, cls), ()):
                line_c = compact(files[fi]['lines'][li])
                if cfn.startswith(base) or (not cfn and (base + '(' in line_c or (base == 'p' and 'partition' in line_c.lower()))):
                    found.append((f'progression {fn}({a}n+{cls})', fi, li))
            for fi, li in nmod.get((a, cls), ()):
                line_c = compact(files[fi]['lines'][li]).lower()
                if base + '(' in line_c or (base == 'p' and 'partition' in line_c) or (base == 'tau' and 'tau' in line_c):
                    found.append((f'progression {fn}: n = {cls} mod {a}', fi, li))
        for m in TEX_LIST.finditer(tc):
            key = tuple(int(m.group(i)) for i in (1, 2, 3))
            for fi, li in lists.get(key, ()):
                found.append((f'list p({key[0]}), p({key[1]}), p({key[2]})', fi, li))
        anchors = sorted({int(x) for x in TEX_INT.findall(tc)} - COMMON)
        if anchors:
            per_line = defaultdict(set)
            for v in anchors:
                post = ints.get(v, ())
                if len(post) > 4000:
                    continue
                for loc in post:
                    per_line[loc].add(v)
            for loc, vs in per_line.items():
                if len(vs) >= 2 or max(vs) >= 100000:
                    found.append(('integers ' + ', '.join(map(str, sorted(vs))), loc[0], loc[1]))
        for name, creg, treg in NAMED:
            if re.search(treg, tc):
                cre = re.compile(creg)
                for fi, f in enumerate(files):
                    if f['ext'] not in PROSE:
                        continue
                    for li, line in enumerate(f['lines']):
                        if len(line) < 6000 and cre.search(compact(line)):
                            found.append(('named form: ' + name, fi, li))
        if found:
            seen, uniq = set(), []
            for k in found:
                if (k[0], k[1], k[2]) not in seen:
                    seen.add((k[0], k[1], k[2])); uniq.append(k)
            hits[r['id']] = uniq
    return hits
