"""P3: von Staudt-Clausen, Bernoulli denominators, level-one dimensions, Delta and tau, lane weights p - 1. Offline exact-integer batch (not a CRAM run)."""
import os, sys, time
from fractions import Fraction as Fr
from math import comb, gcd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto, jacobi

R = Run("P3", "offline exact-integer batch (not a CRAM run)")
S6 = [2, 3, 5, 7, 11, 13]
M = 30030
KB = 120
NT = 2500
t0 = time.monotonic_ns()
PR = primes_upto(10000)
PRS = set(PR)


def bern_rec(n, binom=lambda m, j: comb(m + 1, j), div=lambda m: m + 1):
    B = [Fr(1)]
    for m in range(1, n + 1):
        s = sum(binom(m, j) * B[j] for j in range(m))
        B.append(Fr(-s, 1) / div(m))
    return B


def bern_at(n):
    out, A = [], []
    for m in range(n + 1):
        A.append(Fr(1, m + 1))
        for j in range(m, 0, -1):
            A[j - 1] = j * (A[j - 1] - A[j])
        out.append(A[0])
    return out


def vsc(k):
    return [p for p in PR if p <= k + 1 and k % (p - 1) == 0]


def prod(xs):
    r = 1
    for x in xs:
        r *= x
    return r


def support(n):
    return [p for p in PR if p <= n and n % p == 0]


# ---- P3.1
B = bern_rec(KB)
R.node("P3.1a", "B_0..B_120 by the recurrence; known values; odd B vanish", "k <= 120")
R.eq("B_12", B[12], Fr(-691, 2730))
R.eq("B_2..B_10", [B[k] for k in (2, 4, 6, 8, 10)], [Fr(1, 6), Fr(-1, 30), Fr(1, 42), Fr(-1, 30), Fr(5, 66)])
R.eq("B_1", B[1], Fr(-1, 2))
R.eq("odd k in [3,120] with B_k != 0", [k for k in range(3, KB + 1, 2) if B[k] != 0], [])
R.obs("B_12 = %s; B_60 numerator has %d digits; D_60 = %d" % (B[12], len(str(abs(B[60].numerator))), B[60].denominator))

AT = bern_at(40)
R.node("P3.1b", "Akiyama-Tanigawa oracle equals the recurrence for k <= 40 except k = 1", "k <= 40")
dis = [k for k in range(41) if k != 1 and AT[k] != B[k]]
R.eq("disagreements", dis, [])
R.rec("k = 1: recurrence %s, Akiyama-Tanigawa %s (conventions)" % (B[1], AT[1]))
R.obs("%d of 40 agree; B_1 = %s vs %s" % (40 - len(dis), B[1], AT[1]))

R.node("P3.1c", "von Staudt-Clausen: D_k = prod{p : (p-1) | k} and B_k + sum 1/p integral, every even k <= 120", "even k in [2,120]")
ev = list(range(2, KB + 1, 2))
c1 = sum(B[k].denominator == prod(vsc(k)) for k in ev)
c2 = sum((B[k] + sum(Fr(1, p) for p in vsc(k))).denominator == 1 for k in ev)
R.eq("D_k = prod", c1, 60)
R.eq("B_k + sum 1/p integer", c2, 60)
R.obs("%d of 60 denominators; %d of 60 integral sums" % (c1, c2))

R.node("P3.1d", "Mutants: rule p | k; recurrence with C(m, j); B_12 with 2310", "k <= 120")
mk1 = [k for k in ev if prod([p for p in PR if p <= k and k % p == 0]) != B[k].denominator]
R.mutant("rule p | k", bool(mk1), "first disagreement k = %s (prediction 2)" % (mk1[:1]))
Bm = bern_rec(40, binom=lambda m, j: comb(m, j), div=lambda m: m)
mk2 = [k for k in range(2, 41) if Bm[k] != AT[k]]
R.mutant("recurrence C(m, j)", bool(mk2), "first disagreement k = %s" % mk2[:1])
b12 = Fr(-691, 2310)
mk3 = b12.denominator != prod(vsc(12)) or (b12 + sum(Fr(1, p) for p in vsc(12))).denominator != 1
R.mutant("B_12 = -691/2310", mk3, "denominator 2310 vs rule %d" % prod(vsc(12)))
R.obs("rule p | k first differs at k = %s; C(m, j) recurrence first differs at k = %s; 2310 refused" % (mk1[0], mk2[0]))

