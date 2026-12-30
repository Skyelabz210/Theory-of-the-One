# Cell 50 of the session notebook (notebook.ipynb in this folder).
# Run the two attached verification scripts exactly as written, then the one-line repair where one stops, and check the two Lean statements and the signed winding sum by exact arithmetic
# Run run_f1tfznhte5ttncvetj55y5jadk, admitted 2026-12-30 01:28:34 UTC, 4.1 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, io, re, hashlib, contextlib, time
from fractions import Fraction as Fr
from math import comb
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_attached_scripts.txt')
out = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
p1 = '/mnt/user-data/uploads/8637c5bf-attachment.txt'; p2 = '/mnt/user-data/uploads/827d5225-attachment.txt'
t1 = open(p1, encoding='utf-8').read(); t2 = open(p2, encoding='utf-8').read()
code1 = t1[t1.index('#!/usr/bin/env python3'):t1.index('Run python3 verify_replacement.py')]
code2 = re.search(r"```python\n(.*?)```", t2, re.S).group(1)
P(f'script 1 (verify_replacement.py): {len(code1)} characters, sha256 {hashlib.sha256(code1.encode()).hexdigest()[:16]}; script 2 (three stress tests): {len(code2)} characters, sha256 {hashlib.sha256(code2.encode()).hexdigest()[:16]}')
def run(code, name):
    buf = io.StringIO(); err = None
    with contextlib.redirect_stdout(buf):
        try: exec(compile(code, name, 'exec'), {'__name__': '__main__'})
        except BaseException as e: err = type(e).__name__ + ': ' + str(e)
    return err, buf.getvalue().rstrip()

P(); P('== SCRIPT 1, run exactly as written ==')
e1, o1 = run(code1, 'verify_replacement.py')
P('\n'.join(l for l in o1.split('\n') if not l.startswith(('PREREGISTERED', 'C1', 'C2', 'C3', 'C4', 'C5', 'MUTANT', 'KILL', '             '))))
P(f'-> stopped with: {e1}' if e1 else '-> ran to the end with no assertion raised')

P(); P('== SCRIPT 2, run exactly as written ==')
e2, o2 = run(code2, 'stress_tests.py'); P(o2 if o2 else '(no output before it stopped)')
P(f'-> stopped with: {e2}' if e2 else '-> ran to the end with no assertion raised')
old = 'B = set(range(-r, r + 1))'; new = 'B = {x % V for x in range(-r, r + 1)}'
if e2:
    P(f'why: the box is written as the integers -3..3 and its neighbours as residues 0..36, so sites 34, 35, 36 are not recognised as inside. One line repaired ({code2.count(old)} occurrence): "{old}" -> "{new}". The law is untouched; script 1 has the box right.')
    e2b, o2b = run(code2.replace(old, new), 'stress_tests_repaired.py'); P('== SCRIPT 2 with that one line repaired =='); P(o2b)
    P(f'-> stopped with: {e2b}' if e2b else '-> ran to the end with no assertion raised')

P(); P('== The two Lean statements of the second note, checked by arithmetic (c = 1..40, M = 2..60, moduli above 1) ==')
tot = a1 = a2 = a2c = 0; first = None
for c in range(1, 41):
    for M in range(2, 61):
        lo, up = c*M - 1, c*M + 1
        if lo <= 1: continue
        tot += 1
        a1 += ((M*c) % lo == 1 and (M*c) % up == up - 1)
        ok2 = ((M*M - 1) % lo == 0 and (M*M - 1) % up == 0); a2 += ok2
        if not ok2 and first is None: first = (c, M, (M*M - 1) % lo, (M*M - 1) % up)
        a2c += (((c*M)**2 - 1) % lo == 0 and ((c*M)**2 - 1) % up == 0)
P(f'statement 1 (M is the inverse of c on the lower flank and minus the inverse on the upper): {a1} of {tot}')
P(f'statement 2 as written (M^2 - 1 = 0 on both flanks of cM): {a2} of {tot}; it holds exactly at c = 1; first case where it does not: (c, M, M^2-1 mod lower, mod upper) = {first}')
P(f'statement 2 with the shell written as cM ((cM)^2 - 1 = 0 on both flanks): {a2c} of {tot}')
def counts(n, Mm):
    cnt = [1]
    for _ in range(n):
        pre = [0]
        for v in cnt: pre.append(pre[-1] + v)
        cnt = [pre[min(t + 1, len(pre) - 1)] - pre[max(t + 1 - Mm, 0)] for t in range(len(cnt) + Mm - 1)]
    pre = [0]
    for v in cnt: pre.append(pre[-1] + v)
    def rs(a, b):
        a = max(a, 0); b = min(b, len(cnt)); return pre[b] - pre[a] if b > a else 0
    return [[rs(j*Mm - i, (j + 1)*Mm - i) for j in range(n)] for i in range(n)]
okc = 0; cases = [(1, 36), (2, 36), (3, 36), (8, 36), (1, 30030), (2, 30030), (8, 30030), (27, 30030)]
for c, M in cases:
    B = c*M; N = counts(4, B); J = Fr(N[0][2] - 11*N[2][0], 24*B**4)
    okc += (J == Fr((B - 1)*(B + 1), 144*B**3))
P(f'the four-summand current at the shell cM is (cM - 1)(cM + 1)/(144 (cM)^3), the product of that shell\'s own two flanks: {okc} of {len(cases)} shells {cases}')

P(); P('== The winding sum of the second note, with its sign, on odd and even rings ==')
tot = ok = nosign = 0
for N in (3, 5, 7, 8, 9, 12, 37):
    v = [0]*N; v[0] = 1
    for k in range(1, 15):
        v = [2*v[i] - v[(i - 1) % N] - v[(i + 1) % N] for i in range(N)]
        for d in range(N):
            ws = range(-(2*k)//N - 2, (2*k)//N + 3)
            s = sum((-1)**(d + w*N) * comb(2*k, k + d + w*N) for w in ws if 0 <= k + d + w*N <= 2*k)
            u = sum(comb(2*k, k + d + w*N) for w in ws if 0 <= k + d + w*N <= 2*k)
            tot += 1; ok += (v[d] == s); nosign += (v[d] == u)
P(f'(2 - S - S^-1)^k [0][d] = sum over windings w of (-1)^(d + wN) C(2k, k + d + wN): {ok} of {tot} (rings 3, 5, 7, 8, 9, 12, 37; k = 1..14; every d); with the sign left out, as in the script\'s single even case: {nosign} of {tot}')
P(); P(f'({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
