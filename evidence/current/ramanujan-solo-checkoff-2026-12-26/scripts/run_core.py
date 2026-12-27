"""Driver: controls first, then the papers named in WHICH. Run inside the compute kernel with exec()."""
import json, time, sys, os
W = '/home/claude/ram/work'
exec(open(f'{W}/cram_ramanujan.py').read())
exec(open(f'{W}/tests_core.py').read())
N = int(os.environ.get('RAM_N', '2000'))
LOG = []
def log(s):
    LOG.append(s); print(s, flush=True)
t0 = time.time()
B = Bench(N, log)
SIGT = sigma_tables(N, 31)
B.zns = make_ns(Z, SIGT)
B.tns = make_ns(T, SIGT)
log(f'N = {N} addresses (0..{N-1}); trays = {len(TRAYS)}: lanes {S6}, extension {EXT}, shell {M}, sisters {SIS}, star {ADJ}, {LOW}, lifted {RUNG1}')
log(f'setup {time.time()-t0:.1f} s')
rep = B.controls()
log('contract controls (mandatory, before any data): ' + json.dumps(rep))
REG = register_core(B, B.zns, B.tns)
