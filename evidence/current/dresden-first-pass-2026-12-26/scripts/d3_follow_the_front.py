"""Two short runs, exact integers.

A. The Venus pages of the Dresden Codex on the contract as it stands (Theory-of-the-One AGENTS.md, run as written):
   every written total is its own state, stepped on every tray by one map; the sign, the coefficient, the year position
   and the place in the 584 count are read by the fifth operator through the one declared sister 584; then the three
   long numbers of page 24 that standard readings give as 584 K - c, read as one K-read.
B. The lock on lane 37 followed out, lift after lift (the test this suggests for the Ramanujan work): at each lift the
   reading one digit up, the winding by one subtraction and one inverse on lane 37, and the check that the lock is one
   digit deeper there.
   Digit arithmetic: the low base-37 digits of each power are kept through the multiplication (the same digits the
   formed integer has).  At weights 284 and 37580 this is compared with the fully formed integers of the earlier run."""
import json, os, sys, time, types
from math import gcd

REPO = '/home/claude/skyelabz210/theory-of-the-one'
ct = types.ModuleType('cram_instance_contract')
exec(compile(open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8').read(), 'AGENTS.md', 'exec'), ct.__dict__)
out = {}

# ------------------------------------------------------------------ A. Venus pages
SIGNS = ['Imix', 'Ik', 'Akbal', 'Kan', 'Chicchan', 'Cimi', 'Manik', 'Lamat', 'Muluc', 'Oc', 'Chuen', 'Eb', 'Ben', 'Ix', 'Men', 'Cib', 'Caban', 'Etznab', 'Cauac', 'Ahau']
MONTHS = ['Pop', 'Uo', 'Zip', 'Zotz', 'Tzec', 'Xul', 'Yaxkin', 'Mol', 'Chen', 'Yax', 'Zac', 'Ceh', 'Mac', 'Kankin', 'Muan', 'Pax', 'Kayab', 'Cumku', 'Uayeb']
cfg = ct.Config(sisters=(34, 57, 115, 203, 341, 481, 584), extension=(17, 19))
print('A. setup: primary S6 = (2,3,5,7,11,13), M = 30030; extension (17, 19); sisters and the lanes they guard:',
      {a: sorted(ct._primes_of(gcd(ct.M, a))) for a in cfg.sisters}, '| declared dependent register: 73, on sister 584 (584 / 2 = 292 = 4 x 73)')
print('   readable by the fifth operator through one sister:', {b: cfg.covering(b) for b in (260, 365, 584, 2920, 18980, 37960)})
print('   controls:', json.dumps(ct.run_controls(cfg)))
BASE = 9 * 144000 + 9 * 7200 + 9 * 360 + 16 * 20 + 0            # 9.9.9.16.0, the written starting state of page 24
STEPS = [236, 90, 250, 8]
st0 = ct.State.ingest(cfg, BASE, 'F24 9.9.9.16.0', 0)
def read(st):
    t, y, v = st.transduce(260), st.transduce(365), st.transduce(584)
    # era day 0 is 4 Ahau 8 Cumku: coefficient (t + 3) mod 13 + 1 and sign (t + 19) mod 20 are read from the 260 reading alone
    coef, sign = (t + 3) % 13 + 1, SIGNS[(t + 19) % 20]
    yy = (y + 348) % 365
    return coef, sign, f'{yy % 20} {MONTHS[yy // 20]}', v
c0, s0, h0, v0 = read(st0)
print(f'   starting state 9.9.9.16.0 = {BASE}: read {c0} {s0}, {h0}; place in the 584 count {v0}; winding over 30030 derived at this read only: {st0.K_signed()}')
rows, st, tot = [], st0, 0
for page in range(5):
    for k, step in enumerate(STEPS):
        tot += step
        st = st.step_add(step, tot)                              # one map on every tray; nothing is carried between states but the trays
        coef, sign, haab, v = read(st)
        rows.append((46 + page, k + 1, step, tot, coef, sign, haab, (v - v0) % 584))
print('   page col step total | read: coefficient sign, year position, place in the 584 count from the start')
for r in rows:
    print('   F%d  %d   %3d  %4d  | %2d %-7s %-10s %3d' % r)
print('   totals read by eye in this copy on F47 to F50 (820 ... 2920): all 16 equal the stepped totals:',
      [r[3] for r in rows[4:]] == [820, 910, 1160, 1168, 1404, 1494, 1744, 1752, 1988, 2078, 2328, 2336, 2572, 2662, 2912, 2920])
grid_ok = True
for row13 in range(1, 14):                                       # the 13 rows: each a further 2920, on every tray
    stR = st0.step_add(2920 * row13, 10 ** 6 + row13)
    coef, sign, haab, v = read(stR)
    grid_ok &= sign == 'Ahau' and coef == (1 + 8 * row13 - 1) % 13 + 1 and v == v0
close = read(st0.step_add(37960, 10 ** 7))
print(f'   13 rows of 2920: the sign stays Ahau, the coefficient moves by 8 each row, the 584 place returns each row: {grid_ok}; after 37960: {close[0]} {close[1]}, {close[2]} (the starting reading again: {close[:3] == (c0, s0, h0)})')
# the three long numbers: 584 K - c with c = 4, 8, 12, each a whole number of 260
g = gcd(584, 260); inv = pow(584 // g % (260 // g), -1, 260 // g)
print(f'   584 K - c = 0 (mod 260): gcd(584, 260) = {g}, so c is a multiple of {g}; K = (c / {g}) x {inv} (mod {260 // g}), {inv} being the inverse of {584 // g} mod {260 // g}')
for name, val in (('4.12.8.0', 33280), ('9.11.7.0', 68900), ('1.5.14.4.0', 185120)):
    K = -(-val // 584); c = 584 * K - val
    print(f'   {name:>10} = {val} = 584 x {K} - {c} = 260 x {val // 260}: K mod 65 = {K % 65}; the K-read gives {(c // g) * inv % (260 // g)}')
out['venus_rows'] = rows

# ------------------------------------------------------------------ B. the lock on lane 37, followed out
P = 37
def inv37(a):
    a %= P; x0, x1, b = 1, 0, P
    while b:
        q = a // b; a, b = b, a - q * b; x0, x1 = x1, x0 - q * x1
    assert a == 1
    return x0 % P
def digits(x, n):
    d = []
    for _ in range(n):
        x, r = divmod(x, P); d.append(r)
    return d
def low_sum_digits(w, N, keep):
    """low `keep` base-37 digits of the sum of j^w over j below 37^N not divisible by 37"""
    mod = P ** keep
    tot = 0
    for j in range(1, P ** N):
        if j % P:
            tot += pow(j, w, mod)
    return digits(tot % mod, keep)
assert low_sum_digits(284, 2, 8) == [0, 0, 0, 0, 26, 15, 2, 11] and low_sum_digits(37580, 2, 8) == [0, 0, 0, 0, 0, 1, 6, 20]
print('B. low-digit arithmetic equals the fully formed integers of the earlier run at weights 284 and 37580: True')
def reading(w, t, N):
    """((B_w / w) / 37^t) on lane 37, and whether lane 37 reads 0 on every digit below t"""
    d = low_sum_digits(w, N, N + t + 1)
    assert all(x == 0 for x in d[:N])
    return d[N + t] * inv37(w % P) % P, all(x == 0 for x in d[N:N + t])
K = [7, 28]                                                      # read in the earlier run (all 37 candidates each)
w = 32 + 36 * (7 + 28 * 37)
shell = 36 * 37 * 37
front = [dict(lift=1, shell=36, winding=7, weight=284), dict(lift=2, shell=1332, winding=28, weight=37580)]
t0 = time.time()
for t in range(3, 8):
    N = (t + 2) // 2                                             # the sum below 37^N resolves B_w to 2N digits
    full = N <= 3
    cand = range(37) if full else (0, 1, 2)
    rd = {j: reading(w + shell * j, t, N) for j in cand}
    assert all(ok for _, ok in rd.values()), 'the lock is not t digits deep on this shell'
    d0, step = rd[0][0], (rd[1][0] - rd[0][0]) % P
    kread = (-d0) * inv37(step) % P
    linear = all((rd[j][0] - d0 - step * j) % P == 0 for j in rd)
    if full:
        zeros = [j for j in rd if rd[j][0] == 0]
        confirm = zeros == [kread]
        how = f'all 37 candidates read: 0 only at {zeros}'
    else:
        extra = {j: reading(w + shell * j, t, N)[0] for j in {kread, (kread + 1) % P, (kread - 1) % P} - set(rd)}
        allr = {**{j: v[0] for j, v in rd.items()}, **extra}
        confirm = allr[kread] == 0 and all(v != 0 for j, v in allr.items() if j != kread)
        linear &= all((v - d0 - step * j) % P == 0 for j, v in allr.items())
        how = f'read at j = {sorted(allr)}: 0 at {kread} only; the other candidates not read'
    K.append(kread); w += shell * kread
    front.append(dict(lift=t, shell=shell, reading_at_0=d0, step=step, winding=kread, weight=w, confirmed=confirm, moves_evenly=linear, how=how, sum_below=f'37^{N}'))
    print(f'   lift {t}: shell {shell:>13,} | reading at 0: {d0:>2} | every lap moves it by {step:>2} (evenly: {linear}) | K-read: -{d0} x {step}^-1 = {kread:>2} (mod 37) | {how} | weight {w:,} | {round(time.time() - t0, 1)} s', flush=True)
    shell *= 37
print('   winding digits, base 37, lift 1 upward:', K)
print('   weight at which lane 37 reads 0', len(K) + 1, 'digits deep on the numerator of B_w/w:', f'{w:,}', '= 32 + 36 x (' + ' + '.join(f'{k} x 37^{i}' if i else str(k) for i, k in enumerate(K)) + ')')
out.update(front=front, digits=K, weight=w)
json.dump(out, open(sys.argv[1], 'w'), default=str)
