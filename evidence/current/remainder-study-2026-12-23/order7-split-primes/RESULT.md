# Order 7, split primes (26 Dec 2026): the l = 53 remainder, decomposed

Follows R-5 in `../RESULT.md` (the order-5/7 test of the order-3 R-4 form), which found the
l = 53 cell (G0 -> G1, s = -1, t = 1, r = 2508) a lead: clean off the locus 53 | N up to n = 153
of its K = 1424 terms. This note derives and checks, by exact integer arithmetic, where that
remainder comes from and how generic it is.

Pure non-CRAM arithmetic throughout: exact int64 / Fraction coefficient arithmetic, no residue
lanes, sisters or K. No "PROVED" label; every claim below is a derivation hypothesis with an
exact data test, scoped and reported as holds / not observed / partial, never "refuted".
`guess.py` and `search.py` are kept as a record of the search that did **not** find a match
(the owner's standing rule: record everything, abandon nothing).

Three agents of this investigation's workflow (a broad scan against all 17 series and binary
theta forms; a point-by-point decomposition narrative; an adversarial rerun of every claim) did
not complete: the run hit the account's usage limit mid-session and they returned nothing. Only
the two agents below (`doublesum`, `primes`) finished. I reran their key scripts myself from
this exact repo location before writing this file; every one reproduced the same exact output.
What those three unfinished agents would have added is still open (see "Next tests").

## 1. An exact double-sum / lattice formula for the three seventh-order series

`doublesum/gen_doublesum.py`, `gen_normform.py`, `gen_compact.py` — all **0 mismatches** against
`lift('G0'|'G1'|'G2')` on the full window n = 0..4,000,000 (reran independently from this repo
path; `gen_compact.py` on the full 4M window: `G0 ... mismatches=0`, `G1 ... mismatches=0`,
`G2 ... mismatches=0`, 0.7s).

Compact form, with N = 28m + c_Z (c_G0, c_G1, c_G2 = 1, -3, 9) and (d/7) the Legendre symbol
((d_G0,d_G1,d_G2) = (1,5,3)):

    Q:Z(m) = (d_Z/7) * sum_{y in Z, 42 y^2 < N, N + 7 y^2 = X^2, X > 0} (-1)^y (X/7)

Equivalently, a signed count of totally positive alpha = X + y*sqrt(7) of norm N in the cone
C+ = {X > 7|y|} under the ring Z[sqrt(7)] (class number 1, fundamental unit eps = 8 + 3*sqrt(7)),
weighted by w(alpha) = (-1)^y * (X/7). `gen_normform.py` gives the same thing with explicit
free cone thresholds (A in [d-14,d), B in [-d,14-d)); `gen_doublesum.py` gives the Hickerson-style
(r,s) double sum this was found from, via `search2.py` (an Andrews-style |j|<=n grid search in
`search.py`/`guess.py` found no match up to n = 300; kept as the negative record).

**Scope / not yet done:** these formulas were checked only against this repo's own data, not
against the primary texts (Andrews 1986, Trans. AMS 293; Hickerson 1988, Invent. Math. 94). Their
shape was taken from a quoted form of Hickerson's *fifth*-order sg(r)=sg(s) formula in a survey
(Kyoto RIMS kôkyûroku 1512-4), not read from either paper directly, and the arXiv papers the
owner declined (1907.04803, 2606.22458, 2606.18110) were not opened. Attribution is open; the
data-verified status is not.

## 2. The parity law: Q:G_i(N) is odd iff N is a perfect square

`primes/sq.py`, rerun from this repo path: for all three series, odd-coefficient count = square-N
count = 1512 on the whole 4M window, and the two conditions coincide on every single n (exact
`isqrt` recheck, no float). This is why remainders at split primes are always even: l^2 N is a
square iff N is, so a(l^2 N) and a(N) have the same parity, and D is their (times s) difference.

## 3. The l = 53 cell, decomposed exactly

53 splits in Z[sqrt(7)]: 53 = pi * pibar with pi = 9 + 2*sqrt(7). `doublesum/cell53_normform.py`
(hypothesis H), rerun: **0 mismatches on all K = 1424 terms** —

    D(n) = sum over representations X + y*sqrt(7) of norm 2809*N (N = 28(n+1) - 3), X > 0,
           with X,y NOT both divisible by 53, of (-1)^y (X/7).

