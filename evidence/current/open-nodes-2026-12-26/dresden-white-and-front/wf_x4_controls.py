"""wf_x4_controls.py -- WF-X4, first part: build the C program, control it against the earlier Python run, time dimension 1,000, extrapolate by the cube law, decide whether to run lift 3.
Usage: python3 -I wf_x4_controls.py out.json
Reads wf_x4_sigma_lifts.c and wf_f6_sigma_step.py beside it; writes the binary to /home/claude/agents/whiteFront/code/wf_x4_sigma_lifts (scratch, not a deliverable).
Exact integers only (Python integers; the C program has no floating-point types: audited below). Inverses by extended Euclid (pow(a, -1, m)).
Controls (written before the run, PREREG.md second pass): (i) C against the earlier Python at lifts 1 and 2 (c and the pivot S_B as full residues mod 37^3 on all 40 weights; Euler numbers and the Bernoulli route against exact tangent numbers);
(ii) the same weights at modulus 37^6, which forces the unsigned __int128 accumulation, must give the same residues mod 37^3; (iii) one cross-check at dimension 1,000 (w = 11,996, modulus 37^4) against the Python build;
(iv) the sigma route against the Bernoulli route inside the C program at every weight. Then the timing at dimension 1,000 and 2,000, and the cube-law estimate for 3,132 and 7,239."""
import importlib.util, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'wf_x4_sigma_lifts.c')
BIN = '/home/claude/agents/whiteFront/code/wf_x4_sigma_lifts'
t00 = time.time()
out = {}
P = 37

def run(cmd, **kw):
    return subprocess.run(['nice', '-n', '15'] + cmd, capture_output=True, text=True, **kw)

def parse(text):
    rows = []
    for ln in text.splitlines():
        if ln.startswith('RESULT '):
            rows.append({k: int(v) for k, v in (kv.split('=') for kv in ln.split()[1:])})
    return rows

# ---- 1. audit and build
src = open(SRC).read()
code = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
hits = re.findall(r'\b(?:float|double)\b|%[0-9.]*[feEgGaA]\b', code)
print(f'1. C source {os.path.basename(SRC)}: {len(src)} bytes, {src.count(chr(10))} lines; floating-point types or conversion specifiers in the code (comments removed): {len(hits)}')
cmd = ['gcc', '-O3', '-march=native', '-std=c11', '-Wall', '-Wextra', '-o', BIN, SRC]
r = run(cmd)
print('   build:', ' '.join(cmd), '| return code', r.returncode, '| compiler messages:', repr(r.stderr.strip()) if r.stderr.strip() else 'none')
assert r.returncode == 0 and not hits
out['build'] = dict(returncode=r.returncode, float_hits=len(hits))

# ---- 2. the earlier Python run as the control
spec = importlib.util.spec_from_file_location('wf_f6_sigma_step', os.path.join(HERE, 'wf_f6_sigma_step.py'))
f6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f6)
M3 = f6.M3
wl = [32 + 36 * K for K in range(37)] + [284 + 1332 * j for j in range(3)]
tau_a = f6.tau_table(260)
Aeul = f6.tangent_numbers(max(wl))
ref = {}
for w in wl:
    c, SB = f6.solve_c(w, M3, tau_a)
    u = pow(2, w) * (pow(2, w) - 1)
    T = Aeul[w - 1]
    ref[w] = dict(c=c, SB=SB, T=T % M3, vb=(-T * pow(u % M3, -1, M3)) % M3)
print(f'2. earlier Python run rebuilt on the 40 weights of lifts 1 and 2 (w = 32 + 36 K, K = 0..36, and 284 + 1332 j, j = 0..2), modulus 37^3 = {M3}, exact tangent numbers to index {max(wl) - 1}: {round(time.time() - t00, 1)} s')

