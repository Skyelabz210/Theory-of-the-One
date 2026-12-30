# Cell 55 of the session notebook (notebook.ipynb in this folder).
# Spot check of the files being committed: rerun four of the extracted cell files in an empty folder and compare their logs with the committed logs
# Run run_ra7z7nstxccpt8an7ytxj96h05, admitted 2026-12-30 02:06:03 UTC, 4.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, io, re, hashlib, tempfile, contextlib, time
WD0 = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD0, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_spot_check_of_committed_cells.txt')
REC = '/home/claude/theory-of-the-one/evidence/current/updated-winding-cone-lift-2026-12-29'
out = []
def P(s=''):
    s = str(s); print(s); out.append(s)
def norm(t):
    t = re.sub(r'\(\d+ s\)', '(N s)', t); t = re.sub(r'^seed \d+$', 'seed N', t, flags=re.M)
    return t.split('\nADDENDUM')[0].rstrip('\n')
P('SPOT CHECK (29 Dec 2026, night). Four cell files, as extracted into the record folder, are run again in an empty folder; the log each writes is compared with the log in the record folder. Timings and the printed random seed are set aside; nothing else is.')
jobs = [(47, 'log_arrow_entropy.txt'), (48, 'log_original_definitions.txt'), (51, 'log_star_torus_points.txt'), (52, 'log_falling_clock.txt')]
cwd0 = os.getcwd(); env0 = os.environ.get('CS_WORKDIR'); same = 0
for n, logname in jobs:
    src = open(os.path.join(REC, 'cells', f'cell_{n:02d}.py'), encoding='utf-8').read()
    tmp = tempfile.mkdtemp(prefix='spot_'); os.environ['CS_WORKDIR'] = tmp; os.chdir(tmp); t0 = time.time(); err = None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, f'cell_{n:02d}.py', 'exec'), {'__name__': '__main__'})
    except BaseException as e:
        err = type(e).__name__ + ': ' + str(e)
    finally:
        os.chdir(cwd0)
    new = open(os.path.join(tmp, '.cache', logname), encoding='utf-8').read() if os.path.exists(os.path.join(tmp, '.cache', logname)) else ''
    old = open(os.path.join(REC, 'logs', logname), encoding='utf-8').read()
    eq = (norm(new) == norm(old)) and err is None; same += eq
    P(f'cell {n} -> {logname}: ran {"clean" if err is None else err}; rerun log {len(new)} characters, record log {len(old)}; identical after setting timings and seed aside: {eq}; sha256 of the compared text {hashlib.sha256(norm(new).encode()).hexdigest()[:16]} / {hashlib.sha256(norm(old).encode()).hexdigest()[:16]}   ({time.time() - t0:.1f} s)')
if env0 is None: os.environ.pop('CS_WORKDIR', None)
else: os.environ['CS_WORKDIR'] = env0
P(f'identical: {same} of {len(jobs)}')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
