#!/usr/bin/env python3
"""Reduce the even characteristic-2 Watson divisibility to a finite identity.

Over F_2, polynomials are Python integers (bit i = coefficient of X^i).
Exact integer arithmetic only. Checks, for each k in the range:

  (A) even k: Delta_k = W + (D+1)(1+U) is congruent to
      E_k = sum_{m=1..k} P_m + (P_k+1)(1+U) modulo X^(2k)+1,
      where P_m = prod_{j<m}(1+X^(2j+1)) and U = sum_{n<k} u_n X^(n+1),
      u_n = prod_{i=1..n}(1+X^(2i)).
  (B) every k: X^(2k)+1 divides E_k.
  (C) even k: X^(2k)+1 = (X^k+1)^2 divides Delta_k, which follows from (A),(B).
  (D) every k: P_k^2 = 0 modulo X^(2k)+1, so P_k+1 is its own inverse there.
  (E) every k: U = 1 + S + P_k S modulo X^(2k)+1, S = sum_{m=1..k} P_m.
      Given (D), (E) is equivalent to (B).

Mutation controls must fail: dropping the +1 of (P_k+1), and shifting the
range of the P-sum by one.
"""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path


def times_one_plus(a, e):
    return a ^ (a << e)


def reduce_mod(a, n):
    """a mod X^n+1 over F_2: fold the bits at index >= n down by n."""
    mask = (1 << n) - 1
    while a >> n:
        a = (a & mask) ^ (a >> n)
    return a


def parts(k):
    P = [1]
    for j in range(k):
        P.append(times_one_plus(P[-1], 2*j+1))
    u, U = 1, 0
    for n in range(k):
        if n > 0:
            u = times_one_plus(u, 2*n)
        U ^= u << (n+1)
    return P, U


def mul(a, b):
    r = 0
    while b:
        low = b & -b
        r ^= a << (low.bit_length()-1)
        b ^= low
    return r


def sum_prefix(k):
    P, _ = parts(k)
    S = 0
    for m in range(1, k+1):
        S ^= P[m]
    return S


def delta(k):
    P, U = parts(k)
    suffix = [1]*(k+1)
    for n in range(k-1, -1, -1):
        suffix[n] = times_one_plus(suffix[n+1], 2*n+1)
    W = 0
    for n in range(k):
        W ^= suffix[n] << (n*n)
    return W ^ mul(P[k] ^ 1, 1 ^ U)


def E(k, drop_one=False, shift=0):
    P, U = parts(k + (1 if shift else 0))
    S = 0
    for m in range(1+shift, k+1+shift):
        S ^= P[m]
    head = P[k] if drop_one else P[k] ^ 1
    return S ^ mul(head, 1 ^ U)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--last", type=int, default=96)
    ap.add_argument("--receipt")
    args = ap.parse_args()
    rows = []
    for k in range(1, args.last+1):
        n = 2*k
        e = E(k)
        ok_b = reduce_mod(e, n) == 0
        ok_a = None
        if k % 2 == 0:
            ok_a = reduce_mod(delta(k) ^ e, n) == 0
            ok_c = reduce_mod(delta(k), n) == 0
            if not (ok_a and ok_c):
                sys.exit(f"FAIL (A)/(C) at k={k}")
        if not ok_b:
            sys.exit(f"FAIL (B) at k={k}")
        P, U = parts(k)
        if reduce_mod(mul(P[k], P[k]), n) != 0:
            sys.exit(f"FAIL (D) at k={k}")
        S = 0
        for m in range(1, k+1):
            S ^= P[m]
        if reduce_mod(U ^ 1 ^ S ^ mul(P[k], S), n) != 0:
            sys.exit(f"FAIL (E) at k={k}")
        rows.append(k)
    # Mutation controls on the first even k where the claim is non-trivial.
    for name, kwargs in (("drop +1", {"drop_one": True}), ("shift P range", {"shift": 1})):
        broken = [k for k in range(2, 21, 2) if reduce_mod(E(k, **kwargs), 2*k) != 0]
        if not broken:
            sys.exit(f"FAIL: mutation '{name}' was not caught")
        print(f"mutation '{name}' caught at {len(broken)} of 10 even k in 2..20")
    weak = [k for k in range(2, 21)
            if reduce_mod(parts(k)[1] ^ 1 ^ sum_prefix(k), 2*k) != 0]
    if not weak:
        sys.exit("FAIL: mutation 'E without P_k S term' was not caught")
    print(f"mutation 'E without P_k S term' caught at {len(weak)} of 19 k in 2..20")
    print(f"PASS: (B),(D),(E) for all k in 1..{args.last}; (A),(C) for the {args.last//2} even k among them")
    if args.receipt:
        body = {"last": args.last, "even_checked": args.last//2, "script_sha256":
                sha256(Path(__file__).read_bytes()).hexdigest()}
        Path(args.receipt).write_text(json.dumps(body, indent=2)+"\n")


if __name__ == "__main__":
    main()
