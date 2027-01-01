"""P5: presence rules of the register against prime family flags; Fisher tests, sieve-coupling predictions, conductors. Offline exact-integer batch (not a CRAM run)."""
import glob, json, os, re, sys, time
from fractions import Fraction as Fr
from math import comb, gcd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gatekit import Run
from nt import primes_upto, jacobi, kronecker, fisher_two_sided, divides_some_star, decimal_str

R = Run("P5", "offline exact-integer batch (not a CRAM run)")
t0 = time.monotonic_ns()
X = 10 ** 6
TOP = 2 * X + 10
PR = primes_upto(TOP)
IS = bytearray(TOP + 1)
for p in PR:
    IS[p] = 1
P_ALL = [p for p in PR if p <= X]
W = [p for p in P_ALL if p >= 17]
ALPHA = Fr(1, 20)
S6 = [2, 3, 5, 7, 11, 13]
isp = lambda n: 0 <= n <= TOP and IS[n] == 1


def lcm(a, b):
    return a * b // gcd(a, b)


RULES = {"A": (40, lambda r: jacobi(10, r) == -1), "B": (5, lambda r: jacobi(r % 5, 5) == -1), "G": (28, lambda r: jacobi(7, r) == -1),
         "C": (120, lambda r: jacobi(r % 5, 5) == -1 and r % 24 not in (7, 13))}
FLAGS = {"twin-lower": ("pair", 2), "twin-upper": ("pair", -2), "cousin-lower": ("pair", 4), "cousin-upper": ("pair", -4), "sexy-lower": ("pair", 6), "sexy-upper": ("pair", -6),
         "SG": ("sg", 0), "safe": ("safe", 0), "bright": ("bright", 0)}


