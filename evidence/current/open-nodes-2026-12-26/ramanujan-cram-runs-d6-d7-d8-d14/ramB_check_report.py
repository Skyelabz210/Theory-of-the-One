"""ramB_check_report.py -- checks ramB/REPORT.md against the files that its excerpts and numbers come from.
Run inside a Claude Science cell whose working folder is /home/claude/results/ .
(1) every fenced excerpt is verbatim: each line equals a line of the source file named in the label above it (trailing spaces ignored), in order,
    and every "[... n lines of the file omitted ...]" marker states the true gap;
(2) every number with three or more digits (or a decimal point) in the prose outside the fences appears in an excerpt of the report or in a saved file of ramB/;
(3) a scan of the prose for words that the rules forbid or that hedge;
(4) file names and sizes of the deliverables.
Everything is integer and string work; the output is saved as ramB/REPORT_provenance_log.txt."""
import re, os, glob

D = 'ramB'
EVD = '/home/claude/theory-of-the-one/evidence/current/ramanujan-collected-papers-2026-12-26'
SRC = {'EV': EVD + '/REPORT.md', 'EARLIER': '/home/claude/results/ramanujan_solo_on_cram_report.md'}
OUT = []


def say(s):
    OUT.append(s)
    print(s)


def lines_of(path):
    t = open(path, encoding='utf-8').read().split('\n')
    return [x.rstrip() for x in (t[:-1] if t and t[-1] == '' else t)]


rep = open(f'{D}/REPORT.md', encoding='utf-8').read().split('\n')
blocks, prose = [], []
i = 0
while i < len(rep):
    if rep[i].startswith('```'):
        j = i + 1
        while not rep[j].startswith('```'):
            j += 1
        k = i - 1
        while k >= 0 and rep[k].strip() == '':
            k -= 1
        blocks.append((rep[k] if k >= 0 else '', rep[i + 1:j], i + 1))
        i = j + 1
    else:
        prose.append((i + 1, rep[i]))
        i += 1

say(f'REPORT.md: {len(rep)} lines; {len(blocks)} fenced blocks; {len(prose)} prose lines')

# ---- (1) verbatim check
bad = 0
checked = 0
src_lines_cache = {}
for label, body, ln0 in blocks:
    m = re.search(r'saved in (ramB/[\w. -]+):$', label)
    if m:
        path = m.group(1)
    elif label.startswith('/home/claude/results/ramanujan_solo_on_cram_report.md'):
        path = SRC['EARLIER']
    elif label.startswith('evidence REPORT.md'):
        path = SRC['EV']
    elif label.startswith('ramB/D14_squares_s21_line.csv'):
        path = 'ramB/D14_squares_s21_line.csv'
    elif label.startswith('Printed by the report-building cell'):
        path = 'ramB/REPORT_build_log.txt'
    else:
        path = None
    if path is None:
        say(f'  block at line {ln0}: label not recognised: {label[:100]}')
        bad += 1
        continue
    if path not in src_lines_cache:
        src_lines_cache[path] = lines_of(path)
    src = src_lines_cache[path]
    prev = -1
    pending_gap = None
    for ln in body:
        s = ln.rstrip()
        mm = re.fullmatch(r'\[\.\.\. (\d+) lines of the file omitted \.\.\.\]', s)
        if mm:
            pending_gap = int(mm.group(1))
            continue
        try:
            idx = next(k for k in range(prev + 1, len(src)) if src[k] == s)
        except StopIteration:
            say(f'  NOT VERBATIM (or out of order) in {path}, report line {ln0}: {s[:120]}')
            bad += 1
            continue
        if pending_gap is not None:
            if idx - prev - 1 != pending_gap:
                say(f'  GAP MARKER WRONG in {path}, report line {ln0}: marker says {pending_gap}, file has {idx - prev - 1}')
                bad += 1
            pending_gap = None
        prev = idx
        checked += 1
say(f'(1) excerpt lines checked against their source files: {checked}; problems: {bad}')

# ---- (2) numbers in the prose
pool = []
for label, body, ln0 in blocks:
    pool.extend(body)
for p in glob.glob(f'{D}/*'):
    if p.endswith(('.txt', '.csv', '.py', '.c')) and not p.endswith('REPORT_provenance_log.txt'):
        pool.extend(lines_of(p))
pool.extend(lines_of(SRC['EARLIER']))
pool_tokens = set()
for s in pool:
    for t in re.findall(r'\d[\d,]*(?:\.\d+)?', s):
        pool_tokens.add(t.replace(',', '').rstrip('.'))
ALLOW = {
    '999999': 'the last address of the 1,000,000-address window (1000000 - 1)',
    '1000000': 'the window size (printed as 1000000 in the logs, written with commas in the prose)',
    '2000': 'the size of the earlier window (printed in the logs as 2000 / 2,000)',
    '20000': 'the earlier wide window (printed as 20000 / 20,000)',
}
unmatched = {}
for ln, s in prose:
    if s.startswith('|---'):
        continue
    for t in re.findall(r'(?<![\w^])\d[\d,]*(?:\.\d+)?', s):
        tt = t.replace(',', '').rstrip('.')
        if len(tt.replace('.', '')) < 3 and '.' not in tt:
            continue
        if tt in pool_tokens or tt in ALLOW:
            continue
        unmatched.setdefault(tt, []).append(ln)
say(f'(2) numbers of three or more digits (or with a decimal point) in the prose that appear in no excerpt and no saved file: {len(unmatched)}')
for tt, lns in sorted(unmatched.items(), key=lambda kv: kv[1][0]):
    ctx = next(s for (ln, s) in prose if ln == lns[0])
    k = ctx.find(tt[:3])
    say(f'   {tt}  (report lines {lns[:4]}): ...{ctx[max(0, k - 70):k + 70]}...')

# ---- (3) words
words = ['finite', 'forever', 'steps toward', 'step toward', 'probably', 'maybe', 'perhaps', 'seems', 'appears', 'likely', 'might', 'roughly', 'approximately',
         'around', 'about', 'novel', 'novelty', 'RNS', 'RRNS', 'Garner', 'mixed radix', 'Fermat', 'float']
say('(3) words in the prose outside the fences (each hit with its report line):')
for w in words:
    hits = [(ln, s) for (ln, s) in prose if re.search(r'\b' + re.escape(w) + r'\b', s, flags=re.I)]
    say(f'   {w!r}: {len(hits)} hits' + ''.join(f'\n      line {ln}: {s.strip()[:150]}' for (ln, s) in hits[:8]))

# ---- (4) deliverables
say('(4) deliverables in ramB/ (name rule: letters, digits, spaces, . _ -; size limit 2 MB):')
tot = 0
for p in sorted(glob.glob(f'{D}/*')):
    n = os.path.basename(p)
    sz = os.stat(p).st_size
    tot += sz
    ok = re.fullmatch(r'[A-Za-z0-9 ._-]+', n) is not None and sz < 2 * 1024 * 1024
    say(f'   {n:42s} {sz:9d} B  {"ok" if ok else "PROBLEM"}')
say(f'   {len(glob.glob(D + "/*"))} files, {tot} B')
open(f'{D}/REPORT_provenance_log.txt', 'w', encoding='utf-8').write('\n'.join(OUT) + '\n')
