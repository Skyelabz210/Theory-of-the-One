# The unbroken Safe Basis, sister trays and the winding engine

Anthony Diaz’s fixed-primary CRAM configuration has six lanes, in order **2, 3, 5, 7, 11, 13**. They give one address modulo **30,030**. A sister tray can use any positive modulus, including a composite or a higher power of a primary prime. To read it exactly for every signed source, the machine needs observations that resolve that particular target. The fifth operator, **transduction**, turns those observations into the target signature. This page connects the Lean proofs in Theory of the One to their NINE65 implementation and its limits.

## 1. The primary address

For a signed source $X$, the primary reads $(X\bmod 2,X\bmod 3,X\bmod 5,X\bmod 7,X\bmod 11,X\bmod 13)$. The Chinese remainder theorem makes this a ring isomorphism from $\mathbb Z/30030\mathbb Z$ to the product of the six lane rings. **Every possible six-tuple occurs exactly once per period.** The signed-source theorem checks that the forward map is literally coordinatewise reduction. Its inverse specifies uniqueness of the address. The runtime can consume lane-sized views directly. [Six-lane CRT equivalence](../adapters/MockThetaAnalytic/SafeBasisCRT.lean)

Keeping the primary intact is an architectural contract with a concrete arithmetic consequence. If lane $p$ is omitted, $0$ and $30030/p$ agree on every surviving lane and differ on $p$. Heterogeneous operations that require the intact signature can no longer rely on it. Conversely, a factorization used to *describe* the intact primary removes no lane. For example, $30030=2730\cdot11$ gives eleven sheets over each base address modulo 2730. [Missing-lane proof](../adapters/MockThetaAnalytic/SafeBasisCRT.lean) · [Omission controls](../tools/check_winding_engine.py) · [NINE65 covering coordinates](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/lean4/FoliatedCoprimeGeometry/FoliatedCoprimeGeometry/Integration.lean)

## 2. The sister reading and the winding it resolves

Let $M=30030$, $r=X\bmod M$ with $0\leq r<M$, and write $X=r+MK$. Here $K=\lfloor X/M\rfloor$ names the mathematical quotient. The state retains observations and their bindings. Winding is derived when a consumer requests it.

Read the same source at a positive anchor $A$, obtaining $s=X\bmod A$. Set $d=\gcd(M,A)$, $a=A/d$ and $m=M/d$. Then

$$s\equiv r\pmod d,\qquad K\equiv ((s-r)/d)\,m^{-1}\pmod a.$$

The overlap makes the division exact. The inverse exists because $m$ and $a$ are coprime after division by the full gcd. At $a=1$ the quotient observation is trivial. Equivalently the engine can use the shell's view $r\bmod A$ in the subtraction. This is CLASS-R arithmetic. Fixed public units can be inverted on composite rings. A field is required for a contract promising an inverse for *every* nonzero data value. [Integer readout and nonunit chart](../formal/universal/IntegerSpecialization.lean)

For $A=cM+\varepsilon$, $\varepsilon\in\{-1,1\}$, the public inverse is $-\varepsilon c$. At $M+1$, read $(r-s)\bmod A$. At $M-1$, read $(s-r)\bmod A$. Under $X\mapsto X+M$ the shell is fixed, $K$ increases by one, and the raw sister reading steps by $M\bmod A$. The familiar raw $-1$ or $+1$ occurs for adjacent anchors. Separately, an increment $|e|<M/2$ can change the Euclidean quotient only by $-1,0,1$. To decode an *integer* winding from one residue, the allowed set of windings must contain at most one representative of each queried class. A known interval of span less than $a$ suffices. [Both star signs](../formal/universal/WindingEngine.lean) · [Signed window theorems](../formal/universal/StarLift.lean)

## 3. Which targets become exact

For a positive target $b$, define $h_b=b/\gcd(M,b)$. Once $r$ is fixed, two windings give the same target reading exactly when they agree modulo $h_b$. With sisters $A_i$, their joint winding resolution is

