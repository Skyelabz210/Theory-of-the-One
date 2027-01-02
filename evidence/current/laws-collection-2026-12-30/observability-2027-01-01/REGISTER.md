# Register of tests and observations

[Operating rules and research questions](README.md) · [Historical collection](../REPORT.md) · [Earlier law records](../collect/)

Each result is keyed by run path and criterion ID. Counting the same experiment in two runs does not create independent evidence. The saved source retains its connections, dependency graph, frictions and recorded outcomes. A pass describes that criterion only. Verification of the index checks transcription and source integrity.

Data file | Result files | Criteria | PASS | FAIL | BLOCKED | NOT_RUN
--- | --- | --- | --- | --- | --- | ---
[primary](registry/primary.jsonl) | 45 | 477 | 428 | 28 | 19 | 2
[parallel](registry/parallel.jsonl) | 8 | 145 | 126 | 13 | 5 | 1
[archived](registry/archived.jsonl) | 2 | 34 | 30 | 2 | 2 | 0

[SHA-256 of each full result](registry/results.sha256). Nested drafts and missing-input attempts stay under archived.

## What changes across the two readings

The comparison uses the same criterion ID in both sources. Observation text can differ in formatting or precision. A changed claim or window needs inspection before a numerical comparison. N5b has its own registration.

Test | Same registration | Shared IDs | Changed claim or window | Changed observation text | Changed status class | Unpaired IDs
--- | --- | --- | --- | --- | --- | ---
[N5](../tests/N5/result.json) / [42](../parallel-runs/pr-42/tests/N5/result.json) | yes | 15 | 15 | 0 | — | —
[N7](../tests/N7/result.json) / [42](../parallel-runs/pr-42/tests/N7/result.json) | yes | 19 | 19 | 19 | N7.3.1 | —
[N8](../tests/N8/result.json) / [42](../parallel-runs/pr-42/tests/N8/result.json) | yes | 22 | 22 | 22 | — | —
[N9a](../tests/N9a/result.json) / [42](../parallel-runs/pr-42/tests/N9a/result.json) | yes | 12 | 12 | 11 | — | —
[N9b](../tests/N9b/result.json) / [42](../parallel-runs/pr-42/tests/N9b/result.json) | no | 26 | 26 | 26 | — | —
[P1](../tests/P1/result.json) / [42](../parallel-runs/pr-42/tests/P1/result.json) | yes | 7 | 7 | 7 | — | —
[P2](../tests/P2/result.json) / [42](../parallel-runs/pr-42/tests/P2/result.json) | yes | 39 | 39 | 39 | — | —

[Field differences by criterion](registry/differences.jsonl). All primary and parallel values are preserved in the files above.

## Run directory

