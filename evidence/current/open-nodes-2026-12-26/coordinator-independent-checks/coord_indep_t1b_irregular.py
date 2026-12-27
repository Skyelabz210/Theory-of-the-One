"""Coordinator check of whiteFront T1b, own code, exact integers.
Voronoi/Kummer: for an odd prime p and even k with 2 <= k <= p - 3, p divides the numerator of B_k exactly when
the sum of j^k over j = 1..p-1 is 0 modulo p^2 (the sum is congruent to p B_k modulo p^2, and p does not divide the denominator of B_k for k < p - 1).
Controls: the known irregular pairs (37,32), (59,44), (67,58), (101,68) must give 0 and the regular primes 31, 43, 89, 97 must give no zero for any even k."""
import time
t0 = time.perf_counter_ns()
def s_k(p, k):
    m = p * p
    return sum(pow(j, k, m) for j in range(1, p)) % m
for p, k in ((37, 32), (59, 44), (67, 58), (101, 68)):
    print(f'control, irregular pair ({p},{k}): sum mod p^2 = {s_k(p, k)}')
for p in (31, 43, 89, 97):
    zeros = [k for k in range(2, p - 2, 2) if s_k(p, k) == 0]
    print(f'control, regular prime {p}: even k in 2..{p-3} with sum 0 mod p^2: {zeros}')
p, k = 253651, 122972
m = p * p
v = sum(pow(j, k, m) for j in range(1, p)) % m
print(f'whiteFront T1b pair (p, k) = ({p}, {k}): k even {k % 2 == 0}, 2 <= k <= p-3 {2 <= k <= p - 3}, sum of j^k over j < p mod p^2 = {v}  -> p divides the numerator of B_k: {v == 0}')
print(f'[{(time.perf_counter_ns()-t0)//10**6} ms]')
