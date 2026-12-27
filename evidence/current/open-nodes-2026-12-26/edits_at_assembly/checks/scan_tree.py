#!/usr/bin/env python3
"""scan_tree.py: syntax and leakage scan of an evidence tree (assembly check; reads files, runs none of them).

Usage: python3 -I scan_tree.py ROOT [ROOT ...]

For every file under the roots it checks, and prints counts, and for any hit only the path and the line number:
  A  number of files and bytes
  B  every .py file parses (ast.parse; nothing is executed and no bytecode is written)
  C  every .c file passes `gcc -fsyntax-only -O2` (a program that needs a compile-time constant is retried with -DL=17)
  D  no bytecode (.pyc or __pycache__)
  E  no file over 6 MiB, and every file is UTF-8 text
  F  no access-token or key shape, no private-key block, no authorization header, no password or secret assignment,
     no link to a chat, no path into the work machine's upload folder with an identifier in the file name,
     no e-mail address (each hit is read by hand; third-party contact lines inside data files are the usual ones)
It does not search for the researcher's personal values: that scan needs the values, which are not in this repository.
Exit status 0 when it ran; read the counts.
"""
import ast
import os
import re
import subprocess
import sys

FORBIDDEN = {
    'access-token shape': re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}'),
    'api-key shape': re.compile(r'\bsk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{30,}|xox[abpr]-[A-Za-z0-9-]{10,}'),
    'private-key block': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'authorization header': re.compile(r'(?i)authorization:\s*(bearer|basic|token)\s+\S+'),
    'password or secret assignment': re.compile(r'(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*[\'"]?[A-Za-z0-9/+_\-]{8,}'),
    'chat link': re.compile(r'claude\.ai/(chat|share)/'),
    'upload file name with identifier': re.compile(r'(?<![0-9A-Za-z])[0-9a-f]{8}-[A-Za-z_][A-Za-z0-9_.\-]*\.(pdf|md|csv|zip|png|jpg|mp4|txt|docx)'),
    'e-mail address': re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}'),
}


def main(roots):
    files = []
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn.sort()
            for f in sorted(fn):
                files.append(os.path.join(dp, f))
    print('A. files:', len(files), '| bytes:', sum(os.path.getsize(p) for p in files))
    n_py = n_bad = 0
    for p in files:
        if p.endswith('.py'):
            n_py += 1
            try:
                ast.parse(open(p, encoding='utf-8').read(), p)
            except Exception as e:
                n_bad += 1
                print('   SYNTAX', p, e)
    print('B. python files parsed:', n_py, '| syntax errors:', n_bad)
    cs = [p for p in files if p.endswith('.c')]
    ok = 0
    for p in cs:
        r = subprocess.run(['gcc', '-fsyntax-only', '-O2', p], capture_output=True, text=True)
        note = ''
        if r.returncode != 0:
            r = subprocess.run(['gcc', '-fsyntax-only', '-O2', '-DL=17', p], capture_output=True, text=True)
            note = ' (with -DL=17)'
        ok += r.returncode == 0
        print('   C', 'OK  ' if r.returncode == 0 else 'FAIL', p + note)
    print('C. C programs:', len(cs), '| pass:', ok)
    print('D. bytecode files:', sum(1 for p in files if p.endswith('.pyc') or '__pycache__' in p))
    big = [p for p in files if os.path.getsize(p) > 6 * 1024 * 1024]
    not_text = []
    for p in files:
        try:
            open(p, encoding='utf-8').read()
        except Exception:
            not_text.append(p)
    print('E. files over 6 MiB:', len(big), '| files that are not UTF-8 text:', len(not_text))
    hits = {k: [] for k in FORBIDDEN}
    for p in files:
        try:
            text = open(p, encoding='utf-8').read()
        except Exception:
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            for k, rx in FORBIDDEN.items():
                if rx.search(line):
                    hits[k].append((p, ln))
    for k, v in hits.items():
        print('F.', k + ':', len(v), 'line(s)')
        for p, ln in v[:20]:
            print('     ', p + ':' + str(ln))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