Run and source | Subject | Pass / fail / blocked / skipped | Connections | Frictions
--- | --- | --- | --- | ---
[primary/CY0](../tests/CY0/result.json) | replay of the owner's verifier, number by number against the paper | 10 / 0 / 0 / 0 | 0 | 5
[primary/CY1](../tests/CY1/result.json) | adjacent-anchor winding law for every shell H, star anchors c*H +- 1, the joint step, observation fibres and readability at 36 \| 37 | 7 / 0 / 0 / 0 | 0 | 4
[primary/CY10](../tests/CY10/result.json) | depth and precision at the 36 \| 37 star: what the fixed pair cannot read, the dependent 37-adic tower and its lock, the adjacent product ladder and the freezing of valuations, the generalized Fermat ladder, and the finite content of the profinite statement | 7 / 0 / 0 / 0 | 0 | 12
[primary/CY10b](../tests/CY10b/result.json) | follow-up to CY10: the tower for every adjacent pair, the inverse of the shell at powers of an anchor read by inspection, the Safe Basis star carrying the same tower, and the two routes to the winding | 4 / 0 / 0 / 0 | 0 | 9
[primary/CY2](../tests/CY2/result.json) | the cylinder as sister trays 36, 37, 73, 1332 of the 30,030 tray, under the unchanged contract | 5 / 1 / 0 / 0 | 0 | 7
[primary/CY2b](../tests/CY2b/result.json) | follow-up to CY2.2: a valid mutant for the K_overlap guard at sister 36 | 1 / 0 / 0 / 0 | 0 | 3
[primary/CY3](../tests/CY3/result.json) | the local star pair (36, 37): analogue of the contract, its controls, exhaustive states, the P-1 witness classes, the first lift | 9 / 1 / 0 / 0 | 0 | 10
[primary/CY3b](../tests/CY3b/result.json) | follow-up to CY3.7: the corrected gate on which sister refuses the edge-class mutants at P = 30,030 | 1 / 0 / 0 / 0 | 0 | 3
[primary/CY4](../tests/CY4/result.json) | sign geometry of the cylinder: the four CRT sign maps, Proposition 3 at every shell, the 11-orbit, the doubled-anchor involution, the Gaussian analogue and all involutions of Z/1332 | 6 / 0 / 0 / 0 | 0 | 6
[primary/CY5](../tests/CY5/result.json) | the Safe Basis in the 36 \| 37 spectrum: discrete logarithms, orders, characters and half-turns of the six lanes, the joint ring Z/1332, the paper's role table row by row, the ring-is-not-primality control, the classical congruence column and von Staudt-Clausen | 9 / 0 / 0 / 0 | 0 | 9
[primary/CY6](../tests/CY6/result.json) | twin products on the 36 \| 37 cylinder: the exact identity, the 18-phase selection rule (Proposition 4) by algebra, by sieve to 10^7 and to 10^8, its uniformity, and the same rule on the shells H dividing 36 | 7 / 0 / 0 / 0 | 0 | 9
[primary/CY7](../tests/CY7/result.json) | the ordinary-prime control and the product cells of prime pairs on the 36 \| 37 cylinder: twin, cousin, sexy and Sophie Germain products and further gap families as images of a quadratic, the 18 as a count of the anchor field, and the gap read modulo the joint period 1,332 | 7 / 0 / 0 / 0 | 0 | 8
[primary/CY8](../tests/CY8/result.json) | four-prime square shells on the 36 \| 37 cylinder: the paper's table and census recomputed, the local filters of the primes 5, 7 and 37 as residue facts, an extension to k <= 10^6, the negative control, and the hexagram shells H = 6n(n-1) as a prospective census | 7 / 0 / 0 / 0 | 0 | 12
[primary/CY8b](../tests/CY8b/result.json) | follow-up to CY8: the local-structure expectation for the joint count of the four-prime shells, the exact phases the prime-37 filter allows for the hexagram shells with a prospective census to n = 5,000,000, and the two families at equal height | 3 / 0 / 0 / 0 | 0 | 13
[primary/CY9](../tests/CY9/result.json) | cubic closure H(H+1) = c^3 + 1 and the Mordell curve y^2 = x^3 + 80: the reduction as an exact identity, the eight integral points and what they recover, the bounded scans of the paper and their extensions, every exponent, and the other stars | 7 / 0 / 0 / 0 | 0 | 14
[primary/L1](../tests/L1/result.json) | The repository's own Lean proof checker on formal/universal, Lean 4.27.0-rc1 (pinned) | 3 / 0 / 0 / 0 | 0 | 1
[primary/L1c](../tests/L1c/result.json) | The repository's own proof gate (check_proofs.py) on UniversalCascade.lean: native_decide original against decide +kernel variant (scratch copies) | 5 / 0 / 0 / 0 | 0 | 4
[primary/L2](../tests/L2/result.json) | Lean sweep of every tracked .lean file outside the L1 modules (Lean 4.27.0-rc1, no Mathlib): imports, compile, axiom audit, static policy scan | 4 / 5 / 0 / 0 | 82 | 11
[primary/L2b](../tests/L2b/result.json) | Cross-module resolution of the printed #print axioms names of L2, and axiom sets of the L1 constants outside check_proofs.py's query | 4 / 0 / 0 / 0 | 0 | 2
[primary/L2c](../tests/L2c/result.json) | Kernel-only re-check of the 14 native_decide theorems of UniversalCascade.lean (decide +kernel) | 3 / 2 / 0 / 0 | 0 | 4
[primary/N0](../tests/N0/result.json) | N0 Baseline control: the unbroken Safe Basis graph (nine-phase agenda section 5, 'Baseline Control'), schedules SIX and FIVE | 7 / 0 / 0 / 0 | 30 | 16
[primary/N1](../tests/N1/result.json) | Phase 1: sequential atom removal (drop one lane at a time) as negative controls, with the 1332 localization control | 12 / 0 / 1 / 0 | 46 | 10
[primary/N2](../tests/N2/result.json) | Prime powers p^k as a compute modulus (negative control: Test 2A and the Fermat-inverse mutant) and as a dependent sister (Test 2B) | 6 / 0 / 0 / 0 | 31 | 10
[primary/N3](../tests/N3/result.json) | N3: Phase 3, distributed composites of broken-up primes (tri-tray, schedule, composite floor drop) | 19 / 1 / 1 / 0 | 32 | 11
[primary/N4](../tests/N4/result.json) | Phase 4 mandatory fail-closed negative controls (T08b, T03f, O8, coverage) on the corrected CRAM contract | 28 / 1 / 0 / 0 | 36 | 9
[primary/N4b](../tests/N4b/result.json) | Corrected V1 and the single-gate guard map (follow-up of N4.1g) | 9 / 0 / 0 / 0 | 6 | 3
[primary/N5/drafts_workflow_a30da171](../tests/N5/drafts_workflow_a30da171/result.json) | N5 Phase 5: sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f) | 13 / 0 / 2 / 0 | 45 | 13
[primary/N5](../tests/N5/result.json) | Phase 5, sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f) | 13 / 0 / 2 / 0 | 55 | 2
[primary/N6](../tests/N6/result.json) | Phase 6: transference of laws and update preservation (T08, T08b, barrier synchronization, lumpability) | 13 / 1 / 2 / 0 | 30 | 10
[primary/N6b](../tests/N6b/result.json) | Repair of the N6.2c truncated-signature mutant (successor of N6) | 2 / 0 / 0 / 0 | 1 | 1
[primary/N7](../tests/N7/result.json) | Phase 7, fifth operator (transduction) across lanes, rungs and trays | 16 / 2 / 0 / 1 | 19 | 4
[primary/N8](../tests/N8/result.json) | Phase 8: signed boundary reads, the order-34 boundary triple, rung-wrap edges, and the B8 single- and double-fault counts | 22 / 0 / 0 / 0 | 85 | 9
[primary/N9a](../tests/N9a/result.json) | Static AST and repository hygiene gates (Phase 9 item 4): zero float / complex literals, no / or // inside Fraction functions, no Garner-family words, no Fermat inverse | 7 / 4 / 0 / 1 | 37 | 5
[primary/N9b](../tests/N9b/result.json) | Phase 9 items 1 to 3: operator atlas and subcriticality, check-lane blindness (T30, T30b), Ramanujan cascade defect recovery, Holte carry-chain observer | 19 / 4 / 3 / 0 | 26 | 5
[primary/P1](../tests/P1/result.json) | Dark and bright primes on the star lattice, the 210 x 143 factorization of M, the lane footprints | 7 / 0 / 0 / 0 | 13 | 7
[primary/P2](../tests/P2/result.json) | Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of {5,7,11} in the tested window | 36 / 3 / 0 / 0 | 99 | 4
[primary/P3](../tests/P3/result.json) | von Staudt-Clausen, Bernoulli denominators, level-one dimensions, Delta and tau, and the lane weights p - 1 | 20 / 0 / 1 / 0 | 74 | 5
[primary/P4](../tests/P4/result.json) | Prime gaps, family pairs inside S6, uniqueness statements and gap corridors | 17 / 0 / 1 / 0 | 54 | 5
[primary/P4b](../tests/P4b/result.json) | Sophie Germain flags for p <= 10^6 with the partner searched through 2,000,003 (follow-up to P4.3b) | 6 / 0 / 0 / 0 | 17 | 2
[primary/P5](../tests/P5/result.json) | Presence rules of the register against the prime family flags: association, sieve coupling and conductors | 14 / 0 / 1 / 0 | 51 | 5
[primary/P6](../tests/P6/result.json) | Saturation of the tiers and of M by primes, unit survival on power bases, the decimal scale, the forbidden-carry table | 6 / 1 / 2 / 0 | 17 | 3
[primary/P6b](../tests/P6b/result.json) | Forbidden carry ratio and the 13-lane clustering under the skill's definitions | 9 / 2 / 1 / 0 | 14 | 3
[primary/P7](../tests/P7/result.json) | Lane arithmetic of S6: Fibonacci entry, Pisano, characters and splitting, groups, roles by cross-reference | 13 / 0 / 1 / 0 | 33 | 2
[primary/P8](../tests/P8/result.json) | Order 34, the outer primes, the Dresden sister and configuration, readability of the 426 targets | 10 / 0 / 1 / 0 | 19 | 2
[primary/R27](../tests/R27/result.json) | Regenerate the 1.4M-term series for both register primes and replay the closure laws (n11) | 4 / 0 / 0 / 0 | 0 | 1
[primary/R28](../tests/R28/result.json) | Replay of the 28 Dec 2026 emission-census package against the repository's AGENTS.md | 4 / 0 / 2 / 0 | 0 | 2
[parallel/N5](../parallel-runs/pr-42/tests/N5/result.json) | Phase 5: sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f) | 13 / 0 / 2 / 0 | 37 | 5
[parallel/N5b](../parallel-runs/pr-42/tests/N5b/result.json) | Rebuilds of the two BLOCKED N5 items: T05 / T32 counts and the E-X4 replay check | 5 / 0 / 0 / 0 | 7 | 3
[parallel/N7/_first_run_inputs_missing](../parallel-runs/pr-42/tests/N7/_first_run_inputs_missing/result.json) | Phase 7: fifth operator (transduction) across lanes, rungs and trays | 17 / 2 / 0 / 0 | 10 | 4
[parallel/N7](../parallel-runs/pr-42/tests/N7/result.json) | Phase 7: fifth operator (transduction) across lanes, rungs and trays | 17 / 2 / 0 / 0 | 10 | 4
[parallel/N8](../parallel-runs/pr-42/tests/N8/result.json) | Phase 8: signed / boundary / wrap-around positions, the order-34 boundary triple, rung-wrap edges, and the B8 single- and double-fault counts | 22 / 0 / 0 / 0 | 9 | 12
[parallel/N9a](../parallel-runs/pr-42/tests/N9a/result.json) | Phase 9.4: static AST and repository hygiene gates | 7 / 4 / 0 / 1 | 21 | 5
[parallel/N9b](../parallel-runs/pr-42/tests/N9b/result.json) | Phase 9.1-9.3: operator atlas and subcriticality, blindness removal (T30, T30b), Ramanujan cascade defect recovery, Holte carry-chain observer | 19 / 4 / 3 / 0 | 29 | 9
[parallel/P1](../parallel-runs/pr-42/tests/P1/result.json) | Dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, and the lane footprints | 7 / 0 / 0 / 0 | 21 | 6
[parallel/P2](../parallel-runs/pr-42/tests/P2/result.json) | Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of S_R = {5,7,11} in the tested window | 36 / 3 / 0 / 0 | 9 | 6