# ---- P3.2
R.node("P3.2a", "D_12 = 2730, VSC(12) = S6 minus {11}, 2730 * 11 = M", "k = 12")
R.eq("D_12", B[12].denominator, 2730)
R.eq("VSC(12)", vsc(12), [2, 3, 5, 7, 13])
R.eq("S6 minus VSC(12)", [p for p in S6 if p not in vsc(12)], [11])
R.eq("2730 * 11", 2730 * 11, M)
R.eq("divmod(M, 2730)", divmod(M, 2730), (11, 0))
R.obs("D_12 = %d = %s; %d * 11 = %d" % (B[12].denominator, vsc(12), B[12].denominator, B[12].denominator * 11))

R.node("P3.2b", "Smallest even k with S6 in VSC(k) is 60; VSC(60); D_60 = 56786730 = 30030 * 31 * 61", "even k <= 120")
k60 = [k for k in ev if set(S6) <= set(vsc(k))]
R.eq("smallest k", k60[0], 60)
R.eq("VSC(60)", vsc(60), [2, 3, 5, 7, 11, 13, 31, 61])
R.eq("D_60", B[60].denominator, 56786730)
R.eq("D_60 / 30030", divmod(B[60].denominator, M), (1891, 0))
R.eq("1891", 31 * 61, 1891)
R.obs("smallest k = %d; VSC(60) = %s; D_60 = %d = 30030 * %d" % (k60[0], vsc(60), B[60].denominator, B[60].denominator // M))

R.node("P3.2c", "No D_k has support exactly S6; S6 in VSC(k) forces 31 * 61 | D_k", "Bernoulli k <= 120; rule k <= 6000")
bad1 = [k for k in ev if support(B[k].denominator) == S6]
R.eq("Bernoulli window, support = S6", bad1, [])
ev2 = list(range(2, 6001, 2))
bad2 = [k for k in ev2 if vsc(k) == S6]
full = [k for k in ev2 if set(S6) <= set(vsc(k))]
bad3 = [k for k in full if prod(vsc(k)) % (31 * 61)]
R.eq("rule window, support = S6", bad2, [])
R.eq("S6 in VSC(k) without 31 * 61", bad3, [])
R.rec("above k = 120 the rule prod{p : (p-1) | k} is used as a formula (the theorem's statement); inside k <= 120 P3.1c makes it exact")
R.obs("0 of 60 Bernoulli weights and 0 of %d rule weights have support S6; %d weights contain S6, all with 31 * 61" % (len(ev2), len(full)))

R.node("P3.2d", "Lane-membership counts over even k <= 120; 11 without 13; first k with 11", "even k in [2,120]")
cnt = {p: sum(p in vsc(k) for k in ev) for p in S6}
R.eq("counts", cnt, {2: 60, 3: 60, 5: 30, 7: 20, 11: 12, 13: 10})
w11 = [k for k in ev if 11 in vsc(k) and 13 not in vsc(k)]
R.eq("11 in, 13 out", len(w11), 10)
R.eq("first k with 11", [k for k in ev if 11 in vsc(k)][0], 10)
print("  table k: lanes of S6 in VSC(k)")
for k in range(2, 61, 2):
    print("   %3d %s" % (k, "".join(("%3d" % p) if p in vsc(k) else "  ." for p in S6)))
R.obs("counts %s; 11 without 13 at %s; first k with 11 = 10" % (cnt, w11))

R.node("P3.2e", "Recorded: the even k <= 60 with 11 | D_k", "even k <= 60")
l11 = [k for k in range(2, 61, 2) if B[k].denominator % 11 == 0]
R.rec("11 | D_k at k = %s; 11 does not divide D_k at the other %d even k <= 60" % (l11, 30 - len(l11)))
R.eq("11 does not divide D_12", B[12].denominator % 11 != 0, True)
R.obs("11 | D_k at k = %s (D_10 = %d); 11 does not divide D_12 = 2730" % (l11, B[10].denominator))


# ---- P3.3
def dimM(k):
    if k < 0 or k % 2:
        return 0
    return k // 12 if k % 12 == 2 else k // 12 + 1


def dimS(k):
    if k % 2 or k < 4:
        return 0
    return dimM(k) - 1


def mono(k):
    return sum(1 for a in range(k // 4 + 1) if (k - 4 * a) >= 0 and (k - 4 * a) % 6 == 0)


R.node("P3.3a", "Cusp dimensions at the lane weights p - 1 are 0,0,0,0,0,1 and dim M is 0,0,1,1,1,2", "weights 1, 2, 4, 6, 10, 12")
R.eq("dim S_{p-1}", [dimS(p - 1) for p in S6], [0, 0, 0, 0, 0, 1])
R.eq("dim M_{p-1}", [dimM(p - 1) for p in S6], [0, 0, 1, 1, 1, 2])
R.obs("dim S %s; dim M %s at weights %s" % ([dimS(p - 1) for p in S6], [dimM(p - 1) for p in S6], [p - 1 for p in S6]))

R.node("P3.3b", "Oracle: monomials E4^a E6^b give dim M_k for every even k <= 120", "even k in [0,120]")
dd = [k for k in range(0, KB + 1, 2) if mono(k) != dimM(k)]
R.eq("disagreements", dd, [])
R.obs("%d of 61 weights agree" % (61 - len(dd)))

R.node("P3.3c", "The even k <= 120 with dim S_k = 0 are {0, 2, 4, 6, 8, 10, 14}", "even k in [0,120]")
z = [k for k in range(0, KB + 1, 2) if dimS(k) == 0]
R.eq("set", z, [0, 2, 4, 6, 8, 10, 14])
R.obs("dim S_k = 0 at k = %s; dim S_16 = %d" % (z, dimS(16)))

R.node("P3.3d", "Primes p >= 5 with dim S_{p-1} = 0 are {5, 7, 11}; 13 is the first prime with dim S_{p-1} > 0", "primes p <= 1000")
pp = [p for p in PR if p <= 1000]
R.eq("p >= 5, dim 0", [p for p in pp if p >= 5 and dimS(p - 1) == 0], [5, 7, 11])
R.eq("first p with dim > 0", [p for p in pp if dimS(p - 1) > 0][0], 13)
R.obs("p >= 5 with dim S_{p-1} = 0: %s; first with dim > 0: 13 (dim S_12 = %d)" % ([p for p in pp if p >= 5 and dimS(p - 1) == 0], dimS(12)))


# ---- P3.4
def mul(a, b, L):
    out = [0] * L
    nb = [(j, y) for j, y in enumerate(b[:L]) if y]
    for i, x in enumerate(a[:L]):
        if x:
            lim = L - i
            for j, y in nb:
                if j >= lim:
                    break
                out[i + j] += x * y
    return out


L = NT
E3 = [0] * L
k = 0
while k * (k + 1) // 2 < L:
    E3[k * (k + 1) // 2] += (-1) ** k * (2 * k + 1)
    k += 1
E6 = mul(E3, E3, L); E12 = mul(E6, E6, L); E24 = mul(E12, E12, L)
tau = [0] + E24[:NT]
P = [0] * L
k = 0
while True:
    hit = False
    for g in (k * (3 * k - 1) // 2, k * (3 * k + 1) // 2) if k else (0,):
        if g < L:
            P[g] += (-1) ** k
            hit = True
    if not hit:
        break
    k += 1
P2 = mul(P, P, L); P4 = mul(P2, P2, L); P8 = mul(P4, P4, L); P16 = mul(P8, P8, L); P24 = mul(P16, P8, L)
tau2 = [0] + P24[:NT]
print("  tau series built in %d ms" % ((time.monotonic_ns() - t0) // 10 ** 6))
R.node("P3.4a", "tau(n), n <= 2500, by two routes; known values", "n <= 2500")
R.eq("routes agree", sum(tau[n] == tau2[n] for n in range(1, NT + 1)), NT)
R.eq("tau(1..10)", tau[1:11], [1, -24, 252, -1472, 4830, -6048, -16744, 84480, -113643, -115920])
R.eq("tau(11), tau(13)", (tau[11], tau[13]), (534612, -577738))
R.obs("2500 of 2500 agree; tau(11) = %d; tau(13) = %d; tau(2500) = %d" % (tau[11], tau[13], tau[2500]))

R.node("P3.4b", "Multiplicativity, Hecke recursion at prime powers, Deligne bound; corrupted copy refused", "n <= 2500")
pairs = [(m, n) for m in range(2, NT + 1) for n in range(m + 1, NT // m + 1) if m * n <= NT and gcd(m, n) == 1]
mm = [(m, n) for m, n in pairs if tau[m * n] != tau[m] * tau[n]]
R.eq("multiplicative pairs failing", mm, [])
hk = []
nh = 0
for p in PR:
    if p * p > NT:
        break
    q = p
    while q * p <= NT:
        nh += 1
        if tau[q * p] != tau[p] * tau[q] - p ** 11 * tau[q // p]:
            hk.append(q * p)
        q *= p
R.eq("Hecke prime-power failures", hk, [])
pl = [p for p in PR if p <= NT]
dl = [p for p in pl if tau[p] ** 2 > 4 * p ** 11]
R.eq("Deligne bound failures", dl, [])
tc = tau[:]; tc[1000] += 1
caught = any(tc[m * n] != tc[m] * tc[n] for m, n in pairs if m * n == 1000)
R.mutant("tau(1000) + 1", caught, "pairs with product 1000: %d" % sum(1 for m, n in pairs if m * n == 1000))
R.obs("%d coprime pairs, %d prime powers, %d primes: 0 failures; mutant refused" % (len(pairs), nh, len(pl)))

DIV = [[] for _ in range(NT + 1)]
for d in range(1, NT + 1):
    for m in range(d, NT + 1, d):
        DIV[m].append(d)


def sig(b, n, mod):
    return sum(pow(d, b, mod) for d in DIV[n]) % mod


def v2(x):
    if x == 0:
        return 99
    c = 0
    while x % 2 == 0:
        x //= 2; c += 1
    return c


R.node("P3.4c", "Seven classical congruences as remembered", "n <= 2500 (sub-window n <= 2000 printed)")
forms = [("(i) mod 691 sigma_11", 691, lambda n: sig(11, n, 691), lambda n: True),
         ("(ii) mod 7 n sigma_3", 7, lambda n: n * sig(3, n, 7), lambda n: True),
         ("(iii) mod 5 n sigma_1", 5, lambda n: n * sig(1, n, 5), lambda n: True),
         ("(iv) mod 25 n sigma_9", 25, lambda n: n * sig(9, n, 25), lambda n: True),
         ("(v) mod 27 n^2 sigma_7, n prime to 3", 27, lambda n: n * n * sig(7, n, 27), lambda n: n % 3 != 0),
         ("(vi) mod 256 sigma_11, n = 1 mod 8", 256, lambda n: sig(11, n, 256), lambda n: n % 8 == 1),
         ("(vii) mod 23 zero at non-residues", 23, lambda n: 0, lambda n: n % 23 != 0 and jacobi(n, 23) == -1)]
summ = []
for lab, mod, rhs, dom in forms:
    ns = [n for n in range(1, NT + 1) if dom(n)]
    fl = [n for n in ns if (tau[n] - rhs(n)) % mod]
    f2 = [n for n in fl if n <= 2000]
    R.gate(lab, not fl, "%d values; first failing n = %s; failures n <= 2000: %d" % (len(ns), fl[:1], len(f2)))
    summ.append("%s %s" % (lab.split()[0], "holds" if not fl else "first fails at n = %d" % fl[0]))
v5 = [n for n in range(1, NT + 1) if (tau[n] - n * n * sig(7, n, 27)) % 27]
R.rec("(v) on all n (3 | n included): %d failures, first %s" % (len(v5), v5[:3]))
mv = min(v2(tau[n] - sum(d ** 11 for d in DIV[n])) for n in range(1, NT + 1, 8))
R.rec("(vi) least 2-adic valuation of tau(n) - sigma_11(n) over n = 1 mod 8, n <= 2500: %d" % mv)
summ.append("least 2-adic valuation on n = 1 mod 8: %d" % mv)
R.obs("; ".join(summ))

R.node("P3.4d", "Form search tau(n) = n^a sigma_b(n) mod l and the vanishing form, l in {2,3,5,7,11,13,23,691}", "n <= 2500 prime to l")


def search(series, l, allN=False):
    ns = [n for n in range(1, NT + 1) if allN or n % l]
    tv = [series[n] % l for n in ns]
    hold = []
    for a in range(l):
        pa = [pow(n, a, l) for n in ns]
        for b in range(1, 2 * l + 1, 2):
            ok = True
            for i, n in enumerate(ns):
                if (pa[i] * sig(b, n, l) - tv[i]) % l:
                    ok = False
                    break
            if ok:
                hold.append((a, b))
    return hold


def vanish(series, l):
    if l == 2:
        return None
    ns = [n for n in range(1, NT + 1) if n % l and jacobi(n, l) == -1]
    return all(series[n] % l == 0 for n in ns)


res = {}
for l in (2, 3, 5, 7, 11, 13, 23, 691):
    h = search(tau, l)
    ha = search(tau, l, True) if l <= 23 else None
    vz = vanish(tau, l)
    res[l] = (h, vz)
    print("  l = %d: %d forms hold on n prime to l; first %s; on all n: %s; vanishing at non-residues: %s" % (l, len(h), h[:12], ha if ha is None else len(ha), vz))
exp_ok = all(res[l][0] for l in (2, 3, 5, 7, 691)) and res[23][1] is True and not res[23][0] and not res[11][0] and not res[13][0] and not res[11][1] and not res[13][1]
R.gate("brief pattern", exp_ok, "counts %s; vanishing %s" % ({l: len(v[0]) for l, v in res.items()}, {l: v[1] for l, v in res.items()}))
plant = [0] + [n ** 3 * sum(d ** 5 for d in DIV[n]) for n in range(1, NT + 1)]
c11 = (3, 5) in search(plant, 11); c13 = (3, 5) in search(plant, 13)
R.gate("control planted n^3 sigma_5 found at 11 and 13", c11 and c13, "l = 11: %s; l = 13: %s" % (c11, c13))
R.obs("forms per l %s; vanishing form holds at %s; l = 11 and 13: 0 forms" % ({l: len(v[0]) for l, v in res.items()}, [l for l, v in res.items() if v[1]]))

R.node("P3.4e", "tau(p) mod p on S6; primes p <= 2500 with p | tau(p)", "p <= 2500")
tm = [tau[p] % p for p in S6]
R.eq("tau(p) mod p, p in S6", tm, [0, 0, 0, 0, 1, 8])
nonord = [p for p in pl if tau[p] % p == 0]
R.eq("p | tau(p)", nonord, [2, 3, 5, 7, 2411])
R.obs("tau(p) mod p on S6 = %s; p | tau(p) for p <= 2500: %s" % (tm, nonord))

# ---- P3.5
R.node("P3.5a", "lcm of the lane weights is 60; primes with (p-1) | 60", "divisors of 60")
lc = 1
for p in S6:
    lc = lc * (p - 1) // gcd(lc, p - 1)
R.eq("lcm", lc, 60)
d60 = [d for d in range(1, 61) if 60 % d == 0]
p60 = [d + 1 for d in d60 if d + 1 in PRS]
R.eq("primes", p60, [2, 3, 5, 7, 11, 13, 31, 61])
R.eq("beyond 13", [p for p in p60 if p > 13], [31, 61])
R.obs("lcm = %d; %d divisors; primes %s" % (lc, len(d60), p60))

R.node("P3.5b", "Recorded: even k <= 120 with VSC(k) inside S6", "even k <= 120")
inside = [k for k in ev if set(vsc(k)) <= set(S6)]
R.rec("k = %s; largest %d" % (inside, inside[-1]))
R.eq("Bernoulli check: support(D_k) inside S6 at those k", [k for k in inside if not set(support(B[k].denominator)) <= set(S6)], [])
R.obs("%d weights: %s; largest %d" % (len(inside), inside, inside[-1]))

R.node("P3.6a", "Anchor re-read of the cited records in the upload texts", "uploads")
R.blocked("the uploads Prime_family_forced and the skill text are not present in this session")
R.obs("not run: inputs absent")
print("  elapsed %d ms" % ((time.monotonic_ns() - t0) // 10 ** 6))
R.finish()
