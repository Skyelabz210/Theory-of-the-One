#!/usr/bin/env python3
"""Number-provenance check (Claude's own helper, integers and text only).

usage: python3 -I prov_check.py TARGET.md CORPUS_DIR [CORPUS_DIR ...] [--exclude PATH ...]

Reads every number token of TARGET (two or more digits once thousands commas are taken out),
and prints the tokens that appear in no text file of the corpus directories, with the line of
TARGET that holds them. The target itself and any --exclude path are left out of the corpus,
so a number can not confirm itself. A miss is a lead to read by hand, not a verdict.
"""
import os
import re
import sys

TEXT_EXT = {'.md', '.txt', '.csv', '.json', '.py', '.log', '.tsv', '.c', '.lean', '.toml', '.js', '.diff', '.patch', '.sh', '.out', ''}


def norm(s):
    # thousands commas between digit groups: 1,006 -> 1006 (applied until stable)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
    return s


def main(argv):
    args = argv[1:]
    excl = []
    if '--exclude' in args:
        i = args.index('--exclude')
        excl = [os.path.abspath(a) for a in args[i + 1:]]
        args = args[:i]
    target = os.path.abspath(args[0])
    roots = [os.path.abspath(a) for a in args[1:]]
    excl.append(target)
    blobs = []
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in ('__pycache__', '.git')]
            for f in fn:
                p = os.path.join(dp, f)
                if os.path.abspath(p) in excl:
                    continue
                if os.path.splitext(f)[1].lower() not in TEXT_EXT:
                    continue
                try:
                    with open(p, encoding='utf-8') as fh:
                        blobs.append(norm(fh.read()))
                except (UnicodeDecodeError, OSError):
                    continue
    corpus = '\n'.join(blobs)
    print('corpus files: %d, characters: %d' % (len(blobs), len(corpus)))
    misses = []
    seen = set()
    with open(target, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    for ln, line in enumerate(lines, 1):
        nl = norm(line)
        for m in re.finditer(r'(?<![\w.])\d+(?:\.\d+)?(?:e-?\d+)?(?![\w])', nl):
            tok = m.group(0)
            if len(re.sub(r'\D', '', tok)) < 2:
                continue
            if tok in seen:
                continue
            seen.add(tok)
            pat = re.compile(r'(?<![\d])' + re.escape(tok) + r'(?![\d])')
            if not pat.search(corpus):
                misses.append((ln, tok, line.strip()[:200]))
    print('distinct number tokens checked: %d, not found: %d' % (len(seen), len(misses)))
    for ln, tok, ctx in misses:
        print('MISS line %d: %s | %s' % (ln, tok, ctx))


if __name__ == '__main__':
    main(sys.argv)
