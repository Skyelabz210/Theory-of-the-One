# exploration only: arithmetic spot-checks of numbers I intend to write into prereg.md (not the registered run)
from math import gcd
from itertools import product
M = 30030
S6 = (2, 3, 5, 7, 11, 13)

def mutant_fermat_inverse(a, m):          # MUTANT, exploration only
    return pow(a, m - 2, m)

def W(m):
    return sum(1 for a in range(1, m) if gcd(a, m) == 1 and pow(a, -1, m) != mutant_fermat_inverse(a, m))
def phi(m):
    return sum(1 for a in range(1, m + 1) if gcd(a, m) == 1)
for p, k in [(3,2),(5,2),(7,2),(11,2),(2,2),(2,3),(2,4),(3,3),(5,3)]:
    m = p**k
    print(m, "W", W(m), "of", phi(m), "formula", (p-1)*(p**(k-1)-1))
# prime power count
def pp(limit, kmin=2):
    out = []
    for p in S6:
        k = kmin; v = p**k
        while v <= limit:
            out.append(v); k += 1; v = p**k
    return sorted(out)
print(len(pp(2200)), len(pp(3200)), len(pp(30030)), len(pp(30030, 1)))
print(pp(3200))
# detection arithmetic
for A in (121, 242, 11, 22, 289, 30031, 30029, 30030, 726):
    d = gcd(M, A)
    det = sum(30030*(p-1) for p in S6 if d % p == 0)
    print("A", A, "d", d, "a", A//d, "detected", det, "missed", 1051050-det)
# depth: distinct s over K orbit for r=0
for A in (121, 242, 11, 22, 169, 4, 8, 1331, 2197):
    print(A, len({(M*K) % A for K in range(A)}), "a=", A//gcd(M, A))
# joint capacities
from math import lcm
sis = (260,365,584,819,242)
print("R sisters only", lcm(*[a//gcd(M,a) for a in sis]), "with 121", lcm(*[a//gcd(M,a) for a in sis+(121,)]), "121 instead of 242", lcm(*[a//gcd(M,a) for a in (260,365,584,819,121)]), "11 instead", lcm(*[a//gcd(M,a) for a in (260,365,584,819,11)]))
print("pp schedule R", lcm(*[a//gcd(M,a) for a in (4,9,25,49,121,169)]))
# Fermat map statistics
def fermat_stats(m):
    units = [u for u in range(1, m) if gcd(u, m) == 1]
    img = {}
    for u in units:
        v = pow(u, m - 2, m)
        img[v] = img.get(v, 0) + 1
    right = sum(1 for u in units if (u * pow(u, m - 2, m)) % m == 1)
    return len(units), len(img), max(img.values()), right
for m in (484, 65536, 36, 30030, 121, 30031, 60061):
    print("tray", m, fermat_stats(m))
