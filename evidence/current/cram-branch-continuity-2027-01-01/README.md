# CRAM branch research • 1 January 2027

This folder preserves results from seven December research notes. The [32-entry register](laws.json) assigns each rule or observation an ID, a source key, a verification status and, where applicable, a field in the [replay output](result.json). It separates arithmetic, implementation evidence and unanswered source questions.

## Replay

From this directory with standard Python 3.10 or newer, run

```sh
python3 -B verify.py > /tmp/cram-branch-replay.json
diff -u result.json /tmp/cram-branch-replay.json
```

[verify.py](verify.py) checks the SHA-256 of the repository's executable [reference contract](../../../AGENTS.md) before loading it. Every experiment using this contract shares one declared configuration and runs after its negative controls. The preflight caught 8,486 of 8,486 off-by-one mutations, refused incompatible, foreign and single-tray inputs, and distinguished 30,030 primary tuples. The script refuses optimized Python so that assertions stay enabled.

| Status | Meaning |
|---|---|
| live | Fresh experiment on admitted Python reference states. Full integers supply inputs and independent comparison oracles. |
| oracle | Fresh independent integer or rational calculation outside the state machine. |
| derived | A consequence of the stated assumptions, without a dedicated replay here. |
| reported | Earlier finding retained with provenance. Its original experiment was not repeated here. |

The module leaves the production runtime and formal proofs unchanged. All results concern a specific computational model. They do not establish manuscript authorship, an ancient algorithm or a physical law.

## Signed operations and the 9360 operator

For the Safe Basis S6 = (2,3,5,7,11,13), let M = 30030. Zero and M agree on every primary lane and differ on the declared 37 reading. Addition by d and subtraction by d restored the signed boundary in 7,511 trials. A modular multiplier has an inverse exactly when coprime to M. For any nonunit a, multiplying by a identifies 0 with M/gcd(a,M). This includes the constant zero map.

For positive d and q, write X = dqj + v with 0 ≤ v < dq. Dividing by d and taking the floor leaves qj + floor(v/d). The q-residue follows from that single dq observation even when the divisor shares factors with M. The replay checked 51,504 cases over 1,073 signed sources. For instance floor(−1/7) mod 11 is 10. A zero divisor, zero target and uncovered target 89 were refused. The 1365 × 22 subtraction test is a diagnostic. The contract keeps its usual 2730 × 11 split.

The first positive common multiple h of 36 and 260 satisfying h + 1 = 0 mod 37 is 9360. Its S6 coordinates are (0,0,0,1,−1,0). Squaring retains exactly 7 and 11, yielding 12090 mod M. Cubing returns h. The replay verified the projector on every primary input. It also counted 486 solutions of x³ = x, consistent with two choices modulo 2 and three per odd lane.

## Adjacent closures

For T,P ≥ 2 let s = gcd(T,P), f = gcd(T,P+1) and h = T/(sf). The two shared divisors are coprime. The closures C0 = lcm(T,P) and C1 = lcm(T,P+1) have gcd T and lcm hP(P+1). Among 139,101 integer pairs in 2 ≤ P ≤ 700 and 2 ≤ T ≤ 200, 10,535 had h = 1.

For a full lock h = 1, use authenticated offsets X divisible by T. Set X = nC0 − jC1 modulo P(P+1). Reducing modulo P+1 and P gives n = −(X mod (P+1))/f modulo (P+1)/f and j = −(X mod P)/s modulo P/s. These are exact divisions. All coordinate pairs were traversed for the following T = 260 cases.

| P | C0 | C1 | Distinct pairs |
|---:|---:|---:|---:|
| 364 | 1820 | 18980 | 511 |
| 584 | 37960 | 2340 | 1314 |
| 819 | 16380 | 10660 | 2583 |

The decoder rejects a wrong offset and partial lock P = 116. The separate signed carry oracle checks 9,015 shifts. For X = g + PK with 0 ≤ g < P, the step −(P+1) fixes the upper reading. K falls by two at g = 0 and by one elsewhere.

## Which ring changed?

With A = 16380 and B = 260 lcm(7,8,9,72,73) = 9565920, B−A is a multiple of M with exactly one factor of 11. Repeated steps give a single primary value, eleven values mod 121 and 121 values mod 1331. Reversing the steps restored −119.

The second test fixes the readings mod M, 23, 36, 37, 1332 and the five floor(X/260) phases above. Let H0 = lcm(M,B,1332,37) and H = 23H0 = 89546577120. The chosen shifts U = 13H and V = 121H act independently.

* U preserves mod 169 and translates mod 1331. Divide the observed difference from the start by 11 and multiply by the inverse of U/11 mod 121.
* V preserves mod 1331 and translates mod 169. Divide the observed difference from the start by 13 and multiply by the inverse of V/13 mod 13.

The observations recovered all 1,573 pairs at one visible signature. The counters label checks only. The result is relative to the starting readings. Reversing all steps returned to the original signed value.

Cycle III used H0 for its quotient differences. This replay extends the test to H to preserve 23 as well. The increments scale by 23 modulo 121, leaving the periods unchanged since 23 is a unit. Each entry in `beats_increment_and_period` records the increment followed by the observed period. All five S6 pairs containing 11 have period 121. The pair (2,13) is constant and the remaining nine have period 11.

## Independent checks and unresolved items

* For the Stirling numbers of the second kind, the kth finite difference of x^n at zero equals k! S(n,k). The oracle removes only the exact p-power before inverting the unit part of k!. It agrees with an independent recurrence in 5,280 checks for n ≤ 35, k ≤ min(n,16), six primes and two depths.
* On the 15015 ring, the period under multiplication by four is the lcm of the orders at nonzero lanes. The 1,332 points of period six reduce to 1,300 distinct outputs via either x mod 1332 or (x/11) mod 1332 with canonical representatives. Equal counts alone cannot identify the two structures.
* The page 52 candidates differ by 13 × 144000. They give residues 0 and 156 mod 169. Both satisfy mod 13. Keep them separate until the transcription is resolved. The page 24 and page 55b values in BC30 are also distinct source claims.
* BC28 uses H = 36k² locally with 2100001 ≤ k ≤ 12100000, comparing simultaneous primality of (H+1, 2H+1) and (H+5, H+7). The conditional comparison uses 1,000 blocks of 10,000 and local divisibility masks. The statistic remains a reported sampling result.
* BC29 used modeled conjunctions. It leaves open prediction of actual local visibility. The graph flux and unitary evolution in BC22–23 are mathematical controls. Any physical application needs a specified observable, units and independent measurements.

## Source key

The titles identify the originating project notes. This is a fresh implementation and synthesis. The source documents and raw working records are excluded.

| Key | Research note and relevant sections |
|---|---|
| P | PrimeAtoms at the Dresden Seam, 36/37 cylinder and selective operators |
| I | StarLift × Dresden, continuation and transfer, sections I–V, closure law and source caveats |
| II | Dresden → CRAM, experimental cycle II, sections 1–5, normalized closure and forecast control |
| III | Dresden → CRAM, report mining and experimental cycle III, sections 1–5 and 9–11, phase, transport and transcription tests |
| A | Profinite arithmetic spacetime, sections 2–4 and 7, observation, orbits and finite geometry. BC01–03 extend the signed-operation controls here. |
| Q | Theory of the One, prime isolation and physical correspondence, partition and fluid controls |
| R | Theory of the One, prime mechanics after [PR 40](https://github.com/Skyelabz210/Theory-of-the-One/pull/40), sections 1–3, CY8b.1, CY5c and self-lifts |
