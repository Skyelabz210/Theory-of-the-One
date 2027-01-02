# Dresden → CRAM: report mining and experimental cycle III
**31 December 2026 | Research working record | Anthony Diaz / Theory-of-the-One**

## Purpose and experimental boundary

Extract mathematical mechanisms from the supplied report *The Safe Basis primes 3, 5 and 7: collected sources, exact tests, and the magic circle*, and transpose them into CRAM. This is a computational research cycle: identify useful structure, test whether the transposition obeys CRAM, test the predicted consequences, retain both positive and negative results. Historical intention and physical realization are separate questions; this report does not require either to conduct the mathematical tests.

Inputs: supplied report (bundled as `inputs/source_report.txt`); earlier Cycle II and local Dresden source snapshot; Theory-of-the-One reference contract from AGENTS.md (blob d5e0df0f797ac90250040089b6b27f1ea1425dfa, SHA-256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea); plus independently read [order 5 and 7 CRAM report](https://github.com/Skyelabz210/Theory-of-the-One/blob/main/evidence/current/remainder-study-2026-12-23/cram-order57/REPORT.md) (blob 068629e6895dd2c3a7b77b4458bbdeb5331a2084) and [Stirling transport study](https://github.com/Skyelabz210/Theory-of-the-One/blob/claude/december-project-work/evidence/current/december-studies-2026-12-28/stirling/README.md) (blob 40645502d39d32311af8d9444d174a263b23156c). Other references in the supplied report were not independently re-read in this cycle.

### Principal outcomes

- **New 11³–13² seam:** 36·37−1 = 1331; 3·36²−1 = 3887 = 23·169. The latter quantity encodes the separation 36 between the two star roots modulo 169.
- **Two independent shadow directions:** a 121×13 exact phase lattice in CRAM; 1,573 distinct joint cells, 3,172 forward/inverse transitions and 12 extra commutator transitions; every visible calendar reading in the tested signature fixed.
- **Beat-clock readout of hidden motion:** all five pairs containing 11 distinguish each of the 121 cubic-shadow phases. Other pairs distinguish 11 or 1.
- **Factorial recovery:** 4,470 exact reads and 14,970 expected refusals with the normalized Dresden configuration; 856 reads and 4,904 refusals with direct F24 depth in a separate grid. The FD route is not fundamentally annihilated: a declared sister can recover the information lost at native resolution.
- **Gauss circles:** 41 exact rings, 66,030 live phase transitions, including the full five-lane ring; parity-twisted S6 survives although its untwisted quadratic sum is zero.
- **Pentagonal bridge:** 42 support tests and 37 unsigned chirp tests, including a distinct lane-3 cancellation mechanism. The partition and mock-theta tests are linked through actual coefficient/phase readouts, not by assuming equal support sets.
- **Source audit:** a discrepancy in the p. 52 CSV affects the supposed 13² lock. Do not build on that decimal value without resolving the transcription.

All 15 distinct control runs passed the four mandatory controls, including 85,370/85,370 T03f mutants refused. Arithmetic receipts were reproduced byte-for-byte in a second full arithmetic run. No change to the reference kernel; no remote repository writes.

## 1. New result: the 36/37 seam links two prime-power shadows

Cycle II established the normalized Dresden quantities 7, 8, 9, 72 and 73 from 1820/260, 2340/260 and the adjacent rung. Take d=36, half of 72:

    d(d+1)−1 = 11³ = 1331
    3d²−1 = 23·13² = 3887

The first identity was already in Cycle II. The second was extracted in this cycle from the new report's star-divisibility law. For the star number S(n)=6n(n−1)+1,

    2S(n) = 3(2n−1)²−1.

Thus a root of 3d²≡1 mod 169 creates a pair

    n₋ = (1−d)·2⁻¹ mod 169 = 67
    n₊ = (1+d)·2⁻¹ mod 169 = 103.

They differ by 36. Their full star values are 26,533=169·157 and 63,037=169·373. CRAM read the roots at 169, stepped +36 between them, rejected the ±1 neighbors as star roots, and reversed −36. The 23 factor is also a familiar domain prime in the earlier lunar-unit schedule (11960=520·23). The 73²−4·11³=5 identity follows algebraically from d(d+1)−1=11³ and 73=2d+1; it is not independent evidence of a carry of five.

Bounded control search d=1..10000 against both modular conditions (not exact equality) returned only 36. This is discovery-oriented and post-selected, not a statistical significance calculation.

### Star-root progression

Direct live scans of every class found these roots of S(n)=0:

| Modulus | Roots |
|---:|---|
| 2,3,5,7 | none in each modulus |
| 11 | 5,7 |
| 121 | 5,117 |
| 1331 | 126,1206 |
| 14641 | 6781,7861 |
| 13 | 2,12 |
| 169 | 67,103 |
| 2197 | 912,1286 |

The dark/bright distinction becomes a precise, extensible root family, not just a label. For p=11 or 13 the roots have nonzero derivative 6(2n−1) mod p and each lifts uniquely to the next depth.

## 2. Two independent invisible directions on the visible Dresden domain

Let B=9,565,920, the previous 7/8/9/72/73 joint day closure. The earlier short/long difference kept the primary shell fixed but did not necessarily preserve the entire normalized domain. This cycle starts from the stabilizer of the whole tested domain:

    H₀ = lcm(30030, B, 1332, 37) = 3,893,329,440.

H₀ has exactly one factor of 11 and one of 13. Include 23 as an independently declared readable target (engineering choice inspired by the seam relation):

    H = lcm(H₀,23) = 89,546,577,120
    A = 13H = 1,164,105,502,560
    C = 121H = 10,835,135,831,520.

A preserves the 169 reading while translating the cubic 11 shadow. C preserves 1331 while translating 169. Both preserve g mod 30030, the 2730×11 sheet selector, floor(X/260) mod 7,8,9,72,73, the 36/37/1332 readings, and the 23 reading.

Starting from −119, traverse A 121 times for every C level, then move C, repeating for 13 levels. All 1,573 pairs of cubic/double shadow residues differ. At each state both elapsed coordinates are independently read, not stored:

    u = (r_1331−r0_1331) mod 1331
    i = (u/11) · (A/11)⁻¹ mod 121
    v = (r_169−r0_169) mod 169
    j = (v/13) · (C/13)⁻¹ mod 13.

The divisions are exact by known factors; each derived read uses one covering sister; no residue joining or magnitude reconstruction. The public calibration is the starting observation. Inverse C and inverse A steps returned the starting boundary value. Three signed origins (including ±10³⁰ scale) also passed the commutator +A,+C,−A,−C. The active lifting rung may stay allocated after reversal; numerical readings and boundary value reverse, not allocation identity.

This gives a concrete product of independently readable relative phases of sizes 121 and 13. It does not assign physical dimensions to them. The experiment provides a model with multiple internal degrees of freedom beneath a fixed external observation signature.

## 3. Beat clocks: direct observation of the hidden 11 motion

The supplied report defines beat(p,q;X)=floor(X/p)−floor(X/q).

For X→X+H₀, since both p and q divide H₀, the change is exactly H₀/p−H₀/q. Use the earlier CRAM quotient observation:

    floor(X/p) mod m = (r_(p·m)−r_p)/p.

Read each quotient from one covering sister, then subtract the two quotient observations; no multi-sister merge. At m=121, the 1331 sister has reduced capacity 121 and covers every p·121 target in S6. Under H₀, all visible quantities stay fixed, yet:

| Pair | Increment mod 121 | Distinct phases |
|---|---:|---:|
| 2,11 | 18 | 121 |
| 3,11 | 51 | 121 |
| 5,11 | 29 | 121 |
| 7,11 | 106 | 121 |
| 11,13 | 103 | 121 |
| 2,13 | 0 | 1 |
| all other nine S6 pairs | varies | 11 each |

Why this split occurs: v₁₁(H₀)=1. Dividing by 11 removes the one factor, whereas dividing by any other S6 lane retains it. In the exceptional 2/13 pair, the gap is 11 and supplies another factor. The unit increments for all lane-11 pairs recover the same relative elapsed count modulo 121, independently. All 121 forward steps and 121 reverse steps passed; no primary motion.

The ten ordinary odd-lane pair distributions were reproduced from live quotient reads over the unit classes of pq; e.g. (3,5) 2/4/2, (5,7) 6/12/6, (7,11) 8/15/14/15/8, (11,13) 30/60/30. Gap alone is insufficient to determine a Markov carry current (§9).

## 4. PhaseLock22 is literally a subtraction fast path

Payload P=1365=3·5·7·13; anchor A=22=2·11. P=62A+1. Consequently for X=r+PK, with r=X mod P and s=X mod 22,

    K mod 22 = (s−r) mod 22.

No inverse multiplication is needed because P≡1 mod 22. A +1365 operation fixes payload and advances the (parity,11-shadow) tuple by one in both lanes. Exactly 22 phases close to the original primary state. This was checked at six signed origins, 132 winding reads, all forward/reverse. This is a distinct internal fast read, not an alteration of the sole contract-defined 2730×11 sheet split.

Bernoulli B12=-691/2730 and Σ 1/p over 2,3,5,7,13 add to 1. Among S6 only 11 fails (p−1)|12. The degree 12 is the smallest positive even degree with this exclusion pattern; its multiples not divisible by 10 repeat it (tested through degree 120: 12,24,36,48,72,84,96,108). Therefore it is a true number-theoretic selection, not a degree-12-only miracle or by itself a physical law.

## 5. Factorial transport: the native collapse is recoverable

The repository's Stirling study distinguishes the H recurrence and FD:

    D(n,k)= Σ(-1)^(k−j) C(k,j) j^n = k! S(n,k).

A native p-lane reading of D vanishes whenever p≤k. Factor k!=p^v u where u is a unit modulo p. To recover S modulo p^e, read D modulo p^(v+e), divide the returned class by exactly p^v, and multiply by the inverse of u modulo p^e. Fail closed when the deeper target is not individually readable. This is not inversion of a nonunit, and never stores the original integer.

In the new test the H and FD sources were computed independently at every required modulus, including the admitted star readings. A public bound selected a sufficient lifting rung; the value of D or S was not formed for the residue transport. Integer oracle comparisons happened only at the test boundary.

### Depth from the Dresden domain

The normalized closure 72=2³·3² supplies two additional binary depths and one ternary depth beyond S6. The seam 1331 supplies two additional 11 depths. The direct F24 total 1,366,560=2⁵·3²·5·13·73 supplies two more binary depths than 72.

| Configuration | Binary depth | Ternary depth | 11 depth |
|---|---:|---:|---:|
| S6 only | 1 | 1 | 1 |
| 72 + 1331 (with coverage sisters) | 3 | 2 | 3 |
| F24 1,366,560 + 819 + 1331 | 5 | 2 | 3 |

Relevant thresholds:

- 72 permits recovering S mod 2 through k=3; S mod 4 through k=3; no k≥4 because v₂(4!)=3. (For k=3, v₂(3!)=1.)
- F24 permits S mod 2 through k=7, S mod 4 through k=5, S mod 8 through k=3.
- Both permit S mod 3 through k=5; S mod 9 through k=2.
- 1331 permits S mod 11 through k=32, S mod 121 through k=21, S mod 1331 through k=10. At k=33, v₁₁(33!)=3 and S mod 11 needs 11⁴, so refusal is correct.
- Lanes 5,7,13 have only native depth in these configurations. Their FD collapse is not recovered without more appropriate declared depths. In particular the experimental 169 shadow from §1 is a future candidate for k=13..25, not part of the F24 configuration in this test.

Primary lanes remained exactly S6; prime powers used only as sisters permitted in the current reference contract. The older Stirling study deliberately avoided prime-power trays; this cycle uses the current contract that permits such sisters, not primary lanes. There are no carried registers.

Results:
- n≤60, 1≤k≤min(n,40): 1,620 pairs; 4,470 successful output-depth reads and 14,970 correctly refused queries (six lanes, e=1,2).
- Direct F24 grid k=1..40, n=k..k+7, e=1,2,3: 856 successful reads, 4,904 refusals. Every admitted result matched the independent H oracle.
- Witness examples: S(2,2)=1 recovered mod2 from D mod4 although D mod2=0; S(3,3)=1 recovered mod3 from D mod9; S(11,11)=1 recovered mod11² from D mod1331 although lane11 sees zero.

### The mock theta joint level 840

The earlier order-5/7 sisters had capacities 53 and 17, not binary depth. The current readability law needs h_b=b/gcd(M,b) to divide one sister's capacity.

| target | h_b | 1166 & 46410 | sister 72 | minimal new sister |
|---:|---:|---|---|---:|
| 24 | 4 | no | yes | 8 |
| 60 | 2 | no | yes | 4 |
| 120 | 4 | no | yes | 8 |
| 168 | 4 | no | yes | 8 |
| 840 | 4 | no | yes | 8 |

Neither older sister accounts for the binary level. Their job was reading the split-prime/index targets 53 and 17. An 8 sister is enough for all these levels given S6, and 72 already supplies it. This is a direct arithmetic connection from the normalized Dresden closure to the common mock-theta level. It establishes readability of the level, not an analytic theorem about all 17 functions. The negative read on the older configuration was executed and refused.

## 6. Exact circle and parity structure

The Gauss calculation was carried out by walking CRAM phases, accumulating integer exponent histograms and performing exact polynomial multiplication and reduction modulo the cyclotomic polynomial. No complex floating-point evaluation. All 31 nonempty odd-lane products plus 10 auxiliary rings were checked (66,030 phase transitions).

| n | G(n)² |
|---:|---:|
| 3 | −3 |
| 5 | 5 |
| 7 | −7 |
| 11 | −11 |
| 13 | 13 |
| 1365 | 1365 |
| 15015 | −15015 |
| 36 | 72i |
| 37 | 37 |
| 72 | 144i |
| 73 | 73 |
| 840 | 1680i |
| 1331 | −1331 |
| 1332 | 2664i |
| 22, 30030 | 0 |

In a shared ambient ring, G(15015)=G(1365)G(11) exactly. This completes N1 by direct computation rather than relying on the classical theorem. Here i is represented exactly by ζ_n^(n/4) for n divisible by four.

A new observation addresses N2 in a more concrete way than assigning an imaginary sign to the full anchor:

    T(n)=Σ_{r=0}^{n−1} (−1)^r ζ_n^(r²).

For n≡2 mod4, the untwisted terms indexed by r and r+n/2 cancel, while multiplication by parity makes those contributions add. The anchor's twisted square is T(22)²=−44; T(30030)²=−60,060. Thus lane 2 toggles an exact cancellation channel on the entire S6 phase ring. Its work is structural and has a direct algebraic observable.

A separate live shift test at ring 510510=17M showed +M has 17 distinct lifted phases with S6, payload and anchor unchanged. This is a cyclic-translation test, not a direct test of Schrödinger eigenvectors; the actual Hamiltonian/eigenvector operator needs to be specified or fetched for that part of N2. Exact algebraic magnitudes are not the same as constructing all real numbers or deriving a physical force law. The Jordan content-zero analogy alone cannot establish those statements.

## 7. Pentagonal support, lane 3, and the mock packet bridge

For e(k)=k(3k−1)/2 the exact relation is

    24e(k)+1 = (6k−1)².

The original affine formula is valid only when 24 is invertible. In lane 3, e(k)≡k mod3, so every class is reached. More generally write odd n=3^a·m with gcd(m,6)=1. The support is unrestricted modulo 3^a and restricted to (s²−1)·24⁻¹ modulo m. Explanation: e(k) is bijective mod 3^a (its difference factors as (k−l)(3(k+l)−1)/2, whose second factor is a unit at 3), and completing the square is legitimate on m.

Live CRAM scans (2n steps per n) tested 42 moduli, 72,540 steps. Signed counts canceled in every class across all tested moduli, including the additional even moduli. For odd n this follows immediately from the shift k→k+n, which leaves e(k) mod n fixed and changes parity.

| n | occupied pentagonal classes |
|---:|---:|
| 3 | 3/3 |
| 5 | 3/5 |
| 7 | 4/7 |
| 11 | 6/11 |
| 13 | 7/13 |
| 15 | 9/15 |
| 35 | 12/35 |
| 77 | 24/77 |
| 72 | 72/72 |
| 169 | 79/169 |
| 840 | 288/840 |
| 15015 | 1512/15015 |

### New unsigned chirp experiment

Let E(n)=Σ ζ_n^{e(k)} over one n-period for odd n. Then for 3∤n,

    E(n)² = (−1/n) n · ζ_n^{−12⁻¹}.

For 3|n (odd), the entire unsigned chirp vanishes at primitive nth roots. This follows from the uniform 3-power factor: for each remaining residue the 3-adic classes contribute a complete root-of-unity sum. Both facts were checked by exact cyclotomic arithmetic on 37 rings, 33,995 live index phases, with no failures. In particular G(15015)²=−15015 is nonzero while E(15015)=0. Lane 3 acts as an extinction channel for this particular transform, while it carries complete local index support. It does not destroy the information universally.

The count 1512 coincides with the recorded count of odd coefficients in each seventh-order packet over indices 0..4,000,000. We tested whether the supports coincide rather than assuming equality. For each c in {1,−3,9}, the local square screen of 28n+c on 15015 leaves 1764 classes, not 1512. Enumerating exact square indices in the recorded window gives 1512 terms per series but only 1064,1060,1049 distinct index classes modulo 15015, respectively. Their overlaps with the pentagonal support are 103,38,100. The equal count is not equality of mathematical support and is not evidence of a direct identity. The test enumerates the square side of the repository parity law, not the original 12 million coefficient series.

### Order-7 cone correction rederived

From the actual repository report, independently enumerate the 36 split primes l<400 and solutions X²−7y²=l² in X>7|y| with y>0. Read sign from lane 2 and Legendre weight from lane 7. Six nonzero cone weights emerge without supplying the six primes in the selection:

| l | X | abs(y) | (l/7) | κ | μ=(l/7)+2κ |
|---:|---:|---:|---:|---:|---:|
|31|32|3|−1|−1|−3|
|109|116|15|1|−1|−1|
|167|176|21|−1|−1|−3|
|251|253|12|−1|1|1|
|283|284|9|−1|−1|−3|
|317|331|36|1|1|3|

This checks the exact reported closure term, not a re-derivation of every fifth-order family or all 108 data cells. The remaining order-5 cone and mixed-split-prime packet questions remain active.

## 8. Partition function and the 13-lane

Transport Euler's pentagonal recurrence independently through native lanes and admitted sisters (8,9,1331,169,25,49, M and adjacent witnesses), compare against the unrestricted generating-product exact integer count via admitted CRAM reads. 1,201 coefficients, 18,015 residue comparisons, zero mismatches. The native residue congruence reads are:

- p(5n+4)=0 mod5 throughout the test;
- p(7n+5)=0 mod7;
- p(11n+6)=0 mod11;
- no complete zero class for p(13n+r) mod13 in the window, for any r.

This does not exclude higher-order progressions, an operator involving 13, or a different q-series. The result identifies that the simple Ramanujan progression mechanism does not extend to 13 in the same form. The new 13² shadow in §1–2 is an alternative testable mathematical lead, not an asserted partition congruence.

## 9. Other report observations and corrections

- Void counts [5760,6336,2456,428,34,1] exactly reproduce the coefficients of ∏(p−1+t) over the five odd lanes; complement density product 384/1001 holds for all 32 subsets under the product-density interpretation.
- Prime saturation: 39,223 primes up to 470,000; all 63 S6 subsets enumerated. Full S6 fills at 464561; 480-class subset 2,3,5,7,11 fills at 14557; 1440-class subset 3,7,11,13 fills at 89519. At **prime value** 100000 (not 100000 prime samples), S6 coverage 5211/5760; 5,7,11,13 2858/2880. All tested final fill points agree on addition of lane 2. However, prime 2 can occupy a reduced class of an odd modulus first (e.g. class 2 mod3 at prime 2 vs its corresponding odd unit class 5 mod6 at prime 5). Thus the claimed all-horizons equality / impossibility of first occupancy by 2 does not follow. When the sample is restricted to odd primes, adding parity indeed cannot split the reduced residue classes.
- Primorial-plus-one sequence confirmed: 3,7,31,211,2311 prime; 30031=59·509. The adjacent star anchor need not be prime.
- Inferred schedules from the report's gcds and reduced periods: (260,365,584,819,242). Their d=(130,5,2,273,22), h=(2,73,292,3,11), reduced joint capacity 9636 and total lcm 289369080 match. The 242 value is inferred from the report's table; no independent manuscript claim is made for 242.
- Four-addend Holte transition counts computed exactly by inclusion-exclusion. With Eulerian stationary weights (1,11,11,1)/24, the nonzero current amplitudes equal (M²−1)/(144M³)=901800899/3899675667888000 with the reported signs (J01 negative, J02 positive, J13 negative, J23 positive). A pair-gap-only rule is insufficient: local bases 15,35,143 have gap 2 but distinct current amplitudes. The user-supplied report does not specify a unique decomposition into pair currents; N5 remains open as an exact factorization hypothesis. The beat experiment in §3 provides a concrete reversible kinematic observable, not an identification with dissipative current.

## 10. Dresden p. 52 source discrepancy: preserve rather than erase

The previous repo snapshot `codex_values.csv`, entry DRS_p52_13s, supplies a written digit string with thirteen 13s followed by four zero places. It also supplies a decimal number, with a lower-place assumption explicitly noted. Applying the usual Long Count unit weights 1,20,360,7200,144000,... to that literal string gives a different integer:

| candidate | integer | mod 13 | mod 169 | mod 30030 |
|---|---:|---:|---:|---:|
| stored CSV | 8071275789473682240000 | 0 | 0 | 24570 |
| literal digit-derived | 8071275789473684112000 | 0 | 156 | 4680 |

Difference 1,872,000 = 13·144000, exactly the lowest nonzero 13 place. Both individually pass CRAM admission, because they are different legitimate written sources. CRAM cannot decide which transcription is correct without source resolution. Do not treat the zero mod169 of the stored CSV as independent evidence for the 13² shadow. The mathematical seam root pair of §1 was derived independently of this ambiguous row and survives the audit.

## 11. Open-node disposition and next experiment

| Node from report | Status |
|---|---|
| N1 full five-lane Gauss ring | directly tested |
| N2 payload/anchor phase | exact Gauss factorization, parity twist, and 17-lift translation tested; actual Hamiltonian eigenvectors remain open |
| N3 composite pentagonal support | tested on all odd S6 products and deeper targets; corrected for 3-adic factor |
| N4 zero marginal parity coverage | final fill points reproduced; early-horizon universal wording refuted |
| N5 beat/current identity | Holte currents and beat distributions reproduced; independent hidden-beat operator tested; exact decomposition still open |
| N6 mock level | 840 readability isolated to binary depth, 72 sufficient; old 53/17 sisters insufficient |
| N7 FD shared lane | direct independent in-tray FD/H tests, recovery and refusals completed; new Lean module not compiled |
| N8 B12 shadow | divisibility/rational check and PhaseLock22 live test completed; formal Lean addition not compiled |

**Next research priority:** move beyond a single cyclic orbit to observable-preserving internal dynamics that interact. The 11³ and 13² relative axes are an operational starting point. Use reversible coupled operators (not only translations) whose local action on the two shadow coordinates is observed from sisters, test commutators and invariant measures, then compare their exact transport against the partition/mock-theta shadow packets on independent coefficient data. Compare candidate interpretations against an independently specified physical observable only after the computational map and controls are fixed.

Limitations: used reference Python, not production Rust or new Lean; no Lean toolchain in this environment. Exact algebraic ring testing and bounded scans do not establish ancient intention, arbitrary continuum computation, or a physical theory. No remote pushes. Choice to include 23 in the joint stabilizer, to use declared prime-power sisters under the current contract, and to choose the test horizons were experimental decisions. No held-out physical data test in this cycle. The p. 52 discrepancy remains unresolved. Files contain code, raw receipts, and source snapshots for reproducibility.
