# POST-HOC arithmetic check (offline exact-integer batch, written after the registered N4 run; not part of it).
# Question: why do ext:19 and star2 (P - 1) show T05 labels at 84 lifted mutants (42 states x 2 signs)? Pure integer arithmetic, no contract module.
from math import gcd
M = 30030
def lcg(seed):
    s = seed
    while True:
        s = (6364136223846793005 * s + 1442695040888963407) % (1 << 64)
        yield s
P1 = M * (M + 1); P2 = P1 * (P1 + 1)
WC = [sg * (P * (P // 2 + k) + e) for P in (M, P1, P2) for k in range(-3, 4) for e in (-1, 0, 1) for sg in (1, -1)]
WD1 = [sg * 10 ** n for n in range(9, 103, 3) for sg in (1, -1)]
g7 = lcg(7)
WD2 = [sg * (10 ** n + r) for n in range(10, 103, 3) for r in [next(g7)] for sg in (1, -1)]
def rung(x):
    P, t = M, 0
    while not (-(P // 2) < x // P < P // 2):      # the lifting rule of State.ingest, restated
        P *= P + 1; t += 1
    return t, P
views = [260, 365, 584, 819, 242, 1332, 23, 37, 17, 19, 30029]
Ps = [M]
for _ in range(6):
    Ps.append(Ps[-1] * (Ps[-1] + 1))
print("rung t: P_t mod 19 (recurrence P' = P(P+1)), and gcd of P_t - 1 with each view modulus > 1:")
for t, P in enumerate(Ps[:6]):
    sh = {m: gcd(m, P - 1) for m in views if gcd(m, P - 1) > 1}
    print("  t=%d  P_t mod 19 = %d   shared factors of P_t - 1 with views: %s" % (t, P % 19, sh))
seen = {}
for x in WC + WD1 + WD2:
    t, P = rung(x)
    seen.setdefault(t, []).append(x)
print("states per rung (WC+WD, all of them): %s" % {t: len(v) for t, v in sorted(seen.items())})
lifted = {t: v for t, v in seen.items() if t > 0}
print("lifted states (rung >= 1): %d" % sum(len(v) for v in lifted.values()))
n19 = sum(len(v) for t, v in lifted.items() if gcd(19, Ps[t] - 1) > 1)
print("lifted states at rungs where 19 | P_t - 1: %d states -> %d single-tray +-1 mutants of ext:19 and %d of star2 expected under T05 labels (observed in out.txt: 84 and 84)" % (n19, 2 * n19, 2 * n19))
