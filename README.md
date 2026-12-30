# Theory of the One — Draft

> **Research draft.** Active coherence review and formal verification. See [evidence status](evidence/STATUS.md) for the scope of checked results.

**Configurable Residue Arithmetic Machines**  
Anthony Diaz (Acid) · Research repository

**Theory of the One develops the consequences of Euclid's account of unity, number, and measurement for exact computation.** It begins with the definitions as written, identifies their edition, and makes the mathematical derivations explicit.

**CRAM is the configurable machine architecture developed from that foundation.** It uses coordinated residue observations as operative state. Its contracts specify what those observations determine and how operators preserve their meaning across applications.

Read [the foundational chain](docs/EUCLID_TO_CRAM.md): **Euclid's text → proved consequences → CRAM machine architecture → applications**. Modern notation expresses the derivations; the quoted source text retains its wording. Each result states its definitions and hypotheses, and each machine design identifies its implementation choices.

The name follows the author's current expansion: **Configurable Residue Arithmetic Machines**. Earlier sources using “Chimera” are retained as historical terminology.

## The organizing idea

A computation need not carry a reconstructed integer or a stored scalar winding to answer an exact arithmetic question. It can preserve authentic residue and anchor evidence and derive the required observable when needed.

For adjacent moduli, with `M > 0`, `A = M + 1`, `r = X mod M`, `s = X mod A`, and Euclidean quotient `K = X / M`:

```text
positive query:  (r - s) mod A =  K mod A
negative query:  (s - r) mod A = -K mod A
```

These congruences apply to arbitrary signed integers. An admitted quotient window selects an exact integer K when that is the requested result. K is a derived observable, not a persistent field.

The broader organizing criterion is exact observability: a requested result is recoverable from an observation precisely when it is constant on that observation's fibers. The supplied formal package develops constructive instances, coupled anchors, target transport, bounded divmod/GCD, and operation counts.

For the fixed six-lane configuration, start with the [Safe Basis, phase locking, sister trays and fifth-operator proof guide](docs/WINDING_ENGINE.md). It links the proofs here to the matching CRAM geometry and Rust transduction in NINE65.

## Prime observables: fixed-capacity fluid breakthrough

CRAM can preserve a digit the next nonlinear collision needs without carrying a reconstructed fraction. At the prime-11 pole into step 2050, the chosen center is evaluated at the original ring capacity while the true state's uncertainty is tracked separately. Both fixed-register profiles certify through **step 2062** there, including **431 pressure poles**. Reading one more authentic digit of the starting density moves the first refusal from 2063 to [2076](evidence/current/cram-research-cycle/cram-fluid-loop/step-2063-source-digit-trade/README.md). With four more digits after that and a lossless packed shape, both profiles certify through **step 2108**, across **440 poles**, and first refuse at [2109](evidence/current/cram-research-cycle/cram-fluid-loop/step-2076-compact-shape/README.md), in a smaller stored state than the original. [Result, uploads, and reproduction](evidence/current/cram-research-cycle/prime-observables/README.md).

The [prime-power observability proofs](evidence/current/cram-research-cycle/prime-observables/PROOFS.md) establish sharp source widths for unit monomials and the complete local pressure read, including cancellation at small primes. They separate a digit proved to exist, a packet that actually carries it, and a prime not covered by the declared frame. Six [Lean-checked normalization and alias lemmas](formal/universal/PrimeObservableCenter.lean) pin down what the phase packet determines. The [research queue](evidence/current/cram-research-cycle/prime-observables/research-queue.json) tracks Lean formalization, multi-prime controls, and transfer to other CRAM operators. The [prime return clocks](evidence/current/cram-research-cycle/prime-observables/prime-orbits/README.md) prove exact recurring pole spacings at 11 and 29 on one matched symmetric seed, and eventual pole-free cycles at 13 on named seeds. These are grouped-row results, not general fluid or continuum claims.

At output 2063, where the original profiles stop, the six-digit chart still determines seven digits of the plane-1 minus plane-2 pressure. The plane-0 minus plane-2 pressure has five common digits on that enclosure. The project skill computes either read and the paper proves both limits, including the corresponding 143/145-digit result on the wider chart. [Run the skill](.agents/skills/cram-fluid-prime-power/SKILL.md) · [White paper and proofs](.agents/skills/cram-fluid-prime-power/references/white-paper.pdf) · [Replay the evidence](evidence/current/cram-research-cycle/prime-observables/VERIFICATION.md)