$$R=\operatorname{lcm}_i\big(A_i/\gcd(M,A_i)\big),\qquad MR=\operatorname{lcm}(M,A_1,\ldots,A_n).$$

The target is recoverable for every signed source **if and only if** $h_b\mid R$. With the primary alone this reduces to $b\mid M$. For *every* positive $b$, one sufficient construction is to obtain an authentic sister reading at $A=Mh_b$. Its reduced precision is exactly $h_b$ and its size depends on the target, independently of the source magnitude. A smaller or already available anchor often suffices. A star anchor chosen as a multiple of $h_b$ can exceed $h_b$ even when its gcd with $M$ is one. [Combined resolution and minimality](../formal/universal/CoupledAnchors.lean) · [Recoverability and constructive choice](../formal/universal/WindingEngine.lean)

| Target | Required winding | Authentic observations that suffice |
|---|---:|---|
| 77 or 143 | 1 | Both divide 30,030. Their readings can be taken from the primary. |
| 34 | 17 | Add one reading mod 17. Without it, sources 0 and 30,030 have identical primary readings and target values 0 and 8. |
| 242 | 11 | A mod-121 sister shares 11 with the primary and supplies one further factor of 11. Duplicating the existing mod-11 lane contributes none. |
| 484 | 22 | Mod-4 and mod-121 sisters supply winding modulo 2 and 11. Together the source period is 660,660. Either alone leaves an alias. |

For a worked fifth-operator call, take $X=30031$ and target 242. The primary shell is 1, the sister reading modulo 121 is 23, and $M/11=2730\equiv2\pmod{11}$. The derived winding class is $((23-1)/11)\cdot6\equiv1\pmod{11}$. Transduction gives $(1+30030\cdot1)\bmod242=23$. Replacing the winding representative by 12 produces the same answer. [Exact signed controls](../tools/check_winding_engine.py)

## 4. Transduction, the fifth operator

Transduction changes the tray on which a source is read. In target lane $b$ it consumes the shell view $t_b=r\bmod b$, public $m_b=M\bmod b$, and an on-demand winding reading $q_b$. The output is

$$\operatorname{project}(t_b,q_b,m_b,b)=(t_b+m_b(q_b\bmod b))\bmod b.$$

The Lean theorem `transduction_lane_iff` proves that this value equals $X\bmod b$ exactly when $q_b\equiv K\pmod{h_b}$. `transduction_from_sister` feeds an actual anchor reading and its public inverse into that expression. `transduction_signature_iff` proves the condition for the entire ordered target list, including repeats, composite moduli, and signed sources. Each output lane depends on its own evidence. Neither scalar $X$ nor a winding ledger is an argument of `transduceTray`. [Fifth-operator source and public types](../formal/universal/WindingEngine.lean)

NINE65 implements the arithmetic as `project_with_lift`. Its `transduct_with_lift_provider` requests typed evidence for each target lane. The Rust provider contract requests $K\bmod b$; the Lean theorem proves how much of that class affects the answer. `AdjacentWindingEvidence` holds two readings and returns a representative derived from the adjacent pair. Interpreting that representative outside its fundamental window requires the target-period criterion above. The delegated bounded `TransductionMap` uses an internal scalar CRT rank correction. A theorem about the lane formula alone cannot certify a broader prohibition on internal scalar materialization. [Lift-aware Rust operator](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/exact_transcendentals/src/lifted_transduction.rs) · [Adjacent provider](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/exact_transcendentals/src/cram_anchor.rs) · [Canonical base map](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/exact_transcendentals/src/transduction.rs)

## 5. Phase locking and admissible updates

A finite collection of scalar readings comes from some integer exactly when every pair agrees modulo the gcd of its moduli. Its source class is unique modulo their lcm. For 77 and 143, exactly **1,001 of the 11,011** possible pairs agree modulo 11. These sister views already fit within the primary. A coprime sister has no nontrivial shared-factor check. In either case authenticity requires source, operation, phase and epoch binding by the producer.

