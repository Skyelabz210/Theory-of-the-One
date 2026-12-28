"""wf_f1_lifts67.py -- WF-F1: the lock on lane 37 followed out, ALL 37 candidates read at every lift 1 to 7.
Usage: python3 -I wf_f1_lifts67.py out.json
Source of the question: follow_the_front_report.md node F1 (lifts 6 and 7 had been read at six candidates each).
Exact integers only (no floats). Inverses by extended Euclid on lane 37; no Fermat inverse; K derived at the read.
Method (same quantity as the earlier d3_follow_the_front.py): at lift t the weight is w = w_(t-1) + shell_t * j, shell_t = 36 * 37^(t-1),
reading(w) = ((B_w / w) / 37^t) mod 37, taken from digit N + t of S = sum of j^w over 1 <= j < 37^N, 37 not dividing j, N = (t + 2) // 2,
kept to N + t + 1 base-37 digits; the first N digits of S must be 0 and the next t digits must be 0 for the lock to be t digits deep.
Difference from the earlier file (Claude's choice, undo: use low_sum_digits_pow): j^w mod 37^keep is built from primes (one pow each) and
products of already built powers, instead of one pow per term. The two builds are compared on three candidates before the run.
Slip fixed in my own copy: the first version divided by w mod 37 and stopped (assert) at lift 1, candidate j = 32 (w = 1184 = 37 x 32,
not a unit on lane 37); reading() now takes w = 37^v x u and reads digit t + v of B_w divided by u, with N raised so that 2N > t + v."""
import json, sys, time
from array import array

P = 37

def inv37(a):
    a %= P
    x0, x1, b = 1, 0, P
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
    assert a == 1
    return x0 % P

def digits(x, n):
    d = []
    for _ in range(n):
        x, r = divmod(x, P)
        d.append(r)
    return d

def spf_table(n):
    spf = array('I', range(n + 1))
    p = 2
    while p * p <= n:
        if spf[p] == p:
            for m in range(p * p, n + 1, p):
                if spf[m] == m:
                    spf[m] = p
        p += 1
    return spf

SPF = spf_table(P ** 4)

def low_sum_digits_pow(w, N, keep):
    mod = P ** keep
    tot = 0
    for j in range(1, P ** N):
        if j % P:
            tot += pow(j, w, mod)
    return digits(tot % mod, keep)

def low_sum_digits(w, N, keep):
    mod = P ** keep
    top = P ** N
    pw = array('Q', [0]) * top
    pw[1] = 1
    tot = 1
    for j in range(2, top):
        if j % P == 0:
            continue
        p = SPF[j]
        v = pow(j, w, mod) if p == j else pw[p] * pw[j // p] % mod
        pw[j] = v
        tot += v
    return digits(tot % mod, keep)

def reading(w, t, N):
    # w = 37^v * u with u a unit: B_w = w * (B_w / w), so digit (t + v) of B_w equals u times digit t of B_w / w
    # (the lower digits of B_w / w being 0). v = 0 at every weight but one: lift 1, candidate j = 32 (w = 1184 = 37 x 32), v = 1.
    u, v = w, 0
    while u % P == 0:
        u //= P
        v += 1
    Nj = max(N, (t + v + 2) // 2)
    d = low_sum_digits(w, Nj, Nj + t + v + 1)
    assert all(x == 0 for x in d[:Nj]), 'the first N digits of the power sum are not 0'
    return d[Nj + t + v] * inv37(u % P) % P, all(x == 0 for x in d[Nj:Nj + t + v])

if __name__ == '__main__':
    out = {}
    t0 = time.time()
    # the two builds agree
    chk = []
    for (w, N, keep) in ((325656968 + 67469796 * 3, 3, 9), (42764158652 + 2496382452 * 5, 3, 10), (2444284077476, 4, 12)):
        a, b = low_sum_digits(w, N, keep), low_sum_digits_pow(w, N, keep)
        chk.append(a == b)
    print('builds agree (primes and products against one pow per term) on three weights:', chk, flush=True)
    assert all(chk)
    K, w, front = [], 32, []
    for t in range(1, 8):
        shell = 36 * P ** (t - 1)
        N = (t + 2) // 2
        t1 = time.time()
        rd = {j: reading(w + shell * j, t, N) for j in range(P)}
        vals = [rd[j][0] for j in range(P)]
        deep = all(rd[j][1] for j in range(P))
        step = (vals[1] - vals[0]) % P
        linear = all((vals[j] - vals[0] - step * j) % P == 0 for j in range(P))
        kread = (-vals[0]) * inv37(step) % P
        zeros = [j for j in range(P) if vals[j] == 0]
        K.append(kread)
        w_next = w + shell * kread
        print(f'lift {t}: shell {shell:,} | sum below 37^{N} | lock {t} digits deep at all 37 candidates: {deep} | step per candidate {step} (linear in j: {linear}) | K-read -{vals[0]} x {step}^-1 = {kread} | candidates reading 0: {zeros} | weight {w_next:,} | {round(time.time() - t1, 1)} s', flush=True)
        print('         the 37 readings, j = 0..36:', vals, flush=True)
        front.append(dict(lift=t, shell=shell, N=N, deep_all=deep, step=step, linear=linear, kread=kread, zeros=zeros, readings=vals, weight=w_next))
        w = w_next
    print('winding digits, base 37, lift 1 upward:', K)
    print('earlier run digits [7, 28, 21, 30, 4, 17, 26] and weights 284, 37,580, 1,072,544, 55,777,784, 325,656,968, 42,764,158,652, 2,444,284,077,476 reproduced:',
          K == [7, 28, 21, 30, 4, 17, 26] and [f['weight'] for f in front] == [284, 37580, 1072544, 55777784, 325656968, 42764158652, 2444284077476])
    ok = all(f['deep_all'] and f['linear'] and f['step'] == 21 and f['zeros'] == [f['kread']] for f in front)
    print('WF-F1 gate (0 only at the K-read, every lift 1..7, lock deep at every candidate, same step 21, linear):', ok)
    print('total', round(time.time() - t0, 1), 's')
    out.update(front=front, digits=K, gate=ok)
    json.dump(out, open(sys.argv[1], 'w'))
