# Remainder study, orders 3, 5, 7 (23 Dec 2026). Exact integers, both prime lanes agree on every coefficient.
Data: 4M window (agents2/d1/data4m; order 3: agents2/o7o3/data4m), chi0/chi1 1.4M (agents/gen/data1400k).
Pure non-CRAM arithmetic (raw coefficient differences; no residue lanes, sisters or K). No PROVED labels.

## R-1 Orders 5/7, same-function D = Q:X(l^2 n + r) - s Q:X(n+t) (scan1.py)
- Present primes: D = 0 on the whole window in every cell (A 80, G 36 same-function cells; B, C have no same-function present cell).
- Absent primes (l <= 199, 4M): no zero prefix below a clock. D is nonzero from n = 0..4, density 0.3-0.8, size of the series
  itself (F0 l=11: mean|D| 1.03 -> 0.89, max|D| 4 -> 9 over n in [64, 32768)). Not observed here: an order-3-style clock;
  scope = same function, t in {0,1}, s = +-1.
- Exception kept as a lead: l = 179 (B): F1 zero prefix 21, nnz 19/125; chi1 4/44; F0 8/125 (all |D| = 1 or 3).

## R-2 Fits that were not observed (scopes)
- Integer combination of family members (fit3.py): exact least-squares coefficients are non-integers (e.g. 229001/111652); residual density 20-35%.
- Split-prime Hecke law, constant lam in -4..4, residual only on l | N (hecke4.py): 3 of 659 cells, two with K = 31 (too short).
- Universal remainder / residue-class clock (univ5.py, clock6.py): agreement prefixes 0-8, except G0 (29,113): 29 terms,
  G0 (139,223): whole window 81, G1 same pairs 17 and 23 (c = -1); (113,197), also = mod 84, agrees on 1 term. Lead, not a law.

## R-3 Order 3 (o3clock7.py, o3theta10.py), D(n) = Q:A(l^2 n) - s Q:A(n), s = (-2/l) for psi, (-4/l) for f
- psi: first |D| = 2 at exactly c2 = (2l^2+1)/3 for l = 5..23 (7 of 7).
- Band law: [c1, c2) has length (l^2-1)/2 and exactly 3*floor((l+1)/6) zeros: psi l = 5..23 (7/7); f l = 1 mod 4 with full band 6/6;
  f l = 3 mod 4 after R-4: 7/7 (l = 7..47).
- psi record positions are shared across l (5049: l=5,7; 1610: l=11,13; 10465: l=17,19). Norm not found (24n+-1, 3n+1, 6n+1, 8n+1 not smooth).

## R-4 New exact law (extends register T3 at l = 3 mod 4; hypothesis with data, no PROVED label)
For l = 3 mod 4 and s = (-4/l) = -1:  Q:f(l^2 n) + Q:f(n) = [l | n] c(n/l) + E(n),  sum_m c(m) q^m = 4 - 2 theta(-q)^2,
theta(-q) = sum (-1)^k q^(k^2) (so c(0) = 2, c(m) = 2 (-1)^(m+1) r2(m)), and E(n) = 0 for n < c1 = (l^2+5)/6.
- Holds: E = 0 below c1 at every l = 3 mod 4 from 7 to 83 (12 of 12; l >= 71 the whole 4M window lies below c1).
- For l >= 19 E is also 0 on every l | n above c1 inside the window (l = 7, 11: the cone part is dense there).
- First attempt 2 r2(n/l) was off by one sign (wrong on even m); corrected to (-1)^(m+1).
- Register T3 ("fails at M = 2" at l = 3 mod 4) is the sign-+ statement and stays as written; R-4 records the sign-(-) closure with its theta-square defect.

## Next tests (DAG)
1. R-4 on a longer window (10M+) for l = 59..83 to see the band above c1; derive c1 and the theta-square piece from Watson's f identity.
2. psi analogue: none observed below c1 (first nonzero of D is exactly c1 at l = 5..23, both signs of (-2/l)); test whether an
   x^2 + 2y^2 piece (register T5) appears above c1 once the cone part is separated.
