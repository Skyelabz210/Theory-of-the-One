"""wf_t1_star_tower.py -- WF-T1 (node F3 of follow_the_front_report.md and test 1 of white_gradient_follow_out.md):
does the lock on lane 37 deepen pair by pair along the star tower from (36, 37), whose anchors are 37, 1333, 1,775,557, ... ?
Usage: python3 -I wf_t1_star_tower.py out.json
Exact integers only. Inverses by pow(a, -1, m) (extended Euclid), no Fermat inverse. K derived at the read (one subtraction of two transductions).
The contract is loaded the way n1_natal_on_contract.py loads it (the repo's AGENTS.md run as written), the four negative controls run first.
Sections: A the tower's numbers; B the pair reads on the contract; C the source on tray 1333; D the lock atlas sources on lanes 31 and 43 (with known locks as positive controls)."""
import json, os, sys, time, types
from math import gcd, lcm
REPO = '/home/claude/skyelabz210/theory-of-the-one'
ct = types.ModuleType('cram_instance_contract')
exec(compile(open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8').read(), 'AGENTS.md', 'exec'), ct.__dict__)
M = ct.M
out = {}
t00 = time.time()

def vp(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v

def factor(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def fs(n):
    return ' x '.join(f'{p}' if e == 1 else f'{p}^{e}' for p, e in sorted(factor(n).items()))

# ------------------------------------------------------------------ A. the tower's numbers
print('A. star tower from (36, 37): P_(t+1) = P_t x A_t, A_t = P_t + 1; beside the lock tower\'s own pairs (shell 36 x 37^(s-1), anchor shell + 1) at lift s', flush=True)
tower, (P, A) = [], (36, 37)
for t in range(4):
    tower.append((P, A))
    P, A = P * A, P * A + 1
rows_a = []
for t, (P, A) in enumerate(tower):
    print(f'   pair {t}: P_{t} = {P:,} = {fs(P)} | A_{t} = {A:,} = {fs(A)} | v37(P) = {vp(P, 37)}, v37(A) = {vp(A, 37)} | A mod 37 = {A % 37} | gcd(30030, A) = {gcd(M, A)}')
    rows_a.append(dict(t=t, P=P, A=A, A_factors=factor(A), v37_P=vp(P, 37), v37_A=vp(A, 37)))
R_star = [max(vp(x, 37) for pr in tower[:t + 1] for x in pr) for t in range(len(tower))]
depth_star = [vp(P, 37) + 1 for P, _ in tower]
lock_pairs = [(36 * 37 ** (s - 1), 36 * 37 ** (s - 1) + 1) for s in range(1, 8)]
R_lock = [max(vp(x, 37) for pr in lock_pairs[:s] for x in pr) for s in range(1, 8)]
depth_lock = [vp(P, 37) + 1 for P, _ in lock_pairs]
print(f'   37-part of the modulus resolved by pairs 0..t (exponent of 37 in the lcm of every P_i and A_i, i <= t), star tower, t = 0..3: {R_star}')
print(f'   the same for the lock tower\'s own pairs, lift s = 1..7: {R_lock}')
print(f'   lock depth the shell carries together with lane 37 (v37(P) + 1), star tower t = 0..3: {depth_star}; lock tower lift s = 1..7: {depth_lock}', flush=True)
for s, (P, A) in enumerate(lock_pairs[:5], 1):
    print(f'   lock tower lift {s}: shell {P:,} anchor {A:,} = {fs(A)}')
out['A'] = dict(tower=rows_a, R_star=R_star, R_lock=R_lock, depth_star=depth_star, depth_lock=depth_lock)

# ------------------------------------------------------------------ B. the pair reads on the contract
digits = [7, 28, 21, 30, 4, 17, 26]
Ks = [sum(d * 37 ** i for i, d in enumerate(digits[:s])) for s in range(1, 8)]
ws = [32 + 36 * K for K in Ks]
assert ws == [284, 37580, 1072544, 55777784, 325656968, 42764158652, 2444284077476]
core = (34, 57, 115, 203, 341, 481)
tray = [36, 1332, 1333] + [x for pr in tower[2:] for x in pr]
cfg = ct.Config(sisters=core + tuple(tray), extension=(17, 19))
print('B. setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension lanes (17, 19); sisters (every sister tray takes an arbitrary modulus) and d = gcd(M, a), the lanes each guards:', flush=True)
for a in cfg.sisters:
    print(f'      sister {a:>16,}: d = {gcd(M, a)}, guards {sorted(ct._primes_of(gcd(M, a)))}')
print('   starting offset: none carried; each lock weight w_s = 32 + 36 K_s (K_s from the digits 7, 28, 21, 30, 4, 17, 26 of the earlier run) is written as its own source (State.ingest, source "lock weight w_s", event s)')
print('   declared dependent register: the winding floor(w / P_t) of each lock weight over the tower shell P_t, read at pair t by one subtraction of two transductions (tray P_t and tray A_t), each through one covering sister; no pair is read through two sisters')
ctl = ct.run_controls(cfg)
print('   controls (run before any data):', json.dumps(ctl), flush=True)
out['controls'] = ctl
print('   lock weights:', [f'{w:,}' for w in ws])
rd_ok = 0
rows_b = []
for s, w in enumerate(ws, 1):
    st = ct.State.ingest(cfg, w, f'lock weight w_{s}', s)
    for t, (P, A) in enumerate(tower):
        r = (st.transduce(P) - st.transduce(A)) % A
        orc = (w // P) % A
        okk = r == orc
        rd_ok += okk
        dig = (Ks[s - 1] // 37 ** t) % 37 if s >= t + 1 else None
        rows_b.append(dict(s=s, t=t, w=w, floor=w // P, read=r, equals_floor_mod_A=okk, read_mod_37=r % 37, lock_digit=dig, inside=(w // P) < A // 2))
print(f'   K-read at pair t (transduce(P_t) - transduce(A_t)) mod A_t equals floor(w / P_t) mod A_t (number-line oracle, verification only): {rd_ok} of {len(rows_b)}')
print('   w_s | pair t: floor(w/P_t) -> K-read (mod A_t) | K-read mod 37 | lock digit t+1 of K_s (shown when s >= t+1) | equal')
tally = {}
for t in range(4):
    for r in rows_b:
        if r['t'] == t:
            eq = None if r['lock_digit'] is None else (r['read_mod_37'] == r['lock_digit'])
            if eq is not None:
                tally.setdefault(t, []).append(eq)
            print(f"      s={r['s']} w={r['w']:>16,} pair {t}: floor {r['floor']:>14,} -> read {r['read']:>14,} | mod 37: {r['read_mod_37']:>2} | lock digit {t + 1}: {r['lock_digit'] if r['lock_digit'] is not None else '-':>2} | {'equal' if eq else ('not equal' if eq is False else '-')}")
for t in range(4):
    v = tally.get(t, [])
    print(f'   pair {t}: K-read mod 37 equals the lock digit {t + 1} at {sum(v)} of {len(v)} weights that carry that digit')
out['B'] = dict(rows=rows_b, tally={str(t): [sum(v), len(v)] for t, v in tally.items()})
shells = [36 * 37 ** (s - 1) for s in range(1, 8)]
print('   lock shell at lift s against the star shells P_t:', [f'lift {s}: {sh:,}' for s, sh in enumerate(shells, 1)], '| star shells:', [f'{P:,}' for P, _ in tower])
print('   largest star shell not above the lock shell, and shell / P_t:', [(f'lift {s}', max(t for t, (P, _) in enumerate(tower) if P <= sh), sh // max(P for P, _ in tower if P <= sh), sh % max(P for P, _ in tower if P <= sh)) for s, sh in enumerate(shells, 1)], flush=True)

# ------------------------------------------------------------------ C. the source on tray 1333
def tangent_numbers(wmax):
    A, row = [1], [1]
    for _ in range(wmax):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
        A.append(row[-1])
    return A
WMAX = 420
Tn = tangent_numbers(WMAX)
def breading(w, l):
    """(B_w / w) on lane l: None at a pole, 0 when l divides the numerator, else the residue; B_w/w = (-1)^(w/2 - 1) T_(w/2) / (2^w (2^w - 1)), T_(w/2) = Tn[w - 1]"""
    T, u = Tn[w - 1], 2 ** w * (2 ** w - 1)
    vT, vU = vp(T, l), vp(u, l)
    v = vT - vU
    if v < 0:
        return None
    if v > 0:
        return 0
    sign = -1 if w % 4 == 0 else 1
    return (sign * (T // l ** vT) * pow(u // l ** vU, -1, l)) % l
print('C. the source on tray 1333 = 31 x 43: numerators of B_w / w, even w = 2..420, read mod 31 and mod 43', flush=True)
ws_even = list(range(2, WMAX + 1, 2))
rC = {}
for l in (31, 43):
    rd = {w: breading(w, l) for w in ws_even}
    poles = [w for w, v in rd.items() if v is None]
    zeros = [w for w, v in rd.items() if v == 0]
    assert all(w % (l - 1) == 0 for w in poles) and all(w % (l - 1) == 0 for w in ws_even if w % (l - 1) == 0 and rd[w] is None)
    per = next(p for p in range(2, 2 * l, 2) if all(rd[w] == rd[w + p] for w in ws_even if w + p <= WMAX and rd[w] is not None and rd[w + p] is not None))
    sh = 1332 % (l - 1)
    same = sum(1 for w in ws_even if w + sh <= WMAX and rd[w] is not None and rd[w + sh] is not None and rd[w] == rd[w + sh])
    tot = sum(1 for w in ws_even if w + sh <= WMAX and rd[w] is not None and rd[w + sh] is not None)
    print(f'   lane {l}: readings at {len(ws_even) - len(poles)} weights, poles at {len(poles)} weights (all multiples of {l - 1}: True), readings equal to 0: {len(zeros)}; smallest even period in w seen: {per}; a shift by 1332 acts as a shift by {sh} on lane {l}: reading unchanged at {same} of {tot} weights')
    rC[l] = dict(poles=len(poles), zeros=len(zeros), period=per, shift=sh, same=same, of=tot)
joint = [w for w in ws_even if (breading(w, 31) == 0) or (breading(w, 43) == 0)]
print(f'   tray 1333: weights at which either prime reads 0: {len(joint)}; joint period lcm(30, 42) = {lcm(30, 42)}; the lock weights modulo 210:', [w % 210 for w in ws], flush=True)
out['C'] = dict(lanes={str(k): v for k, v in rC.items()}, joint_zero_weights=len(joint))

# ------------------------------------------------------------------ D. the lock atlas sources on lanes 31 and 43
N = 2000
def partitions(n):
    p = [1] + [0] * (n - 1)
    for m in range(1, n):
        s, k = 0, 1
        while True:
            g1, g2 = k * (3 * k - 1) // 2, k * (3 * k + 1) // 2
            if g1 > m:
                break
            sg = 1 if k % 2 else -1
            s += sg * p[m - g1]
            if g2 <= m:
                s += sg * p[m - g2]
            k += 1
        p[m] = s
    return p
def tau_values(n):
    sig1 = [0] * (n + 1)
    for d in range(1, n + 1):
        for m in range(d, n + 1, d):
            sig1[m] += d
    a = [1]
    for m in range(1, n):
        s = sum(sig1[k] * a[m - k] for k in range(1, m + 1))
        assert (-24 * s) % m == 0
        a.append(-24 * s // m)
    return [0] + a                       # tau(n) = a[n - 1]
seqs = {'p(n)': (partitions(N), 0), 'tau(n)': (tau_values(N), 1)}
def forced(seq, start, l, min_live=20):
    cls = []
    for r in range(l):
        addr = [n for n in range(start, N) if n % l == r]
        if all(seq[n] % l == 0 for n in addr) and sum(1 for n in addr if seq[n] != 0) >= min_live:
            cls.append(r)
    return cls
print(f'D. the lock atlas sources on the lanes of tray 1333 (and the known locks as positive controls); addresses n = {{start}}..{N - 1}; a class of addresses is forced when the lane reads 0 at every address of it (at least 20 non-zero integers)', flush=True)
known = {('p(n)', 5): [4], ('p(n)', 7): [5], ('p(n)', 11): [6], ('tau(n)', 5): [0], ('tau(n)', 23): [5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22]}
okc = []
rD = {}
for (name, l), want in known.items():
    seq, st0 = seqs[name]
    got = forced(seq, st0, l)
    okc.append(got == want)
    print(f'   control {name} on lane {l}: forced classes {got} (the known locks: {want}) -> {got == want}')
for name in seqs:
    for l in (31, 43):
        seq, st0 = seqs[name]
        got = forced(seq, st0, l)
        rD[f'{name}@{l}'] = got
        print(f'   {name} on lane {l}: forced classes {got}')
print('   positive controls all found:', all(okc))
fac2 = factor(tower[2][1])
print(f'   the anchor A_2 = {tower[2][1]:,} = {fs(tower[2][1])}; A_3 = {tower[3][1]:,} = {fs(tower[3][1])}; primes of A_2, A_3 above the window {N}: can carry a class of addresses only when the window holds 20 addresses of a class, i.e. below {N // 20}', flush=True)
for pr in sorted(set(factor(tower[2][1])) | set(factor(tower[3][1]))):
    if pr < N // 20:
        for name in seqs:
            seq, st0 = seqs[name]
            print(f'   {name} on lane {pr}: forced classes {forced(seq, st0, pr)}')
out['D'] = dict(forced=rD, controls_found=all(okc))

# ------------------------------------------------------------------ verdict as written in PREREG.md
grow = [R_star[0] > 0] + [R_star[t] > R_star[t - 1] for t in range(1, 3)]
zero_on_tray = len(joint) > 0
print('WF-T1 as written before the run: (1) the resolved 37-part grows at pair t = 0, 1, 2:', grow, '| (2) the source reads 0 on tray 1333 at some class:', zero_on_tray)
first_stop = next((t for t in range(1, 4) if R_star[t] == R_star[t - 1]), None)
print('   verdict:', 'PASS' if all(grow) and zero_on_tray else 'FAIL', '| first pair where the resolved 37-part stops growing:', first_stop, tower[first_stop] if first_stop is not None else None, '| lock depth carried by pair t (v37(P_t) + 1):', depth_star, 'against the lock lift s needing depth s')
out['verdict'] = dict(grow=grow, zero_on_tray_1333=zero_on_tray, first_stop=first_stop)
print('total', round(time.time() - t00, 1), 's')
json.dump(out, open(sys.argv[1], 'w'), default=str)
