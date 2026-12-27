"""wf_t456_natal.py -- WF-T4 (axis pairs and mutant), WF-T5 (ladder), WF-T6 (one-page case) on the contract.
Usage: python3 -I wf_t456_natal.py hold/natal_inputs.json hold/wf_t456_natal_detail.json
Inputs and the detailed output are birth-derived and live under hold/ only; stdout prints chart-independent constants, booleans and counts only.
Exact integers only; the bodies are integer arcseconds admitted from an IEEE 754 baseline (labelled 'baseline (IEEE 754)' wherever they appear)."""
import json, os, sys, time, types
from math import gcd
REPO = '/home/claude/skyelabz210/theory-of-the-one'
ct = types.ModuleType('cram_instance_contract')
exec(compile(open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8').read(), 'AGENTS.md', 'exec'), ct.__dict__)
M, S6 = ct.M, ct.S6
inp = json.load(open(sys.argv[1]))
N = inp['N']
H, W = N // 2, N // 12
assert N == 1296000 and 2 * H == N and W == 108000
cfg = ct.Config(sisters=(34, 57, 115, 203, 341, 481, W, H, N), extension=(17, 19))
t00 = time.time()
print('setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension (17, 19); sisters and d = gcd(M, a), lanes guarded:', {a: (gcd(M, a), sorted(ct._primes_of(gcd(M, a)))) for a in cfg.sisters}, flush=True)
print(f'   ring: one turn N = {N} arcseconds (sister N), half circle H = {H} (sister H), sign width W = {W} (sister W); starting offset: none, every written cell is its own source (State.ingest); declared dependent register: the position on the ring, read by transduction through the sister N (the pair read = two such reads and one subtraction); K reads run: K_signed of a lanewise difference state (one subtraction on the star pair (M, M + 1))')
ctl = ct.run_controls(cfg)
print('   controls (before any data):', json.dumps(ctl), flush=True)

class Counter:
    reads = 0
def rd(st, b):
    Counter.reads += 1
    return st.transduce(b)

def ingest(x, label, ev):
    return ct.State.ingest(cfg, x % N if label != 'half' else x, label, ev)

TRAYS = list(S6 + cfg.extension)
def tuple_of(st):
    return tuple([st.lanes[p].val for p in TRAYS] + [st.sis[m].val for m in cfg.sisters])

def diff_state(a, b, label):
    R = ct.Reading
    mk = lambda ra, rb: R(ra.mod, rb.val - ra.val, label, 0)
    return ct.State(cfg, {p: mk(a.lanes[p], b.lanes[p]) for p in a.lanes}, mk(a.g, b.g), {m: mk(a.sis[m], b.sis[m]) for m in a.sis}, mk(a.adj, b.adj), mk(a.low, b.low), label, 0, ())

stH = ct.State.ingest(cfg, H, 'half circle', 0)
stmH = ct.State.ingest(cfg, -H, 'minus half circle', 0)
ref_plus, ref_minus = tuple_of(stH), tuple_of(stmH)
print('   reference tuple of the half circle H over the trays', TRAYS, 'then sisters', list(cfg.sisters), ':', ref_plus, '(chart-independent)')
print('   winding of +H and of -H over the star pair (one subtraction):', stH.K_signed(), stmH.K_signed(), '| H / M =', H // M, 'remainder', H % M, flush=True)

detail = {}
summary = {}
def pair_ring_ok(sa, sb):
    return (rd(sb, N) - rd(sa, N)) % N == H

def chart(name, cells):
    states = [ct.State.ingest(cfg, c, f'cusp {j + 1} ({name})', j + 1) for j, c in enumerate(cells)]
    det = dict(cells=cells)
    # ---- T4: pairs
    plus = minus = other = 0
    windings = {}
    ring_ok = 0
    half_same = 0
    wrap_minus1 = 0
    for i in range(6):
        a, b = states[i], states[i + 6]
        ds = diff_state(a, b, f'difference of cusps {i + 7} and {i + 1}')
        ds.admit()
        k, x = ds.K_signed(), ds.boundary_X()
        t = tuple_of(ds)
        if t == ref_plus:
            plus += 1
        elif t == ref_minus:
            minus += 1
        else:
            other += 1
        windings[k] = windings.get(k, 0) + 1
        r = (rd(b, N) - rd(a, N)) % N
        ring_ok += (r == H)
        half_same += (rd(a, H) == rd(b, H))
        wrap_minus1 += (x == -H)
        det[f'pair_{i + 1}_{i + 7}'] = dict(difference_X=x, winding=k, ring_difference=r)
    print(f'   [{name}] WF-T4 number-line difference read lanewise: tuple = +H at {plus} of 6 pairs, = -H at {minus}, other {other}; windings of the difference over the star pair {dict(sorted(windings.items()))}; ring read through sister N: difference = H at {ring_ok} of 6 pairs; same residue on the half-circle tray at {half_same} of 6 pairs; pairs where the difference crosses the ring origin (winding over N = -1): {wrap_minus1} of 6', flush=True)
    # ---- T4: mutants (+1 and -1 unit on each cusp)
    own_only = 0
    fails = []
    for sgn in (1, -1):
        for j in range(12):
            mst = list(states)
            mst[j] = ct.State.ingest(cfg, (cells[j] + sgn) % N, f'cusp {j + 1} mutant ({name})', 100 + j)
            bad = [i for i in range(6) if not pair_ring_ok(mst[i], mst[i + 6])]
            fails.append((sgn, j + 1, bad))
            own_only += (bad == [j % 6])
    print(f'   [{name}] WF-T4 mutants: {own_only} of 24 one-unit moves (+1 and -1 on each of the 12 cusps) fail exactly their own pair and no other; mutants caught by some pair: {sum(1 for _, _, b in fails if b)} of 24', flush=True)
    det['mutants'] = fails
    # ---- T5: ladder with the tray reads counted
    base_reads = Counter.reads
    direct = [rd(s, N) for s in states]                                  # 12 direct reads
    r_direct = Counter.reads - base_reads
    Counter.reads = 0
    pair_level = [rd(states[i], N) for i in range(6)]                    # 6 reads: the six axes
    derived = pair_level + [(c + H) % N for c in pair_level]             # opposite cusps derived by adding H
    pair_reads = Counter.reads
    Counter.reads = 0
    c1, c4 = rd(states[0], N), rd(states[3], N)                          # 2 reads: cusps 1 and 4
    A1 = (c4 - c1) % N
    A2 = (H - A1) % N
    arcs_derived = [A1, A2, A1, A2]
    quad_reads = Counter.reads
    arcs_direct = [(direct[3] - direct[0]) % N, (direct[6] - direct[3]) % N, (direct[9] - direct[6]) % N, (direct[0] - direct[9]) % N]
    circle_closes = sum(arcs_direct) % N == 0 and sum(arcs_derived) % N == 0
    same_cusps = sum(1 for x, y in zip(derived, direct) if x == y)
    same_arcs = sum(1 for x, y in zip(arcs_derived, arcs_direct) if x == y)
    print(f'   [{name}] WF-T5 ladder: tray reads by level: cusps direct {r_direct}; cusp pairs {pair_reads} (cusps 1 to 6 read on sister N, cusps 7 to 12 derived by +H); quadrant arcs {quad_reads} (cusps 1 and 4 read, arcs 1 to 4 derived); derived equal direct: cusps {same_cusps} of 12, arcs {same_arcs} of 4; the four arcs close the circle (sum = N): {circle_closes}', flush=True)
    det['ladder'] = dict(arcs=arcs_derived, derived_cusps=derived)
    Counter.reads = 0
    summary[name] = dict(plus=plus, minus=minus, other=other, windings=windings, ring_ok=ring_ok, half_same=half_same, wrap=wrap_minus1, own_only=own_only, caught=sum(1 for _, _, b in fails if b), r_direct=r_direct, pair_reads=pair_reads, quad_reads=quad_reads, same_cusps=same_cusps, same_arcs=same_arcs, circle=circle_closes)
    detail[name] = det
    return states

st_pl = chart('Placidus', inp['placidus'])
st_rg = chart('Regiomontanus', inp['regiomontanus'])

# ---- T6: bodies (one-page units) -- values from an IEEE 754 baseline, integer arcseconds
bodies = inp['bodies_arcsec_baseline_IEEE754']
Counter.reads = 0
ok = 0
places = {}
for k, (nm, v) in enumerate(bodies.items()):
    st = ct.State.ingest(cfg, v, f'{nm} (baseline (IEEE 754))', 200 + k)
    t = rd(st, N)
    sign, deg, minute = t // W, (t % W) // 3600, (t % 3600) // 60
    jud = (v // W, (v % W) // 3600, (v % 3600) // 60)
    ok += ((sign, deg, minute) == jud)
    places[nm] = (sign, deg, minute)
body_reads = Counter.reads
pair_reads_bodies = 0                                                   # no pair exists for a body: nothing to read
print(f'WF-T6 bodies (baseline (IEEE 754) places admitted as integer arcseconds): {len(bodies)} bodies, each its own source; place (sign, degree, minute) read by one transduction through sister N each ({body_reads} tray reads, {pair_reads_bodies} pair reads); equal to the integer judge at {ok} of {len(bodies)}', flush=True)
body_mut = 0
for k, (nm, v) in enumerate(bodies.items()):
    st = ct.State.ingest(cfg, (v + 1) % N, f'{nm} mutant (baseline (IEEE 754))', 300 + k)
    body_mut += 0                                                       # a pair read needs a partner state; a body has none
cusp_caught = sum(summary[n]['caught'] for n in summary)
print(f'   mutants: cusp moves caught by the pair read: {cusp_caught} of 48 (24 in each system); body moves (10 bodies, +1 unit) caught by a pair read: {body_mut} of {len(bodies)} (no pair exists for a body)', flush=True)
detail['bodies_baseline_IEEE754_places'] = places
# ---- verdicts as written in PREREG.md
t4 = {n: (s['plus'] == 6 and s['ring_ok'] == 6 and len(s['windings']) == 1 and s['own_only'] == 24) for n, s in summary.items()}
t4_ring = {n: (s['ring_ok'] == 6 and s['half_same'] == 6 and s['own_only'] == 24) for n, s in summary.items()}
t5 = {n: (s['pair_reads'] == 6 and s['quad_reads'] == 2 and s['same_cusps'] == 12 and s['same_arcs'] == 4 and s['circle'] and s['caught'] == 24) for n, s in summary.items()}
t6 = (ok == len(bodies) and pair_reads_bodies == 0 and body_mut == 0 and cusp_caught == 48)
print('WF-T4 as written (six number-line tuples all equal to +H, one winding, own-pair mutants):', t4, '| on the ring (difference read through sister N = H at 6 of 6, same residue on the half-circle tray, own-pair mutants):', t4_ring)
print('WF-T5 as written (6 pair reads, 2 quadrant reads, derived = direct 12 of 12 and 4 of 4, circle closes, mutants caught):', t5)
print('WF-T6 as written (10 of 10 places with no pair read; 48 of 48 cusp mutants caught, 0 of 10 body mutants):', t6)
print('total', round(time.time() - t00, 1), 's')
json.dump(dict(detail=detail, summary={n: {k: (dict(v) if isinstance(v, dict) else v) for k, v in s.items()} for n, s in summary.items()}, controls=ctl), open(sys.argv[2], 'w'), default=str)