3. Orders 5/7: the same "sign by the character, defect on l | n" form with the family's own character ((10/l), (5/l), (7/l)) and a
   weight-1 theta of discriminant 40/20/28; test against l | N, N = den (n + d).
4. l = 179 (B) and the G pairs (29,113), (139,223): longer windows.

## R-5 R-4 form tested on orders 5/7 (24 Dec 2026; r4ext11.py, r4ext12.py)
Test: at absent primes, D = Q:X(l^2 n + r) - s Q:Y(n+t) is zero off a locus L below a clock (order 3: L = l | n, clock (l^2+5)/6).
Best over Y in family, t in {0,1}, s = +-1; loci l | N_Y(n+t), l | n, l | (n+t); l < 400; 4M window (chi 1.4M).
- A, B, C: not observed. No cell is clean off the locus for even l terms (A 0/136, B 0/136, C 0/90 under every locus).
  Longest: B F0->F0 l = 179, 50 terms (the l = 179 lead again).
- G: lead. G0->G1 at l = 53 (s = -1, t = 1): clean off l | N_Y to n = 153 (about l^2/18.4), off l | n to n = 54.
  G2->G0 l = 53: 44; G2->G1 l = 19: 23 (l | N). 2 of 105 cells reach l terms. No clock law across primes.
- Next: on-locus values at G0->G1 l = 53 against a weight-1 theta of discriminant 28 (the R-4 analogue); 10M+ window for l = 179 (B).

## R-6 The l = 53 lead, decomposed exactly (26 Dec 2026; order7-split-primes/RESULT.md)
Full write-up, scripts and exact outputs: `order7-split-primes/RESULT.md`. Summary:
- Found and verified (0 mismatches, 4M window) an exact double-sum / Z[sqrt(7)] lattice-point formula for all three
  seventh-order series; 53 = pi*pibar splits in that ring, and D(n) at l = 53 is exactly the sum over representations
  of 53^2 N not divisible by 53 (0 mismatches, all 1424 terms).
- l = 53 is the sparsest split-prime cell found of 36 checked (l < 400), not a generic one: new square-locus law
  a_X(l^2 N) = mu_l P(X,Y) a_Y(N) holds exactly (0 violations) wherever N carries no second split prime; l = 53's
  sparseness is because its off-locus failures are confined to N with a second split prime factor, which is rare.
- The workflow's broad-scan, decomposition-narrative and adversarial-verify agents did not complete (usage limit);
  that work is still open.

## R-7 R-1, R-5 and R-6 run through CRAM (26 Dec 2026; cram-order57/REPORT.md)
Full record, scripts, kernel copy and exact outputs: `cram-order57/`. Signed v3.2 kernel plus a tray engine holding the
same formulas; Safe Basis intact; every coefficient ingested once; remainders formed lanewise and admitted; K read lazily.
- Parity law: 1,512 / 1,512 on G0, G1, G2, lane 2 of every coefficient, trays and kernel; with one 22*l sister per split
  prime l < 400 the lanes alone pick out the 1,512 squares.
- Lattice formula: 7.2M lattice points summed lanewise, 4,000,001 addresses per series, 0 mismatches on every modulus.
- l = 53 cell and decomposition: 1,424 / 1,424, both parts, trays and kernel. n = 153 is the first unbalanced conjugate
  pair; the adjacent pairs are the lattice step 68 + 74 sqrt7.
- Square-locus law: 108 cells, 1,085 points, 0 violations, multiplier read lanewise; mu_l = (l/7) + 2 kappa(pi^2),
  kappa = weight of the cone translate of pi^2, 108 / 108 cells (|mu_l| = 3 at 31, 167, 283, 317).
- R-1 and R-5: 1,401 / 1,401 cells equal r4ext12.json; present-prime closure A 80, G 36 cells.
- Fifth order: the square-locus law transposed holds at every absent prime l < 400 for A (34) and B (34); C 18 of 45, open.