For heterogeneous updates of two scalar-compatible lanes, compatibility of **every** admitted input pair is preserved exactly when the two updates descend to one common map on the shared quotient. Incrementing both 77 and 143 works. Incrementing only the 77 lane is a bijection on that lane, yet it takes the valid pair $(0,0)$ to the invalid pair $(1,0)$. A system intentionally implementing a different joint relation must declare and preserve that relation. [General shared-update theorem](../formal/universal/WindingEngine.lean) · [Concrete NINE65 equivalences and phase-lock theorem](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/lean4/FoliatedCoprimeGeometry/FoliatedCoprimeGeometry/Integration.lean) · [Owner’s fixed-primary contract](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/docs/proofs/cram/FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md)

A clean sister can also serve as a fault check under a separate, explicit model. In a contiguous source window of cardinality $W\le 30030$, one changed primary lane $m_i$ is always detected exactly when $W\le\operatorname{lcm}(30030/m_i,A)$ for a trusted checker modulo $A$. This is detection, not source authentication or correction. [Pinned proof and counterexamples](../evidence/current/cram-research-cycle/f05/README.md)

## 6. Infinitely many possible sisters

Two statements have different quantifiers. **For every target** a suitable finite observation can be specified. **For a fixed family** of admitted observations, only the targets dividing one of its refined source periods can be read. A compatible tower for the full profinite integers would need joint periods cofinal for *all* positive moduli, together with the corresponding same-source observations for machine use.

The selected tower in this repository admits $M^n$ for $n\geq0$. It refines precisely the finite moduli whose prime factors lie in the six primary lanes, in the sense that each such modulus divides a stage. It misses 17 at every stage. Repeating the same primary reading, even many times, gives no new precision. For example $0$ and $30030$ agree modulo $M$ and differ modulo $M^2=901800900$.

The selected compatible tuples form a compact Hausdorff space with clopen finite-coordinate neighborhoods and a dense integer image. Every continuous readout from it to a discrete space factors through a single finite stage. Continuous additive circle characters likewise factor through finite stages and are labeled by values at the integer source 1 killed by some $M^n$. A general limit point need not be an ordinary integer. An infinite Fourier transform or an identification with a mock theta function requires separate analytic hypotheses. [Topology](../adapters/MockThetaAnalytic/ResidueTopology.lean) · [Finite readouts](../adapters/MockThetaAnalytic/ResidueReadout.lean) · [Characters](../adapters/MockThetaAnalytic/ResidueCharacters.lean) · [Character parameters](../adapters/MockThetaAnalytic/ResidueParameters.lean) · [Revised profinite manuscript](../foundations/profinite_bridge/2026-11-20/profinite_bridge/The_Profinite_Bridge_Revised.md)

**Directed sister schedules (17 December 2026).** A schedule adds sister readings stage by stage while the primary stays configured. It covers $b$ when $b$ divides the joint period of some stage, and one stage reads the target residue of every signed source exactly when $b$ divides that period. Every $b$ splits by gcd-stripping as $g\cdot c$ with $g\mid M^b$ and $\gcd(c,M)=1$, so a schedule reads every positive modulus exactly when it reads each $M^e$ and each $c$ coprime to $M$. Refined stars, with sisters at $M^{i+1}$ and $(c+1)M^{i+1}+1$, read every positive modulus. 34 is read at stage 2 through 60,061. Stars $cM+1$ at one precision read $b$ exactly when $\gcd(b/\gcd(M,b),M)=1$, so they miss 4 and 242. Composite sisters $22^{i+1}$ locked to lanes 2 and 11 beside the stars read 4, 242, 484 and 34 at stage 2. A target whose required winding period shares 3, 5, 7 or 13 with the primary needs that lane in the lock. Over a schedule that reads every modulus, the compatible readings are homeomorphic to the readings at all positive moduli, and every circle point of finite order is a character. Every even order is reached, which gives the radial packet limits below and their return to integer coefficients with Safe Basis addresses. [Schedules](../adapters/MockThetaAnalytic/SisterSchedule.lean) · [Tower](../adapters/MockThetaAnalytic/ScheduleTower.lean) · [Characters](../adapters/MockThetaAnalytic/ScheduleCharacters.lean) · [Phase and readback](../adapters/MockThetaAnalytic/SafeBasisPhase.lean) · [Radial limit and return](../adapters/MockThetaAnalytic/ScheduleRadial.lean) · [Review](reviews/2026-12-17-safe-basis-to-continuum.md)

