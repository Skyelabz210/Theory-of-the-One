# dp_unit_test_highm.py (latticeD8): the same checks with 7 to 13 residue cells (the sizes of the p = 7, 11, 13 tests), s <= 5: synthetic checks of dp_tail (integer enclosure) and exact_tail_enum against brute force with exact Fractions.
# Synthetic data only (T <= 200); no residue of any series is read here.  Integers only for sizes and counts; no floating point.
import sys, random, math
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L
rng = random.Random(20261228)

def brute_tail(T, s, Ns, x):
    cells = [N for N in Ns if N > 0]; m = len(cells); acc = {'tot': 0, 'hit': 0}
    def rec(i, rem, o, w):
        if i == m - 1:
            if rem <= cells[i]:
                o2 = o + [rem]; w2 = w * math.comb(cells[i], rem); acc['tot'] += w2
                if L.pearson(T, s, cells, o2) >= x: acc['hit'] += w2
            return
        for oi in range(0, min(cells[i], rem) + 1):
            rec(i + 1, rem - oi, o + [oi], w * math.comb(cells[i], oi))
    rec(0, s, [], 1)
    assert acc['tot'] == math.comb(T, s)
    return Fraction(acc['hit'], acc['tot'])

def rand_cells(T, p):
    mode = rng.choice(['uniform', 'skew', 'rare', 'equal'])
    if mode == 'equal':
        k = max(2, T // p); return [k] * p, mode
    if mode == 'uniform':
        cuts = sorted(rng.sample(range(1, T), p - 1)); return [b - a for a, b in zip([0] + cuts, cuts + [T])], mode
    if mode == 'skew':
        w = [rng.randint(1, 60) ** 3 for _ in range(p)]; tw = sum(w); parts = [T * wi // tw for wi in w]
        parts[parts.index(max(parts))] += T - sum(parts); return parts, mode
    parts = [rng.randint(0, 3) for _ in range(p - 1)]; parts.append(T - sum(parts)); return parts, mode

def rand_obs(T, s, Ns, kind):
    if kind == 'null':
        pos = rng.sample(range(T), s); edges = []; run = 0
        for N in Ns: edges.append((run, run + N)); run += N
        return [sum(1 for q in pos if a <= q < b) for a, b in edges]
    o = [0] * len(Ns); rem = s
    order = sorted(range(len(Ns)), key=lambda i: Ns[i])
    for i in order:
        take = min(Ns[i], rem); o[i] = take; rem -= take
    return o

CT = (30, 150, 600); ALPHAS = [Fraction(1, 2040), Fraction(1, 20), Fraction(1, 3)]
stat = {ct: dict(widths=[], viol=0, dec_bad=0, REACHES=0, NOT_REACHED=0, UNSETTLED=0, loss_max=0) for ct in CT}
cases = 0; enum_checked = 0; enum_bad = 0; shown = 0; modes = {}; U63 = 1 << 63
for it in range(260):
    p = rng.randint(7, 13); T = rng.randint(40, 200)
    Ns, mode = rand_cells(T, p); T = sum(Ns)
    nz = [N for N in Ns if N > 0]
    if len(nz) < 2 or T < 20: continue
    smax = 5
    s = rng.randint(1, min(max(nz), smax, T - 1))
    o = rand_obs(T, s, Ns, 'null' if ((rng.getrandbits(27) << 26) | rng.getrandbits(26)) < 6305039478318694 else 'extreme')   # the test is rng.random() < 0.7, written in integers
    x = L.pearson(T, s, Ns, o)
    if x == 0: continue
    exact = brute_tail(T, s, Ns, x); cases += 1; modes[mode] = modes.get(mode, 0) + 1
    if len(nz) <= 3:
        e2 = L.exact_tail_enum(T, s, Ns, o); enum_checked += 1
        if e2 != exact: enum_bad += 1; print('ENUM MISMATCH', T, s, Ns, o, e2, exact)
    for ct in CT:
        Lo, Up, D, C, mf, mc = L.dp_enclosure(T, s, Ns, x, ct)
        st = stat[ct]; st['widths'].append(Up - Lo)
        if not (Lo <= exact <= Up): st['viol'] += 1; print('VIOLATION', ct, T, s, Ns, o, 'exact', exact, 'L', Lo, 'U', Up)
        st['loss_max'] = max(st['loss_max'], U63 - mf, U63 - mc)
        for a in ALPHAS:
            d = L.decide(Lo, Up, a)
            if d == 'REACHES' and not (exact < a): st['dec_bad'] += 1
            if d == 'NOT_REACHED' and not (exact >= a): st['dec_bad'] += 1
            if a == ALPHAS[1]: st[d] += 1
        if ct == 150 and shown < 6:
            shown += 1
            print(f'example: T={T} s={s} cells={Ns} obs={o} X2={x} exact_tail={exact} ({L.dec(exact,6)}) D={D} C={C} L={L.dec(Lo,6)} U={L.dec(Up,6)}')
print(f'synthetic cases checked: {cases}  (cell-size modes {modes}); exact_tail_enum vs brute force: {enum_checked} checked, {enum_bad} mismatches')
for ct in CT:
    st = stat[ct]; w = sorted(st['widths'])
    print(f'ctarget={ct}: enclosure violations (exact outside [L,U]) = {st["viol"]}; wrong decisions at alpha 1/2040,1/20,1/3 = {st["dec_bad"]}; '
          f'median width = {L.dec(w[len(w)//2],6)}; max width = {L.dec(w[-1],6)}; decisions at alpha=1/20: REACHES {st["REACHES"]}, NOT_REACHED {st["NOT_REACHED"]}, UNSETTLED {st["UNSETTLED"]}; max total mass lost to rounding = {st["loss_max"]} units of 2^-63')
try:
    L.dp_enclosure(50, 40, [10, 10, 10, 10, 10], Fraction(1, 3), 30); print('guard test: NOT raised (unexpected)')
except RuntimeError as e:
    print('guard test (largest cell smaller than s): raised as designed ->', str(e).strip()[:80])
