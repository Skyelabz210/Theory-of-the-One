#!/usr/bin/env python3
"""d3_report_check.py -- reads REPORT.md and checks (1) every line of every fenced block occurs, as a whole line (leading and trailing blanks ignored),
in one of the saved logs / tables of this folder, and (2) every file name the report writes in backticks exists in this folder (or is one of the named
external files). Text matching only; no numbers are computed.
Usage: python3 d3_report_check.py DIR   (writes report_blocks_check_log.txt in DIR)."""
import sys, os, re, glob

DIR = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


rep = open(os.path.join(DIR, 'REPORT.md'), encoding='utf-8').read()
rep_lines = rep.split('\n')
corpus = {}
files = [p for p in sorted(glob.glob(os.path.join(DIR, '*'))) if os.path.isfile(p) and os.path.basename(p) not in ('REPORT.md', 'MANIFEST.md')
         and (p.endswith('.txt') or p.endswith('.csv'))]
for p in files:
    with open(p, encoding='utf-8', errors='replace') as fh:
        for ln in fh.read().split('\n'):
            s = ln.strip()
            if s:
                corpus.setdefault(s, os.path.basename(p))
say(f'corpus: {len(files)} text/csv files, {len(corpus)} distinct non-empty lines')

blocks, inb, cur, start = [], False, [], None
for i, ln in enumerate(rep_lines, 1):
    if ln.strip().startswith('```'):
        if not inb:
            inb, cur, start = True, [], i
        else:
            inb = False
            blocks.append((start, i, cur))
    elif inb:
        cur.append((i, ln))
say(f'fenced blocks in REPORT.md: {len(blocks)}')
bad = 0
for (s, e, lines) in blocks:
    miss = [(i, ln.strip()) for (i, ln) in lines if ln.strip() and ln.strip() not in corpus]
    nonempty = sum(1 for _, ln in lines if ln.strip())
    say(f'   block at lines {s}..{e}: {nonempty} non-empty lines, found as whole lines in {sum(1 for _, ln in lines if ln.strip() and ln.strip() in corpus)}, not found {len(miss)}')
    for (i, t) in miss:
        say(f'      NOT FOUND at report line {i}: {t[:160]}')
    bad += len(miss)
say(f'lines not found in any saved log: {bad}')

names = sorted(set(re.findall(r'`([A-Za-z0-9_\-\.]+\.(?:txt|csv|py|md|c|bin))`', rep)))
external = {'gen_q_series.c': '/home/claude/agents/_shared/gen_q_series.c',
            'one_series_for_the_seventeen.md': '/home/claude/results/one_series_for_the_seventeen.md',
            'extra_2147145001_4000000.bin': '/home/claude/agents/postD3/extra_2147145001_4000000.bin',
            'extra_2147024881_4000000.bin': '/home/claude/agents/postD3/extra_2147024881_4000000.bin',
            'pilot_2147145001_200000.bin': '/home/claude/agents/postD3/pilot_2147145001_200000.bin',
            'venus_prereg_t3_t4.txt': '/home/claude/results/venus/venus_prereg_t3_t4.txt'}
missing = []
for n in names:
    if os.path.exists(os.path.join(DIR, n)):
        continue
    if n in external and os.path.exists(external[n]):
        continue
    missing.append(n)
say(f'file names written in backticks: {len(names)}; not present in this folder and not a named external file: {missing if missing else "none"}')
with open(os.path.join(DIR, 'report_blocks_check_log.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LOG) + '\n')
