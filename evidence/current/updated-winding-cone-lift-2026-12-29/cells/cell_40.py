# Cell 40 of the session notebook (notebook.ipynb in this folder).
# Independent audit of the flanked-shell construction: the two K-congruences, the composite-sister seating, the single-lane fault claim, and where that claim's scope ends
# Run run_0tntmse2jz3zhak119rq6sz2b1, admitted 2026-12-29 23:17:40 UTC, 20.2 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time, random
from math import gcd
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_flank_audit.txt')
out = []; kills = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: kills.append(name)
    return ok
def el(): return int(time.time() - t0)
M = 30030; LANES = [2, 3, 5, 7, 11, 13]
IDEM = {p: (M//p)*pow(M//p, -1, p) % M for p in LANES}
assert IDEM == {2: 15015, 3: 20020, 5: 6006, 7: 25740, 11: 16380, 13: 6930}
rng = random.Random(2026122917)

PRE = """PREREGISTERED (29 Dec 2026, 17:10). AUDIT of the flanked-shell construction (the claims of report section 24), by routes independent of the morning run: new code written from the equations, new seeds, full windows, other shells, computed blind sets.
Q1 two congruences. Shell M (any integer >= 2), multiple c >= 1, X = g + M K, 0 <= g < M. K = c (s_lo - g) mod (cM - 1) and K = c (g - s_up) mod (cM + 1). Reason: cM = 1 mod (cM - 1) and cM = -1 mod (cM + 1). Checks: every X of the full window for every shell 2..120 at c = 1, 2, 3; the Safe Basis shell at c = 1, 2, 8, 27, 36, 30030, 300,000 sources each over the full window, plus the edge rows at c = 1. Mutants (swapped sign; anchors cM -+ 2) must fail.
Q2 seating. Trays 5 (cM - 1) and 13 (cM + 1), c = 1, 2, 8, 27: gcd with M is 5 and 13; every true source passes the lane lock; the canon overlapping read with the inverse by extended Euclid equals the one-subtraction read and the judge, with every tray stepped together; a tray stepped alone by 1 is always refused; stepped alone by its lane it passes the lock and the two reads disagree; a foreign reading is refused by the lock in (p - 1)/p of cases.
Q3 fault claim. Inside the common window (K <= cM - 2) any wrong shell value makes the two reads disagree, and the true shell value is the only one of all M shell values on which they agree. Reason: agreement gives a number below M (cM - 1) equal to X modulo both flanks; the flanks are coprime because M is even, and their product exceeds the window. Checks: exhaustive at even shells 6, 10, 12, 30, 42, 66 (c = 1, 2) and 210 (c = 1); Safe Basis shell: all 35 single-lane faults on 6,000 sources at each of c = 1, 2, 8, 27 over the full common window (840,000 cases), each located and corrected, none non-unique; all 30,030 shell values scanned on 200 sources; 200,000 arbitrary wrong shell values detected.
Q3-odd (prediction, mine). At an odd shell the flanks share the factor 2 and the claim fails: wrong shell values exist on which the two reads agree. Exhaustive at shells 15, 21, 35, 105; sampled on the Safe Basis with lane 2 removed (15015).
Q4 scope (new). A wrong FLANK reading is always detected. The decoder that assumes the fault is in the shell then blames a shell lane for exactly the wrong readings that one single-lane candidate explains: at most 35 of the 30,028 wrong lower readings and 35 of the 30,030 wrong upper readings (bare seating). With the standard seven sisters seated (34, 57, 115, 203, 341, 481, 584) no wrong flank reading is blamed on the shell, and every single-unit fault among the six lanes and the two flank trays is located and corrected.
KILL: one inexact read; one mutant passing everywhere; one wrong shell value undetected or mislocated inside the window at an even shell; the Q4 arbiter test below 100 per cent."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---------------- Q1 ----------------
P('== Q1 the two congruences ==')
n_lo = n_up = bad_lo = bad_up = 0; mut_sw = mut_m2 = mut_p2 = 0; mut_n = 0
for Mm in range(2, 121):
    for c in (1, 2, 3):
        A1 = c*Mm - 1; A2 = c*Mm + 1; W1 = Mm*A1
        for X in range(Mm*A2):
            g = X % Mm; K = X // Mm
            n_up += 1; bad_up += ((c*(g - X % A2)) % A2 != K)
            if X < W1:
                n_lo += 1; bad_lo += ((c*(X % A1 - g)) % A1 != K)
                if A1 > 2:
                    mut_n += 1; mut_sw += ((c*(g - X % A1)) % A1 != K)
                    if c*Mm - 2 > 1: mut_m2 += ((c*(X % (c*Mm - 2) - g)) % (c*Mm - 2) != K % (c*Mm - 2))
                    mut_p2 += ((c*(g - X % (c*Mm + 2))) % (c*Mm + 2) != K % (c*Mm + 2))
P(f'every shell 2..120, c = 1, 2, 3, every X of the full window: lower read exact {n_lo - bad_lo} of {n_lo}; upper read exact {n_up - bad_up} of {n_up}  ({el()} s)')
want('Q1 small', bad_lo == 0 and bad_up == 0)
P(f'mutants on the same {mut_n} sources: swapped sign wrong on {mut_sw}; anchor cM - 2 wrong on {mut_m2}; anchor cM + 2 wrong on {mut_p2}')
want('Q1 mutants', min(mut_sw, mut_m2, mut_p2) > 0)
for c in (1, 2, 8, 27, 36, 30030):
    A1 = c*M - 1; A2 = c*M + 1; ok1 = ok2 = 0; n = 300000
    for _ in range(n):
        X = rng.randrange(M*A1); g = X % M; K = X // M
        ok1 += ((c*(X % A1 - g)) % A1 == K); ok2 += ((c*(g - X % A2)) % A2 == K)
    P(f'Safe Basis shell, multiple {c}: flanks {A1} and {A2}; window below {M*A1}; lower exact {ok1} of {n}; upper exact {ok2} of {n}')
    want(f'Q1 c={c}', ok1 == n and ok2 == n)
A1 = M - 1; A2 = M + 1; n = bad = 0
for K in (0, 1, M - 3, M - 2):
    for g in range(M):
        X = g + M*K; n += 1; bad += ((X % A1 - g) % A1 != K or (g - X % A2) % A2 != K)
for g in (0, 1, M - 1):
    for K in range(M - 1):
        X = g + M*K; n += 1; bad += ((X % A1 - g) % A1 != K or (g - X % A2) % A2 != K)
P(f'edge rows at c = 1 (all g at K = 0, 1, M-3, M-2; all K at g = 0, 1, M-1): both reads exact on {n - bad} of {n}  ({el()} s)')
want('Q1 edges', bad == 0); P()

# ---------------- Q2 ----------------
P('== Q2 the composite seating: 5 x lower flank, 13 x upper flank ==')
SIS = [(34, 2), (57, 3), (115, 5), (203, 7), (341, 11), (481, 13), (584, 2)]
for c in (1, 2, 8, 27):
    A1 = c*M - 1; A2 = c*M + 1; TL = 5*A1; TU = 13*A2
    invL = pow(M//5, -1, A1); invU = pow(M//13, -1, A2)
    insp = (invL == (5*c) % A1 and invU == (-13*c) % A2)
    n = 50000; gate = canon = sub = 0; r1 = r5 = dis5 = rf = df = ru = du = 0
    for _ in range(n):
        X = rng.randrange(M*A1 - 4000); g = X % M; tl = X % TL; tu = X % TU      # source loaded at its own offset
        for _s in range(3):                                                       # every tray stepped together
            st = rng.randrange(1, 1000); X += st; g = (g + st) % M; tl = (tl + st) % TL; tu = (tu + st) % TU
        K = X // M
        gate += (tl % 5 == g % 5 and tu % 13 == g % 13)
        canon += ((((tl - g)//5)*invL) % A1 == K and (((tu - g)//13)*invU) % A2 == K)
        sub += ((c*(tl - g)) % A1 == K and (c*(g - tu)) % A2 == K)
        r1 += ((tl + 1) % TL % 5 != g % 5)
        t5 = (tl + 5) % TL; r5 += (t5 % 5 != g % 5); dis5 += ((c*(t5 - g)) % A1 != (c*(g - tu)) % A2)
        f = rng.randrange(TL)
        if f != tl: rf += (f % 5 != g % 5); df += ((c*(f - g)) % A1 != (c*(g - tu)) % A2)
        f = rng.randrange(TU)
        if f != tu: ru += (f % 13 != g % 13); du += ((c*(tl - g)) % A1 != (c*(g - f)) % A2)
    P(f'multiple {c}: trays {TL} (gcd with M {gcd(M, TL)}) and {TU} (gcd {gcd(M, TU)}); inverses by inspection 5c and -13c equal extended Euclid: {insp}; lane lock passes {gate} of {n}; canon read exact {canon}; one-subtraction read exact {sub}')
    P(f'   lower tray stepped alone by 1: refused {r1}; by its lane 5: refused {r5}, the two reads disagree {dis5}; foreign lower reading: refused by the lock {rf} (4/5 of {n} = {4*n//5}), reads disagree {df}; foreign upper reading: refused {ru} (12/13 of {n} = {12*n//13}), reads disagree {du}')
    want(f'Q2 c={c}', gcd(M, TL) == 5 and gcd(M, TU) == 13 and insp and gate == n and canon == n and sub == n and r1 == n and r5 == 0 and dis5 == n)
cov = sorted({p for A, p in SIS} | {5, 13}); cov2 = sorted({q for A, p in SIS for q in LANES if gcd(M, A) % q == 0})
P(f'lanes hooked by the two lift trays alone: [5, 13]; by the standard seven sisters: {cov2}; together: {cov}  ({el()} s)'); P()

# ---------------- Q3 ----------------
P('== Q3 the fault claim ==')
for Mm in (6, 10, 12, 30, 42, 66, 210):
    for c in ((1, 2) if Mm < 210 else (1,)):
        A1 = c*Mm - 1; A2 = c*Mm + 1; srcs = und = nonu = 0
        for X in range(Mm*A1):
            g = X % Mm; slo = X % A1; sup = X % A2
            ag = [gc for gc in range(Mm) if (c*(slo - gc)) % A1 == (c*(gc - sup)) % A2]
            srcs += 1; nonu += (ag != [g]); und += len(ag) - (g in ag)
        P(f'even shell {Mm}, multiple {c}: {srcs} sources (the whole window) x {Mm - 1} wrong shell values = {srcs*(Mm - 1)} cases; undetected {und}; sources where the true value is not the only agreeing one: {nonu}')
        want(f'Q3 even {Mm},{c}', und == 0 and nonu == 0)
P(f'({el()} s)')
for Mm in (15, 21, 35, 105):
    A1 = Mm - 1; A2 = Mm + 1; srcs = und = 0; ds = set()
    for X in range(Mm*A1):
        g = X % Mm; slo = X % A1; sup = X % A2
        for gc in range(Mm):
            if gc != g and (slo - gc) % A1 == (gc - sup) % A2: und += 1; ds.add((gc - g) % Mm)
        srcs += 1
    P(f'odd shell {Mm}: {srcs*(Mm - 1)} cases; undetected {und}; the blind shifts (mod the shell): {sorted(ds)}; (M-1)/2 = {(Mm - 1)//2}, (M+1)/2 = {(Mm + 1)//2}')
    want(f'Q3 odd {Mm}', und > 0)
Mo = 15015; A1 = Mo - 1; A2 = Mo + 1; n = 100000; und_half = und_rand = 0
for _ in range(n):
    X = rng.randrange(Mo*A1); g = X % Mo; slo = X % A1; sup = X % A2
    for d in ((Mo - 1)//2, (Mo + 1)//2):
        gc = (g + d) % Mo; und_half += ((slo - gc) % A1 == (gc - sup) % A2)
    gc = (g + rng.randrange(1, Mo)) % Mo; und_rand += ((slo - gc) % A1 == (gc - sup) % A2)
P(f'Safe Basis with lane 2 removed (shell 15015, flanks 15014 and 15016, gcd {gcd(A1, A2)}): shifts 7507 and 7508 undetected on {und_half} of {2*n}; a random shift undetected on {und_rand} of {n}')
want('Q3 odd 15015', und_half > 0)
P(f'Safe Basis shell 30030: flanks 30029 and 30031, gcd {gcd(M - 1, M + 1)}  ({el()} s)')
FAULTS = [(p, d) for p in LANES for d in range(1, p)]; CANDS = [(0, 0, 0)] + [(p, d, d*IDEM[p] % M) for p, d in FAULTS]
assert len(FAULTS) == 35
tot = loc = nonu_t = 0
for c in (1, 2, 8, 27):
    A1 = c*M - 1; A2 = c*M + 1; n = 6000; located = nonu = cases = 0
    for _ in range(n):
        X = rng.randrange(M*A1); g = X % M; slo = X % A1; sup = X % A2
        for p, d in FAULTS:
            gf = (g + d*IDEM[p]) % M; hits = []
            for q, e, sh in CANDS:
                gc = (gf - sh) % M
                if (c*(slo - gc)) % A1 == (c*(gc - sup)) % A2: hits.append((q, e, gc))
            cases += 1
            if len(hits) == 1: located += (hits[0] == (p, d, g))
            else: nonu += 1
    P(f'multiple {c}: {n} sources over the full common window x 35 single-lane faults = {cases}; located and corrected {located}; not unique {nonu}  ({el()} s)')
    tot += cases; loc += located; nonu_t += nonu
P(f'all four multiples: located and corrected {loc} of {tot}; not unique {nonu_t}')
want('Q3 single-lane', loc == tot and nonu_t == 0)
A1 = M - 1; A2 = M + 1; okall = 0
for _ in range(200):
    X = rng.randrange(M*A1); g = X % M; slo = X % A1; sup = X % A2
    okall += ([gc for gc in range(M) if (slo - gc) % A1 == (gc - sup) % A2] == [g])
P(f'all 30,030 shell values scanned, c = 1: the true value is the only agreeing one on {okall} of 200 sources')
want('Q3 all candidates', okall == 200)
n = 200000; det = 0
for _ in range(n):
    X = rng.randrange(M*A1); g = X % M; gf = (g + rng.randrange(1, M)) % M
    det += ((X % A1 - gf) % A1 != (gf - X % A2) % A2)
P(f'arbitrary wrong shell value (any number of lanes), c = 1: the two reads disagree on {det} of {n}  ({el()} s)')
want('Q3 arbitrary', det == n); P()

# ---------------- Q4 ----------------
P('== Q4 where the claim stops: a wrong flank reading ==')
A1 = M - 1; A2 = M + 1; SH = [sh for q, e, sh in CANDS[1:]]
blo = bup = amb = 0; mn = 99; mx = 0; S = 300
for _ in range(S):
    X = rng.randrange(M*A1); g = X % M; slo = X % A1; sup = X % A2; lo = {}; up = {}
    for sh in SH:
        gc = (g - sh) % M; Kc = (gc - sup) % A2
        if Kc <= A1 - 1: lo[(gc + Kc) % A1] = lo.get((gc + Kc) % A1, 0) + 1
        Kc = (slo - gc) % A1; up[(gc - Kc) % A2] = up.get((gc - Kc) % A2, 0) + 1
    assert slo not in lo and sup not in up
    b1 = sum(1 for v in lo.values() if v == 1); b2 = sum(1 for v in up.values() if v == 1)
    amb += sum(1 for v in list(lo.values()) + list(up.values()) if v > 1)
    blo += b1; bup += b2; mn = min(mn, b1, b2); mx = max(mx, b1, b2)
P(f'bare seating, {S} sources: wrong lower readings blamed on a shell lane {blo} of {S*(A1 - 1)}; wrong upper readings blamed {bup} of {S*(A2 - 1)}; per source between {mn} and {mx}; two candidates explaining one reading: {amb}')
bf_det = bf_bl = bf_n = 0; st_bl = 0
for _ in range(3):
    X = rng.randrange(M*A1); g = X % M; slo = X % A1; sup = X % A2
    gcs = [g] + [(g - sh) % M for sh in SH]; ku = [(gc - sup) % A2 for gc in gcs]
    for s in range(A1):
        if s == slo: continue
        h = [i for i in range(36) if (s - gcs[i]) % A1 == ku[i]]
        bf_n += 1; bf_det += (0 not in h); bf_bl += (len(h) == 1 and h[0] != 0)
    st = {}
    for sh in SH:
        gc = (g - sh) % M; Kc = (gc - sup) % A2
        if Kc <= A1 - 1: st[(gc + Kc) % A1] = st.get((gc + Kc) % A1, 0) + 1
    st_bl += sum(1 for v in st.values() if v == 1)
P(f'brute force on 3 sources, every wrong lower reading: detected {bf_det} of {bf_n}; blamed on a shell lane {bf_bl}; the count by the short route {st_bl}: {want("Q4 brute", bf_det == bf_n and bf_bl == st_bl)}  ({el()} s)')
# composite seating, lower tray, brute force on one source
TL = 5*A1; TU = 13*A2; X = rng.randrange(M*A1); g = X % M; tl = X % TL; tu = X % TU
gcs = [g] + [(g - sh) % M for sh in SH]; ku = [(gc - tu % A2) % A2 for gc in gcs]
okc = [gc % 13 == tu % 13 for gc in gcs]; n = det = bl = refused = 0
for t in range(TL):
    if t == tl: continue
    n += 1; s = t % A1; l5 = t % 5
    h = [i for i in range(36) if okc[i] and gcs[i] % 5 == l5 and (s - gcs[i]) % A1 == ku[i]]
    det += (0 not in h); refused += (l5 != g % 5); bl += (len(h) == 1 and h[0] != 0)
P(f'composite seating, one source, every wrong value of the lower tray: detected {det} of {n}; refused at once by the lane-5 lock {refused}; blamed on a shell lane {bl}  ({el()} s)')
want('Q4 composite detect', det == n)
# standard seven sisters as arbiters: every single-unit fault among six lanes and two flank trays
SD = [(A, gcd(M, A), A//gcd(M, A), pow(M//gcd(M, A), -1, A//gcd(M, A))) for A, p in SIS]
GUARD = {p: [A for A, q in SIS if q == p] for p in LANES}
def diagnose(g, tl, tu, ss):
    broken = [p for p in LANES if any(ss[A] % p != g % p for A in GUARD[p])]
    if broken:
        if len(broken) != 1: return ('refuse', None)
        p = broken[0]; fix = []
        for r in range(p):
            if r == g % p: continue
            gc = (g + (r - g % p)*IDEM[p]) % M
            if (tl % A1 - gc) % A1 == (gc - tu % A2) % A2 and tl % 5 == gc % 5 and tu % 13 == gc % 13 and all(ss[A] % q == gc % q for A, q in SIS): fix.append(gc)
        return ('lane %d' % p, (fix[0], tl, tu)) if len(fix) == 1 else ('refuse', None)
    kl = (tl % A1 - g) % A1; kuu = (g - tu % A2) % A2
    if tl % 5 == g % 5 and tu % 13 == g % 13 and kl == kuu: return ('clean', (g, tl, tu))
    wl = all(kl % a == (((ss[A] - g)//d)*iv) % a for A, d, a, iv in SD); wu = all(kuu % a == (((ss[A] - g)//d)*iv) % a for A, d, a, iv in SD)
    if tl % 5 != g % 5 or (wu and not wl):
        if not wu: return ('refuse', None)
        return ('lower tray', (g, (g + M*kuu) % TL, tu))
    if tu % 13 != g % 13 or (wl and not wu):
        if not wl: return ('refuse', None)
        return ('upper tray', (g, tl, (g + M*kl) % TU))
    return ('refuse', None)
N = 20000; res = {}; kinds = ['clean'] + ['lane %d' % p for p in LANES] + ['lower tray', 'upper tray']
for k in kinds: res[k] = [0, 0]
for _ in range(N):
    X = rng.randrange(M*A1); g = X % M; tl = X % TL; tu = X % TU; ss = {A: X % A for A, p in SIS}; truth = (g, tl, tu)
    for k in kinds:
        gg, a, b = g, tl, tu
        if k.startswith('lane'):
            p = int(k.split()[1]); gg = (g + rng.randrange(1, p)*IDEM[p]) % M
        elif k == 'lower tray':
            a = rng.randrange(TL)
            while a == tl: a = rng.randrange(TL)
        elif k == 'upper tray':
            b = rng.randrange(TU)
            while b == tu: b = rng.randrange(TU)
        v, fixed = diagnose(gg, a, b, ss); res[k][1] += 1; res[k][0] += (v == k and fixed == truth)
P('standard seven sisters seated as arbiters, composite seating, c = 1; one unit wrong, located and corrected (right of tried): ' + '; '.join(f'{k}: {res[k][0]} of {res[k][1]}' for k in kinds))
want('Q4 arbiter', all(res[k][0] == res[k][1] for k in kinds))
P(f'note: the corrected flank tray is written from the shell and the winding read on the other flank (g + M K on that tray), a number-line read at the boundary')
P()
P(f'KILL conditions hit: {len(kills)} {kills}   ({el()} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
