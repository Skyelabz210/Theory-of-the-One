"""wf_x1_own_pairs.py -- WF-X1: the lock read on the lock tower's own pairs (shell 36 x 37^(s-1), anchor shell + 1).
Usage: python3 -I wf_x1_own_pairs.py out.json
Node as written in REPORT.md section 4 before this run: claim: the lock deepens when read on the lock tower's own pairs;
test: K-read at own pair s of the lock weights w_s..w_7 on the contract, compared with floor(w / shell) and the lock digits;
PASS: pair s reads digit s mod 37 at every weight that carries it; FAIL: any weight where it does not.
Exact integers only. Inverses inside the contract are pow(a, -1, m) (extended Euclid). K is derived at the read: one subtraction of two
transductions (tray shell, tray anchor), each through one covering sister; nothing is carried or stored.
The contract is loaded the way wf_t1_star_tower.py loads it (the repo's AGENTS.md run as written); the four negative controls run first.
Each lock weight w_t (t = 1..7, K digits 7, 28, 21, 30, 4, 17, 26 of the earlier run) is written as its own source (State.ingest)."""
import json, os, sys, time, types
from math import gcd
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

def b37(n):
    """base-37 digits of n >= 0, lowest first (the empty list for 0)"""
    d = []
    while n:
        d.append(n % 37)
        n //= 37
    return d

digits = [7, 28, 21, 30, 4, 17, 26]
Ks = [sum(d * 37 ** i for i, d in enumerate(digits[:t])) for t in range(1, 8)]
ws = [32 + 36 * K for K in Ks]
assert ws == [284, 37580, 1072544, 55777784, 325656968, 42764158652, 2444284077476]
shells = [36 * 37 ** (s - 1) for s in range(1, 8)]
anchors = [x + 1 for x in shells]
assert shells[1] == 1332 and anchors[1] == 1333

# ------------------------------------------------------------------ A. the own pairs
print("A. the lock tower's own pairs: shell_s = 36 x 37^(s-1), anchor_s = shell_s + 1, lift s = 1..7 (pair 2 is the star tower's pair (1332, 1333) of WF-T1)", flush=True)
for s in range(1, 8):
    sh, an = shells[s - 1], anchors[s - 1]
    print(f'   pair {s}: shell {sh:,} = {fs(sh)} | anchor {an:,} = {fs(an)} | v37(shell) = {vp(sh, 37)}, so the lock depth carried by the shell with lane 37 is {vp(sh, 37) + 1} | anchor mod 37 = {an % 37} | gcd(30030, anchor) = {gcd(M, an)}')
depth = [vp(sh, 37) + 1 for sh in shells]
print(f'   lock depth carried (v37(shell) + 1), pairs 1..7: {depth} (the lock lift s needs depth s)')

# ------------------------------------------------------------------ B. setup on the contract
core = (34, 57, 115, 203, 341, 481)
cfg = ct.Config(sisters=core + tuple(shells) + tuple(anchors), extension=(17, 19))
print('B. setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension lanes (17, 19); sisters (every sister tray takes an arbitrary modulus) and d = gcd(M, a), the lanes each guards:', flush=True)
for a in cfg.sisters:
    print(f'      sister {a:>16,}: d = {gcd(M, a)}, guards {sorted(ct._primes_of(gcd(M, a)))}')
print('   starting offset: none carried; each lock weight w_t = 32 + 36 K_t is written as its own source (State.ingest, source "lock weight w_t", event t)')
print('   declared dependent register: the winding floor(w / shell_s) of each lock weight over the own shell, read at own pair s by one subtraction of two transductions (tray shell_s and tray anchor_s), each through one covering sister (the covering sister of each target is printed); no pair is read through two sisters')
cover = {}
for s in range(1, 8):
    for b in (shells[s - 1], anchors[s - 1]):
        cover[b] = cfg.covering(b)
print('   covering sister of each target: ' + '; '.join(f'{b:,} <- {a:,}' for b, a in cover.items()))
ctl = ct.run_controls(cfg)
print('   controls (run before any data):', json.dumps(ctl), flush=True)
out['controls'] = ctl
states = [ct.State.ingest(cfg, w, f'lock weight w_{t}', t) for t, w in enumerate(ws, 1)]
print('   lock weights:', [f'{w:,}' for w in ws], '| lock digits (base 37, lift 1 upward):', digits)

# ------------------------------------------------------------------ C. the reads
print('C. K-read at own pair s of the lock weight w_t (t >= s: the weights that carry digit s): read r = (transduce(shell_s) - transduce(anchor_s)) mod anchor_s, against the number-line oracle floor(w_t / shell_s) mod anchor_s (verification only)', flush=True)
rows = []
for s in range(1, 8):
    P, A = shells[s - 1], anchors[s - 1]
    for t in range(s, 8):
        w = ws[t - 1]
        st = states[t - 1]
        r = (st.transduce(P) - st.transduce(A)) % A
        q = w // P
        rows.append(dict(s=s, t=t, w=w, quotient=q, read=r, oracle_ok=(r == q % A), wraps=q // A, read_mod_37=r % 37, digit=digits[s - 1],
                         equal_digit=(r % 37 == digits[s - 1]), quotient_mod_37=q % 37, quotient_in=(q < A), read_base37=b37(r), digits_s_to_t=digits[s - 1:t]))
