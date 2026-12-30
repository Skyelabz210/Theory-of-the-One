# Cell 25 of the session notebook (notebook.ipynb in this folder).
# Run the proof canon's two exact check scripts once (sanity anchor before citing the adjacent-anchor read)
# Run run_cr6kvfk76nc9r5v1s9h5107bqg, admitted 2026-12-29 14:41:18 UTC, 9.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import subprocess, sys, os, hashlib
base = '/root/.claude/skills/synced/ACCOUNT-ID-REMOVED/cram-canon'
neutral = os.path.join(os.environ.get('CS_WORKDIR', os.getcwd()), '.cache', 'canon_run_empty'); os.makedirs(neutral, exist_ok=True)
for s in ('scripts/exact_checks.py', 'scripts/canon_checks.py'):
    p = os.path.join(base, s)
    print(s, 'present:', os.path.exists(p), 'sha256', hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.exists(p) else '')
    r = subprocess.run([sys.executable, '-I', p], capture_output=True, text=True, timeout=300, cwd=neutral)
    print('exit', r.returncode); print(r.stdout[-2600:]); print(r.stderr[-600:])