## Branch findings

[Source keys and checks](../../cram-branch-continuity-2027-01-01/README.md) · [Replay](../../cram-branch-continuity-2027-01-01/result.json) · [All branch and session rules](registry/findings.jsonl)

Live denotes a run of the Python reference contract. Oracle denotes an external calculation. Derived denotes a deduction. Reported entries need further testing.

ID | Source | Status | Rule or observation
--- | --- | --- | ---
BC01 | A | live | For a signed source, add d and then −d. The boundary returns exactly, including at zero. Primary equality alone cannot certify integer equality.
BC02 | A | live | For d,q>0, floor(X/d) mod q = floor((X mod dq)/d), including negative X and shared factors. A single covering read is required.
BC03 | A | oracle | Multiplication modulo 30030 has 5760 units, 24269 nonzero nonunits and the zero map. Only units admit unrestricted multiplicative division.
BC04 | P | oracle | 9360 is the first positive multiple of 36 and 260 with 37 dividing its successor. Its cube equals itself modulo 30030. Its square projects onto lanes 7 and 11.
BC05 | I | oracle | For T,P≥2, h=T/(gcd(T,P)gcd(T,P+1)). With C0=lcm(T,P), C1=lcm(T,P+1), gcd(C0,C1)=T and C0 C1=T h P(P+1).
BC06 | I | live | At h=1 and X=0 modulo T, two signed quotient coordinates determine the class on the T-zero coset of the adjacent closure. Invalid epoch and partial lock fail.
BC07 | I | oracle | For g=X mod P and Y=X−d(P+1), the quotient changes by −d+floor((g−d)/P). Upper residue stays fixed and lower changes by −2d.
BC08 | I | derived | Shifting by P(P+1) leaves the seat and upper tray fixed and changes the lower tray by 2 modulo P−1. A finite set of tray residues has a common period.
BC09 | II | live | A=16380 and B=9565920 agree on the primary ring. The B−A step at depths 30030,121,1331 has periods 1,11,121.
BC10 | III | live | For H=89546577120, shifts 13H and 121H preserve the declared visible signature. The relative phase pair has 121×13 distinct states in the calibrated grid.
BC11 | III | live | Under H, the difference of the p and q floor quotients advances by H/p−H/q modulo 121. Across S6, five pairs have period 121, nine have 11 and one has 1.
BC12 | III | live | Since 1365=1 modulo 22, (X mod 22 − X mod 1365) mod 22 reads floor(X/1365) mod 22. A diagnostic independent of the standard sheet convention.
BC13 | III | oracle | 36·37−1=11³ and 3·36²−1=23·13² imply paired prime-power targets. Roots of 6n(n−1)+1 are 126,1206 mod 1331 and 67,103 mod 169.
BC14 | III | oracle | To remove k! from its product with a Stirling number of the second kind mod p^e, read at p^(e+v_p(k!)), divide the exact power, and invert the remaining unit.
BC15 | III | oracle | The literal 13-place reconstruction and the stored integer differ by 1872000. They agree mod 13 and disagree mod 169. Arithmetic alone cannot select the transcription.
BC16 | III | derived | The reduced capacity for 840 is 4. Either sister 8 or 72 supplies that depth, while prime sisters 17 and 53 do not. This concerns level readability.
BC17 | A | oracle | Multiplication by four on Z/15015 has 1332 points of period six and 13320 of period thirty. Two natural reductions each occupy only 1300 slots modulo 1332.
BC18 | A | derived | Writing X=r+MK, a residue of K modulo b/gcd(b,M) suffices for X mod b. One sister must cover that period. Joint capacity does not alone authorize a query.
BC19 | A | derived | If a=cM+e and gcd(M,a)=1, −ce is the inverse of M modulo a exactly when e²=1 mod a.
BC20 | A | derived | At a primitive root ζ of odd order d, T_n=ζ^(n²)/∏_{j=1}^n(1+ζ^j)² has T_(n+d)=T_n/4. Exact summation multiplies the first block by 4/3.
BC21 | A | reported | For three order-seven summands the raw denominator zero counts at order d count multiples of d in [n+1,2n], [n,2n−1], [n+1,2n+1]. Whole-series cancellation needs a separate argument.
BC22 | A | derived | The graph Laplacian with one source and uniform sink has net source 1_{0 in D}−\|D\|/V on D. The resulting flux depends on the chosen graph and region.
BC23 | A | derived | For Hermitian H the Cayley transform (I−iH)(I+iH)^−1 is unitary. Bare powers of the cycle Laplacian generally fail that check.
BC24 | Q | reported | The partition count at 6 is 11 and the smallest-parts total is 26. The second rank moment 80 reconciles these through 6·11−80/2.
BC25 | Q | reported | For z ↦ (1−z+z²)/(1−z−z²), a quadratic root of the denominator can exist without the trajectory ever hitting it. The study records 19 as a miss.
BC26 | R | derived | For consecutive self-lifts P ↦ P(P+1), the next anchor after a=P+1 is a²−a+1. Every prime q>3 dividing that next anchor is 1 modulo 6. The first anchor is exceptional.
BC27 | R | reported | In 1217 prime anchors from 38 through 10000, exactly 15 have primitive subset {2,5,13} among S6. The equal-subset conditional comparison predicts 283/20.
BC28 | R | reported | In ten million new square-index trials the anchor and positive twin counts overlap 658 times. Blockwise independence predicts 870.4688 without masks and 662.0171 with masks through 997.
BC29 | II | reported | A seven-phase selector reduced total absolute error by 299185 microdays over 78 holdout intervals of modeled Venus conjunctions. This is exploratory.
BC30 | I | reported | Keep page 24 candidate 9100 separate from page 55b candidate 9360. The numerical closure 10660 does not establish an inscription or intent.
BC31 | III | reported | Adding parity to an odd modulus preserves reduced-class occupancy for odd prime inputs. Prime 2 can alter first-hit times when included.
BC32 | III | oracle | With B12=−691/2730, adding reciprocals of the five S6 primes other than 11 gives 1. The omitted prime signals the Bernoulli denominator convention.