print('   oracle: the K-read equals floor(w / shell) mod anchor at', sum(r['oracle_ok'] for r in rows), 'of', len(rows), 'reads')
print('   pair s | weight w_t | floor(w/shell) | wraps (floor // anchor) | K-read | K-read mod 37 | lock digit s | equal | floor mod 37 | K-read in base 37 (lowest first) | lock digits s..t')
for r in rows:
    print(f"      s={r['s']} t={r['t']} w={r['w']:>16,} | floor {r['quotient']:>14,} | wraps {r['wraps']:>3} | read {r['read']:>14,} | mod 37: {r['read_mod_37']:>2} | digit {r['digit']:>2} | {'equal' if r['equal_digit'] else 'NOT equal'} | floor mod 37: {r['quotient_mod_37']:>2} | base 37: {r['read_base37']} | digits {r['digits_s_to_t']}")
print('   floor(w_t / shell_s) mod 37 equals the lock digit s at', sum(r['quotient_mod_37'] == r['digit'] for r in rows), 'of', len(rows), 'reads (arithmetic identity: floor(w / (36 x 37^(s-1))) = floor(K / 37^(s-1)))')
tally = {}
for s in range(1, 8):
    v = [r for r in rows if r['s'] == s]
    tally[s] = (sum(r['equal_digit'] for r in v), len(v), sum(r['quotient_in'] for r in v))
    print(f"   pair {s}: K-read mod 37 equals the lock digit {s} at {tally[s][0]} of {tally[s][1]} weights that carry it; the quotient is below the anchor (read exact, no wrap) at {tally[s][2]} of {tally[s][1]}")
diag = [next(r for r in rows if r['s'] == s and r['t'] == s) for s in range(1, 8)]
print('   the first weight that carries digit s, read at pair s (t = s): reads', [r['read'] for r in diag], 'against the lock digits', digits, '->', all(r['read'] == digits[r['s'] - 1] for r in diag), f"({sum(r['read'] == digits[r['s'] - 1] for r in diag)} of 7)")
exact = [r for r in rows if r['quotient_in']]
print(f"   where the quotient is below the anchor the K-read is the whole quotient and its base-37 digits are the lock digits s..t: {sum(r['read_base37'] == r['digits_s_to_t'] for r in exact)} of {len(exact)} exact reads")
reach = {s: max(r['t'] for r in rows if r['s'] == s and r['quotient_in']) for s in range(1, 8)}
print('   largest t read exactly (quotient below the anchor) at each pair s = 1..7:', [reach[s] for s in range(1, 8)], '| pair 1 is read mod 37 itself (anchor 37), so every weight reads digit 1 through the wrap')
bad = [(r['s'], r['t']) for r in rows if not r['equal_digit']]
out['C'] = dict(rows=rows, tally={str(k): v for k, v in tally.items()}, reach=reach, bad=bad)

# ------------------------------------------------------------------ D. the pair where tray 1333 stopped the star tower
print('D. the pair (1332, 1333) = own pair 2 = the first pair where WF-T1 stopped (tray 1333 = 31 x 43 never reads 0): what the pair read returns, for every lock weight', flush=True)
P, A = 1332, 1333
for t in range(1, 8):
    st = states[t - 1]
    a, b = st.transduce(P), st.transduce(A)
    r = (a - b) % A
    q = ws[t - 1] // P
    print(f'      w_{t} = {ws[t - 1]:>16,}: w mod 1332 = {a:>5}, w mod 1333 = {b:>5} -> K-read {r:>5} | floor(w/1332) = {q:>14,} | wraps {q // A:>9,} | read mod 37 = {r % 37:>2} (lock digit 2 = 28)')
print('   anchor 1333 is below 37^2 = 1369: the pair holds the quotient exactly only while it has at most two base-37 digits (w_2 and w_3); from w_4 on the read is the quotient minus 1333 times the wrap count')
out['D'] = dict(pair=[P, A])

# ------------------------------------------------------------------ verdict as written
ok_all = all(r['equal_digit'] for r in rows)
print(f"WF-X1 as written before the run: pair s reads digit s mod 37 at every weight that carries it (28 reads): {ok_all} | reads that do not: {len(bad)} of {len(rows)} at (s, t) = {bad}")
print('   verdict:', 'PASS' if ok_all else 'FAIL', '| every miss is a read whose quotient reached the anchor (wrap):', all((not r['equal_digit']) <= (not r['quotient_in']) for r in rows) and all(r['equal_digit'] or r['wraps'] > 0 for r in rows))
out['verdict'] = dict(passed=ok_all, bad=bad)
print('total', round(time.time() - t00, 1), 's')
json.dump(out, open(sys.argv[1], 'w'), default=str)
