"""P7: lane arithmetic of S6: Fibonacci entry, Pisano, quadratic characters, splitting, groups and primitive roots, roles by cross-reference. Offline exact-integer batch (not a CRAM run)."""
import json, os, sys
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gatekit import Run
from nt import primes_upto, jacobi, kronecker

R = Run("P7", "offline exact-integer batch (not a CRAM run)")
S6 = [2, 3, 5, 7, 11, 13]
PR = primes_upto(1000)


def factor(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d); n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def alpha(p):
    a, b, k = 0, 1, 0
    while True:
        a, b, k = b, a + b, k + 1
        if a % p == 0:
            return k


def pisano(m):
    a, b, k = 0, 1, 0
    while True:
        a, b, k = b % m, (a + b) % m, k + 1
        if a == 0 and b == 1:
            return k


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def lcm(a, b):
    return a * b // gcd(a, b)


R.node("P7.1a", "alpha(p) and F(alpha(p)) on S6; prime and composite entry", "p in S6")
al = [alpha(p) for p in S6]
fa = [fib(k) for k in al]
R.eq("alpha", al, [3, 4, 5, 8, 10, 7])
R.eq("F(alpha)", fa, [2, 3, 5, 21, 55, 13])
R.eq("composite entry", [p for p, f in zip(S6, fa) if f != p], [7, 11])
R.obs("alpha = %s; F(alpha) = %s; composite entry at 7 (21 = %s) and 11 (55 = %s)" % (al, fa, factor(21), factor(55)))

R.node("P7.1b", "Pisano periods of the lanes and of 30030", "p in S6; m = 30030")
pp = [pisano(p) for p in S6]
L = 1
for x in pp:
    L = lcm(L, x)
pm = pisano(30030)
R.eq("pi(p)", pp, [3, 8, 20, 16, 10, 28])
R.eq("pi(30030) direct", pm, 1680)
R.eq("lcm", L, 1680)
R.obs("pi(p) = %s; pi(30030) = %d direct, lcm %d" % (pp, pm, L))

R.node("P7.1c", "Fibonacci primes <= 100; 7 and 11 are not Fibonacci", "primes <= 100")
fs = set()
a, b = 0, 1
while a <= 1000:
    fs.add(a); a, b = b, a + b
P100 = [p for p in PR if p <= 100]
R.eq("Fibonacci primes", [p for p in P100 if p in fs], [2, 3, 5, 13, 89])
R.eq("7, 11 Fibonacci", [7 in fs, 11 in fs], [False, False])
for p in P100:
    k = alpha(p)
    print("   p = %3d alpha %3d pi %4d F(alpha) = %s" % (p, k, pisano(p), "*".join(map(str, factor(fib(k))))))
R.obs("Fibonacci primes <= 100: %s; 7 and 11 are not Fibonacci numbers" % [p for p in P100 if p in fs])

R.node("P7.1d", "alpha(p) | p - (5/p); pi(p) | p - 1 or 2(p + 1)", "primes <= 1000")
b1 = [p for p in PR if p != 5 and (p - kronecker(5, p)) % alpha(p)]
b2 = [p for p in PR if p not in (2, 5) and (((p - 1) % pisano(p)) if kronecker(5, p) == 1 else ((2 * (p + 1)) % pisano(p)))]
R.eq("alpha failures", b1, [])
R.eq("alpha(5)", alpha(5), 5)
R.eq("pi failures", b2, [])
R.obs("0 failures of either divisibility over %d primes" % len(PR))

R.node("P7.2a", "Kronecker table of the lanes", "p in S6; 11 values of D")
DS = [-1, 2, 3, 5, 6, 7, 10, 11, 13, -3, -4]
print("   p  mod4 mod8 mod12 mod24 | " + " ".join("%4d" % d for d in DS))
for p in S6:
    print("  %2d   %d    %d    %2d    %2d  | " % (p, p % 4, p % 8, p % 12, p % 24) + " ".join("%4d" % kronecker(d, p) for d in DS))
R.eq("(5/p)", [kronecker(5, p) for p in S6], [-1, -1, 0, -1, 1, -1])
R.eq("(-3/p)", [kronecker(-3, p) for p in S6], [-1, 0, -1, 1, -1, 1])
R.obs("(5/p) = %s; (-3/p) = %s" % ([kronecker(5, p) for p in S6], [kronecker(-3, p) for p in S6]))

R.node("P7.2b", "Splitting of the lanes in Q(sqrt 5), Q(sqrt 10), Q(sqrt 7), Q(i), Q(sqrt -3)", "p in S6")
name = {1: "split", -1: "inert", 0: "ramified"}
FD = {"Q(sqrt 5)": 5, "Q(sqrt 10)": 40, "Q(sqrt 7)": 28, "Q(i)": -4, "Q(sqrt -3)": -3}
want = {"Q(sqrt 5)": "inert inert ramified inert split inert", "Q(sqrt 10)": "ramified split ramified inert inert split", "Q(sqrt 7)": "ramified split inert ramified inert inert",
        "Q(i)": "ramified inert split inert inert split", "Q(sqrt -3)": "inert ramified inert split inert split"}
got = {f: " ".join(name[kronecker(D, p)] for p in S6) for f, D in FD.items()}
for f in FD:
    print("   %-11s %s" % (f, got[f]))
R.eq("30 entries", got, want)
R.obs("; ".join("%s: %s" % (f, got[f]) for f in FD))