## Mock theta functions in the residue construction

Lean constructs the coefficients of all four functions in Ramanujan's original third-order group. Each summand has numerator $q^{n^2}$.

| Function | First index $n$ | Denominator of the $n$th summand |
|---|---:|---|
| $f(q)$ | 0 | $\prod_{j=1}^n(1+q^j)^2$ |
| $\phi(q)$ | 0 | $\prod_{j=1}^n(1+q^{2j})$ |
| $\psi(q)$ | 1 | $\prod_{j=1}^n(1-q^{2j-1})$ |
| $\chi(q)$ | 0 | $\prod_{j=1}^n(1-q^j+q^{2j})$ |

Each denominator has a unique formal reciprocal. Only summands with $n^2\le d$ can contribute to coefficient degree $d$. For each series $g$, the finite root theorem recovers $g_N(t\zeta)$ from the complete weighted residue packets at period $L$ when $\zeta^L=1$. The coupled-anchor theorem supplies such a period for a certified target root. [Formalization and source map](docs/reviews/2026-11-20-profinite-mock-theta-formalization.md)

Both fifth-order groups are formalized. For $i=0,1$, each of $f_i,\phi_i,\psi_i,\chi_i,F_i$ has a coefficient construction, a bound on its contributing summands, and a finite root evaluation using the coupled-anchor period. [Zero-subscript Lean source](formal/universal/MockThetaFifthZero.lean) · [One-subscript Lean source](formal/universal/MockThetaFifthOne.lean) · [Formulas and proof map](docs/reviews/2026-11-20-fifth-order-mock-theta.md)

The seventh-order module constructs $\mathcal F_0,\mathcal F_1,\mathcal F_2$ and proves finite evaluation for each. This completes coefficient and packet coverage for all seventeen original functions, across the groups of four, ten, and three. [Seventh-order Lean source](formal/universal/MockThetaSeventh.lean) · [Formulas, index conventions, and independent checks](docs/reviews/2026-11-20-seventh-order-mock-theta.md)

The four mock theta suites passed **32,866 exact assertions**, including independent coefficients of all seventeen functions through degree 40 and fourteen seventh-order Euler-product comparisons reaching degree 108. The even-order boundary values of the third-order $f$ are covered below.

The standalone Lean adapter pairs a signed NINE65 quotient and target readout with the finite packet evaluation for each of the four third-order functions. Its Lake project pins the two upstream revisions and includes executable examples for adjacent and other invertible anchors. [CRAMMockThetaBridge source and verification](adapters/CRAMMockThetaBridge/README.md)

## Partition rank, crank, and the shadow prime 11

The eleven partitions of six have one ordinary crank in each class modulo 11. Their rank histogram has empty bins at 4 and 7. Lean proves both results and exact integer criteria for uniform counts. It also proves that the coefficients of each seventh-order series can weight partition sizes in a finite crank character sum. Paired S8 readings evaluate that sum when each partition's crank supplies the signed increment in the specified transition. [Partition definitions](formal/universal/PartitionCrank11.lean) · [S6 and S8 readings](formal/universal/CrankShadow11.lean) · [Character and weighted pairing theorems](formal/universal/CrankCharacter11.lean) · [Formulas and examples](docs/reviews/2026-11-20-crank-shadow-eleven.md)

The crank and shadow suite passed **247 exact assertions**. [Crank execution log](evidence/current/profinite-mock-theta/crank-shadow-smoke.log)

## The analytic shadow of the third-order f

For $q=e^{2\pi i z}$, the holomorphic part of the normalized completion $M_f$ is $q^{-1}f(q^{24})$. Its weight-$3/2$ shadow is $4\sum_{m\equiv1\ (6)}m q^{m^2}$. Projecting the completion onto Fourier degrees $r$ modulo 11 projects its shadow onto degrees $-r$. Exactly five of the eleven projected completions have zero shadow. The review derives this result from Zwegers' completion and spells out what a CRAM degree observation supplies. [Formula, proof, and evidence](docs/reviews/2026-11-20-third-order-analytic-shadow.md) · [Exact Lean coefficients](formal/universal/MockThetaShadow.lean)

