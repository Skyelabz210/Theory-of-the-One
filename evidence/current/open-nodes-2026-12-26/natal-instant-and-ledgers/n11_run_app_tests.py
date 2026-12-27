#!/usr/bin/env python3
"""n11_run_app_tests.py -- node N11: run the app's own test suite (node test/run.js) on a scratch copy of the app.

Usage:  python3 -I n11_run_app_tests.py APP_DIR WORK_DIR PATCH_FILE OUT_DIR
  APP_DIR     the app repository (read only: it is copied, never modified; .git and node_modules are not copied)
  WORK_DIR    scratch folder for the copy and its node_modules (made new each run)
  PATCH_FILE  unified diff with a/ b/ prefixes from the repository root (patch -p1), the true-obliquity patch
  OUT_DIR     where the full logs and the fixture patch go

Four runs on the copy, each a plain `node test/run.js` after `npm install`:
  as_given       the app as it stands in APP_DIR (if the patch is already in it, this is the patched app)
  original       the same copy with the patch taken out again (patch -R), if the patch was in; else the patch is put in
  patched        the patch in, nothing else
  patched_fixed  the patch in, plus the one fixture line the patch makes stale (a degenerate-geometry test built from
                 the MEAN obliquity while the solver now uses the TRUE one): meanObliquityDeg -> trueObliquityDeg
Nothing here computes a result: it runs the tools and writes what they print.  Single process, nice 10.
"""
import sys, os, shutil, subprocess, time, difflib, re

APP, WORK, PATCH, OUT = sys.argv[1:5]
ENV = dict(os.environ, NO_COLOR='1', FORCE_COLOR='0', npm_config_update_notifier='false', npm_config_fund='false',
           npm_config_audit='false')
REG = 'project/test/present/calculation-regressions.test.js'


def run(cmd, cwd, timeout, tag, stdin=None):
    t0 = time.time()
    try:
        p = subprocess.run(['nice', '-n', '10'] + cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=ENV,
                           input=stdin)
        out, rc = p.stdout + (('\n[stderr]\n' + p.stderr) if p.stderr.strip() else ''), p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout.decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or '')) + f'\n[TIMEOUT after {timeout} s]'
        rc = 'timeout'
    dt = time.time() - t0
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, tag + '.log')
    with open(path, 'w') as f:
        f.write(f'$ {" ".join(cmd)}\n[cwd {cwd}]\n[exit {rc}]  [{dt:.1f} s]\n\n{out}')
    return rc, dt, out, path


def summary(title, rc, dt, out, path):
    lines = out.splitlines()
    print(f'--- {title}: exit {rc}, {dt:.1f} s, {len(lines)} lines (full log {path}) ---')
    keep = [l for l in lines if re.search(r'^\s*(FAIL|ok\s+no-float|ok\s+full|PASS|\s*failures:|.* :: )', l) or 'assertions' in l
            or l.startswith('  discovered')]
    for l in keep:
        print(l[:260] if not l.startswith('  discovered') else l[:60] + ' ...')
    fails = [l for l in lines if l.strip().startswith('FAIL ') and '/' in l and l.strip().split()[-1].count('/') == 1]
    return [l for l in lines if ' :: ' in l]


def tests(tag, title):
    r = run(['node', 'test/run.js'], proj, 2400, f'n11_tests_{tag}')
    return summary(title, *r)


def fixture_fix():
    path = os.path.join(WORK, REG)
    a = open(path).read()
    b = a.replace("import { gastDeg, meanObliquityDeg, ttFromUtc } from '../../tools/ephemeris/timescale.js';",
                  "import { gastDeg, trueObliquityDeg, ttFromUtc } from '../../tools/ephemeris/timescale.js';")
    b = b.replace("90 - meanObliquityDeg(jdTt)", "90 - trueObliquityDeg(jdTt)")
    assert a != b and 'meanObliquityDeg' not in b
    diff = ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), 'a/' + REG, 'b/' + REG, n=3))
    open(path, 'w').write(b)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'calculation_regressions_true_obliquity.patch'), 'w').write(diff)
    return diff


shutil.rmtree(WORK, ignore_errors=True)
shutil.copytree(APP, WORK, symlinks=True, ignore=shutil.ignore_patterns('.git', 'node_modules'))
proj = os.path.join(WORK, 'project')
print(f'copy of the app: {WORK} (from {APP}; .git and node_modules not copied)')
print('node', subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip(),
      '| npm', subprocess.run(['npm', '--version'], capture_output=True, text=True).stdout.strip())
summary('npm install', *run(['npm', 'install', '--no-audit', '--no-fund'], proj, 900, 'n11_npm_install'))
r = run(['npm', 'ls', '--depth=0'], proj, 120, 'n11_npm_ls')
print('\n'.join(r[2].splitlines()[:16]))

res = {}
res['as_given'] = tests('as_given', 'RUN 1 as_given: the app as it stands')
# is the patch already in the copy?  (patch -R succeeds in a dry run only when it is)
dry_r = run(['patch', '-p1', '-R', '--dry-run', '-i', PATCH], WORK, 120, 'n11_patch_reverse_dry_run')
patch_in = dry_r[0] == 0
print(f'the patch is already in the app as given: {patch_in}')
if patch_in:
    ap = run(['patch', '-p1', '-R', '-i', PATCH], WORK, 120, 'n11_patch_reverse')
    print('patch -R:', ap[2].strip().replace('\n', ' | '))
    res['original'] = tests('original', 'RUN 2 original: the patch taken out again (the app before it)')
    ap = run(['patch', '-p1', '-i', PATCH], WORK, 120, 'n11_patch_apply')
    print('patch applied again:', ap[2].strip().replace('\n', ' | '))
else:
    res['original'] = res['as_given']
    ap = run(['patch', '-p1', '-i', PATCH], WORK, 120, 'n11_patch_apply')
    print('patch applied:', ap[2].strip().replace('\n', ' | '))
res['patched'] = tests('patched', 'RUN 3 patched: the true-obliquity patch in, nothing else')
d = fixture_fix()
print('fixture fix written to calculation_regressions_true_obliquity.patch:')
print(d)
res['patched_fixed'] = tests('patched_fixed', 'RUN 4 patched_fixed: patch in, plus the fixture line made true-obliquity')
print('\nFAILING ASSERTIONS PER RUN')
for k, v in res.items():
    print(f'  {k:<14} {len(v)}: {v}')
