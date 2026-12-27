# Exact-integer alignment check. Nothing here re-tests his theorems.
# It takes the polynomial U_k exactly as his repo defines it
#   (Theory-of-the-One docs/reviews/2026-11-22-cram-even-roots.md, "Integer certificates":
#    U = sum_{n<k} X^(n+1) * prod_{j=1..n} (1+X^j)^2 ; radial value at a primitive root of order 2k is -4*U_k)
# and compares -4*U_k, reduced by the cyclotomic polynomial of order 2k, with the values
# that the main chat's run of 2026-12-15 wrote into star_lift_ono_values.txt / its ledger.
import sys
def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): out[i + j] += x * y
    return out
def padd(a, b):
    n = max(len(a), len(b)); return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def pdivmod_monic(a, m):                      # exact division by a monic integer polynomial
    a = a[:]; q = [0] * max(1, len(a) - len(m) + 1)
    for i in range(len(a) - len(m), -1, -1):
        c = a[i + len(m) - 1]; q[i] = c
        if c:
            for j, y in enumerate(m): a[i + j] -= c * y
    return q, a[:len(m) - 1]
def cyclotomic(n):                            # Phi_n by exact division of X^n - 1 by Phi_d, d | n, d < n
    p = [-1] + [0] * (n - 1) + [1]
    for d in range(1, n):
        if n % d == 0:
            p, r = pdivmod_monic(p, cyclotomic(d)); assert not any(r)
    return p
def U(k):
    total = [0]; prod = [1]
    for n in range(k):
        if n >= 1: f = [1] + [0] * (n - 1) + [1]; prod = pmul(prod, pmul(f, f))
        total = padd(total, [0] * (n + 1) + prod)
    return total
def value(order):
    k = order // 2
    _, r = pdivmod_monic([-4 * c for c in U(k)], cyclotomic(order))
    return r
v36 = value(36)
print("order 36: -4*U_18 reduced by Phi_36, constant term first:")
print("   ", v36)
ledger36 = [0, -4, 4, -4, 4, -8, 0, -4, -4, 8, -4, 0]
print("    equals the value in the main chat's ledger of 2026-12-15:", v36 == ledger36)
for order in (2, 4, 6, 8, 10, 12):
    print("order %2d: -4*U_%d reduced by Phi_%d = %s" % (order, order // 2, order, value(order)))
# his integer certificate, stated in the same note: at X = -1 (order 2, k = 1) the value is -4*U_1(-1) = 4
print("order 2 value as an integer:", value(2), "(Ramanujan's 4 at q = -1)")