The Laurent normalization and unary theta coefficients passed **9,504 exact checks**. [Exact execution](evidence/current/profinite-mock-theta/third-order-shadow-smoke.log) · [Numerical evidence](evidence/current/analytic-shadow/README.md)

Lean now differentiates the **full infinite Fourier completion**. It proves holomorphicity of the defining series for $f$ inside the disk, bounds the nonholomorphic modes and their derivatives uniformly above any fixed positive height, and obtains $\xi_{1/2}M_f=4\Theta$ at every point of the upper half-plane. The projected shadow vanishes identically exactly in classes $1,3,4,5,9$ modulo 11. Zwegers supplies the modular transformation law. [Named completion theorem](adapters/MockThetaAnalytic/MockCompletion.lean) · [Infinite differentiation](adapters/MockThetaAnalytic/ShadowInfinite.lean) · [Analytic audit](adapters/MockThetaAnalytic/verification.json)

## Quantum radial limits of the rank and crank

At the cusp $-1$ the singular terms of $f(q)+b(q)$ cancel and leave 4. At $i$, the corrected function is $f(q)-b(q)$ and the value is $4i$. Lean proves both limits. At the eleventh root $w=\zeta=e^{2\pi i/11}$ the general rank/crank theorem of Folsom, Ono, and Rhoades gives $(1-\zeta)^2$ with compensating scalar $\zeta$. Lean proves the finite formula there. The signed coefficient series sums to the defining $f$ everywhere in the open disk. The review gives the radial hypotheses and Zagier's transformation criterion for quantum modularity. [Radial formulas and proof map](docs/reviews/2026-11-20-quantum-radial.md) · [Finite boundary formulas](formal/universal/QuantumRadial.lean) · [Taylor series and radial transfer](adapters/MockThetaAnalytic/ThirdOrderTaylor.lean) · [Numerical evidence](evidence/current/quantum-radial/README.md)

