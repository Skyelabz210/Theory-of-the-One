"""
five_tools_arrow_gate.py  (2026-12-15, kept by Claude for the walk-through)

His answer (2026-12-15): the five tools are not used because they break the
architecture: they break the reversibility of the compute, and with it the
downstream processes such as transduction (lane-to-lane carry events).
His note of 2026-12-09 gives the cause for prime powers: zero divisors break
reversibility and uniformity.

This file applies HIS arrow gate (exact fiber census: fiber 1 = reversible,
fiber L > 1 = L-to-1) to prime powers only. Garner / mixed radix, Fermat
inversion and DynCRT are already in his record and are NOT re-run here.
K-Elimination is applied nowhere here and is not re-tested.

Exact integers only. No inverse computed. No primality test. Nothing carried.
"""
SAFE = [2, 3, 5, 7, 11, 13]
M = 1
for p in SAFE:
    M *= p                                   # 30030, the unbroken Safe Basis

checks = 0

def census(m):
    """For lane modulus m: over every nonzero multiplier a, the fiber size of
    x -> a*x (exact count), and how many nonzero elements some power sends to 0."""
    merged = 0            # nonzero multipliers whose map is not one-to-one
    worst = 1
    least_image = m
    for a in range(1, m):
        seen = {}
        for x in range(m):
            y = (a * x) % m
            seen[y] = seen.get(y, 0) + 1
        f = max(seen.values())
        if f > 1:
            merged += 1
            worst = max(worst, f)
            least_image = min(least_image, len(seen))
    dead = 0              # nonzero a with a^j = 0 for some j
    for a in range(1, m):
        y = a
        for _ in range(64):
            if y == 0:
                dead += 1
                break
            y = (y * a) % m
    return merged, worst, least_image, dead

print("Safe Basis shell M =", M)
print()
print("Z1  One lane, every nonzero multiplier a, map x -> a*x (exact fiber census)")
print("    %-12s %-26s %-14s %-22s %s" % ("lane", "multipliers that merge", "worst fiber", "smallest image", "nonzero a with a^j = 0"))
for p in SAFE:
    for m in (p, p * p, p * p * p):
        if m > 400:
            continue
        merged, worst, img, dead = census(m)
        checks += 1
        print("    %-12d %-26s %-14s %-22s %d" % (m, "%d of %d" % (merged, m - 1), "%d-to-1" % worst, "%d of %d values" % (img, m), dead))
print()
print("Z2  Same census on moduli that are products of different lanes")
for m in (6, 30, 39, 143, 210):
    merged, worst, img, dead = census(m)
    checks += 1
    print("    %-12d %-26s %-14s %-22s %d" % (m, "%d of %d" % (merged, m - 1), "%d-to-1" % worst, "%d of %d values" % (img, m), dead))
print()
print("C1  The lane-to-lane carry event: one winding of the shell (K -> K+1) moves")
print("    the next lane by the step s = M mod lane. Census over the lane's own window.")
print("    %-14s %-10s %-22s %s" % ("next lane", "step s", "values of lane hit", "windings per value"))
for lane in (4, 9, 25, 49, 121, 169, 1331, M + 1):
    s = M % lane
    hit = {}
    for K in range(lane):
        v = (K * s) % lane
        hit[v] = hit.get(v, 0) + 1
    sizes = sorted(set(hit.values()))
    checks += 1
    name = "M+1" if lane == M + 1 else str(lane)
    print("    %-14s %-10d %-22s %s" % (name, s, "%d of %d" % (len(hit), lane), sizes))
print()
print("TOTAL checks=%d" % checks)
