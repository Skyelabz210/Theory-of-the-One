# d8_n3.py (latticeD8): node D8-N3, primes 17 and 19 (extension lanes): series regenerated modulo 323 = 17 x 19 by gen17, 34 tests, threshold 1/680.
import sys, subprocess, time, hashlib
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
OUT = '/home/claude/agents/latticeD8/ser17_323_1400000.bin'; t0 = time.time()
r = subprocess.run(['nice', '-n', '10', '/home/claude/agents/latticeD8/gen17', '323', '1400000', OUT, '30000'], capture_output=True, text=True)
print(r.stdout); print('gen17 modulus 323: rc', r.returncode, 'seconds', round(time.time() - t0, 1), flush=True)
if r.stderr: print('STDERR', r.stderr[:500])
h = hashlib.sha256(open(OUT, 'rb').read()).hexdigest(); print('sha256 ser17_323_1400000.bin =', h)
mm = np.memmap(OUT, dtype=np.uint32, mode='r', shape=(19, R.NMAX + 1))
lift = np.load('/home/claude/agents/latticeD8/lift_rows_int64.npy', mmap_mode='r')
diff = 0
for i in range(19): diff += int(np.count_nonzero(np.asarray(mm[i]).astype(np.int64) != (np.asarray(lift[i]) % 323)))
print('rows modulo 323 versus the exact lifted integers reduced modulo 323: differing entries', diff, 'of', 19 * (R.NMAX + 1), flush=True)
assert diff == 0
stars = R.star_positions(1, 483); alpha = Fraction(1, 680)
recs = ND.run_node('N3', mm, None, stars, [17, 19], alpha)
dec = [r_['decision'] for r_ in recs]
print(f'\nN3: REACHES {dec.count("REACHES")}, NOT_REACHED {dec.count("NOT_REACHED")}, UNSETTLED {dec.count("UNSETTLED")} of {len(dec)}; threshold 1/680')
print('REACHES:', [(r_['series'], r_['prime']) for r_ in recs if r_['decision'] == 'REACHES'])
print('N3 status (pass: some test REACHES; fail: none):', 'PASS' if 'REACHES' in dec else ('BLOCKED' if 'UNSETTLED' in dec else 'FAIL'))
ND.write_csv(recs, '/home/claude/results/latticeD8/D8_N3_primes17_19_34_tests.csv')
print('total', round(time.time() - t0), 's')
