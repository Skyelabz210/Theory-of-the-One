# Cell 5 of the session notebook (notebook.ipynb in this folder).
# Structure of the lap sum W_p at primes 1 mod 6 (star anchors included): coefficient by multiplicative class of 24i - 1
# Run run_wcc53jm38f52x7w3423q1sndvj, admitted 2026-12-28 17:52:10 UTC, 1.9 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, time
from collections import Counter, defaultdict
if 'lap_W' not in globals(): raise RuntimeError("kernel state lost: rerun the previous cells")
t0 = time.time()
LOG = []
def P(*a):
    s = " ".join(str(v) for v in a); print(s); LOG.append(s)
def prim_root(p):
    for g in range(2, p):
        acc = 1; order = 0
        while True:
            acc = acc * g % p; order += 1
            if acc == 1: break
        if order == p - 1: return g
def index_table(p):
    g = prim_root(p); ind = {}; acc = 1
    for e in range(p - 1): ind[acc] = e; acc = acc * g % p
    return g, ind
S = lambda n: 6 * n * (n - 1) + 1
P("== R6. Where the coefficients of W_p sit: p prime, p = 1 mod 6 (every star prime 13, 37, 73, 181 is one). Coefficients of 1, z, ..., z^(p-1) with the top one 0 ==")
P("test written before the run: with i0 = 1/24 mod p and d = 24 i - 1 mod p, the coefficient is 2 at i0 and elsewhere depends only on the class of d modulo sixth powers")
allok = True
for p in (7, 13, 19, 31, 37, 43, 61, 67, 73, 79, 97, 181):
    c = lap_W(p) + [0]; g, ind = index_table(p); i0 = inv_mod(24, p)
    by6 = defaultdict(set)
    for i in range(p):
        d = (24 * i - 1) % p
        if d: by6[ind[d] % 6].add(c[i])
    const = all(len(v) == 1 for v in by6.values()); pattern = {k: next(iter(v)) for k, v in sorted(by6.items())} if const else {k: sorted(v) for k, v in sorted(by6.items())}
    ones = sorted(k for k, v in pattern.items() if v == 1) if const else None
    three = [k for k, v in pattern.items() if v == 3] if const else None
    names = {}
    for nm, t in (("1", 1), ("-1", p - 1), ("2", 2), ("-2", p - 2), ("3", 3), ("-3", p - 3), ("6", 6), ("-6", p - 6)): names[nm] = ind[t % p] % 6
    star = " (star prime S_%d)" % next(n for n in range(2, 9) if S(n) == p) if p in [S(n) for n in range(2, 9)] else ""
    ok = const and c[i0] == 2 and sorted(pattern.values()) == [0, 0, 1, 1, 1, 3] and ones in ([0, 2, 4], [1, 3, 5])
    allok &= ok
    P(f"p = {p}{star}: generator {g}; i0 = 1/24 = {i0}, coefficient there {c[i0]}; coefficient by class (index of d mod 6): {pattern}; constant on classes: {const}; the 1s fill {'the squares' if ones == [0, 2, 4] else 'the non-squares' if ones == [1, 3, 5] else ones}; the 3s sit on class {three}; classes of 1,-1,2,-2,3,-3,6,-6: {names}; pattern holds: {ok}")
P("holds for all twelve primes:", allok)
P("-- primes 5 mod 6 for contrast (no sixth-power classes): coefficient by square class of d = 24 i - 1 --")
for p in (5, 11, 17, 23, 29, 41):
    c = lap_W(p) + [0]; g, ind = index_table(p); i0 = inv_mod(24, p)
    sq = Counter(); ns = Counter()
    for i in range(p):
        d = (24 * i - 1) % p
        if d: (sq if ind[d] % 2 == 0 else ns)[c[i]] += 1
    P(f"p = {p}: coefficient at i0 = {i0}: {c[i0]}; on squares {dict(sorted(sq.items()))}; on non-squares {dict(sorted(ns.items()))}")
cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache")
open(os.path.join(cache, "log_ramanujan3.txt"), "w").write("\n".join(LOG))
print("elapsed s", int(time.time() - t0))
