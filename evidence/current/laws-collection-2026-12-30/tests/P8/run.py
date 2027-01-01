"""P8: order 34 and the outer primes against S6; the Dresden sister 11960 and configuration; readability of the 426 targets.
CRAM run: the contract module (repo AGENTS.md) is loaded unchanged through cram_preflight; every configuration is preflighted (setup print and the four
controls T05, T08b, O8, T03f) before any reading. P8.1 is offline arithmetic. Exact integers only; no K stored; no Garner / mixed radix; inverses only inside the module."""
import json, os, sys
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cram_preflight as PF
from gatekit import Run
from nt import primes_upto, kronecker

R = Run("P8", "CRAM run with offline exact-integer parts")
S6 = [2, 3, 5, 7, 11, 13]
M = 30030
OUT = [17, 19, 23, 31, 37, 61, 71, 73]
PR = primes_upto(1000)
PS = set(PR)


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


bright = lambda p: p >= 5 and p % 12 in (1, 11)

# ---- P8.1 [offline]
R.node("P8.1a", "Outer primes: bright/dark, neighbours, alpha, p -+ 1 lanes, characters [offline]", "17, 19, 23, 31, 37, 61, 71, 73")
pool = set(S6 + OUT)
for p in OUT:
    nb = {g: [q for q in (p - g, p + g) if q in pool] for g in (2, 4, 6)}
    print("   p = %2d mod12 %2d %s | twin %s cousin %s sexy %s | alpha %2d | p-1 = %s lanes %s | p+1 = %s lanes %s | (5/p) %2d (10/p) %2d (7/p) %2d" % (
        p, p % 12, "bright" if bright(p) else "dark", nb[2], nb[4], nb[6], alpha(p), factor(p - 1), sorted(set(factor(p - 1)) & set(S6)),
        factor(p + 1), sorted(set(factor(p + 1)) & set(S6)), kronecker(5, p), kronecker(10, p), kronecker(7, p)))
R.eq("bright", [p for p in OUT if bright(p)], [23, 37, 61, 71, 73])
R.eq("dark", [p for p in OUT if not bright(p)], [17, 19, 31])
R.eq("alpha", [alpha(p) for p in OUT], [9, 18, 24, 30, 19, 15, 70, 37])
R.eq("lanes dividing p - 1", [sorted(set(factor(p - 1)) & set(S6)) for p in OUT], [[2], [2, 3], [2, 11], [2, 3, 5], [2, 3], [2, 3, 5], [2, 5, 7], [2, 3]])
R.obs("bright %s; dark %s; alpha %s; 23 - 1 = 2 * 11, 23 + 1 = 2^3 * 3" % ([p for p in OUT if bright(p)], [p for p in OUT if not bright(p)], [alpha(p) for p in OUT]))

R.node("P8.1b", "(17, 19) is the first twin pair above 13; none of the eight is in {5, 7, 11} (P2.2b) [offline]", "primes <= 1000; P2 result")
tw = [(p, p + 2) for p in PR if p + 2 in PS]
i = tw.index((11, 13))
R.eq("next twin pair after (11, 13)", tw[i + 1], (17, 19))
try:
    st = {c["id"]: c["status"] for c in json.load(open(os.path.join(os.path.dirname(HERE), "P2", "result.json")))["criteria"]}.get("P2.2b", "missing")
except OSError:
    st = "missing"
R.eq("P2.2b", st, "PASS")
R.obs("twin pairs %s; next after (11, 13) is %s; P2.2b %s" % (tw[:6], tw[i + 1], st))

R.node("P8.1c", "Dresden numbers factor over {2,3,5,7} and {13, 23, 73}, all bright (U02-register-V-VII:0046) [offline]", "seven numbers")
DN = [260, 365, 584, 780, 819, 11960, 18980]
fs = {n: factor(n) for n in DN}
outer = sorted({q for f in fs.values() for q in f if q > 7})
for n in DN:
    print("   %5d = %s" % (n, fs[n]))
R.eq("outer factors", outer, [13, 23, 73])
R.eq("all bright", [bright(q) for q in outer], [True, True, True])
R.obs("outer factors %s, residues mod 12 %s" % (outer, [q % 12 for q in outer]))

# ---- P8.2 [CRAM]
print("\n##### PREFLIGHT (setup print + T05, T08b, O8, T03f) #####", flush=True)
FIVE = (260, 365, 584, 819, 242)
DRES = (260, 365, 584, 819, 242, 11960, 36, 530, 23, 37)
C, cD = PF.preflight("C_dresden: Dresden sisters + declared coprime 23, 37 + extension (17, 19)", DRES, (17, 19), carried=(23, 37),
                     reads=("readable / transduce over the 426 targets",))
_, c5 = PF.preflight("C_five: five sisters (order-34 negative control, b = 2p table)", FIVE, reads=("transduce 34 refusal", "transduce 22", "readable 2p"))
_, c17 = PF.preflight("C_ext17: five sisters + extension 17", FIVE, (17,), reads=("transduce 34",))
_, c34 = PF.preflight("C_sis34: five sisters + sister 34", FIVE + (34,), reads=("transduce 34",))
_, c61 = PF.preflight("C_60061: five sisters + sister 60061", FIVE + (60061,), reads=("readable 34",))
_, c51 = PF.preflight("C_51: five sisters + sister 51", FIVE + (51,), reads=("readable 34",))
CV = C.ContractViolation