## Signed order-34 endpoint

The [order-34 integration](reviews/order34-native-transduction.md) feeds a same-source reading at 60061 through signed StarLift and the fifth operator into the translated endpoint. It includes the analytic error budget, the producer boundary and an independent parity/mod-17 oracle.

### Zeta as a test of exact residue transport

For a positive integer $n$, let $r=n\bmod 30030$ and let $u=n\bmod17$ be an authentic reading of the same source. Derive the quotient class $k=15(u-r)\bmod17$ on demand. Because $30030\equiv8\pmod{34}$, the order-34 reader returns $(r+8k)\bmod34=n\bmod34$ without reconstructing or retaining the full quotient. The primary by itself cannot do this: 1 and 30,031 have the same primary address but land in classes 1 and 9. Lean proves agreement with the independent parity-plus-mod-17 readout. [Signed-source proof](../adapters/MockThetaAnalytic/Order34Source.lean)

For $\Re(s)>1$, write each positive index uniquely as $34m+j$, with $m\ge0$ and $1\le j\le34$. Routing the absolutely convergent Riemann zeta series by these addresses gives

$\zeta(s)=34^{-s}\sum_{j=1}^{34}\zeta(s,j/34),$

where $\zeta(s,a)$ is the Hurwitz zeta function and $j=34$ represents residue zero. This identity extends meromorphically. The defining Dirichlet series itself does not converge on the critical line. CRAM supplies exact addresses, not the analytic continuation or a statement about zeros.

An independent weighted test uses the primitive quadratic character modulo 17 and its induced character modulo 34. Both give $L(0)=0$, but deleting the even classes changes $L(-1)$ from $-4$ to $+4$. The order-34 reader is unchanged. The pinned Lean audit verifies the routing, two separating controls and finite Bernoulli numerators; the interpretation as analytic special values is classical. [Proof and exact replay](../evidence/current/cram-research-cycle/dirichlet-34/README.md)

