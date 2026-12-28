"""ramB2_hkeys.py -- node H-keys (closing test): the harness files that register the tests must register every test key of the earlier run's
tray_test_results.csv that has integers past the first lift (152 keys).  ramB's copy of d1_paper18_part2.py now registers the two
'R18-0299 [f_22]' variants of the earlier run.  Pass: 152 of 152 keys found, and for the two added keys the judge's count of integers past
the first lift equals the earlier run's past_rung1.  Fail: any key missing.
Usage (from /home/claude/results/):  nice -n 10 python3 -I /home/claude/agents/ramB/src/ramB2_hkeys.py
Integers only; timings by time.perf_counter_ns in whole milliseconds."""
import os, sys, time, json, csv, collections, hashlib, difflib
exec(compile(open('/home/claude/agents/ramB/src/ramB2_common.py').read(), 'ramB2_common.py', 'exec'), globals())
T0 = time.perf_counter_ns()
LOGL = []


def log(s):
    LOGL.append(str(s))
    print(s, flush=True)


log('node H-keys closing test, started ' + utc_stamp())
EDITED = HARNESS + '/d1_paper18_part2.py'
ORIG = '/home/claude/agents/ramB/ramB2_prev/ramB2_orig_d1_paper18_part2.py'
he, ho = hashlib.sha256(open(EDITED, 'rb').read()).hexdigest(), hashlib.sha256(open(ORIG, 'rb').read()).hexdigest()
log('harness copy edited: %s  sha256 %s' % (EDITED, he))
log('unmodified file kept as %s  sha256 %s' % (ORIG, ho))
a = open(ORIG).read().split('\n')
b = open(EDITED).read().split('\n')
ud = list(difflib.unified_diff(a, b, lineterm='', n=0))
added = [ln[1:] for ln in ud if ln.startswith('+') and not ln.startswith('+++')]
removed = [ln[1:] for ln in ud if ln.startswith('-') and not ln.startswith('---')]
log('lines added to the file: %d; lines removed: %d' % (len(added), len(removed)))
os.makedirs('ramB', exist_ok=True)
open('ramB/ramB2_harness_added_lines_d1_paper18_part2.txt', 'w').write(
    '# lines added to ramB\'s copy of d1_paper18_part2.py (inside run_part2_squares, after the loop over s); the rest of the file is unchanged\n# unmodified sha256 %s\n# edited     sha256 %s\n' % (ho, he)
    + '\n'.join(added) + '\n')

G = load_harness()
N = 2000
B = G['Bench'](N, log)
setup_and_controls(G, B, log)
t1 = time.perf_counter_ns()
SIGT = G['sigma_tables'](N, 31)
G['SIGT'] = SIGT
B.zns = G['make_ns'](G['Z'], SIGT)
B.tns = G['make_ns'](G['T'], SIGT)
log('namespaces built %d ms' % ms_since(t1))
captured = []


def cap_run(ids, text, fn, kind='eq', lo=0, hi=None, note='', read=True):
    captured.append(dict(ids=ids, text=text, fn=fn, kind=kind, lo=lo, hi=hi, note=note, read=read))


B.run = cap_run
B.log = lambda s: None
t1 = time.perf_counter_ns()
REG = G['register_core'](B, B.zns, B.tns)
RW = G['register_wide'](B)
for fn in (REG['p30'], REG['p25'], REG['p28'], REG['p29'], REG['p26'], RW['p18'], RW['p21'],
           lambda: G['run_part1'](B), lambda: G['run_part2_E'](B), lambda: G['run_part2_psi'](B), lambda: G['run_part2_squares'](B), lambda: G['run_paper21'](B)):
    fn()
cap = {(c['ids'], c['text']): c for c in captured}
log('registered %d tests (%d distinct keys) in %d ms' % (len(captured), len(cap), ms_since(t1)))
old = list(csv.DictReader(open('tray_test_results.csv')))
sel = {(r['ids'], r['text']): r for r in old if int(r['past_rung1'] or 0) > 0}
log('keys of the earlier run with integers past the first lift: %d; their integers %d' % (len(sel), sum(int(r['past_rung1']) for r in sel.values())))
NEW_IDS = ('R18-0299 [f_22] as the web copy prints it', 'R18-0299 [f_22] with 1109416 and -944768, R18-0298 (147), R18-0282 (136), R18-0296 (145), R18-0278 (134)')
without = {k: v for k, v in cap.items() if k[0] not in NEW_IDS}
found_without = [k for k in sel if k in without]
found = [k for k in sel if k in cap]
missing = [k for k in sel if k not in cap]
log('lookup in the registry without the two added tests: %d of %d (missing %d)' % (len(found_without), len(sel), len(sel) - len(found_without)))
for k in sel:
    if k not in without:
        log('   missing before the edit: %s | %s' % (k[0][:70], k[1][:80]))
log('lookup in the registry of the edited copy: %d of %d (missing %d)' % (len(found), len(sel), len(missing)))
for k in missing:
    log('   NOT FOUND: %s | %s' % (k[0][:70], k[1][:80]))
# the two added tests against the earlier run's counts: the judge's integers past the first lift
P = G['M']
Pt = [P]
for _ in range(14):
    P = P * (P + 1)
    Pt.append(P)


def need(x):
    t = 0
    while not B.ct._inside(x // Pt[t], Pt[t]):
        t += 1
    return t


ok2 = True
for k in sel:
    if k[0] in NEW_IDS and k in cap:
        c = cap[k]
        zL, zR = c['fn'](B.zns)
        lo, hi = c['lo'], (N if c['hi'] is None else min(c['hi'], N))
        past = sum(1 for n in range(lo, hi) if zL.a[n] and need(zL.a[n]) >= 2)
        same = past == int(sel[k]['past_rung1'])
        ok2 = ok2 and same
        # the earlier run's verdict of the test: the printed pair fails (holds False), the corrected pair holds
        bad = sum(1 for n in range(lo, hi) if zL.a[n] != zR.a[n])
        log('   added test %s: integers past the first lift %d; earlier run %s; equal %s; judge: non-zero coefficients of left - right: %d (earlier run holds = %s, judge_mismatch %s)'
            % (k[0][:60], past, sel[k]['past_rung1'], same, bad, sel[k]['holds'], sel[k]['judge_mismatch']))
verdict = 'PASS' if (len(found) == len(sel) and ok2) else 'FAIL'
log('H-keys closing test: %d of %d keys found; counts of the two added tests equal the earlier run: %s  =>  %s' % (len(found), len(sel), ok2, verdict))
log('total %d ms; finished ' % ms_since(T0) + utc_stamp())
open('ramB/ramB2_hkeys_log.txt', 'w').write('\n'.join(LOGL) + '\n')