## Session rules and findings

Each row identifies what to read and when it applies. Follow the evidence link for inputs, controls and exceptions. The prefix distinguishes these records from historical itinerary labels.

ID | Status | Observable | Rule and scope | Evidence
--- | --- | --- | --- | ---
S01 | contract | Base and split | S6 is (2,3,5,7,11,13), M=30030 and the sole internal split is 2730 × 11. Extensions are explicitly declared. | [source](../../../../AGENTS.md)
S02 | contract | Read coverage | A target b is readable only when one declared sister covers b/gcd(M,b). Joint coverage is a different, separately qualified observable. | [source](../../../../AGENTS.md)
S03 | contract | Phase and event identity | Check pairwise phase lock and same source and event, then update every tray by the same map. Run T05, T08b, O8 and T03f before data. | [source](../../../../AGENTS.md)
S04 | derived | Adjacent winding | For X=r+MK, r=X mod M and s=X mod (M+1), the winding residue K is r−s mod (M+1). The signed integer itself needs a covering or boundary. | [source](../../transduction-laws-2026-12-31/README.md)
S05 | tested | Mutant detection and propagation | A +1 corrupted noncoprime derived view can be refused at T05 without changing the downstream quotient. Both outcomes must be recorded. | [source](../parallel-runs/pr-42/tests/N7/result.json)
S06 | tested | Recovered blocked experiments | N5b constructs independent experiments reproducing the stated numerical counts. The original N5.1c and N5.5b remain blocked on source identification. | [source](../parallel-runs/pr-42/tests/N5b/result.json)
S07 | tested | Phase alias and event order | On 1573 calibrated relative states, the two full-register update orders are conjugate. One channel delayed by one tick reproduces the opposite order. Joint synchronized readouts and known initial state distinguish them. | [source](science/README.md)
S08 | proved | Four-addend carry current | Independent uniform digits in base b have stationary current J01=−(b²−1)/(144b³). Every deterministic binary observation is reversible for all word lengths, while the full state is not. | [source](science/README.md)
S09 | proved | Noisy carry sensor | Under conditionally independent emissions, a four-bit or five-bit word can detect directional information for a state-dependent stochastic sensor. Its equality conditions and counterexamples are in the certificate. | [source](science/README.md)
S10 | tested | Five-addend binary direction | A threshold detector on five addends has a positive four-bit reversal gap in the stationary independent uniform model. | [source](science/carry_observer.json)
S11 | tested | Quotient differences and variance | The quotient-difference variance determines the digit variance on complete uniform periods, including shared divisor factors. Verified for 2016 divisor pairs of 30030 and six smaller bases. | [source](science/README.md)
S12 | control | Joint digit distribution | The same uniform one-digit quotient differences can accompany zero carry current under correlated complementary pairs. Full-period and independence assumptions are measurable requirements. | [source](science/beat.json)
S13 | tested | Coefficient ring projection | For four addends in base 36, the nonzero rational current has rank two while its image in characteristic 37 is zero. Include the coefficient ring and normalization in the receipt. | [source](studies/video_audit/CRAM_Ring_Readout_Analysis.md)
S14 | tested | Torus phase | The four moduli 260,365,584,11960 have LCM 873080. Phase shearing straightens modular exclusions. Its effect depends on the chosen registered prime factors and does not by itself decide primality. | [source](studies/prime_torus/CRAM_Prime_Torus_Discovery.md)
S15 | tested | Prime recurrence | Independent sieves agree through 600000000. Conditional recurrence ratios improve after registering more local exclusions, including on a 100–300 million holdout. The residual and baseline depend on window and model. | [source](studies/atom_layers_next/CRAM_Atom_Registration_Extended_Verification.md)
S16 | tested | Composite depth | Divisibility crossings at each prime power provide support and multiplicity separately. The ten-million-address test found no mismatch with independently computed factor depth. | [source](studies/composite_extension/CRAM_Composite_Extension_Verification.md)
S17 | tested | Composite recurrence | Composite and square lag labels have their own local factors and pooled comparisons. The conditional expectation uses exact overlap terms; it is a bounded test rather than a global asymptotic theorem. | [source](studies/composite_extension/CRAM_Composite_Extension_Verification.md)
S18 | tested | Prime sign / CM class | The primes 97 and 1429 share residues modulo 36 and 37 yet have opposite eta coefficients. A class-sensitive observable supplies information beyond a fixed finite residue stack. | [source](studies/audit/README.md)
S19 | tested | Class polynomial and Gaussian generator | For the 39175 split primes below one million the quartic Frobenius cycle class agrees with the Gaussian phase. The cycle reader identifies inverse order-four classes together. | [source](studies/audit/primes.json)
S20 | tested | Cyclotomic pair and third channel | For the specified unscaled order-37 f and f0 lap observations, an integer polynomial reconstructs the root. At order 231 an explicit composite-ring case requires a third channel to separate a collision. | [source](studies/composite_extension/CRAM_Composite_Extension_Verification.md)
S21 | tested | Reversible transport carry | On the constructed 1332-state sector, the transported operation needs an explicit carry. The untwisted product fails for 739260 of 1774224 tested ordered pairs. | [source](studies/expanded_cram/CRAM_Ring_Aware_Expansion.md)
S22 | tested | Manuscript atlas | The mechanical atlas indexes 78 positions and 134 records, with 129 runnable programs, 3143 instructions and five open records. These are model and transcription results. | [source](studies/atlas/CRAM_Mechanics.md)
S23 | tested | Glyph assignment | The supplied page 25–28 to page 74 registration has only two matching pages in the scored placement. The damaged prefixes and transcription alternatives remain observable hypotheses. | [source](studies/audit/registration.json)
S24 | tested | Fault coverage | In the supplied finite model, adding a 299 sister to the four rings plus existing sister corrected 26894 single-register substitutions. Coverage concerns the declared fault model. | [source](studies/mock_insights/CRAM_Mock_Theta_Insight_Mining.md)
S25 | tested | Five-day seam | The 1820 and 1825 shifts give different positions on the declared phase registers. Their relationship is an arithmetic boundary and a historical interpretation to be evaluated independently. | [source](studies/audit/registration.json)
S26 | tested | Graph field | The discrete torus model checks its prescribed source equation at 97236 sites. Its potential, gradient and beam response depend on graph, field, weight and boundary choices. | [source](../../star-torus-lambda-2026-12-30/REPORT.md)
S27 | failed prediction | Cone pull bound | The preregistered A3 pull bound failed in the cone calculation. The accompanying field equalities passed their stated tests. Retain both outcomes. | [source](../../cone-lift-lambda-2026-12-30/REPORT.md)
S28 | control | Radial theta mutant | The selected radial test did not distinguish the proposed swapped-coefficient mutant at all 45 cases. A different independent observable is required for that fault. | [source](../../four-open-items-2026-12-31/REPORT.md)
S29 | tested | N5 and N7 versions | The same criterion IDs can have different windows, measurements, and statuses. Always include the run path, preregistration, observable, source and event before comparing. | [source](REGISTER.md)
S30 | tested | Corrected prime factors | 11960=8×5×13×23. The factor 73 enters the joint four-ring LCM through 365 and 584. | [source](studies/atom_layers_next/CRAM_Atom_Registration_Extended_Verification.md)
S31 | open | Physics inference | A mathematical probability current or graph solution is a candidate for a physical model. Test with synchronized states, units, independent interventions and energy measurements before drawing physical conclusions. | [source](science/README.md)
S32 | open | Source and production | The Python reference, independent integer models and atlas execute in software. Source-authenticated event streams, hardware timing and manuscript intent require their own evidence. | [source](README.md)
P48A1 | derived | Fifth-operator target precision | For X=r+MK and h=b/gcd(M,b), K mod h suffices for X mod b. Authentic observation and sufficient precision remain necessary. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48A2 | derived | Floor-drop and seventh-order support | The report derives Euclidean floor-drop and tests a seventh-order application. The named Rust implementation was not located in the reviewed trees. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48A3 | derived | Star-anchor inverse | The inverse formula with e=±1 holds under its stated conditions. The report records a control against an unrestricted extension. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48A4 | tested | Cascade support and blindness | Linear propagation and parity support hold under the stated input factors. At deep levels some lanes become insensitive to the specified inputs. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48A5 | tested | Finite observation window | Six lanes are irredundant for the reported original full window. Minimum distance and extended coverage require a specified input window. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48T1 | derived | Carry symmetry and current | The report gives the symmetry-allowed dimension, a threshold for nonreversibility and realized-rank certificates. Coefficient field and input model remain part of the reading. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48T2 | conditional | Uniform-fiber entropy | The entropy expression depends on uniform fibers. Its mathematical value alone does not establish physical entropy production. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48T3 | tested | Multiplication-by-four orbit | The odd-shell orbit distribution was enumerated on 15015 points. The natural residue projection maps 1332 period-six points to only 1300 target slots. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48T4 | reported | Stirling transport | The source script was located. The report did not rerun it or establish claims beyond the specified sampling and admissibility assumptions. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48G1 | derived | Graph flux | For a connected finite graph with a zero-sum source, the sum of boundary fluxes equals the enclosed source. Box and source conditions matter. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48G2 | conditional | Graph compatibility weight | Uniform compatibility weight follows from the report’s specified conditions. A physical conductance law needs additional evidence. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48G3 | derived | Flank and norm algebra | The arithmetic flank and split-complex norm relations are mathematical identities in the specified construction. Physical signature is a separate question. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48G4 | derived | Quadratic-form signature | The report derives the signature for its specified n+2 variables with positive n. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48Q1 | tested | Binomial and unitary evolution | The binomial winding identity is a separate observable from unitary propagation. Seven cycle sizes and a rational Cayley alternative were checked. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48Q2 | derived | Odd-order radial limit | The report supplies an analytic argument for the raw f limit at odd roots and identifies an earlier compensated-rate statement. Lean was not rerun. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48Q3 | derived | Denominator progression | The denominator-zero progression is determined for the stated series. Radial singularity claims for a full function need further analysis. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)
P48Q4 | derived | Odd-order lap and tail | The f lap at odd order has an exact geometric tail correction. This does not establish a blanket truncation rule for all seventeen functions. | [source](../../profinite-synthesis-verification-2027-01-01/REPORT.md)

## Independent Dresden–CRAM session, cycles I–III (31 December 2026)

[Complete 46-entry law and observable ledger](../parallel-runs/dresden-cram-session-2026-12-31/LAW_REGISTER.md) · [machine-readable records](../../dresden-cram-session-2026-12-31/laws.json) · [source reports and replay](../../dresden-cram-session-2026-12-31/README.md). The new ledger preserves scope, overlap with BC01–BC32, and original receipts. Its entries are not added to the historical criterion counters above.