For historical context, [Guth and Maynard](https://annals.math.princeton.edu/2026/203-2/p06) improved a zero-density bound, not an exclusion result. [Clay's December 4 statement](https://www.claymath.org/news/millennium-prize-problems-update/) acknowledges Levent Alpöge's November 20 announcement of a formally verified proof of the Riemann Hypothesis and distinguishes it from the ongoing work of rigorous human understanding. Neither result is a premise of the CRAM theorems.

## Which star orientations do the targets require?

Take local shell readings modulo 36, 72 and 144 from one signed integer. Give each shell one adjacent sister, either its successor (+) or its predecessor (−). Give the last frame an additional reading modulo 77. The destinations and the observations available to each destination determine the signs. The six-prime primary stays configured throughout.

| Shell | Target | Required winding period | Local observations that suffice | Collision if the sign flips |
|---|---|---|---|---|
| 36 | 74 | 37 | 36, 37 | 0 and 1,260 agree modulo 36 and 35, but differ by 2 modulo 74. |
| 72 | 584 | 73 | 72, 73 | 0 and 5,112 agree modulo 72 and 71, but differ by 440 modulo 584. |
| 144 | 1,001 | 1,001 | 144, 143, 77 | 0 and 1,607,760 agree modulo 144, 145 and 77, but differ by 154 modulo 1,001. |

For a given route let $P$ be the LCM of its observation moduli. Sources with the same observations differ by multiples of $P$. An all-signed target $b$ is readable exactly when $b$ divides $P$. Otherwise 0 and $P$ witness the failure. With local observations, or with all three frames pooled, **(+, +, −)** is the only choice that supplies all three targets. The first two targets require 37 and 73. Without the primary, only 143 supplies the factor 13 for the last target. If the pooled reader can also query the primary, **(+, +, +)** works too, since the primary already supplies 7, 11 and 13. [Coupled-anchor proof](../formal/universal/CoupledAnchors.lean) · [Signed fifth-operator proof](../formal/universal/WindingEngine.lean)

Run `python3 -I tools/check_winding_engine.py` from the repository root. The replay exercises all eight sign choices, three routing rules and three targets on 15 signed sources (1,080 cases). It derives the needed components of the winding from sister readings. The source integer supplies the independent expected result. The Venus phase boundaries 0, 236, 326, 576 and 584 give the (11, 13) readings (0, 0), (5, 2), (7, 1), (4, 4) and (1, 12). The closing addition of 8 takes residue 4 to 12 modulo 143, where $12^2=1\pmod{143}$. [Executable controls](../tools/check_winding_engine.py)

### A pointwise flow readout

The same command reads 20 samples of the integer $x$-vorticity component at grid point (4, 4, 4), ten each from the N=32 Taylor–Green and ABC runs. The fixture retains the reported six lanes, signed oracle and step from each run's Test 5 table. For consecutive samples $x,y$ of the same flow, the decoder forms $y^2-x^2$ lane by lane. The 11 and 13 lanes give its shell modulo 143. The remaining four give its winding modulo 210. The signed columns independently check both that winding class and the result modulo 30,030. [Fixture](../tools/fixtures/n32_x_vorticity.csv) · [Pinned solver log](https://github.com/Skyelabz210/NS-Regularity/blob/5662881315eb72adc4595ae34015a14acac94181/fp2_nttns/NS_FULL_TEST_OUTPUT.txt#L458-L482)

Across 18 transitions, exactly two satisfy $y=ux\pmod{143}$ for some $u$ with $u^2=1\pmod{143}$. Both occur in the ABC trace. At steps 4→5 the multiplier is 12 and the squared-change winding is 165 modulo 210. At steps 8→9 they are 131 and 87. A zero squared change modulo 143 therefore coexists with a nonzero squared change in each recorded example. This readout measures one component at one grid point. Controlling continuum vortex stretching would require an estimate over space and scales. [ABC source rows](https://github.com/Skyelabz210/NS-Regularity/blob/5662881315eb72adc4595ae34015a14acac94181/fp2_nttns/NS_FULL_TEST_OUTPUT.txt#L625-L647)

## Proof locations and replay

| Question | Source of record |
|---|---|
| What is the portable mathematical contract? | Theory of the One’s standard-library proof of [winding and transduction](../formal/universal/WindingEngine.lean) and [Mathlib proof of CRT saturation](../adapters/MockThetaAnalytic/SafeBasisCRT.lean). |
| Where are the other CRAM proofs? | NINE65’s [universal K-elimination package](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/lean4/CRAMUniversal/README.md), [finite geometry proof map](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/lean4/FoliatedCoprimeGeometry/README.md), and [kernel verification receipt](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/lean4/FoliatedCoprimeGeometry/evidence/runs/20261128T214234Z-i5us5ovf/verification.json). |
| Which code consumes encrypted winding? | In NINE65, the digit evaluator's carry ciphertext is added to the affine component in the low plaintext field before slot return. In the reference configuration this uses $K\bmod65537$. The planner still enforces a unique signed interval for its 36/37 restoration certificate and checks source history and error bounds. This is a source trace. Widened encrypted configurations and their cost require separate runs. [Consumer and certificate](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/nine65/src/ops/public_refresh_circuit.rs) · [Runtime status](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/docs/PUBLIC_REFRESH_STATUS.md). |
| How do I check this integration? | With pinned Lean and Mathlib available, run `sh tools/verify_winding_engine.sh` from the repository root. The [local receipt](../evidence/current/winding-engine/README.md) gives the pins, named audits, independent controls and regression counts. |

The NINE65 links are pinned to `f92b521b48978ae3be089f5addaa9c62efd72461`. The mathematical results use exact modular arithmetic. Building and auditing these proofs establishes their statements under the declared hypotheses. Authenticating a live stream and measuring a particular execution remain implementation tasks.