# ---- 3. control (i): C at 37^3
r3 = run([BIN, '3'] + [str(w) for w in wl])
rows3 = {d['w']: d for d in parse(r3.stdout)}
ok_sb = all(rows3[w]['SB'] == ref[w]['SB'] for w in wl)
ok_c = all((ref[w]['c'] is None) == (rows3[w]['sbunit'] == 0) and (ref[w]['c'] is None or rows3[w]['c'] == ref[w]['c']) for w in wl)
ok_T = all(rows3[w]['T'] == ref[w]['T'] and rows3[w]['vbern'] == ref[w]['vb'] for w in wl)
readable = [w for w in wl if rows3[w]['sbunit']]
ok_eq = all(rows3[w]['equal'] == 1 for w in readable)
print(f'3. control (i), C at modulus 37^3 on the 40 weights (return code {r3.returncode}): pivot S_B equal as a full residue on 40 of 40: {ok_sb} | c equal on the {len(readable)} readable weights (pivot a unit mod 37) and unreadable at the same {40 - len(readable)}: {ok_c} | Euler number mod 37^3 and Bernoulli route -T/u equal to the exact values on 40 of 40: {ok_T} | sigma route equals Bernoulli route as full residues in C at every readable weight: {ok_eq} ({sum(rows3[w]["equal"] == 1 for w in readable)} of {len(readable)})')
print('   unreadable weights in C (pivot not a unit mod 37):', [w for w in wl if not rows3[w]['sbunit']])
# ---- 4. control (ii): modulus 37^6 forces the unsigned __int128 path
r6 = run([BIN, '6'] + [str(w) for w in wl])
rows6 = {d['w']: d for d in parse(r6.stdout)}
ok6 = all(rows6[w]['SB'] % M3 == rows3[w]['SB'] and rows6[w]['c'] % M3 == rows3[w]['c'] and rows6[w]['T'] % M3 == rows3[w]['T'] and rows6[w]['vsigma'] % M3 == rows3[w]['vsigma'] for w in readable)
eq6 = all(rows6[w]['equal'] == 1 for w in readable)
print(f'4. control (ii), the same weights at modulus 37^6 = {rows6[wl[0]]["mod"]} (unsigned __int128 accumulation, uint64 only up to {r6.stdout.split("up to")[1].split()[0]} terms): residues mod 37^3 equal those at 37^3 on {len(readable)} of {len(readable)} readable weights: {ok6} | sigma route equals Bernoulli route as full residues mod 37^6: {eq6}')
# ---- 5. control (iii): dimension 1000 and the next two dimensions against the Python build at modulus 37^4
ok1k, readable_k = True, 0
tau1000 = f6.tau_table(1003)
for kk in (1000, 1001, 1002):
    t1 = time.time()
    w1 = 12 * (kk - 1) + 8
    c_py, SB_py = f6.solve_c(w1, 37 ** 4, tau1000)
    tpy = round(time.time() - t1, 1)
    d1 = parse(run([BIN, '4', str(w1)]).stdout)[0]
    same_ = d1['SB'] == SB_py and ((c_py is None and d1['sbunit'] == 0) or (c_py is not None and d1['sbunit'] == 1 and d1['c'] == c_py and d1['equal'] == 1))
    ok1k &= same_
    readable_k += (c_py is not None)
    print(f'5. control (iii), w = {w1} (dimension {d1["k"]}) at modulus 37^4 = {d1["mod"]}: Python build (numpy int64 convolutions, {tpy} s): pivot S_B = {SB_py}, c = {c_py} | C: S_B = {d1["SB"]}, c = {d1["c"] if d1["sbunit"] else None}{" | sigma route equals Bernoulli route as full residues mod 37^4: " + str(d1["equal"] == 1) if d1["sbunit"] else " (pivot divisible by 37: not readable on lane 37 alone, in both)"} | agree: {same_}')
ok1k &= readable_k > 0
out['controls'] = dict(sb=ok_sb, c=ok_c, T=ok_T, eq=ok_eq, u128=ok6, eq6=eq6, k1000=ok1k)

# ---- 6. timing and the cube-law estimate
print('6. timing (integer milliseconds, C program, one process, nice 15):')
tim = {}
for kk in (1000, 2000):
    w = 12 * (kk - 1) + 8
    d = parse(run([BIN, '4', str(w)]).stdout)[0]
    tim[kk] = d
    print(f'   dimension {kk} (w = {w}): series {d["ms_series"]} ms + rows {d["ms_rows"]} ms + Euler triangle {d["ms_bern"]} ms = {d["ms_series"] + d["ms_rows"] + d["ms_bern"]} ms | sigma route equals Bernoulli route: {d["equal"]} (1 = equal, -1 = pivot not a unit) | pivot unit mod 37: {d["sbunit"] == 1}')
tot = lambda d: d['ms_series'] + d['ms_rows'] + d['ms_bern']
t1000 = tot(tim[1000])
print(f'   cube law from dimension 1000 ({t1000} ms): time(k) = {t1000} x (k / 1000)^3 ms; check at dimension 2000: estimate {t1000 * 8} ms, measured {tot(tim[2000])} ms')
est = {k: t1000 * k ** 3 // 1000 ** 3 for k in (3132, 7239)}
for k, v in est.items():
    print(f'   estimate at dimension {k}: {v} ms = {v // 1000} s = {v // 60000} min')
total_ms = sum(est.values())
LIMIT = 90 * 60 * 1000
run_it = total_ms <= LIMIT
print(f'   estimate for the two weights together: {total_ms} ms = {total_ms // 60000} min {total_ms % 60000 // 1000} s of one core; limit 90 min = {LIMIT} ms; decision: {"RUN w = 37,580 and 86,864 (job below)" if run_it else "DO NOT RUN, BLOCKED with this estimate"}')
out['timing'] = {str(k): v for k, v in tim.items()}
out['estimate_ms'] = est
out['decision_run'] = run_it
allok = all([ok_sb, ok_c, ok_T, ok_eq, ok6, eq6, ok1k])
print('   all controls pass:', allok)
print('total', round(time.time() - t00, 1), 's')
json.dump(out, open(sys.argv[1], 'w'), default=str)
