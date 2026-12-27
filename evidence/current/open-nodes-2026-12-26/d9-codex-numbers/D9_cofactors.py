#!/usr/bin/env python3
"""D9_cofactors.py  (agent codexD9; register node D9)  N1, N2, N3 as multiples of the cycle numbers 260, 365, 584, 819.
Usage: python3 -I D9_cofactors.py <outdir>  (reads D9_factor_table.csv); exact integers only."""
import csv, hashlib, os, sys
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()
rec = open(os.path.join(OUT, 'D9_prediction_sha256.txt')).read().split()[0]
assert sha_file(os.path.join(OUT, 'D9_prediction.md')) == rec
def small_factor(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f
def fstr(f):
    return '*'.join(str(p) if e == 1 else f'{p}^{e}' for p, e in sorted(f.items())) if f else '1'
def vstr(n):
    bad = [p for p in small_factor(n) if p >= 11 and p % 12 in (5, 7)]
    return 'FAIL ' + ','.join(f'{p}({p % 12})' for p in bad) if bad else 'pass'
rows = list(csv.DictReader(open(os.path.join(OUT, 'D9_factor_table.csv'), encoding='utf-8')))
for t in ('N1', 'N2', 'N3'):
    nums = sorted(set(int(r['number']) for r in rows if r['table'] == t))
    print(f'\n{t}: number = cycle number x cofactor (first cycle number among 260, 365, 584, 819 that divides it); cofactor factorisation and verdict')
    for n in nums:
        base = next((b for b in (260, 365, 584, 819) if n % b == 0), None)
        if base is None:
            print(f'  {n} = {fstr(small_factor(n))}: divisible by none of 260, 365, 584, 819 | {vstr(n)}')
        else:
            c = n // base
            print(f'  {n} = {base} x {c} | cofactor {c} = {fstr(small_factor(c))} | cofactor verdict {vstr(c)} | number verdict {vstr(n)}')
