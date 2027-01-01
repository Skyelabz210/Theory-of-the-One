"""P6: saturation of the tiers, transport core and M by primes; unit survival on power bases; decimal scale; forbidden-carry candidates. Offline exact-integer batch (not a CRAM run)."""
import os, sys, time
from fractions import Fraction as Fr
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, decimal_str

R = Run("P6", "offline exact-integer batch (not a CRAM run)")
t0 = time.monotonic_ns()
X = 10 ** 6
PR = primes_upto(X)
MODS = [30, 210, 2310, 3003, 30030]
GRID = [10 ** 3, 10 ** 4, 5 * 10 ** 4, 10 ** 5, 150000, 10 ** 6]
S6 = [2, 3, 5, 7, 11, 13]


def pf(n):
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def phi(m):
    r = m
    for q in pf(m):
        r = r // q * (q - 1)
    return r


R.node("P6.1a", "phi of 30, 210, 2310, 3003, 30030", "the five moduli")
R.eq("phi", [phi(m) for m in MODS], [8, 48, 480, 1440, 5760])
R.obs("phi = %s" % [phi(m) for m in MODS])

least = {}
for m in MODS:
    d = {}
    for p in PR:
        r = p % m
        if gcd(r, m) == 1 and r not in d:
            d[r] = p
    least[m] = d
R.node("P6.1b", "Occupied counts on the N grid and N*(m); N*(30030) = 464561", "primes <= 10^6")
print("   m      phi    " + " ".join("%9d" % n for n in GRID) + "   N*")
nstar = {}
for m in MODS:
    full = len(least[m]) == phi(m)
    nstar[m] = max(least[m].values()) if full else None
    print("   %-6d %-6d " % (m, phi(m)) + " ".join("%9d" % sum(1 for v in least[m].values() if v <= n) for n in GRID) + "   %s" % nstar[m])
R.eq("N*(30030)", nstar[30030], 464561)
R.obs("N* = %s" % {m: nstar[m] for m in MODS})

R.node("P6.1c", "At 150000: 3003 full, 30030 has 177 missing", "N = 150000")
occ3 = sum(1 for v in least[3003].values() if v <= 150000)
miss = sorted(r for r in range(30030) if gcd(r, 30030) == 1 and least[30030].get(r, X + 1) > 150000)
R.eq("3003 occupied", occ3, 1440)
R.eq("30030 missing", len(miss), 177)
R.obs("3003: %d of 1440 occupied; 30030: %d missing, %d of 5760 occupied = %s%%" % (occ3, len(miss), 5760 - len(miss), decimal_str(Fr(100 * (5760 - len(miss)), 5760), 2)))

R.node("P6.1d", "Histograms of the missing classes and the exact dispersion; 13 largest (my reading)", "missing classes at N = 150000")


def disp(cls, q):
    E = Fr(len(cls), q - 1)
    h = {c: 0 for c in range(1, q)}
    for r in cls:
        h[r % q] += 1
    return h, sum((Fr(h[c]) - E) ** 2 / E for c in h)


nd = {}
for q in (2, 3, 5, 7, 11, 13):
    h, D = disp(miss, q)
    if q > 2:
        nd[q] = D / (q - 2) if q > 2 else D
    print("   mod %2d: %s  D = %s, D/(q-2) = %s" % (q, h, D, decimal_str(D / (q - 2), 4) if q > 2 else "-"))
allu = [r for r in range(30030) if gcd(r, 30030) == 1]
ctrl = [disp(allu, q)[1] for q in (3, 7, 11, 13)]
R.eq("control: all units give D = 0", ctrl, [0, 0, 0, 0])
top = max((3, 7, 11, 13), key=lambda q: nd[q])
R.eq("largest normalised dispersion", top, 13)
R.obs("D/(q-2): %s; largest at q = %d" % ({q: decimal_str(nd[q], 4) for q in (3, 7, 11, 13)}, top))


def survive_mark(m, g, kind="pair"):
    bad = bytearray(m)
    for q in pf(m):
        bad[0::q] = b"\x01" * len(range(0, m, q))
        if kind == "pair":
            s = (-g) % q
        else:
            s = ((q - 1) * pow(2, -1, q)) % q if q != 2 else None
        if s is not None:
            bad[s::q] = b"\x01" * len(range(s, m, q))
    good = m - sum(bad)
    return Fr(good, phi(m))


def survive_prod(m, g):
    f = Fr(1)
    for q in pf(m):
        if q == 2:
            continue
        f *= 1 if g % q == 0 else Fr(q - 2, q - 1)
    return f


R.node("P6.2a", "Twin 33/128 and gap-6 33/64 on three power bases, by marking and by product", "moduli 1576575, 4729725, 23648625")
bases = [9 * 25 * 49 * 11 * 13, 27 * 25 * 49 * 11 * 13, 27 * 125 * 49 * 11 * 13]
mk, pr = [], []
for m in bases:
    for g in (2, 6):
        a = survive_mark(m, g); b = survive_prod(m, g)
        mk.append(a); pr.append(b)
        print("   m = %d, g = %d: marking %s, product %s" % (m, g, a, b))