def flag(name, l):
    k, g = FLAGS[name]
    if k == "pair":
        return isp(l + g)
    if k == "sg":
        return isp(2 * l + 1)
    if k == "safe":
        return l % 2 == 1 and isp((l - 1) // 2)
    return l >= 5 and jacobi(3, l) == 1


def admissible(name, Q):
    k, g = FLAGS[name]
    if k == "pair":
        return [r for r in range(Q) if gcd(r, Q) == 1 and gcd((r + g) % Q, Q) == 1]
    if k == "sg":
        return [r for r in range(Q) if gcd(r, Q) == 1 and gcd((2 * r + 1) % Q, Q) == 1]
    if k == "safe":
        return [(2 * q + 1) % Q for q in range(Q) if gcd(q, Q) == 1 and gcd((2 * q + 1) % Q, Q) == 1]
    return [r for r in range(Q) if gcd(r, Q) == 1 and jacobi(3, r) == 1]


ADM = {}


def predict(rule, name, Q):
    f = rule
    key = (name, Q)
    if key not in ADM:
        ADM[key] = admissible(name, Q)
    a = ADM[key]
    return Fr(sum(1 for r in a if f(r)), len(a))


def fisher_fast(a, b, c, d):
    r1, N, c1 = a + b, a + b + c + d, a + c
    K, n = c1, r1
    lo, hi = max(0, n - (N - K)), min(n, K)
    obs = comb(K, a) * comb(N - K, n - a)
    t = comb(K, lo) * comb(N - K, n - lo)
    tot = 0
    for k in range(lo, hi + 1):
        if t <= obs:
            tot += t
        if k < hi:
            t = t * (K - k) * (n - k) // ((k + 1) * (N - K - n + k + 1))
    return Fr(tot, comb(N, n))


def binom_fast(k, n, pr):
    a, b = pr.numerator, pr.denominator
    if a == 0 or a == b:
        return Fr(1)
    obs = comb(n, k) * a ** k * (b - a) ** (n - k)
    t = (b - a) ** n
    tot = 0
    for j in range(n + 1):
        if t <= obs:
            tot += t
        if j < n:
            t = t * (n - j) * a // ((j + 1) * (b - a))
    return Fr(tot, b ** n)


def binom_direct(k, n, pr):
    pm = [comb(n, j) * pr ** j * (1 - pr) ** (n - j) for j in range(n + 1)]
    return sum((x for x in pm if x <= pm[k]), Fr(0))


def pexp(p):
    if p == 0:
        return "0"
    e = 0
    while p * 10 ** (e + 1) <= 1:
        e += 1
    return "p < 10^-%d" % e if e >= 6 else "p = %s" % decimal_str(p, 6)


def table(rule, name, ps):
    a = b = c = d = 0
    for l in ps:
        rr, ff = rule(l), flag(name, l)
        if rr and ff: a += 1
        elif rr: b += 1
        elif ff: c += 1
        else: d += 1
    return a, b, c, d


def pipeline(rules, names, ps, m, conductor, pred_rule=None, quiet=False):
    out = {}
    lim = ALPHA / m
    for rn, rule in rules.items():
        for fn in names:
            a, b, c, d = table(rule, fn, ps)
            pf = fisher_fast(a, b, c, d)
            lab = "independent in window" if pf > lim else "association in window"
            rec = dict(tab=(a, b, c, d), pf=pf, lab=lab)
            if lab == "association in window" and conductor is not None:
                Q = lcm(conductor[rn], 30030)
                pr = predict((pred_rule or {}).get(rn, rule), fn, Q)
                n, k = a + c, a
                pb = binom_fast(k, n, pr)
                rec.update(pred=pr, obs=Fr(k, n), pb=pb, lab2="explained by the sieve" if pb > lim else "left over")
            out[rn, fn] = rec
            if not quiet:
                s = "   %-2s x %-12s [[%d,%d],[%d,%d]] Fisher %s: %s" % (rn, fn, a, b, c, d, pexp(pf), lab)
                if "lab2" in rec:
                    s += " | observed %s, predicted %s, diff %s, binomial %s: %s" % (decimal_str(rec["obs"], 6), rec["pred"], decimal_str(rec["obs"] - rec["pred"], 6), pexp(rec["pb"]), rec["lab2"])
                print(s, flush=True)
    return out


# ---- P5.1
R.node("P5.1a", "Residue classes of each rule and their Dirichlet densities", "units mod 40, 5, 28, 120")
dens = {}
for rn, (f, rule) in RULES.items():
    units = [r for r in range(f) if gcd(r, f) == 1]
    cl = [r for r in units if rule(r)]
    dens[rn] = Fr(len(cl), len(units))
    print("   %s mod %d: %d of %d classes %s" % (rn, f, len(cl), len(units), cl))
R.eq("densities", [dens[k] for k in "ABGC"], [Fr(1, 2), Fr(1, 2), Fr(1, 2), Fr(3, 8)])
R.obs("A 1/2 of 16 mod 40, B 1/2 of 4 mod 5, G 1/2 of 12 mod 28, C %s of 32 mod 120" % dens["C"])


def present(rn, l):
    if rn == "A":
        return l != 2 and jacobi(10, l) == -1 if l % 2 else kronecker(10, l) == -1
    if rn == "B":
        return jacobi(5, l) == -1 if l % 2 else kronecker(5, l) == -1
    if rn == "G":
        return jacobi(7, l) == -1 if l % 2 else kronecker(7, l) == -1
    return present("B", l) and l % 24 not in (7, 13)


R.node("P5.1b", "Observed presence counts against the densities", "primes l <= 10^6 and W")
oks = []
for rn in "ABGC":
    k_all = sum(present(rn, l) for l in P_ALL)
    k_w = sum(present(rn, l) for l in W)
    pb = binom_fast(k_w, len(W), dens[rn])
    oks.append(pb > ALPHA / 4)
    print("   %s: %d of %d (all primes), %d of %d on W = %s, density %s, binomial %s" % (rn, k_all, len(P_ALL), k_w, len(W), decimal_str(Fr(k_w, len(W)), 6), dens[rn], pexp(pb)))
R.eq("within band", oks, [True] * 4)
R.obs("A %d, B %d, G %d, C %d present of %d primes <= 10^6" % tuple([sum(present(rn, l) for l in P_ALL) for rn in "ABGC"] + [len(P_ALL)]))

R.node("P5.1c", "The two forms of C1 agree", "primes 7 <= l <= 10^6")
dis = [l for l in P_ALL if l >= 7 and (jacobi(5, l) == -1 and l % 24 not in (7, 13)) != (jacobi(5, l) == -1 and not (jacobi(-2 % l, l) == -1 and jacobi(-3 % l, l) == 1))]
R.eq("disagreements", dis, [])
R.obs("0 disagreements over %d primes" % len([l for l in P_ALL if l >= 7]))

# ---- P5.2
R.node("P5.2a", "Bright by (3/l) = +1 equals divides_some_star", "primes 5 <= l <= 5000")
bd = [l for l in P_ALL if 5 <= l <= 5000 and (jacobi(3, l) == 1) != divides_some_star(l)]
R.eq("disagreements", bd, [])
R.eq("2, 3 dark", [divides_some_star(2), divides_some_star(3)], [False, False])
R.obs("0 disagreements over %d primes; 2 and 3 divide no star number" % len([l for l in P_ALL if 5 <= l <= 5000]))

R.node("P5.2b", "Flag counts on W; recount in an independent prime set", "W")
PS = set(primes_upto(TOP))
alt = {"twin-lower": lambda l: l + 2 in PS, "twin-upper": lambda l: l - 2 in PS, "cousin-lower": lambda l: l + 4 in PS, "cousin-upper": lambda l: l - 4 in PS,
       "sexy-lower": lambda l: l + 6 in PS, "sexy-upper": lambda l: l - 6 in PS, "SG": lambda l: 2 * l + 1 in PS, "safe": lambda l: (l - 1) // 2 in PS, "bright": lambda l: divides_some_star(l) if l < 200 else jacobi(3, l) == 1}
fc = {fn: sum(flag(fn, l) for l in W) for fn in FLAGS}
fa = {fn: sum(alt[fn](l) for l in W) for fn in FLAGS}
R.eq("counts agree", fc, fa)
R.rec("twin-lower on W counts l <= 10^6 with l + 2 prime (partner may exceed 10^6): %d; P4's twin pairs with p + 2 <= 10^6 were 8169" % fc["twin-lower"])
R.obs("flags on W: %s" % fc)

# ---- P5.3
names = list(FLAGS)
R.node("P5.3a", "Fast Fisher and binomial equal the direct exact computations", "17 <= l <= 2000")
sub = [l for l in W if l <= 2000]
bad_f = bad_b = 0
for rn, (f, rule) in RULES.items():
    for fn in names:
        a, b, c, d = table(rule, fn, sub)
        if fisher_fast(a, b, c, d) != fisher_two_sided(a, b, c, d):
            bad_f += 1
        pr = predict(rule, fn, lcm(f, 30030))
        if binom_fast(a, a + c, pr) != binom_direct(a, a + c, pr):
            bad_b += 1
R.eq("Fisher mismatches", bad_f, 0)
R.eq("binomial mismatches", bad_b, 0)
R.obs("36 of 36 Fisher and 36 of 36 binomial values equal on %d primes" % len(sub))

R.node("P5.3b", "Predictions with Q = lcm(f, 30030) equal those with Q' = lcm(f, 210); (B, twin-lower) = 1/3", "36 pairs")
PRED = {}
agree = 0
for rn, (f, rule) in RULES.items():
    for fn in names:
        p1 = predict(rule, fn, lcm(f, 30030)); p2 = predict(rule, fn, lcm(f, 210))
        PRED[rn, fn] = p1
        agree += p1 == p2
print("   predicted(R | F): " + "; ".join("%s|%s %s" % (rn, fn, PRED[rn, fn]) for rn in "ABGC" for fn in names))
R.eq("agree", agree, 36)
R.eq("(B, twin-lower)", PRED["B", "twin-lower"], Fr(1, 3))
R.obs("36 of 36 agree; (B, twin-lower) = %s; (C, twin-lower) = %s" % (PRED["B", "twin-lower"], PRED["C", "twin-lower"]))

R.node("P5.3c", "36 Fisher tests on W; every association checked against the sieve prediction", "W, m = 36")
cond = {k: v[0] for k, v in RULES.items()}
res = pipeline({k: v[1] for k, v in RULES.items()}, names, W, 36, cond)
assoc = [k for k, v in res.items() if v["lab"] == "association in window"]
left = [k for k in assoc if res[k]["lab2"] == "left over"]
R.eq("left over", left, [])
R.obs("%d of 36 associations in window, %d explained by the sieve, %d left over; independent: %d" % (len(assoc), len(assoc) - len(left), len(left), 36 - len(assoc)))

R.node("P5.3d", "Brightness against presence (U02-register-V-VII:0007) on W", "W, m = 36")
bl = [res[rn, "bright"]["lab"] for rn in "ABGC"]
R.eq("labels", bl, ["independent in window"] * 4)
R.obs("A, B, G, C x bright: %s; predicted(R | bright) = %s" % (bl, [str(PRED[rn, "bright"]) for rn in "ABGC"]))

# ---- P5.4
R.node("P5.4a", "Permuted rules: no association", "W, m = 36")
x = 1
idx = list(range(len(W)))
for i in range(len(W) - 1, 0, -1):
    x = (6364136223846793005 * x + 1442695040888963407) % (1 << 64)
    j = x % (i + 1)
    idx[i], idx[j] = idx[j], idx[i]
perm = {W[i]: W[idx[i]] for i in range(len(W))}
prules = {k + "perm": (lambda rule: (lambda l: rule(perm[l]) if l in perm else rule(l)))(v[1]) for k, v in RULES.items()}
rp = pipeline(prules, names, W, 36, None, quiet=True)
pa = [k for k, v in rp.items() if v["lab"] != "independent in window"]
R.eq("associations", pa, [])
R.obs("%d of 36 independent; smallest Fisher p %s" % (36 - len(pa), pexp(min(v["pf"] for v in rp.values()))))

R.node("P5.4b", "Fake characters a = 2, 3, 6, 11, 13: none left over", "W, m = 45")
fakes = {"(%d/l)" % a: (lambda a: (lambda l: jacobi(a, l) == -1))(a) for a in (2, 3, 6, 11, 13)}
fcond = {"(2/l)": 8, "(3/l)": 12, "(6/l)": 24, "(11/l)": 44, "(13/l)": 13}
rf = pipeline(fakes, names, W, 45, fcond)
fa_ = [k for k, v in rf.items() if v["lab"] == "association in window"]
fl = [k for k in fa_ if rf[k]["lab2"] == "left over"]
R.eq("left over", fl, [])
R.obs("%d associations, %d explained by the sieve, %d left over, %d independent" % (len(fa_), len(fa_) - len(fl), len(fl), 45 - len(fa_)))

R.node("P5.4c", "Planted association is found and left over", "W, twin-lower")
B = RULES["B"][1]
planted = {"Pl": lambda l: B(l) or (flag("twin-lower", l) and l % 4 == 1)}
rpl = pipeline(planted, ["twin-lower"], W, 1, {"Pl": 5}, pred_rule={"Pl": B})
v = rpl["Pl", "twin-lower"]
R.eq("Fisher label", v["lab"], "association in window")
R.eq("band label", v.get("lab2"), "left over")
R.obs("planted: Fisher %s; observed %s vs predicted %s, binomial %s: %s" % (pexp(v["pf"]), decimal_str(v["obs"], 6), v["pred"], pexp(v["pb"]), v["lab2"]))

# ---- P5.5
R.node("P5.5a", "Lane footprint for S6 and 17, 19, 23; L9", "l in S6 and 17, 19, 23")
for l in S6 + [17, 19, 23]:
    sy = [kronecker(10, l), kronecker(5, l), kronecker(7, l)]
    print("   l = %2d: (10/l), (5/l), (7/l) = %s, l mod 24 = %2d, present %s, flags %s, in {5,7,11}: %s" % (l, sy, l % 24, [rn for rn in "ABGC" if present(rn, l)], [fn for fn in names if flag(fn, l)], l in (5, 7, 11)))
R.eq("l = 5 symbols", [kronecker(10, 5), kronecker(5, 5)], [0, 0])
R.eq("l = 5 absent", [present(rn, 5) for rn in "ABC"], [False, False, False])
R.eq("l = 7 symbol and G absent", [kronecker(7, 7), present("G", 7)], [0, False])
R.rec("l = 2: the register's Legendre symbol is not defined; the Kronecker values are printed above")
R.obs("L9: (10/5) = (5/5) = 0, (7/7) = 0; A, B, C absent at 5 and G absent at 7")


def pf(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            if d not in out:
                out.append(d)
            n //= d
        d += 1
    if n > 1 and n not in out:
        out.append(n)
    return out


R.node("P5.5b", "Conductor primes lie in {2,3,5,7}; symbols in register presence and sign records", "conductors; U01 and U02 records")
cp = sorted({q for f in (40, 5, 28, 120) for q in pf(f)})
R.eq("conductor primes", cp, [2, 3, 5, 7])
pat = re.compile(r"\((−|-)?\s*(\d+)\s*/\s*(ℓ|l|\\ell)\)")
T2 = os.path.join(os.path.dirname(HERE), "..", "work", "t2")
rs, anyd = {}, {}
for fn_ in sorted(glob.glob(os.path.join(T2, "U0[12]-*.records.jsonl"))):
    for line in open(fn_):
        r = json.loads(line)
        s = r.get("statement") or ""
        ds = [int(m.group(2)) * (-1 if m.group(1) else 1) for m in pat.finditer(s)]
        for d in ds:
            anyd.setdefault(d, []).append(r["rid"])
        if re.search(r"closure law|sign|presence", s, re.I):
            for d in ds:
                rs.setdefault(d, []).append(r["rid"])
prs = sorted({q for d in rs for q in pf(abs(d))})
R.eq("prime factors of symbols in presence/sign records", [q for q in prs if q not in (2, 3, 5, 7)], [])
for d in sorted(anyd):
    print("   (%d/l): %d records, first %s; in presence/sign records: %s" % (d, len(anyd[d]), anyd[d][0], d in rs))
R.rec("symbols anywhere in U01/U02: %s; with 11 or 13 in d: %s" % (sorted(anyd), {d: anyd[d][:3] for d in anyd if any(q in (11, 13) for q in pf(abs(d)))}))
R.obs("conductor primes %s; presence/sign symbols d = %s with primes %s; 13 appears only in %s" % (cp, sorted(rs), prs, [anyd[d][:2] for d in anyd if 13 in pf(abs(d))]))

R.node("P5.6a", "Rules re-read in the upload text 76fe3f32", "upload")
R.blocked("the upload 76fe3f32 (Working laws) is not present in this session")
R.obs("not run: input absent")
print("  elapsed %d ms" % ((time.monotonic_ns() - t0) // 10 ** 6))
R.finish()