R.node("P7.2c", "Ramified lanes of the presence fields are dark; 11 and 13 unramified in all five", "p in S6")
ram = {f: [p for p in S6 if kronecker(D, p) == 0] for f, D in FD.items()}
R.eq("presence fields", [ram["Q(sqrt 5)"], ram["Q(sqrt 10)"], ram["Q(sqrt 7)"]], [[5], [2, 5], [2, 7]])
R.eq("11, 13 ramified anywhere", [p for p in (11, 13) if any(p in v for v in ram.values())], [])
inert = {p: [fam for fam, f in (("A", "Q(sqrt 10)"), ("B", "Q(sqrt 5)"), ("G", "Q(sqrt 7)")) if kronecker(FD[f], p) == -1] for p in S6}
R.rec("presence = inert reading at the lanes: %s" % inert)
R.obs("ramified %s; inert-reading families per lane %s" % (ram, inert))

R.node("P7.3a", "Group orders, factorizations, lanes dividing p - 1, smallest primitive roots", "p in S6")


def primroot(p):
    if p == 2:
        return 1
    qs = sorted(set(factor(p - 1)))
    g = 2
    while any(pow(g, (p - 1) // q, p) == 1 for q in qs):
        g += 1
    return g


rows = [(p, p - 1, factor(p - 1), sorted(set(factor(p - 1)) & set(S6)), primroot(p)) for p in S6]
for r in rows:
    print("   lane %2d order %2d = %s lanes %s primitive root %d" % (r[0], r[1], r[2] or [1], r[3], r[4]))
R.eq("orders", [r[1] for r in rows], [1, 2, 4, 6, 10, 12])
R.eq("lanes dividing", [r[3] for r in rows], [[], [2], [2], [2, 3], [2, 5], [2, 3]])
R.eq("primitive roots", [r[4] for r in rows], [1, 2, 2, 3, 2, 2])
R.obs("orders %s; lanes in p - 1: %s; primitive roots %s" % ([r[1] for r in rows], [r[3] for r in rows], [r[4] for r in rows]))

R.node("P7.3b", "phi(30030) = 5760 = 2^7 3^2 5; exponent 60 by the order of every unit", "units mod 30030")
units = [u for u in range(1, 30030) if gcd(u, 30030) == 1]


def order(u, m=30030):
    k, x = 1, u % m
    while x != 1:
        x = x * u % m; k += 1
    return k


ords = [order(u) for u in units]
R.eq("phi", len(units), 5760)
R.eq("5760", 2 ** 7 * 3 ** 2 * 5, 5760)
R.eq("max order", max(ords), 60)
R.eq("lcm of lane orders", 60, (lambda: __import__("functools").reduce(lcm, [1, 2, 4, 6, 10, 12]))())
R.obs("5760 units; largest order %d, attained by %d units" % (max(ords), ords.count(60)))

R.node("P7.3c", "Roles recorded as STATED", "owner's labels")
roles = {2: "parking", 3: "fabric / transport", 5: "parking", 7: "bridge", 11: "shadow", 13: "boundary", 1: "time"}
for k, v in roles.items():
    print("   lane %2d: %s (STATED)" % (k, v))
R.rec("tiers (STATED): fabric {2, 3}, measurement {5, 7, 11}, boundary {13}; transport core {3, 7, 11, 13}; parking {2, 5}")
R.gate("table printed, every role STATED", True, "7 labels")
R.obs("7 roles recorded as STATED")

TESTS = os.path.dirname(HERE)


def status(tid, cid):
    try:
        r = json.load(open(os.path.join(TESTS, tid, "result.json")))
    except OSError:
        return "missing"
    return {c["id"]: c["status"] for c in r["criteria"]}.get(cid, "missing")


R.node("P7.4a", "13: outside {5,7,11} and first with dim S_{p-1} > 0 (cross-reference)", "P2, P3 results")
s1, s2 = status("P2", "P2.2b"), status("P3", "P3.3d")
R.eq("P2.2b, P3.3d", [s1, s2], ["PASS", "PASS"])
R.obs("P2.2b %s; P3.3d %s" % (s1, s2))

R.node("P7.4b", "11: outside VSC(12), 2730 * 11 = M (cross-reference)", "P3 result")
s3 = status("P3", "P3.2a")
R.eq("P3.2a", s3, "PASS")
R.eq("2730 * 11", 2730 * 11, 30030)
R.obs("P3.2a %s; 2730 * 11 = %d" % (s3, 2730 * 11))

R.node("P7.4c", "7: S_R meet T = {7, 11}; with VSC(12) = {7}; (7, 11) cousin pair (cross-reference)", "sets; P4 result")
SR, T, V12 = {5, 7, 11}, {3, 7, 11, 13}, {2, 3, 5, 7, 13}
i1, i2 = sorted(SR & T), sorted(SR & T & V12)
s4 = status("P4", "P4.4b")
R.eq("S_R meet T", i1, [7, 11])
R.eq("with VSC(12)", i2, [7])
R.eq("P4.4b", s4, "PASS")
R.obs("S_R meet T = %s; meet VSC(12) = %s; P4.4b %s" % (i1, i2, s4))

R.node("P7.6a", "Skill table and tier sentences re-read in the skill text", "uploads")
R.blocked("the skill text is not present in this session")
R.obs("not run: input absent")
R.finish()
