# d8_n8_gen.py (latticeD8): generate the 17 series (plus Watson sum and (q;q)) modulo 30030 to q^8,000,000 for node D8-N8,
# compare the first 4,000,001 entries of each of the 19 rows with the N = 4,000,000 file (0 must differ).
import sys, subprocess, time, hashlib
import numpy as np
OUT = '/home/claude/agents/latticeD8/ser17_30030_8000000.bin'; OLD = '/home/claude/agents/latticeD8/ser17_30030_4000000.bin'; N = 8000000; t0 = time.time()
r = subprocess.run(['nice', '-n', '10', '/home/claude/agents/latticeD8/gen17', '30030', str(N), OUT, '30000'], capture_output=True, text=True)
print(r.stdout); print('gen17 modulus 30030, N = 8000000: rc', r.returncode, 'seconds', round(time.time() - t0, 1), flush=True)
if r.stderr: print('STDERR', r.stderr[:500])
mm = np.memmap(OUT, dtype=np.uint32, mode='r', shape=(19, N + 1)); old = np.memmap(OLD, dtype=np.uint32, mode='r', shape=(19, 4000001))
diff = 0
for i in range(19): diff += int(np.count_nonzero(np.asarray(mm[i, :4000001]) != np.asarray(old[i])))
print('first 4,000,001 entries of each of the 19 rows versus the N = 4,000,000 file: differing entries', diff, 'of', 19 * 4000001)
print('largest stored value', int(max(np.asarray(mm[i]).max() for i in range(19))), '(modulus 30030, so below 30030)')
h = hashlib.sha256()
with open(OUT, 'rb') as fh:
    for chunk in iter(lambda: fh.read(1 << 24), b''): h.update(chunk)
print('sha256 ser17_30030_8000000.bin =', h.hexdigest(), ' size', 19 * (N + 1) * 4)
print('total', round(time.time() - t0), 's')
