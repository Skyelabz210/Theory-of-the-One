# Cell 20 of the session notebook (notebook.ipynb in this folder).
# Independent recheck of the flank lift with separate whole-number code (fresh kernel)
# Run run_eezhct6hfbw7aneh3xb6gtt0np, admitted 2026-12-29 14:14:56 UTC, 0.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, random, hashlib
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_flank_lift_checks.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
random.seed(881122)
M = 30030; LANES = [2, 3, 5, 7, 11, 13]
P('== second route: whole numbers one at a time, K from divmod, composite trays 5 x lower and 13 x upper ==')
tot = bad = lockbad = 0
for c in [1, 2, 3, 8, 27, 1000, M*M - 1, 7*M + 5]:
    lo, up = c*M - 1, c*M + 1; T_lo, T_up = 5*lo, 13*up
    for _ in range(20000):
        X = random.randrange(-10**30, 10**30); K, g = divmod(X, M)
        s_lo, s_up = X % T_lo, X % T_up; tot += 1
        lockbad += ((s_lo - g) % 5 != 0) or ((s_up - g) % 13 != 0)
        bad += ((c*(s_lo - g)) % lo != K % lo) or ((c*(g - s_up)) % up != K % up)
P(f'8 multipliers c (among them 3, 1000, M^2-1 and 7M+5), signed sources between -10^30 and 10^30: {tot} sources, reads wrong {bad}, lane locks broken {lockbad}')
# why the read does not change with the seating: s' = s mod flank, and (s' - g) is a whole multiple of p
P('algebra: X = g + M K. On the lower flank cM = 1, so c X = c g + K. On the upper flank cM = -1, so c X = c g - K. A composite tray p x flank holds the same X mod flank, plus X mod p = g mod p.')
# lock strength, exact
for p in (5, 13):
    passes = sum(1 for t in range(p) for gm in range(p) if t == gm); P(f'a foreign reading passes the lane-{p} lock in {passes} of {p*p} equally likely cases: refused {Fr(p*p - passes, p*p)} of the time')
P('measured in the main run: 160070/200000 =', Fr(160070, 200000), 'against 4/5 ; 184560/200000 =', Fr(184560, 200000), 'against 12/13 =', Fr(12, 13))
# single-lane fault decode, separate implementation
def egcd(a, b):
    x0, x1 = 1, 0
    while b:
        q = a//b; a, b = b, a - q*b; x0, x1 = x1, x0 - q*x1
    return a, x0
idem = {}
for p in LANES:
    g_, x = egcd((M//p) % p, p); idem[p] = (M//p)*(x % p)
faults = [(p, e) for p in LANES for e in range(1, p)]
ok = amb = n = 0
for _ in range(20000):
    X = random.randrange(0, 1000*M); K, g = divmod(X, M); s_lo, s_up = X % (M - 1), X % (M + 1)
    p, e = random.choice(faults); gf = (g + e*idem[p]) % M
    hits = []
    for cand in [None] + faults:
        gt = gf if cand is None else (gf - cand[1]*idem[cand[0]]) % M
        a, b = (s_lo - gt) % (M - 1), (gt - s_up) % (M + 1)
        if a == b and a < 1000: hits.append((cand, a))
    n += 1
    if len(hits) != 1: amb += 1
    elif hits[0][0] == (p, e) and hits[0][1] == K: ok += 1
P(f'one lane wrong, windings below 1000, decoded from the two flank reads: corrected {ok} of {n}, not unique {amb}')
# how far the window for that decode reaches: smallest winding bound at which two candidates can collide
# two candidates d1 != d2 both accepted needs (d1 - d2) = t (mod M-1) and = -t (mod M+1) with |t| < bound
diffs = set((e1*idem[p1] - e2*idem[p2]) % M for (p1, e1) in faults + [(2, 0)] for (p2, e2) in faults + [(2, 0)] if (p1, e1) != (p2, e2))
worst = None
for d in diffs:
    for dd in (d, d - M):
        # K_lo shifts by -dd, K_up by +dd; a false accept needs K - dd = K' and K + dd = K' modulo the two flanks with small K, K'
        t1 = (-dd) % (M - 1); t2 = dd % (M + 1)
        for u in (t1, t1 - (M - 1)):
            for v in (t2, t2 - (M + 1)):
                if u == v:
                    worst = abs(u) if worst is None else min(worst, abs(u))
P('smallest shift at which two different single-lane corrections could both be accepted:', worst, '(None means no pair of candidates can ever agree on both flanks)')
# shell 36 census, separate loop
W = 35*36*37; seen = {}
for X in range(W): seen.setdefault((X % 35, X % 36, X % 37), []).append(X)
P('shell 36: window', W, 'distinct triples', len(seen), '; 36^2 mod 35 =', 36*36 % 35, ', 36^2 mod 37 =', 36*36 % 37, '; 36^2 - 1 =', 36*36 - 1, '= 35 x 37')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
