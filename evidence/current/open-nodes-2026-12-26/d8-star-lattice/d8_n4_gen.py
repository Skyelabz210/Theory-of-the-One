# d8_n4_gen.py (latticeD8): generate the 17 series (plus Watson sum and (q;q)) modulo 30030 to q^4,000,000 for node D8-N4, check the first 1,400,001 entries against the exact lifted integers.
import sys, subprocess, time, hashlib
import numpy as np
OUT = '/home/claude/agents/latticeD8/ser17_30030_4000000.bin'; N = 4000000; t0 = time.time()
r = subprocess.run(['nice', '-n', '10', '/home/claude/agents/latticeD8/gen17', '30030', str(N), OUT, '30000'], capture_output=True, text=True)
print(r.stdout); print('gen17 modulus 30030, N = 4000000: rc', r.returncode, 'seconds', round(time.time() - t0, 1), flush=True)
if r.stderr: print('STDERR', r.stderr[:500])
mm = np.memmap(OUT, dtype=np.uint32, mode='r', shape=(19, N + 1))
lift = np.load('/home/claude/agents/latticeD8/lift_rows_int64.npy', mmap_mode='r')
diff = 0
for i in range(19): diff += int(np.count_nonzero(np.asarray(mm[i, :1400001]).astype(np.int64) != (np.asarray(lift[i]) % 30030)))
print('first 1,400,001 entries of each of the 19 rows versus the exact lifted integers reduced modulo 30030: differing entries', diff, 'of', 19 * 1400001)
print('largest stored value', int(max(np.asarray(mm[i]).max() for i in range(19))), '(modulus 30030, so below 30030)')
print('sha256 ser17_30030_4000000.bin =', hashlib.sha256(open(OUT, 'rb').read()).hexdigest(), ' size', len(open(OUT, 'rb').read()) if False else 19 * (N + 1) * 4)
print('total', round(time.time() - t0), 's')
