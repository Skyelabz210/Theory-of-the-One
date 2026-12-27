"""
star_lift_ono.py  (2026-12-15, kept by Claude for the walk-through)

His direction (2026-12-15 12:33 PM): use the star lift; it is what makes the
finite system unbounded and what attaches it to the mock theta functions and
ports in Ono's q-series. Look from the residue side out, not from the analytic
side in.

What this does, from the residue side only:
  Ono's finite series at a root of unity of even order 2k
  (Folsom-Ono-Rhoades 2013; it gives Ramanujan's O(1) constant for f(q)):
        L = -4 * sum_{n=0}^{k-1} x^(n+1) * prod_{j=1}^{n} (1 + x^j)^2
  Every exponent is held ONLY as its residues on the star tower of shell 36:
        lanes (36, 37, 1333)      37 = 36+1,  1333 = 36*37+1
  Exponents are added lanewise. No exponent is ever stored, no carry is tracked,
  no inverse is computed. The winding is read once, at the end, by one
  subtraction per rung:  K0 = (r36 - r37) mod 37 ;  K1 = (e - r1333) mod 1333.

Exact integers only. No floating point, no decimals, no limits taken.
K-Elimination is applied here, not re-tested.
"""
import hashlib

LANES = (36, 37, 1333)

# ---------- exact polynomial helpers (ascending coefficient lists) ----------
def trim(a):
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a

def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    out[i + j] += x * y
    return out

def pdivmod_monic(a, b):
    a = a[:]
    db = len(b) - 1
    q = [0] * max(1, len(a) - db)
    for i in range(len(a) - 1, db - 1, -1):
        c = a[i]
        if c:
            q[i - db] = c
            for j in range(db + 1):
                a[i - db + j] -= c * b[j]
    return trim(q), trim(a[:db] if db > 0 else [0])

_phi = {}
def cyclotomic(m):
    if m in _phi:
        return _phi[m]
    num = [-1] + [0] * (m - 1) + [1]
    for d in range(1, m):
        if m % d == 0:
            num, rem = pdivmod_monic(num, cyclotomic(d))
            assert rem == [0]
    _phi[m] = num
    return num

def reduce_mod_phi(coeffs, m):
    phi = cyclotomic(m)
    _, r = pdivmod_monic(coeffs + [0], phi)
    r = r + [0] * (len(phi) - 1 - len(r))
    return r

# ---------- the series, three ways ----------
def on_the_line(k):
    """plain integer exponents (the number-line read)"""
    S = {0: 1}
    T = {}
    for n in range(k):
        if n >= 1:
            new = dict(S)
            for e, c in S.items():
                new[e + n] = new.get(e + n, 0) + 2 * c
                new[e + 2 * n] = new.get(e + 2 * n, 0) + c
            S = new
        for e, c in S.items():
            T[e + n + 1] = T.get(e + n + 1, 0) + c
    return {e: -4 * c for e, c in T.items() if c}

def shift(cell, s):
    return tuple((c + s) % m for c, m in zip(cell, LANES))

def on_the_star_tower(k):
    """exponents held only as residues on (36, 37, 1333); added lanewise"""
    S = {(0, 0, 0): 1}
    T = {}
    for n in range(k):
        if n >= 1:
            new = dict(S)
            for cell, c in S.items():
                a = shift(cell, n)
                b = shift(cell, 2 * n)
                new[a] = new.get(a, 0) + 2 * c
                new[b] = new.get(b, 0) + c
            S = new
        for cell, c in S.items():
            t = shift(cell, n + 1)
            T[t] = T.get(t, 0) + c
    return {cell: -4 * c for cell, c in T.items() if c}

def read_winding(cell):
    r, v, w = cell
    K0 = (r - v) % 37            # first rung: one subtraction
    e1 = 36 * K0 + r
    K1 = (e1 - w) % 1333         # second rung: one subtraction
    return K0, K1, 1332 * K1 + e1

def direct_in_cyclotomic(m):
    """the root-of-unity value computed directly in Z[x]/Phi_m (as the Dec 13 script did)"""
    k = m // 2
    phi = cyclotomic(m)
    def red(p):
        _, r = pdivmod_monic(p, phi)
        return r
    acc = [1]
    total = [0]
    for n in range(k):
        if n >= 1:
            f = [1] + [0] * (n - 1) + [1]
            acc = red(pmul(pmul(acc, f), f))
        term = red([0] * (n + 1) + acc)
        L = max(len(total), len(term))
        total = [(total[i] if i < len(total) else 0) + (term[i] if i < len(term) else 0) for i in range(L)]
    out = [-4 * c for c in total]
    return out + [0] * (len(phi) - 1 - len(out))

RECORD_DEC13 = {2: [4], 4: [0, 4], 6: [0, -4], 8: [4, 4, -4, 0], 10: [0, 4, -4, 8], 12: [4, -4, -8, 4]}

print("Star tower of shell 36: lanes", LANES, " capacity of rung 1 = 36*37 =", 36 * 37, " rung 2 = 1332*1333 =", 1332 * 1333)
print()
print("%-6s %-5s %-10s %-12s %-9s %-9s %-14s %-12s %-12s %s" % (
    "order", "k", "exponents", "top exponent", "max K0", "max K1", "past rung 1", "star == line", "root value", "Dec 13 record"))
values = {}
for m in (2, 4, 6, 8, 10, 12, 36, 72, 74, 210):
    k = m // 2
    line = on_the_line(k)
    star = on_the_star_tower(k)
    back = {}
    K0max = K1max = past = 0
    for cell, c in star.items():
        K0, K1, e = read_winding(cell)
        K0max = max(K0max, K0)
        K1max = max(K1max, K1)
        if K1 > 0:
            past += 1
        back[e] = c
    same_line = (back == line)
    folded = [0] * m
    for cell, c in star.items():
        _, _, e = read_winding(cell)
        folded[e % m] += c                       # sum over the winding at order m
    val = reduce_mod_phi(folded, m)
    values[m] = val
    same_root = (val == direct_in_cyclotomic(m))
    rec = "-"
    if m in RECORD_DEC13:
        rec = "matches" if val == RECORD_DEC13[m] else "DIFFERS"
    print("%-6d %-5d %-10d %-12s %-9d %-9d %-14d %-12s %-12s %s" % (
        m, k, len(line), "%d = %d^2" % (max(line), k), K0max, K1max, past,
        same_line, "exact" if same_root else "DIFFERS", rec))
print()
print("Value at order 36 (the shell), in Z[x]/Phi_36, constant term first:")
print("   ", values[36])
for m in (72, 74, 210):
    h = hashlib.sha256(repr(values[m]).encode()).hexdigest()[:16]
    print("Value at order %d: %d coefficients, sha256 %s (full list in star_lift_ono_values.txt)" % (m, len(values[m]), h))
with open("star_lift_ono_values.txt", "w") as f:
    for m in sorted(values):
        f.write("order %d, Z[x]/Phi_%d, constant term first:\n%r\n\n" % (m, m, values[m]))
