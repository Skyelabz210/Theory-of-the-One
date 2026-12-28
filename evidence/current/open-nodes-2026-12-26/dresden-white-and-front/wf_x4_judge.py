"""wf_x4_judge.py -- WF-X4, second part: read the log of the C job (w = 37,580 and 86,864, modulus 37^4) and apply the pass and fail written before the run.
Usage: python3 -I wf_x4_judge.py out.json      (reads wf_x4_sigma_lifts_log.txt, wf_x4_controls.json and wf_f1_lifts67.json beside it)
Exact integers only; inverses by pow(a, -1, m) (extended Euclid).
Pass and fail as written (REPORT.md section 4 and PREREG.md, second pass): PASS: at both weights the pivot S_B is a unit mod 37, the sigma route and the Bernoulli route agree as full residues mod 37^4,
the step between the readings at 37,580 and 86,864 is 21 mod 37, and the winding from the two readings alone is 21. FAIL: any difference or another step. A weight whose pivot is not a unit mod 37 is
listed 'not readable on lane 37 alone' (not a fail).
Beside the verdict: the third route (the readings of WF-F1 at lift 3, candidates j = 0 and 1, from sums of j^w), the lock depth read from the sigma residue, the time against the estimate."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = 37
M4 = P ** 4
rows = []
for ln in open(os.path.join(HERE, 'wf_x4_sigma_lifts_log.txt')):
    if ln.startswith('RESULT '):
        rows.append({k: int(v) for k, v in (kv.split('=') for kv in ln.split()[1:])})
assert [r['w'] for r in rows] == [37580, 86864] and all(r['mod'] == M4 for r in rows)
ctl = json.load(open(os.path.join(HERE, 'wf_x4_controls.json')))
f1 = json.load(open(os.path.join(HERE, 'wf_f1_lifts67.json')))
lift3 = next(d for d in f1['front'] if d['lift'] == 3)
print(f'C job: weights {[r["w"] for r in rows]}, dimensions {[r["k"] for r in rows]}, modulus 37^4 = {M4}')
print(f'controls of part 1 (C against Python at lifts 1 and 2, the 37^6 path, dimension 1000 to 1002, sigma = Bernoulli in C): {ctl["controls"]}')
read_s, read_b = [], []
for r in rows:
    v, vb = r['vsigma'], r['vbern']
    deep = v % P ** 3 == 0 and vb % P ** 3 == 0
    rs = (v // P ** 3) % P if v % P ** 3 == 0 else None
    rb = (vb // P ** 3) % P if vb % P ** 3 == 0 else None
    read_s.append(rs)
    read_b.append(rb)
    print(f'   w = {r["w"]:>6} (k = {r["k"]}): pivot S_B = {r["SB"]} (mod 37: {r["SB"] % P}, unit: {r["sbunit"] == 1}) | c = {r["c"]} | -2c mod 37^4 = {v} = {v // P ** 3} x 37^3 + {v % P ** 3} | Bernoulli route (Euler number {r["T"]} mod 37^4, u = {r["u"]}): B_w/w mod 37^4 = {vb} | full residues equal: {v == vb} | 37^3 divides both: {deep} | reading ((B_w/w)/37^3) mod 37: sigma {rs}, Bernoulli {rb}')
print(f'   third route, WF-F1 (wf_f1_lifts67.json, lift 3, shell {lift3["shell"]}, candidates j = 0, 1 at w = 37,580 + {lift3["shell"]} j): readings {lift3["readings"][:2]} | equal to the sigma readings: {lift3["readings"][:2] == read_s}')
ok_unit = all(r['sbunit'] == 1 for r in rows)
ok_eq = all(r['vsigma'] == r['vbern'] for r in rows)
step = (read_s[1] - read_s[0]) % P if None not in read_s else None
wind = (-read_s[0]) * pow(step, -1, P) % P if step else None
print(f'   step between the readings at 37,580 and 86,864: ({read_s[1]} - {read_s[0]}) mod 37 = {step} | winding from the two readings alone: -{read_s[0]} x {step}^-1 = {wind} (mod 37) | lock digit 3 of the earlier run: {f1["digits"][2]}')
passed = ok_unit and ok_eq and step == 21 and wind == 21
print(f'WF-X4 as written before the run: pivots units {ok_unit} | sigma route = Bernoulli route as full residues mod 37^4 {ok_eq} | step 21 {step == 21} | winding 21 {wind == 21}  ->  verdict: {"PASS" if passed else "FAIL"}')
est = ctl['estimate_ms']
meas = {r['k']: r['ms_series'] + r['ms_rows'] + r['ms_bern'] for r in rows}
print(f'time: measured {meas} ms (series + rows + Euler triangle) against the cube-law estimate {est} ms from dimension 1000 ({ctl["timing"]["1000"]["ms_series"] + ctl["timing"]["1000"]["ms_rows"] + ctl["timing"]["1000"]["ms_bern"]} ms); the pair together took {sum(meas.values())} ms of one core')
json.dump(dict(readings_sigma=read_s, readings_bernoulli=read_b, step=step, winding=wind, passed=passed, measured_ms={str(k): v for k, v in meas.items()}), open(sys.argv[1], 'w'))
