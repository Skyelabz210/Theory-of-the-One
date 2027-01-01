"""MEASURED BASELINE (floating point, outside the CRAM path): names the entries of S on the seventh-order span.
Every number printed here is a measured baseline, used only to name the exact entries that item2 checks in F_p."""
import cmath, math
H = [(1, 13, 29, 41), (5, 19, 23, 37), (11, 17, 25, 31)]
def kron_m21(h):
    def jacobi(a, n):
        a %= n; res = 1
        while a:
            while a % 2 == 0:
                a //= 2
                if n % 8 in (3, 5): res = -res
            a, n = n, a
            if a % 4 == 3 and n % 4 == 3: res = -res
            a %= n
        return res if n == 1 else 0
    return jacobi(-21, h)
CH = [kron_m21, lambda h: 1, lambda h: 1]
e = lambda x: cmath.exp(2j * math.pi * x)
c = e(1 / 8) / math.sqrt(84)
reps = [1, 5, 11]
S = [[0] * 3 for _ in range(3)]
for j in range(3):
    vec = {}
    for h in H[j]:
        for hh, s in ((h, CH[j](h)), (84 - h, -CH[j](h))):
            for k in range(84):
                vec[k] = vec.get(k, 0) + s * c * e(hh * k / 84)
    for a in range(3):
        S[a][j] = vec[reps[a]] / CH[a](reps[a])
for row in S: print(['%.12f%+.12fi' % (z.real, z.imag) for z in row])
print('S / e(-1/8)? rows:', [['%.12f%+.12fi' % ((z / e(-1/8)).real, (z / e(-1/8)).imag) for z in row] for row in S])
print('(2/sqrt7) sin(pi k/7), k = 1, 2, 3:', [2 / math.sqrt(7) * math.sin(math.pi * k / 7) for k in (1, 2, 3)])
