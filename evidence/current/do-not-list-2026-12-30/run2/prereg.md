# Preregistration, run 2: Ramanujan's partition statements as rows of the do-not table

Written 2026-12-30 before run.py was run. Exact integers only; p(n) by Euler's pentagonal recurrence, exact, n < 20000.
Ramanujan's own words used (1927 print, his record evidence/current/ramanujan-collected-papers-2026-12-26/source/by_paper, P25 and P28, read in full):
 P25: "If delta = 5^a 7^b 11^c and 24 lambda = 1 (mod delta), then p(lambda), p(lambda+delta), ... = 0 (mod delta). This theorem is supported by all the available evidence; but I have not yet been able to find a general proof."
 P25 sections 2 and 3: his proof of (1) and (2) turns on (2mu+1)^2 + 2(nu+1)^2 = 0 (mod 5) and (2mu+1)^2 + (2nu+1)^2 = 0 (mod 7) forcing both terms to be multiples of 5 (of 7).
 P28: "It appears that there are no equally simple properties for any moduli involving primes other than these three."
Dyson's later work is not used as a result here. The readings marked [reading] are Claude's. Builds on the coordinator's ramanujan_ladder.py (n < 20000) without repeating its sweep except where a node needs the same numbers.

## Nodes and predictions
Q1 his proof step, per tray. Pairs (a,b) mod q with a^2 + 2 b^2 = 0 (form F5) and a^2 + b^2 = 0 (form F7).
   Prediction: F5 has only (0,0) on trays 5 and 13 [as -2 is not a square there] and nonzero pairs on 2, 3, 7, 11; F7 has only (0,0) on 3, 7, 11 and nonzero pairs on 2, 5, 13.
   On a prime power p^2 where the form has only (0,0) mod p, the solutions are exactly the p^2 pairs of multiples of p: every nonzero solution powers to 0. On a squarefree composite the solutions are the lane products.
Q2 his conjecture on the ladder, through the contract (S6 intact, schedule 260,365,584,819,242,1332 plus seats 5 x 30029 and 13 x 30031, four controls first):
   each delta in 5, 25, 125, 625, 7, 49, 343, 2401, 11, 121, 1331, 35, 385, 1715 is added as a sister; every term p(lambda + k delta) < index 20000 is ingested as a written state.
   Prediction: every state admitted; transduce(delta) equals p mod delta on every term; zero on every term except at 343 (32 of 58), 2401 (0 of 8), 1715 (6 of 12).
Q3 the same moduli as primary lanes (the atom replaced, shell kept): partition sources admitted only when K = 0 mod p; the congruence does not change admission.
Q4 as flank seats delta x 30029 and delta x 30031 with the schedule: the four controls pass; the seat reads p mod delta exactly; the inverse of M/gcd by inspection is right only when delta is squarefree.
Q5 where the 7 shortfall sits. For each 7^b (b = 1..5) the least 7-adic valuation on the progression; record against floor(b/2)+1 [measured in his record].
   Fifth-operator split on sister 343: X mod 343 = (r mod 343 + 189 q) mod 343 with q = K mod 49. Prediction: on every term lane 7 reads 0 and the reading mod 49 is 0; the failing terms are those where r mod 343 + 189 q is a nonzero multiple of 49.
   His record's two-depth recurrence p(343 m + 243)/49 = 5 p(7 m + 5)/7 (mod 7): every m with 343 m + 243 < 20000.
   Same question at 5 and 11 (125 m + 99, 1331 m + ...): the next-depth digit relation is recorded, not predicted.
Q6 lanes 2, 3, 13 (and 17, 19, 23 as outside controls) in the partition readings:
   zero rate of p(n) mod q on each class n mod q, n < 20000; prediction: no class at 100 percent; every class nonzero at least once.
   On the three congruence progressions (5n+4, 7n+5, 11n+6), the distribution of p mod 2, 3, 13: recorded; prediction: every residue of each of these lanes appears.
   Composite moduli m <= 60 with a class where m | p(mn+c) for every n: prediction: they are exactly the divisors built from 5, 7, 11 and their listed powers (5, 7, 11, 25, 35, 49, 55); every other m has none.
Q7 control that must fail: claim "343 | p(343 m + 243) for all m" (Q5 shows not); claim "13 | p(13n+6)": count hits (the source's 21 of 200 to be compared on its own window n < 2600).
