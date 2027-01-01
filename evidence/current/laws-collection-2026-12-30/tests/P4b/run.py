"""P4b: Sophie Germain flags for p <= 10^6 with the partner 2p + 1 searched through 2,000,003 (follow-up to P4.3b). Offline exact-integer batch (not a CRAM run).
Exact integers only; no floats, no random; Miller-Rabin uses positive exponents only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gatekit import Run
from nt import primes_upto

R = Run("P4b", "offline exact-integer batch (not a CRAM run)")
X = 10 ** 6
TOP = 2 * X + 3
PR = primes_upto(TOP)
IS = bytearray(TOP + 1)
for p in PR:
    IS[p] = 1
PXS = [p for p in PR if p <= X]


def td(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def mr(n):
    """Deterministic Miller-Rabin, bases 2, 3, 5, 7: exact for n < 3,215,031,751."""
    if n < 2:
        return False
    for q in (2, 3, 5, 7):
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


R.node("P4b.1", "The sieve to 2,000,003 agrees with trial division (n <= 20,000) and with Miller-Rabin (every 61st n up to 2,000,003)", "n <= 2,000,003")
bad_td = [n for n in range(20001) if bool(IS[n]) != td(n)]
bad_mr = [n for n in range(20001, TOP + 1, 61) if bool(IS[n]) != mr(n)]
R.eq("disagreements with trial division", bad_td, [])
R.eq("disagreements with Miller-Rabin", bad_mr, [])
R.obs("0 disagreements over 20001 integers (trial division) and %d integers (Miller-Rabin); %d primes in the table" % (len(range(20001, TOP + 1, 61)), len(PR)))

SG = [p for p in PXS if IS[2 * p + 1]]
R.node("P4b.2", "SG flag count for p <= 10^6 with the partner searched in the whole table is 7,746 = 7,742 (P5.2b on W) + 4 (p = 2, 3, 5, 11); a second count in an independent set agrees", "p <= 10^6; partner <= 2,000,001")
S2 = set(primes_upto(2 * X + 10))
SG2 = [p for p in PXS if 2 * p + 1 in S2]
R.eq("SG flags (table lookup)", len(SG), 7746)
R.eq("SG flags (independent set)", len(SG2), 7746)
R.eq("SG flags below 17", [p for p in SG if p < 17], [2, 3, 5, 11])
R.obs("SG flags %d (independent recount %d); %d of them are < 17 and %d are on W" % (len(SG), len(SG2), len([p for p in SG if p < 17]), len([p for p in SG if p >= 17])))

R.node("P4b.3", "The window effect: 4,324 SG flags have 2p + 1 <= 1,000,100 (P4's recorded value, equal to the safe-prime count), 3,422 have a larger partner", "p <= 10^6")
near = [p for p in SG if 2 * p + 1 <= X + 100]
safe = [p for p in PXS if p % 2 == 1 and IS[(p - 1) // 2]]
R.eq("SG flags with 2p + 1 <= 1,000,100", len(near), 4324)
R.eq("safe primes <= 10^6", len(safe), 4324)
R.eq("SG flags with 2p + 1 > 1,000,100", len(SG) - len(near), 3422)
big = max(SG)
R.rec("largest SG prime <= 10^6 is %d with partner %d; smallest SG flag with partner above 1,000,100 is %d" % (big, 2 * big + 1, min(p for p in SG if 2 * p + 1 > X + 100)))
R.obs("%d + %d = %d SG flags; %d safe primes" % (len(near), len(SG) - len(near), len(SG), len(safe)))


def flag_counts(lo):
    ps = [p for p in PXS if p >= lo]
    out = {}
    for name, g in (("twin", 2), ("cousin", 4), ("sexy", 6)):
        out[name + "-lower"] = sum(1 for p in ps if IS[p + g])
        out[name + "-upper"] = sum(1 for p in ps if p - g >= 0 and IS[p - g])
    out["SG"] = sum(1 for p in ps if IS[2 * p + 1])
    out["safe"] = sum(1 for p in ps if p % 2 == 1 and IS[(p - 1) // 2])
    return out


R.node("P4b.4", "The other seven flags of P4.3b recomputed in the full table equal P4's recorded values", "p <= 10^6")
full = flag_counts(0)
want4 = {"twin-lower": 8169, "twin-upper": 8169, "cousin-lower": 8144, "cousin-upper": 8144, "sexy-lower": 16386, "sexy-upper": 16386, "safe": 4324}
R.eq("seven flags", {k: v for k, v in full.items() if k != "SG"}, want4)
R.obs("flags in the full table: %s" % full)

R.node("P4b.5", "The eight flags on W = primes 17 <= p <= 10^6 equal P5.2b's printed counts", "17 <= p <= 10^6")
onw = flag_counts(17)
want5 = {"twin-lower": 8166, "twin-upper": 8166, "cousin-lower": 8141, "cousin-upper": 8142, "sexy-lower": 16382, "sexy-upper": 16384, "SG": 7742, "safe": 4321}
R.eq("flags on W", onw, want5)
R.obs("flags on W: %s" % onw)

R.node("P4b.6", "Forcing statements over all 7,746 SG flags: p > 3 has p = 2 mod 3; p > 5 has p mod 5 in {1, 3, 4}", "7,746 SG primes")
R.eq("SG p > 3 with p mod 3 != 2", [p for p in SG if p > 3 and p % 3 != 2], [])
R.eq("SG p > 5 with p mod 5 not in {1,3,4}", [p for p in SG if p > 5 and p % 5 not in (1, 3, 4)], [])
R.obs("0 exceptions among %d SG primes; p = 3 is the SG prime with p = 0 mod 3" % len(SG))

R.finish()
