import time, sys
from bisect import bisect_right
N = int(sys.argv[1])
PL, MI = [], []
k = 1
while True:
    a, b = k * (3 * k - 1) // 2, k * (3 * k + 1) // 2
    if a > N: break
    (PL if k % 2 else MI).append(a)
    if b <= N: (PL if k % 2 else MI).append(b)
    k += 1
PL.sort(); MI.sort()
t = time.monotonic()
T = [1]
for n in range(1, N + 1):
    cp = bisect_right(PL, n); cm = bisect_right(MI, n)
    T.append(sum([T[n - g] for g in PL[:cp]]) - sum([T[n - g] for g in MI[:cm]]))
print(N, time.monotonic() - t, T[100], len(str(T[-1])))