R.node("P8.2a", "11960 = 2^3 5 13 23; d = 130; reduced 92 = 4 * 23; 46 * 260 = 920 * 13", "11960")
R.eq("factor", factor(11960), [2, 2, 2, 5, 13, 23])
R.eq("d", gcd(M, 11960), 130)
R.eq("lanes of d", [p for p in S6 if 130 % p == 0], [2, 5, 13])
R.eq("reduced", 11960 // 130, 92)
R.eq("23 does not divide d", 130 % 23 != 0, True)
R.eq("46 * 260, 920 * 13", (46 * 260, 920 * 13), (11960, 11960))
R.obs("11960 = %s; d = %d (lanes 2, 5, 13); reduced modulus %d = 4 * 23" % (factor(11960), gcd(M, 11960), 11960 // 130))

R.node("P8.2b", "Dresden configuration preflight: coverage and the four controls", "C_dresden")
R.eq("guarded", cD.guarded, S6)
R.gate("four controls ran and passed", True, "preflight returned (it raises SystemExit otherwise)")
R.obs("guarded %s; R = %d; reduced moduli %s" % (cD.guarded, cD.R, [a // gcd(M, a) for a in DRES + (17, 19)]))

T426 = list(range(1, 421)) + [484, 1955, 2920, 11960, 37960, 60061]
x = 1
SRC = list(range(2048))
for _ in range(2048):
    x = (6364136223846793005 * x + 1442695040888963407) % (1 << 64)
    SRC.append(x % 10 ** 12)


def sweep(cfg, targets):
    bad, refused_ok, nread = 0, 0, 0
    readable = [b for b in targets if cfg.readable(b)]
    unread = [b for b in targets if not cfg.readable(b)]
    st0 = C.State.ingest(cfg, 7, "p8", 0)
    for b in unread:
        try:
            st0.transduce(b)
        except CV as e:
            refused_ok += ("declare a sister at %d" % C.sister_for(b)) in str(e)
    for k, X in enumerate(SRC):
        st = C.State.ingest(cfg, X, "p8", k)
        for b in readable:
            nread += 1
            bad += st.transduce(b) != X % b
    return readable, unread, bad, refused_ok, nread


R.node("P8.2c", "Readability of the 426 targets under the Dresden configuration; transduce = X mod b; refusals name sister_for", "4096 sources")
rd, ur, bad, rok, nread = sweep(cD, T426)
six = {b: cD.readable(b) for b in (2920, 11960, 37960, 484, 1955, 60061)}
R.eq("named six", six, {2920: True, 11960: True, 37960: True, 484: False, 1955: False, 60061: False})
R.eq("transduce disagreements", bad, 0)
R.eq("refusals naming sister_for", rok, len(ur))
R.rec("readable among 1..420: %d; unreadable among 1..420: %s" % (sum(1 for b in rd if b <= 420), [b for b in ur if b <= 420][:60]))
R.obs("%d of 426 readable (%d of 1..420); %d transductions, 0 disagreements; %d refusals, all naming sister_for; 484 -> sister %d" % (len(rd), sum(1 for b in rd if b <= 420), nread, len(ur), C.sister_for(484)))

# ---- P8.3 [CRAM]
R.node("P8.3a", "transduce(34): refused on five sisters naming 17; accepted with extension 17 or sister 34", "4096 sources")
msg = ""
try:
    C.State.ingest(c5, 7, "p8", 0).transduce(34)
except CV as e:
    msg = str(e)
R.eq("h_34", (gcd(M, 34), 34 // gcd(M, 34)), (2, 17))
R.gate("five sisters refuse 34", "declare a sister at 17" in msg, msg)
okc = []
for cfg in (c17, c34):
    _, _, b2, _, n2 = sweep(cfg, [34])
    okc.append((b2, n2))
R.eq("extension 17, sister 34: disagreements", [b for b, _ in okc], [0, 0])
R.obs("refused: '%s'; ext 17 and sister 34: %s transductions, 0 disagreements" % (msg[:90], [n for _, n in okc]))

R.node("P8.3b", "22 is in-basis: h = 1, transduce(22) = X mod 22 with no sister", "4096 sources")
_, _, b3, _, n3 = sweep(c5, [22])
R.eq("h_22", 22 // gcd(M, 22), 1)
R.eq("disagreements", b3, 0)
R.obs("h_22 = 1; %d transductions, 0 disagreements" % n3)

R.node("P8.3c", "b = 2p, p <= 50, on five sisters: readable exactly for p in S6", "p prime <= 50")
rows = [(p, 2 * p // gcd(M, 2 * p), c5.readable(2 * p), C.sister_for(2 * p)) for p in PR if p <= 50]
for r in rows:
    print("   b = %3d h = %2d readable %-5s sister_for %d" % (2 * r[0], r[1], r[2], r[3]))
R.eq("readable p", [r[0] for r in rows if r[2]], S6)
R.eq("others: h = p = sister_for", [r[0] for r in rows if not r[2] and not (r[1] == r[0] == r[3])], [])
R.obs("readable for p in %s; h = sister_for = p for %s" % ([r[0] for r in rows if r[2]], [r[0] for r in rows if not r[2]]))

R.node("P8.3d", "readable(34) exactly when 17 | R (docs-reviews-01:0448)", "five configurations")
cs = {"five": c5, "ext17": c17, "sis34": c34, "sis60061": c61, "sis51": c51}
tab = {k: (v.readable(34), v.R % 17 == 0) for k, v in cs.items()}
R.eq("readable(34) == (17 | R)", [a == b for a, b in tab.values()], [True] * 5)
R.obs("(readable 34, 17 | R): %s" % tab)

R.node("P8.6a", "Arbitrary_Moduli_in_CRAM and the skill text re-read", "uploads")
R.blocked("the uploads are not present in this session")
R.obs("not run: inputs absent")
R.finish()
