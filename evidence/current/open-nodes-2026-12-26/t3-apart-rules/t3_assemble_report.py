#!/usr/bin/env python3
"""t3_assemble_report.py -- node T3: builds REPORT.md from REPORT_template.md by copying, byte for byte, the log excerpts and the T1 table that the template names.
Markers in the template: {{T1TABLE}} (the T1 table of t3_report_tables.md); {{LOG:file}} (whole file); {{LOGLINES:file:a-b}} (lines a to b); {{LOGFROM:file:prefix}} (from the first line that starts with prefix to the end).
Usage: python3 -I t3_assemble_report.py OUT_DIR     (OUT_DIR holds REPORT_template.md and the files named in it; writes REPORT.md). No numbers are computed here.
"""
import sys, os, re

OUT = sys.argv[1]
tpl = open(os.path.join(OUT, 'REPORT_template.md'), encoding='utf-8').read()
count = {'T1TABLE': 0, 'LOG': 0, 'LOGLINES': 0, 'LOGFROM': 0}


def fence(text):
    assert '```' not in text
    return '```text\n' + text.rstrip('\n') + '\n```'


def read(name):
    return open(os.path.join(OUT, name), encoding='utf-8').read()


def sub(m):
    kind, arg = m.group(1), m.group(2) or ''
    count[kind] += 1
    if kind == 'LOG':
        return fence(read(arg))
    if kind == 'LOGLINES':
        name, rng = arg.rsplit(':', 1)
        a, b = (int(x) for x in rng.split('-'))
        lines = read(name).split('\n')
        return fence('\n'.join(lines[a - 1:b]))
    if kind == 'LOGFROM':
        name, prefix = arg.split(':', 1)
        lines = read(name).split('\n')
        i = next(k for k, l in enumerate(lines) if l.startswith(prefix))
        return fence('\n'.join(lines[i:]))
    if kind == 'T1TABLE':
        lines = read('t3_report_tables.md').split('\n')
        i = next(k for k, l in enumerate(lines) if l.startswith('| l | family'))
        j = next(k for k, l in enumerate(lines) if k > i and not l.startswith('|'))
        return '\n'.join(lines[i:j])
    raise ValueError(kind)


out = re.sub(r'\{\{(T1TABLE|LOGLINES|LOGFROM|LOG)(?::([^}]*))?\}\}', sub, tpl)
assert '{{' not in out and '}}' not in out
open(os.path.join(OUT, 'REPORT.md'), 'w', encoding='utf-8').write(out)
t1_rows = sum(1 for l in out.split('\n') if l.startswith('| ') and l.rstrip().endswith('|') and ' | PASS | ' in l)
print('markers replaced:', count)
print('REPORT.md bytes:', len(out.encode('utf-8')), ' lines:', out.count('\n') + 1, ' table rows with PASS (T1 table only has them):', t1_rows)