At $w=1$, the same two-variable series gives the weight-$3/2$ quantum modular form proved by Bryson, Ono, Pitman, and Rhoades. Lean evaluates its terminating cusp sums and proves its translation law. At $x=1/11$, the finite inversion defect agrees with an independent eta period integral to better than $2\times10^{-61}$. [Known quantum form and source conventions](docs/reviews/2026-11-20-quantum-radial.md#a-quantum-modular-form-from-the-same-two-variable-series) · [Exact cusp construction](adapters/MockThetaAnalytic/QuantumStrange.lean)

Lean proves the weight-$1/2$ quantum transformation at the reflected cusps $-1/34$ and $-1/10$. The normalized cusp difference $\phi_{\rm FKTY}(-1/34)-\sqrt{17/5}\,\phi_{\rm FKTY}(-1/10)$ equals the integral of one half of the differential shadow of $f$ at $u/24$, with kernel $(u+1/34)^{-1/2}$, along the vertical ray from $-1/24$ to $i\infty$. The proof identifies both boundary values by finite Fourier moments and derives the change of variables from the Jacobi theta transformation. [Period identity](adapters/MockThetaAnalytic/EichlerBridge.lean) · [Cusp limits](adapters/MockThetaAnalytic/EichlerBoundaryValues.lean) · [Derivation and independent numerical check](docs/reviews/2026-11-20-order-34-to-10.md)

For any signed source, the primary reading modulo $30030$ supplies its order-10 phase. Combining the primary with a mod-17 reading of the same source supplies the order-34 phase at period $510510$. After removing these phases, the complete packet arrays give the proved integral exactly. [Signed-source observations](adapters/MockThetaAnalytic/Order34Source.lean) · [Finite packet identity](adapters/MockThetaAnalytic/Order34QuantumPackets.lean)

Lean proves the radial limit of $f+b$ at every primitive 34th root. Watson’s identity gives $f(q)+b(q)=2\phi(-q)$ throughout the open disk, where $\phi$ is Ramanujan’s third-order series. At the root its summands halve after 17 steps. The resulting finite sum agrees with the stabilized boundary packets. At $e^{2\pi i/34}$ this identifies the compensated Taylor packet limit with the order-10 value and the shadow period. [Watson series at the root](adapters/MockThetaAnalytic/FORPhiRadial.lean) · [Order-34 radial limit and packet theorem](adapters/MockThetaAnalytic/FOROrder34.lean)

At every primitive 34th root Lean also proves a rate. With $\Phi(q)=\sum_n(-q)^{n^2}/\prod_{j<n}(1+q^{2j+2})$, which is Lean's `watsonPhi`, $|\Phi(t\zeta)-\Phi(\zeta)|\le K_\zeta(1-t)$ and $|f(t\zeta)+b(t\zeta)-B_{17}(\zeta)|\le2K_\zeta(1-t)$. Here $K_\zeta$ is an explicit finite expression in the first 17 endpoint terms, 1,572,318.7 at $e^{2\pi i/34}$. A second theorem keeps the norm of each endpoint factor instead of their least value and gives a constant 3.5 to 3.8 times smaller, 445,639.1 at $e^{2\pi i/34}$ (`phiRateConstantExact`, never larger than the first). A ball-arithmetic replay shows that the exponent 1 is attained and that the constants are 229 to 700 times (first) and 59.7 to 198.3 times (exact norms) the limiting slope, which no constant can undercut, so the bounds are informative only very close to the boundary. [Rate note](docs/reviews/2026-12-28-radial-rate-order34.md) · [Proof](adapters/MockThetaAnalytic/FORPhiRate.lean) · [Exact factor norms](adapters/MockThetaAnalytic/FORPhiRateExact.lean) · [Compensated rate](adapters/MockThetaAnalytic/FOROrder34Rate.lean) · [Replay receipt](evidence/current/quantum-radial/phi-radial-rate-order34.json)

The degree-labeled S6 residues of $f$ recover its shadow polynomial. Lean proves that integrating successive recovered polynomials over the full cusp ray converges to the order-34 to order-10 quantum period. The cutoff bound holds for the full period and for each prime-11 sector. Combining the finite integral with the order-10 endpoint and a same-source mod-17 reading gives the translated order-34 endpoint within $7680/\lfloor\sqrt{24D+1}\rfloor$ from the prefix through degree $D$. The rational cutoff theorem gives a sufficient degree for any positive tolerance. [S6 reconstruction](docs/reviews/2026-11-21-cram-shadow-reconstruction.md) · [Cutoff proof and replay](docs/reviews/2026-11-22-cram-shadow-period.md#a-certified-cutoff-for-the-translated-endpoint)

At the starting cusp $-1/24$, the raw period truncations have two distinct subsequential values. Averaging two cutoffs of the same S6 prefix using the sign-reversing shift gives uniform convergence at all real boundary parameters. At $-1/24$ the full average already equals the terminating FKTY value from the prefix through degree 852. [Endpoint proof and replay](docs/reviews/2026-11-22-cram-shadow-endpoint.md)

Lean proves that $f-b$ has the finite FOR radial limit at every primitive 24th root, using Watson’s identity $f(q)-b(q)=-4\psi(-q)$. The primary reading and a same-source reading modulo 8 determine the four winding classes at period $120120$. At the positive-angle root, the phase-normalized Taylor packets converge to the same exact value as the averaged S6 shadow period at $-1/24$. A mod-4 reading aliases two sources with opposite phases. [Order-24 theorem and replay](docs/reviews/2026-11-22-cram-order24.md)

At every primitive even root, Lean proves that the compensated radial series and the actual Taylor packets converge to the finite FOR value. The normalized packet limit gives the FKTY value at every rational of even reduced denominator. For order 22, removing prime 11 from S6 loses the character phase. A mod-11 reading from the same source restores it. [All-even-order proof and prime-11 control](docs/reviews/2026-11-22-cram-even-roots.md)

The unreduced Watson polynomial difference is divisible by $X^k+1$ in $\mathbb Z[X]$ for every $k\ge0$. For even $k>0$ it is also divisible by $X^s+1$ for every odd divisor $s$ of $k$. For every positive $k$ and every prime $p>3$, the root at $-1$ over $\mathbb F_p$ has multiplicity two when $k$ is odd and $p\mid k+1$. In all other cases the multiplicity is the largest power of $p$ dividing $k$. In characteristic 11 this gives eleven factors of $X+1$ at both $k=11$ and $k=22$. In characteristic 2, Lean proves that $(X^k+1)^2$ divides the difference for every $k$, and that the multiplicity is exactly $2^{v_2(k)+1}$: 2 for odd $k$, and $2^{e+1}$ for $k=2^eh$ with $h$ odd. For even $k$ one cyclic recursion proves the identity that gives the divisibility, and an exact cofactor with value 1 at $X=1$ gives the exact multiplicity. In characteristic 3, Lean classifies every positive $k$: the multiplicity is $3^{v_3(k)}$, except for odd $k\equiv2\pmod3$, where it is 4 when $k\equiv17\pmod{18}$ and 3 otherwise. [Exceptional characteristics](docs/reviews/2026-12-05-watson-exceptional-characteristics.md) [Universal congruences](adapters/MockThetaAnalytic/FORWatsonCongruence.lean) · [Exact multiplicities](adapters/MockThetaAnalytic/FORWatsonMultiplicity.lean) · [Characteristic two, even $k$](adapters/MockThetaAnalytic/FORWatsonCharTwoExact.lean)

The original fifth-order $\chi_0$ and seventh-order $\mathcal F_0$ have verified holomorphic defining series throughout $|q|<1$. Lean proves that their existing integer coefficients sum to those functions. They share the reciprocal product over $j=n+1,\ldots,2n$ and have different numerator powers, $q^n$ and $q^{n^2}$. [Fifth- and seventh-order source](adapters/MockThetaAnalytic/FifthSeventhHolomorphic.lean)

The ordinary partition crank, signed by parity and corrected by $-2q$, has Euler quotient $E(q)^3/E(q^2)^2$ in every degree. After Euler-square weighting, equality with the unary shadow is equivalent to a triangular divisor recurrence. The recurrence holds for the weighted product in Lean and has been replayed on the signed shadow through degree 4,096. Lean proves the equality itself in every degree: the Euler-square weighted crank coefficient at $n$ is the signed square coefficient at $24n+1$, for every $n$ and every cutoff $J\ge n$. [All-degree theorem](adapters/MockThetaAnalytic/CrankComposeFinal.lean) · [Proof](docs/reviews/c05/quintuple-composition.md) · [Recurrence and replay](docs/reviews/c05/shadow-recurrence.md)

The core proof check passes **498 theorems in 39 files** (25 December 2026, `python3 check_proofs.py --lean lean`), using only Lean's three standard axioms. [Count for each file](formal/universal/README.md). The six mock theta and radial suites plus the crank suite passed **44,196 exact assertions**, including 1,579 finite checks for the radial formulas. [Proof audit and execution](evidence/current/profinite-mock-theta/README.md)

The signed StarLift/fifth-operator endpoint now has a reproducible [local NINE65 producer-to-consumer path](docs/reviews/order34-execution.md), including the exact tolerance-1 certificate and an independent Lean/Arb replay. The producer binds the source event inside trusted plaintext Rust execution. See the [technical white paper](docs/reviews/order34-white-paper.md) for the proof, evidence, and scope; authenticated encrypted ingress is separate.

## The updated winding: both neighbours of the shell, the cone, and the carry

The adjacent read has two orientations, and held together they are one object. For a shell $M$, a multiple $c$ and $g=X\bmod M$, the winding is one subtraction on each neighbour, with no inverse: $K\equiv c(s_{\rm lo}-g)\pmod{cM-1}$ and $K\equiv c(g-s_{\rm up})\pmod{cM+1}$. Under the instance contract 1,600,000 of 1,600,000 reads were exact, and the two congruences hold at every source of every window for shells 2 to 120. The two reads check each other: a wrong shell value makes them disagree whenever $M(cM-1)\le\operatorname{lcm}(cM-1,cM+1)$, which fails only at $c=1$ with $M$ odd, on exactly $(M-1)^2$ pairs. On the Safe Basis 840,000 of 840,000 single-lane faults were located and corrected. [Record and reproduction](evidence/current/updated-winding-cone-lift-2026-12-29/README.md) · [Report](evidence/current/updated-winding-cone-lift-2026-12-29/REPORT.md) · [White paper](evidence/current/updated-winding-cone-lift-2026-12-29/WHITE_PAPER.md)

At $c=1$ the two flank readings are $u=g+K$ and $v=g-K$ inside the window $K\le g\le M-2-K$. Every field $F[u]+H[v]$ satisfies $\varphi(X+1)+\varphi(X-1)=\varphi(X+M)+\varphi(X-M)$, which is the identity $U+U^{-1}-U^{M}-U^{-M}=-U^{-M}(U^{M-1}-1)(U^{M+1}-1)$ in the step $U$. A disturbance moves at most one phase step per winding, a whole-number energy is conserved, $g^2-K^2=uv$ is multiplicative, and $K/g$ composes by $(x+y)/(1+xy)$.

The winding itself obeys that law with a source: $WK=[g=M-1]-[g=0]$, the carry, one unit per wrap (204,000 of 204,000 sources). On a closed ring a one-signed source has no field alone. Closure forces the uniform background $1/V$, and the carry's potential is $t(M-t)/(2M)$ with $t=(g+1)\bmod M$. The flux out of any box equals the source inside minus the box's share of the background, so the mean pull is inverse square in three open directions. On the $36\times37\times73$ torus, proved two-sided bounds put $4\pi(r+\tfrac12)^2$ times the pull at a point between 0.947 and 1.071 for $r=4,\dots,8$ on all three axes.

The carry chain shows the same space between the neighbours. For $n$ summands in base $M$ its count matrix is the identity modulo $M-1$ and $(-1)^n$ times the reversal modulo $M+1$ when $n!$ is prime to that neighbour, so neither neighbour sees a current. Every current is zero for $n=2,3$. For $n=4$ it is $(M^2-1)/(144M^3)$ on one cycle at every base, because each count is one polynomial in $M$. Its entropy production is $\frac{M^2-1}{36M^3}\operatorname{artanh}\frac{4M}{11M^2-36}$, with leading term $1/(99M^2)$.

For Ramanujan's third-order $f$ at a root of unity of odd order $h$, $(4/3)W_h(z)=2\sum_{m=1}^{6h}\chi(m)\left(\tfrac12-\tfrac{m}{6h}\right)z^{-(m^2-1)/24}$, with $\chi(m)=\pm1$ for $m\equiv1,5\pmod 6$ and $W_h$ one lap sum. It is derived from his lost-notebook identity and checked from the definition on 153 odd orders. The coefficient steps of his squares table (paper 18, Table VI) hold on every line from 18 to 64 squares at 192 later addresses, and the printed 22-squares line carries $2^{13}$ where $2^{11}$ belongs.

On the Safe Basis torus itself, with one direction per lane and the 30,030 residue tuples as sites, the potential of a unit source is exact. Summed over the other five lanes it is each lane's own ring potential $t(p-t)/(2p)-(p^2-1)/(12p)$, the same closed form as the carry's on the shell, and summed over any set of lanes it is the potential of the remaining lanes' torus. A box wider than a lane therefore sees that lane drop out exactly: at radius 2 the box problem is the three-direction problem on $7\times11\times13$, and with lanes 17 and 19 on top the three open lanes are 13, 17 and 19 at radius 5. The field on a face is not uniform; the exact laws are the mean over the boundary and the total through a wall, $(p-2r-1)/(2p)$.

Lean checks part of this section. [`FlankSpacetime.lean`](formal/universal/FlankSpacetime.lean) has 38 theorems in core Lean with no Mathlib: the two flank reads for every integer $c$ and $M$; the readings $g+K$ and $g-K$ inside the window; the wave law on flank fields; the carry as the source for every positive shell and every signed source; the ring potential and its mean; the exact inverse of the coin walk; and that three summands admit no complement-invariant current while four admit exactly one cycle. With it `check_proofs.py` passes 619 theorem declarations in 43 modules. [Package and rerun](evidence/current/updated-winding-cone-lift-2026-12-29/flank-operator-laws/README.md) The rest of the section is exact integer and rational runs with written proofs in the report, not Lean: the exact condition of the mutual check, the value of the four-summand current and its entropy production, the three-direction flux law and point values, the closed form for $f$, and the two laws on the Safe Basis torus. One result is a hypothesis test: when the coupling of the two flanks follows the carry's potential, a packet at rest in the exactly unitary two-flank walk falls toward the carry at the rate $s'/s$, from both sides. The rule that would set that coupling from inside the machine, and a wave law for light whose cone tilts, are open. The working name for the two-sided lift is the Ramanujan cone lift.

## Read the project in four layers

| Layer | Purpose | Start here |
|---|---|---|
| Euclid's text | Edition-identified definitions and statements | [Text and derivation guide](docs/EUCLID_TO_CRAM.md) and the thesis appendices |
| Theory of the One | Consequences for units, compatible states, observation, exactness and composition | [Manuscript](foundations/theory_of_the_one/theory_of_the_one.md) and [foundations](docs/FOUNDATIONS.md) |
| Machine architecture | Configurable bases, typed operators, on-demand queries and source binding | [Architecture contract](docs/ARCHITECTURE.md) |
| Applications | Explicit bridges to NINE65, DSP, numerical methods and other systems | [Application map](docs/APPLICATIONS.md) |

This repository begins with the foundation and formal source package. Production engines are migrated only after their actual input/output contracts and dependencies are mapped.

## Evidence included

- [Arbitrary moduli and the profinite bridge — 20 November 2026](foundations/profinite_bridge/2026-11-20/README.md): both papers, editable sources, reproducible exact arithmetic, pinned source receipts, and the distinction between finite coefficient constructions and the proposed analytic correspondence.
- Editable thesis and its original figures and exact finite checker.
- Standalone Lean source package pinned to `leanprover/lean4:v4.27.0-rc1`.
- [Source reconciliation](docs/SOURCE_RECONCILIATION.md), publication hashes and separate historical/current evidence.
- [The updated winding — 27 to 29 December 2026](evidence/current/updated-winding-cone-lift-2026-12-29/README.md): the running report with every run's exact output, the white paper, the run logs, the notebook, the code of every cell, and the flank operator laws package behind [`FlankSpacetime.lean`](formal/universal/FlankSpacetime.lean).

The [16 November 2026 deep review](docs/reviews/2026-11-16-deep-analysis.md) checked the complete 61-file source snapshot. Fresh pinned Lean verification passed all **130 theorem declarations**; the package build and **1,809 executable comparison/divmod/GCD pairs plus four controls** passed. The integer reference checker passed **821,881 assertions**. See [verification status](evidence/STATUS.md) and the [manuscript-to-Lean coverage map](docs/reviews/2026-11-16-formal-coverage.md) for the exact scope. These results cover the stated arithmetic contracts; application integration and performance have their own evidence requirements.

## Reproduce

Run the reference mathematics with Python 3.11 or newer:

```sh
python3 tools/run_reference_checks.py
```

With the pinned Lean/Lake installation available, reproduce the fresh proof audit, package build, and the executable smoke checks from the repository root:

```sh
python3 tools/verify_profinite_mock_theta.py --lean lean
```

The equivalent individual commands are:

```sh
cd formal/universal
python3 check_proofs.py --lean lean
lake build
lake env lean ClosureSmoke.lean
lake env lean MockThetaSmoke.lean
lake env lean FifthZeroSmoke.lean
lake env lean FifthOneSmoke.lean
lake env lean SeventhSmoke.lean
lake env lean MockThetaShadowSmoke.lean
lake env lean QuantumRadialSmoke.lean
lake env lean CrankShadowSmoke.lean
```

The standard-library checker rebuilds project imports in a fresh temporary directory. The smoke commands execute the concrete operations and independent coefficient oracles. The complex-analytic adapter has a separate Mathlib build and audit. [Analytic verification command](adapters/MockThetaAnalytic/README.md#reproduction) The latest receipts are under `evidence/current/profinite-mock-theta/`; the 16 November run remains under `evidence/current/lean/`, and supplied historical receipts remain under `evidence/historical/formal/`.

## Development contract

Read [AGENTS.md](AGENTS.md) before changing the project. Preserve integer-only internal arithmetic, authentic source/phase binding, on-demand K, declared observation boundaries, and separate scalar-compatible versus heterogeneous product-state semantics. Gates check current evidence and invariants; they must not require an earlier positive or negative conclusion to remain unchanged.

## Research lineage and rights

Euclid's account of units and measurement is the starting text of Theory of the One. The work develops consequences through explicit definitions and proofs, then realizes them in CRAM's representations and operators. Modern modular arithmetic, CRT and RNS research supply established mathematical context; see [sources](docs/SOURCES.md).

No new open-source license is selected by this publication. Preserve the authorship, citations and any existing license notices of imported material. Original research archives are held separately from this research core.
