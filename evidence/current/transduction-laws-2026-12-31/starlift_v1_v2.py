"""StarLift v1 (lifted rung tower) and v2 (single rung at 36/37), exact integers only.
Reading note: status words are not verdicts; every result stays active."""
import random
M, A = 36, 37

def v2(X):            # single-rung adjacent read: K mod 37
    return ((X % M) - (X % A)) % A

def v1(X):            # lifted read, X >= 0: climb P -> P(P+1) until X sits in the rung window
    rungs = [M]
    while X >= rungs[-1] * (rungs[-1] + 1):
        rungs.append(rungs[-1] * (rungs[-1] + 1))
    # top rung: exact winding from its own adjacent pair
    P = rungs[-1]
    K = ((X % P) - (X % (P + 1))) % (P + 1)          # = X // P exactly in its window
    # descend: at rung t the shell reading X mod P_{t+1} holds the next digit, read at (P_t, P_t+1)
    for t in range(len(rungs) - 2, -1, -1):
        Pt, Pn = rungs[t], rungs[t + 1]
        y = X % Pn                                   # the rung-(t+1) shell reading
        d = ((y % Pt) - (y % (Pt + 1))) % (Pt + 1)   # exact: 0 <= y < Pt(Pt+1)
        K = K * (Pt + 1) + d                          # X // Pt = (Pt+1) * (X // Pn) + (X mod Pn) // Pt
    return K, len(rungs)

def v_minus(X):       # opposite orientation, anchor M-1 = 35, public inverse +1
    return ((X % 35) - (X % M)) % 35

print("== 1. v2 = K mod 37 for every signed X in [-50000, 50000]")
bad = [X for X in range(-50000, 50001) if v2(X) != (X // M) % A]
print("mismatches:", len(bad))
print("== 2. v2 around the steps (X, r, s, v2, K = X//36)")
for X in [34, 35, 36, 37, 38, 71, 72, 73, 1330, 1331, 1332, 1333, 1368, 2664]:
    print(f"  X={X:5d} r={X%M:2d} s={X%A:2d} v2={v2(X):2d} K={X//M}")
print("  first X > 0 with K > 0 and v2 = 0:", next(X for X in range(1, 10**6) if X // M > 0 and v2(X) == 0))
print("== 3. v1 lifted read == X//36")
bad = [X for X in range(0, 2_000_000) if v1(X)[0] != X // M]
print("  X in [0, 2,000,000): mismatches", len(bad))
random.seed(20261231)
big = [random.randrange(0, 10**60) for _ in range(20000)]
bad = [X for X in big if v1(X)[0] != X // M]
print("  20,000 random X < 10^60: mismatches", len(bad), " max rungs used", max(v1(X)[1] for X in big))
for X in [1331, 1332, 1333, 1332*1333 - 1, 1332*1333, 10**30 + 7]:
    print(f"  X={X} v1={v1(X)[0]} rungs={v1(X)[1]} v2={v2(X)} X//36={X//M}")
print("== 4. opposite orientation (s35 - r) mod 35 == K mod 35, X in [-50000, 50000]")
print("  mismatches:", sum(1 for X in range(-50000, 50001) if v_minus(X) != (X // M) % 35))
print("== 5. anchor 73 = 2*36+1, inverse -2: ((s73 - r) * -2) mod 73 == K mod 73")
print("  mismatches:", sum(1 for X in range(-50000, 50001) if (((X % 73) - (X % M)) * -2) % 73 != (X // M) % 73))
print("== 6. truncated N subtraction form ((r - s) clipped at 0) mod 37 vs K, X in [0, 1332)")
nat = [X for X in range(0, 1332) if max(X % M - X % A, 0) % A != X // M]
print("  differing points:", len(nat), " first:", nat[:5])
print("== 7. Commensuration Arrow compendium H9 table rows (N, K, r, vA, table k_elim)")
for N, Kt, r, vA, tab in [(36, 1, 0, 36, 1), (37, 1, 1, 0, 0), (73, 2, 1, 36, 1), (35113, 975, 13, 0, 13)]:
    formula = ((vA - r) * 36) % 37
    print(f"  N={N:5d} r={N%M} vA={N%A} K={N//M} K mod 37={(N//M)%37}  formula ((vA-r)*36) mod 37={formula}"
          f"  table={tab}  floor(vA/36)={vA//36}")
