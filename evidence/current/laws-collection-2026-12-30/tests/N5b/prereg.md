# PREREG N5b: rebuilds of the two BLOCKED items of N5 (N5.1c T05 / T32 counts, N5.5b the E-X4 wrap-around replay check)

Date (UTC): 2026-12-30. Kind: **offline exact-integer batch (not a CRAM run)**: plain arithmetic over residues of the stated pairs; no S6 state is
loaded through the contract module, so no preflight. Exact integers only: no floats, no random module (integer LCG), no Garner / mixed radix /
DynCRT, no Fermat inverse (the only inverse is `pow(m, -1, a)`, extended Euclid), no stored K, no `X += step`. One process.
N5 and its registered prereg are unchanged; N5.1c and N5.5b stay BLOCKED there. This test is new and says what it rebuilds.

Disclosure: both computations were first run on 2026-12-30 (about 20:50 UTC) by another session of this project, before this file existed, as
lock_counts.py and replay_check.py; their printed counts are known. This prereg therefore fixes the gates to those counts AND adds controls and
mutants that were not run then. Sources: the pair list and sampling grid of T05 come from an earlier record of the owner's v9 test battery (not in
the repository); the T32 fault rule is INFERRED (no script located); the E-X4 check is built from the written specification of the SD-11 signature
and the E-X4 replay error (the owner's document "The Prime Family, the Fifth Operator, and the 36/37 StarLift Markov Arrow (Updated Edition)",
sections 3.3 and 3.5, in his Drive), not from the original nnp_arrow_scale.py, which was not found. A rebuild says nothing about the original file.

## Nodes
- N5b.1 T05 authentic checks. Pairs P14 = (30030,242), (30030,260), (30030,365), (30030,584), (30030,819), (30030,11960), (30030,34), (30030,391), (77,143),
  (36,37), (36,73), (60,45), (12,18), (8,12). For every pair (M, A) and every X in [0, lcm(M, A)): r = X mod M, s = X mod A, d = gcd(M, A); the lock
  s = r (mod d) holds; with m = M/d, a = A/d, K mod a = ((s - r)/d) * pow(m, -1, a) mod a equals floor(X/M) mod a (a > 1). Gate: the number of checks equals
  the stated 26,461,631 (sum of the 14 lcms) and 0 refused, 0 K wrong. Mutant that must fail: K read with the inverse sign flipped (-pow(m, -1, a)) is
  wrong on a counted set (> 0).
- N5b.2 T05 inauthentic pairs. Grid: r = 0, step max(1, M // 97), below M; s = 0, step max(1, A // 89), below A. Inauthentic: r != s (mod d). Gate: the
  count equals the stated 67,995 and the lock refuses 67,995 of 67,995. Independent control (not a restatement of the lock): for every pair with
  lcm(M, A) <= 2,000,000 the set of grid pairs realised by some X in [0, lcm) equals the set the lock admits (0 admitted-unrealised, 0 realised-refused).
  Mutant that must fail: the lock with d replaced by d / q (q the least prime of d, d > 1) admits a counted number of inauthentic grid pairs (> 0).
- N5b.3 T32 rebuild (fault rule inferred). Sisters (260, 365, 584, 11960, 73, 77, 143, 242, 819, 385); start values X in {0, 7, ..., 30023} (4,290) and,
  as a control of X-independence, X in [0, 4290); every single-lane fault of the primary reading r' = (X + t*(M/p)) mod M, p in S6, t = 1..p-1 (35
  faults); the lock sees the fault iff s != r' (mod gcd(M, A)). "Locked" means p | gcd(M, A). Gate: checks = 1,501,500; locked caught = 549,120,
  locked missed 0, unlocked missed 952,380, unlocked caught 0 (the stated 549,120 caught, 952,380 missed); both start sets give the same counts.
  Independent check: each fault word differs from the clean word on exactly lane p (direct lane comparison). Mutant that must fail: the lock with
  modulus gcd(d, 2) in place of d misses a counted number of locked faults (> 0).
- N5b.4 E-X4 rebuild. SD-11 = (11^6, 13, 17, 19), Sigma = 7,438,784,639. A state is (x mod M, x mod (M+1), the four SD-11 readings, x mod (M(M+1)+1)).
  A hop reads K = (r - a) mod (M+1) (the star read on (M, M+1), inverse by inspection), forms the boundary read x_hat = r + M*K, and refuses (E-X4) when
  the SD-11 readings of x_hat differ from the state's. For M = 36 all 1,332 x of [0, 1332), for M = 30,030 20,000 x from the LCG (seed 20261230, value
  (s >> 11) mod M(M+1)): every authentic state is admitted and its hop to 584 equals x mod 584; replays x + j*M(M+1), j in {1, 2, 3, 7, 143, 210, 1000,
  10^6, per - 1, per + 1} with per = Sigma / gcd(M(M+1), Sigma), are refused in every case (M = 36: 13,320; M = 30,030: 200,000). Mutant that must
  fail: the check removed refuses 0 replays.
- N5b.5 The SD-11 limit and the next rung. per = 7,438,784,639 for M = 36 and 52,019,473 for M = 30,030. Gate: at j = per the four SD-11 readings
  repeat and the SD-11 check refuses 0 of the replays (the limit, printed); the reading mod M(M+1) + 1 (the next tower rung) refuses all of them and
  refuses 0 authentic states.

## Kill criteria
Any count that differs from its gate, any mutant that is not caught, any control with a nonzero disagreement marks that node FAIL with the first
witness printed. rc 0 if no node FAILs, 1 otherwise.
