import sys; sys.path.insert(0, '.')
from geneta import *
import random
random.seed(1)
N = 30
C = cusps_gamma1(N); print("Gamma1(30): number of cusps", len(C), " sum of widths", sum(h for a, c, h in C), "(should equal [PSL2:Gamma1(30)] = 288)")
# Valence: a modular function on Gamma1(N) with no zeros/poles in H has total order 0 over the cusps
divs = [d for d in range(1, N+1) if N % d == 0]
tested = 0; bad = 0
while tested < 300:
    f = {}
    for d in divs:
        for g in range(0, d//2 + 1):
            if random.random() < 0.25: f[(d, g)] = Fr(random.randint(-3, 3)) if g else Fr(2*random.randint(-3, 3), 2)
    f = {k: v for k, v in f.items() if v}
    if not f or weight(f) != 0 or not robins(f, N): continue
    tot = sum(order_at(f, a, c, h) for a, c, h in C)
    tested += 1; bad += (tot != 0)
print("valence check on", tested, "random weight-0 quotients passing Robins' conditions: nonzero totals", bad)
# order at infinity must equal the q-order of the expansion
f = {(5, 1): Fr(1), (5, 2): Fr(-1)}
print("rho = eta_{5,1}/eta_{5,2}: robins(N=5)", robins(f, 5), " q-order", q_order(f), "(Rogers-Ramanujan r(tau) = q^(1/5) rho)")
# weight-k form check: Delta(tau) = eta^24 on Gamma1(30): total order = 12/12 * 288 = 288? (sum over cusps of orders = k*[PSL2:G]/12)
D = eta_plain(1, 24)
print("Delta: total cusp order", sum(order_at(D, a, c, h) for a, c, h in C), " expected k*288/12 =", 12*288//12)
