# exploration only: tau by several methods, timing, congruences
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt

NMAX = 2000          # tau(n) for n = 1..NMAX needs series coefficients a(0..NMAX-1)
L = NMAX             # series length (degrees 0..L-1)


def mul(a, b, L):
    """truncated product of two integer lists (dense), degrees < L"""
    out = [0] * L
    for i, x in enumerate(a):
        if x == 0:
            continue
        lim = L - i
        for j in range(min(lim, len(b))):
            y = b[j]
            if y:
                out[i + j] += x * y
    return out


def sigma_table(k, L):
    s = [0] * (L + 1)
    for d in range(1, L + 1):
        dk = d ** k
        for m in range(d, L + 1, d):
            s[m] += dk
    return s


t0 = time.time()
# method A: pentagonal series, ^24 by repeated multiplication
P = [0] * L
k = 0
while True:
    done = True
    for kk in ((k, -k) if k else (0,)):
        e = kk * (3 * kk - 1) // 2
        if e < L:
            P[e] += -1 if kk % 2 else 1
            done = False
    if done and k > 0:
        break
    k += 1
P2 = mul(P, P, L); print("P2", time.time() - t0)
P4 = mul(P2, P2, L); P8 = mul(P4, P4, L); P16 = mul(P8, P8, L); P24 = mul(P16, P8, L)
tauA = [0] + P24[:NMAX]           # tau(n) = coefficient of q^(n-1) of P^24
print("A time", time.time() - t0, tauA[1:11])

# method B: log-derivative recurrence
t1 = time.time()
s1 = sigma_table(1, L)
a = [0] * L
a[0] = 1
for n in range(1, L):
    acc = 0
    for kk in range(1, n + 1):
        acc += s1[kk] * a[n - kk]
    acc *= -24
    assert acc % n == 0
    a[n] = acc // n
tauB = [0] + a[:NMAX]
print("B time", time.time() - t1, tauB == tauA)

# method C: Jacobi J^8
t2 = time.time()
J = [0] * L
j = 0
while j * (j + 1) // 2 < L:
    J[j * (j + 1) // 2] = (-1) ** j * (2 * j + 1)
    j += 1
J2 = mul(J, J, L); J4 = mul(J2, J2, L); J8 = mul(J4, J4, L)
tauC = [0] + J8[:NMAX]
print("C time", time.time() - t2, tauC == tauA)

# method D: (E4^3 - E6^2)/1728
t3 = time.time()
s3 = sigma_table(3, L); s5 = sigma_table(5, L); s11 = sigma_table(11, L)
E4 = [1] + [240 * s3[n] for n in range(1, L)]
E6 = [1] + [-504 * s5[n] for n in range(1, L)]
E4_2 = mul(E4, E4, L); E4_3 = mul(E4_2, E4, L); E6_2 = mul(E6, E6, L)
diff = [E4_3[n] - E6_2[n] for n in range(L)]
assert all(x % 1728 == 0 for x in diff)
tauD = [0] + [x // 1728 for x in diff][1:NMAX + 1] if False else None
Dq = [x // 1728 for x in diff]          # Delta = sum tau(n) q^n, Dq[n] = tau(n)
tauD = Dq[:NMAX]    # indexes 0..NMAX-1 -> tau(0..NMAX-1); need NMAX too (len L = NMAX gives up to NMAX-1)
print("D time", time.time() - t3, [Dq[i] for i in range(0, 11)])
print("tauA vs D (n<=NMAX-1):", all(tauA[n] == Dq[n] for n in range(1, NMAX)))
# method E: 691 relation
okE = True
for n in range(1, NMAX):
    num = 691 * E4_3[n] - 65520 * s11[n]
    if num % 432000 != 0 or num // 432000 != tauA[n]:
        okE = False
        break
print("E ok", okE)
# note: window for tau needs n=NMAX too; here tau(n) for n up to NMAX-1 comes from series length NMAX
import json
json.dump(tauA, open("tauA.json", "w"))
print("total", time.time() - t0)
