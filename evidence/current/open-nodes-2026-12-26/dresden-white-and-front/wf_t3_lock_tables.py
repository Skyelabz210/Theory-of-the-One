"""wf_t3_lock_tables.py -- WF-T3: what sits at the lock?  (test 3 of white_gradient_follow_out.md)
Sources p(n) (lock lanes 5, 7, 11) and tau(n) (lock lanes 5, 7, 23), every value written as its own source on the contract (State.ingest), readings = lanes and sisters of that state.
States are split by the reading on the lock lane (0 / not 0); tables of what every other lane and sister reads at the 0-states and at the other states;
D = sum over tables and residues r of (c1(r) n0 - c0(r) n1)^2 in exact integers; 10,000 relabelings (which states are the 0-states, same sizes) from random.Random(20261226 + index of the pair).
Usage: python3 -I wf_t3_lock_tables.py out.json   (numpy int64 used as an exact integer array; no floats anywhere)"""
import json, os, random, sys, time, types
from math import gcd
import numpy as np
REPO = '/home/claude/skyelabz210/theory-of-the-one'
ct = types.ModuleType('cram_instance_contract')
exec(compile(open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8').read(), 'AGENTS.md', 'exec'), ct.__dict__)
M = ct.M
N, NREL = 2000, 10000
LANES = (2, 3, 5, 7, 11, 13, 17, 19)
SIST = (34, 57, 115, 203, 341, 481, 23)
cfg = ct.Config(sisters=SIST, extension=(17, 19))
t00 = time.time()
print('setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension lanes (17, 19); sisters and d = gcd(M, a), lanes guarded:', {a: (gcd(M, a), sorted(ct._primes_of(gcd(M, a)))) for a in cfg.sisters}, flush=True)
print('   starting offset: none; every written value is its own source (State.ingest, source "p(n)" or "tau(n)", event n); declared dependent register: none (no K read and no transduction run here: every reading is a lane or a sister reading of the state itself)')
ctl = ct.run_controls(cfg)
print('   controls (before any data):', json.dumps(ctl), flush=True)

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
    return [0] + a

def forced(seq, start, l, min_live=20):
    cls = []
    for r in range(l):
        addr = [n for n in range(start, N) if n % l == r]
        if all(seq[n] % l == 0 for n in addr) and sum(1 for n in addr if seq[n] != 0) >= min_live:
            cls.append(r)
    return cls

def ingest_all(name, seq, start):
    lanes = {p: [] for p in LANES}
    sis = {a: [] for a in SIST}
    for n in range(start, N):
        st = ct.State.ingest(cfg, seq[n], f'{name}({n})', n)
        for p in LANES:
            lanes[p].append(st.lanes[p].val)
        for a in SIST:
            sis[a].append(st.sis[a].val)
    return {p: np.array(v, dtype=np.int64) for p, v in lanes.items()}, {a: np.array(v, dtype=np.int64) for a, v in sis.items()}

def tables(lock, lanes, sis, literal):
    tabs = []
    for p in LANES:
        if p != lock:
            tabs.append((f'lane {p}', p, lanes[p]))
    for a in SIST:
        if a == lock:
            continue
        if literal:
            tabs.append((f'sister {a} (full)', a, sis[a]))
            continue
        a2 = a // lock if a % lock == 0 else a
        if a2 == 1 or a2 in LANES or a2 in [m for _, m, _ in tabs]:
            continue
        tabs.append((f'sister {a}' + (f' mod {a2}' if a2 != a else ''), a2, sis[a] % a2))
    return tabs

def D_tables(tabs, totals, idx0, n0, n1):
    out = []
    for (lab, m, arr), tot in zip(tabs, totals):
        c0 = np.bincount(arr[idx0], minlength=m).astype(np.int64)
        c1 = tot - c0
        out.append(int(np.sum((c1 * n0 - c0 * n1) ** 2)))
    return out

def run_split(tabs, nst, idx_real, seed):
    totals = [np.bincount(arr, minlength=m).astype(np.int64) for _, m, arr in tabs]
    n0 = len(idx_real)
    n1 = nst - n0
    real = D_tables(tabs, totals, idx_real, n0, n1)
    rng = random.Random(seed)
    per = [[] for _ in tabs]
    tot = []
    for _ in range(NREL):
        idx = np.array(rng.sample(range(nst), n0), dtype=np.int64)
        d = D_tables(tabs, totals, idx, n0, n1)
        for k, v in enumerate(d):
            per[k].append(v)
        tot.append(sum(d))
    Dreal = sum(real)
    reach = sum(1 for v in tot if v >= Dreal)
    per_reach = [sum(1 for v in per[k] if v >= real[k]) for k in range(len(tabs))]
    return dict(n0=n0, n1=n1, D_real=Dreal, relabelings_reaching=reach, max_relabeled=max(tot), written_on=reach == 0,
                per_table=[(tabs[k][0], real[k], per_reach[k]) for k in range(len(tabs))])

res = {}
pairs = [('p(n)', 5), ('p(n)', 7), ('p(n)', 11), ('tau(n)', 5), ('tau(n)', 7), ('tau(n)', 23)]
data = {}
for name, seq, start in (('p(n)', partitions(N), 0), ('tau(n)', tau_values(N), 1)):
    lanes, sis = ingest_all(name, seq, start)
    data[name] = (seq, start, lanes, sis)
    print(f'{name}: {N - start} values ingested, each as its own source, {round(time.time() - t00, 1)} s', flush=True)
for idx, (name, lock) in enumerate(pairs):
    seq, start, lanes, sis = data[name]
    nst = N - start
    lockread = lanes[lock] if lock in lanes else sis[lock]
    idx_real = np.nonzero(lockread == 0)[0].astype(np.int64)
    cls = forced(seq, start, lock)
    in_class = np.array([(n % lock) in cls for n in range(start, N)])
    idx_class = np.nonzero(in_class)[0].astype(np.int64)
    t1 = time.time()
    tabs = tables(lock, lanes, sis, literal=False)
    r_read = run_split(tabs, nst, idx_real, 20261226 + idx)
    r_lit = run_split(tables(lock, lanes, sis, literal=True), nst, idx_real, 20261226 + idx)
    r_cls = run_split(tabs, nst, idx_class, 20261226 + 100 + idx)
    print(f'--- {name}, lock lane {lock}: states {nst}; lane reads 0 at {r_read["n0"]} (forced class of addresses {cls} holds {len(idx_class)}); tables: {[t[0] for t in tabs]}', flush=True)
    for tag, r in (('split by the reading on the lock lane', r_read), ('literal tables (full sister readings; carry the lock prime)', r_lit), ('split by the forced class of addresses', r_cls)):
        print(f'   {tag}: D = {r["D_real"]:,}; relabelings reaching D: {r["relabelings_reaching"]} of {NREL}; largest relabeled D = {r["max_relabeled"]:,}; verdict: {"written on" if r["written_on"] else "clear ground"}', flush=True)
    print('      lane by lane, split by reading (D, relabelings reaching that table\'s D):', '; '.join(f'{lab}: {d:,}, {k}' for lab, d, k in r_read['per_table']))
    print('      literal tables lane by lane:', '; '.join(f'{lab}: {d:,}, {k}' for lab, d, k in r_lit['per_table']), f'| {round(time.time() - t1, 1)} s', flush=True)
    res[f'{name}@{lock}'] = dict(classes=cls, reading=r_read, literal=r_lit, forced_class=r_cls)
verd = {k: ('written on' if v['reading']['written_on'] else 'clear ground') for k, v in res.items()}
print('WF-T3 verdicts (split by reading, tables without the trivial part):', verd)
print('total', round(time.time() - t00, 1), 's')
json.dump(dict(controls=ctl, results=res, verdicts=verd), open(sys.argv[1], 'w'), default=str)