R.eq("marking", mk, [Fr(33, 128), Fr(33, 64)] * 3)
R.eq("product", pr, [Fr(33, 128), Fr(33, 64)] * 3)
R.obs("all three bases: twin %s = %s%%, gap-6 %s = %s%%" % (mk[0], decimal_str(100 * mk[0], 2), mk[1], decimal_str(100 * mk[1], 2)))

R.node("P6.3a", "Gaps 2, 4, 6, 12, 30 on 30030, 3003, 210: marking = product", "the three moduli")
ok = 0
for m in (30030, 3003, 210):
    row = []
    for g in (2, 4, 6, 12, 30):
        a = survive_mark(m, g); b = survive_prod(m, g)
        ok += a == b
        row.append(str(a))
    print("   m = %5d: %s" % (m, row))
R.eq("agree", ok, 15)
R.obs("15 of 15; 30030 twin %s, gap-30 %s; 210 twin %s" % (survive_mark(30030, 2), survive_mark(30030, 30), survive_mark(210, 2)))

R.node("P6.4a", "gcd with 10000; 3003 coprime to it; 3003 * 10 = 30030", "S6")
gs = [gcd(p, 10000) for p in S6]
R.eq("gcd(p, 10000)", gs, [2, 1, 5, 1, 1, 1])
R.eq("gcd(3003, 10000)", gcd(3003, 10000), 1)
R.eq("3003 * 10", 3003 * 10, 30030)
R.eq("phi(3003)", phi(3003), 1440)
R.eq("10000", 2 ** 4 * 5 ** 4, 10000)
R.obs("gcd(p, 10000) = %s; parking {2, 5}; transport {3, 7, 11, 13} coprime; gcd(3003, 10000) = 1" % gs)

R.node("P6.5a", "Forbidden-carry candidates K1..K6 on 210", "base [2,3,5,7]")
B4 = [2, 3, 5, 7]
fams = {"twin": ("pair", 2), "cousin": ("pair", 4), "sexy": ("pair", 6), "SG": ("sg", 0)}


def roots(q, kind, g):
    if kind == "pair":
        return sorted({0, (-g) % q})
    return sorted({0} | ({((q - 1) * pow(2, -1, q)) % q} if q != 2 else set()))


def partner(r, kind, g):
    return r + g if kind == "pair" else 2 * r + 1


cand = {}
for fn, (kind, g) in fams.items():
    units = [r for r in range(210) if gcd(r, 210) == 1]
    us = sum(1 for r in units if gcd(partner(r, kind, g) % 210, 210) == 1)
    allr = sum(1 for r in range(210) if gcd(r, 210) == 1 and gcd(partner(r, kind, g) % 210, 210) == 1)
    u105 = [r for r in range(105) if gcd(r, 105) == 1]
    s105 = sum(1 for r in u105 if gcd(partner(r, kind, g) % 105, 105) == 1)
    k3 = Fr(sum(1 for q in B4 if len(roots(q, kind, g)) == 2), 4)
    k4 = Fr(sum(len(roots(q, kind, g)) for q in B4), 17)
    k6 = Fr(sum(1 for q in B4 if any(x != 0 for x in roots(q, kind, g))), 4)
    cand[fn] = {"K1": 1 - Fr(us, len(units)), "K2": 1 - Fr(allr, 210), "K3": k3, "K4": k4, "K5": 1 - Fr(s105, len(u105)), "K6": k6}
target = {"twin": Fr(3, 4), "SG": Fr(11, 16), "cousin": Fr(7, 8), "sexy": Fr(15, 16)}
for k in ("K1", "K2", "K3", "K4", "K5", "K6"):
    print("   %s: %s" % (k, "  ".join("%s %s = %s%%" % (fn, cand[fn][k], decimal_str(100 * cand[fn][k], 2)) for fn in fams)))
match = [k for k in ("K1", "K2", "K3", "K4", "K5", "K6") if all(cand[fn][k] == target[fn] for fn in target)]
partial = {k: [fn for fn in target if cand[fn][k] == target[fn]] for k in ("K1", "K2", "K3", "K4", "K5", "K6")}
R.rec("targets twin 3/4, SG 11/16, cousin 7/8, sexy 15/16; full matches: %s; partial: %s; Goldbach: not computable without a target N" % (match, partial))
if match:
    R.gate("a candidate matches all four", True, str(match))
else:
    R.blocked("definition not stated; no candidate of six matches all four")
R.obs("full matches %s; partial matches %s" % (match, {k: v for k, v in partial.items() if v}))

R.node("P6.6a", "Skill numbers re-read from the skill text", "uploads")
R.blocked("the skill text is not present in this session")
R.obs("not run: input absent")
print("  elapsed %d ms" % ((time.monotonic_ns() - t0) // 10 ** 6))
R.finish()