The representations divisible by 53 give exactly -Q:G1(n+1) (the closure term); D is the sum
over everything else. 56 of 1424 n have a nonzero D, values in {-4,-2,2}. The counts of
non-53-divisible representations per n: {0: 1012, 2: 48, 4: 327, 6: 7, 8: 30}; every contributing
representation has (v_pi, v_pibar) in {(0,2),(0,3),(0,4),(2,0),(3,0),(4,0)} — i.e. it is pi^2,
pi^3, pi^4, pibar^2, pibar^3 or pibar^4 times a unit times an element of norm N/53^{2k}. (Two
further independent re-derivations, `cell53_cone.py` and `cell53_sliver.py`/`cell53_sliver_split.py`,
also gave 0 mismatches on all 1424 terms; not independently rerun by me this round, see "Next
tests".)

## 4. Is l = 53 generic? Scan of all 36 split primes l < 400

`primes/sign_rule.py` and `primes/h2verify.py`, rerun. Harness control holds: `sign_rule.py` on
all 132 cells with l < 200 found **0 inert cells with D != 0 and 0 split cells with D == 0** —
the closure law (present primes) and its failure (split primes) are both exactly where the
derived sign rule s = (l/7)(d_X/7)(d_Y/7) predicts.

**l = 53 is not a generic split prime** — it is the sparsest cell found:

| l | best cell | K | nonzero D | nz / (a or b nonzero) |
|---|---|---|---|---|
| 53 | G0<-G1, s=-1 | 1424 | 56 | 56/405 |
| 251 | G2<-G2, s=+1 | 63 | 2 | 2/21 |
| 373 | G2<-G1, s=+1 | 28 | 1 | 1/10 |
| 29 | G2<-G2, s=+1 | 4755 | 1502 | 1502/2141 |
| 3 | G2<-G0, s=+1 | 444444 | 110519 | 110519/170006 |

(251 and 373 look sparser but their windows are tiny — 63 and 28 terms.) Not observed: density
proportional to 1/l or 1/l^2 (nz*l/K ranges 0.75 to 177, not constant); an order-3-style clock
(fixed multiple of l^2 below which D = 0) — l = 53 is the *only* split prime with its first
off-locus nonzero N above l^2 (N/l^2 = 4309/2809); at every other prime the first off-locus
failure is small (e.g. l = 31: N = 29, N/l^2 = 29/961). Holds: the value set is always even
(claim 2); not always {+-2,+-4} ({+-2,...,+-8,12} occur at small l). The (X,Y) pair the integer
shift forces is fixed by l^2 mod 28 (classes 1, 9, 25), present and split primes alike; which of
the 3 pairs in a class is sparsest is not a function of l mod 28 alone.

## 5. New law: the square-locus multiplier

`primes/h2verify.py`, rerun on all 36 split primes l < 400: for off-locus N whose only split
prime factor is l itself, **a_X(l^2 N) = mu_l * P(X,Y) * a_Y(N) exactly, 0 violations** across
1085 such points. P is the sign pattern of claim 4's classes: (+,-,+) on the l^2=9 class, (+,+,-)
on l^2=25, (+,+,+) diagonal. mu_l in {+-1,+-3}; |mu_l| = 3 only at l = 31, 167, 283, 317 of the 36
primes checked. At l = 53, every off-locus nonzero D sits at an N carrying a split prime factor
*other* than 53 (e.g. N = 4309 = 31*139, or N itself a large split prime like 8117); this is why
53 looks sparse — its failure is confined to N built from a second split prime, and that subset
is rare in the window. `primes/l283.py`: at l = 283, a_(G1)(283^2 N) = -3 a_(G2)(N) holds on
every off-locus point of the K = 49 window (only nonzero D is on-locus).

## Reproduce

    python3 -I doublesum/gen_compact.py 4000000      # claim 1, ~1s
    python3 -I primes/sq.py                            # claim 2
    python3 -I doublesum/cell53_normform.py             # claim 3
    python3 -I doublesum/sign_rule.py                   # claim 4 (harness control)
    python3 -I primes/h2verify.py                       # claim 5, ~50s

All read data from `../data/` and `../../working-laws-2026-12-22/`, already in this repo
(no scratchpad paths). `*.txt`/`*.json` files are the original run outputs, kept for the record.

## Next tests (DAG)

1. Finish what the three unfinished agents were asked: (a) a broad scan of D against all 17
   series and against binary theta series of other discriminants; (b) a term-by-term
   decomposition narrative explaining the n = 153 onset from the cone geometry, and the
   `D(n) = -D(n+1)` adjacent pairs at n = 988/989, 1062/1063, 1100/1101, 1178/1179, 1218/1219,
   1300/1301, 1342/1343; (c) an adversarial rerun trying to break every claim here.
2. Identify mu_l: |mu_l| = 3 at only 4 of 36 primes (31, 167, 283, 317); find the congruence or
   quartic-character condition on the prime above l in Q(sqrt7) that picks those out, and its
   sign rule.
3. Split-prime two-prime law: when N = p*M for a second split prime p != l, test whether
   a_X(l^2 N) is an exact combination of mu_l, mu_p and a correction term (cross.py's exact ratio
   tables at l = 29, 31 are a first look).
4. On-locus (l | N) terms: fit a_X(l^2 N) - mu_l P a_Y(N) against a_Y(N/l), a_Y(N/l^2) using the
   per-l mu_l (extends the main RESULT.md's "not observed" weight-1 recursion test with a prime
   multiplier instead of a fixed sign).
5. Repeat the l = 53 decomposition (section 3) for the other two pairs at the same prime
   (G1<-G2, 64 nonzero; G2<-G0, 74 nonzero) and check whether the failing-N sets coincide.
6. Attribute the double-sum/lattice formulas (section 1) against the primary texts once
   available, keeping the data-verified status separate from the citation.
