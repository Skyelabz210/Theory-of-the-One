---
title: "Exact Order-34 Transport with Bound CRAM Observations"
subtitle: "Signed StarLift, reduced transduction, and a certified mock-theta endpoint"
author: "Anthony Diaz · Theory of the One"
date: "30 November 2026"
geometry: margin=0.82in
fontsize: 11pt
---

## Abstract

We connect a same-event producer of Configurable Residue Arithmetic Machines (CRAM) observations to a certified analytic readout. The fixed six-prime Safe Basis supplies an exact primary sheet. One independently observed composite sister supplies precisely the winding precision needed to transport the phase to order 34. A signed StarLift derives that precision at query time. The fifth operator uses the reduced winding class rather than demanding the full winding modulo the target. On a separate authentic coefficient prefix of the third-order mock theta function $f$, we use the translated order-34 endpoint identity, a rigorous tail bound, and complex ball arithmetic. The NINE65 v7 producer and the Theory of the One evaluator reproduce the three signed reference certificates with radius $400000000003/500000000000<1$. The proof applies to authentic signed observations; the executable binding covers a trusted local plaintext process. No encrypted producer or wire authentication is asserted.

## 1. Architecture and observation model

Write $S=(2,3,5,7,11,13)$, $M=\prod S=30030$, $A=2M+1=60061=17\cdot3533$.
At a named event the observations are $v=(X\bmod p)_{p\in S}$ and $s=X\bmod A$. The primary basis does not change. The sister is not a seventh primary lane and is not computed from $v$. Euclidean division gives $X=r+MK$ with $0\le r<M$, including negative $X$. The CRT chart defines $r$ from $v$. It is used only at observation time; the producer neither forms $X$ from the chart nor stores $K$. No mixed-radix path is needed.

Authenticity is an event property, not a congruence. In the Lean statement `SameSource X v s` is a hypothesis. In the Rust implementation each observation handle carries a private reference to a particular immutable event, and admission compares that event with the source's current event. One complete event holds the six canonical residues and the sister reading. Descent is a signed input boundary. Each signed translation adds the same `delta` in all seven moduli and publishes a new event. It never adds two unbounded scalar states. For an initial input $x$ and translations $d_j$, induction gives each stored reading as the residue of the mathematical sum $x+\sum_j d_j$, even if that sum exceeds `i128`. Reissuing an event with an unchanged value invalidates the old handles. Sharing this guarantee outside the trusted local process requires a distinct protocol.

## 2. Reduced fifth-operator projection

**Proposition 1 (minimal winding period).** For any positive target $b$ the map $K\mapsto r+MK\pmod b$ has period $h_b=b/\gcd(M,b)$, with no smaller positive period. Indeed, a shift $d$ is a period exactly when $b\mid Md$. Dividing by the common divisor leaves two coprime integers, so this is equivalent to $h_b\mid d$. The operation uses the least winding precision for this target; it does not state which specific sister a system must deploy.

**Proposition 2 (signed star query).** Since $-2M=1-A$, multiplication by $-2$ in the sister ring sends $M$ to $1$. Reduction of $s-r\equiv MK\pmod A$ therefore gives
$$
q=\bigl((-2(s-r))\bmod A\bigr)\bmod17=K\bmod17 .
$$
For order 34, $h_{34}=17$ and $M\equiv8\pmod{34}$. Hence $(r+8q)\bmod34=X\bmod34$. For order 10, $10\mid M$ gives $r\bmod10=X\bmod10$ independently. The result holds without a finite recovery window. The projection uses $q$ as a representative at reduced precision, not as evidence for $K\bmod34$. For instance, $0$ and $MA$ have identical $v,s$, but the two windings differ by $A\equiv17\pmod{34}$. No algorithm using only these observations can supply their distinct windings modulo 34.

**Negative control.** The adjacent anchor $M+1$ is useful for other queries. It cannot replace this observation on all signed sources: $0$ and $M(M+1)$ agree modulo both $M$ and $M+1$, but have order-34 phases 0 and 4. The obstruction applies to that pair of observations, not to CRAM's permitted sister family. A second control splices the star reading of $M$ into the zero event: phase 8 is arithmetically plausible, while admission correctly rejects the splice.

## 3. Analytic lift and its certificate

The analytic input is a second object: the authentic degree-indexed $f$ coefficient prefix. Source events transport phases; the source `X` does not generate or stand in for the coefficient prefix in this experiment. Let $P_D$ denote the truncated period sum at the prescribed cusp separation, and let $T_{10}(j_{10})$ be the translated order-10 packet contribution with its source phase divided out and normalization applied. The analytic adapter evaluates the order-34 expression of the form
$$
Y_D(j_{34},j_{10})=
\frac{e^{2\pi i j_{34}/34}}{c_{34}}
\bigl(P_D+T_{10}(j_{10})\bigr).
$$
Here $c_{34}=(1+i)\sqrt6\,e^{-2\pi i/(24\cdot34)}$; the matching order-10 factor and cusp normalization are fixed by `ShadowPeriod`. The Lean theorem `Order34Native.endpoint_eq` identifies this construction with the translated endpoint expression under `SameSource`. The cited `translated_tail` theorem specializes to the authentic prefix and the hypotheses $N_{34}\ge17$ and $N_{10}\ge5$ for the stabilized sums. At $D=4267$ the strict tail bound is $4/5$. This statement concerns an explicit analytic function and boundary value, not identification of an arbitrary continuum object by finitely many observations.

Arb encloses the 107 finite modes of the period with a specified branch in the integration formula. The replay bounds three rounding contributions, each $2/10^{12}$, for the finite evaluation, order-10 contribution, and final phase/rounding. The phase is a unit complex multiplier. The triangle inequality gives the certified radius $4/5+6/10^{12}=0.800000000006$. The terminating order-34 comparison runs as an independent check; it does not supply the output phase or the reported center. Rust arithmetic is integer-only. Arb is a numerical ball-arithmetic boundary, not a float approximation in CRAM's residue compute path.

| Signed state | Order-34 phase | Order-10 phase | Center numerator pair, denominator $10^{12}$ |
|---:|---:|---:|:---|
| $-1$ | 33 | 9 | $(692927843851,11340672485979)$ |
| $0$ | 0 | 0 | $(-1402713670486,11274901143232)$ |
| $30030$ | 8 | 0 | $(-11356230491838,-356413309663)$ |

These three rows were produced by a **single Rust source trajectory**: descend $-1$, translate by $1$, then translate by $30030$. The Python consumer uses the emitted pair for both phase-dependent operations. It rejects invalid phase format, out-of-range values, and the tested missing-source protocol input; it also checks the known fixture phases and centers. This harness tests a trusted executable, not a validation algorithm for a malicious binary or untrusted message.

## 4. Execution and evidence

1. **Pin the input trees.** Verify the archive manifest, apply the analytic prerequisite before the native patch, and preserve the already-merged documentation. Start the Rust path from the recorded v7 tree. Compare the proposed PR head tree against the locally executed tree.
2. **Replay the algebra and analysis.** Build the pinned Lean dependencies with warnings fatal; compile the new modules and inspect the nine named axiom reports. Replay the independent finite evaluator, reference phase path, alias and omission controls, and exact budget comparison. Treat a mathematical failure as a repair of that premise, not as a reason to abandon independent work.
3. **Exercise the native producer.** Run the exact-transcendentals unit and integration suite (695 passed in the release candidate). The signed sweep checks all 30,030 primary representatives in each of 17 successive winding classes, plus signed integer extremes. Reject stale, foreign, missing and equal-valued foreign handles. Compile without default features on the host and retain the existing float guard; add no new workflow.
4. **Exercise the actual consumer.** Build the Rust phase example and pass that executable directly to the Theory replay driver. Require all three phases and both center coordinates to agree with the independent records, require radius strictly less than 1, and require a failed update without a source. Preserve the exact result and package/toolchain versions.
5. **Confirm publication separately.** Merge producer then consumer using expected PR-head SHAs. Re-read both PR records and both main references, and compare final trees and expected paths. The paper does not count a locally tested tree, an open PR, or a successful merge API response alone as a confirmed main state.

The trusted code boundary is narrower than an encryption claim. A future encrypted or remote producer must independently supply a same-source sister through its authorized computation. It must bind the source and operation, phase, epoch and ownership to the consumer's admission decision, and reject replay without introducing any scalar fallback or stored $K$. The current local checkpoint does not exercise that route.

## 5. Sources and reproducibility

- [Winding engine, merged Theory baseline](https://github.com/Skyelabz210/Theory-of-the-One/blob/cca5e10bda78a34b8f71f0a501ab339c4e82ac45/docs/WINDING_ENGINE.md): signed queries, source-bound observation contract, reduced periods.
- [Shadow-period derivation](https://github.com/Skyelabz210/Theory-of-the-One/blob/cca5e10bda78a34b8f71f0a501ab339c4e82ac45/docs/reviews/2026-11-22-cram-shadow-period.md) and [analytic Lean source](https://github.com/Skyelabz210/Theory-of-the-One/blob/cca5e10bda78a34b8f71f0a501ab339c4e82ac45/adapters/MockThetaAnalytic/ShadowPeriod.lean).
- [Native NINE65 producer and controls, PR 210](https://github.com/Skyelabz210/NINE65_v7/pull/210). Producer main merge `46243f8017a45627d8e62008227b9c6ab4d888ae`.
- The companion repository files `checks/Order34Native.lean`, `checks/Order34Readout.lean`, `checks/Order34NativeAudit.lean`, and `check_order34_nine65.py` are under `adapters/MockThetaAnalytic`. The [execution and quality gates](order34-execution.md) give commands and the evidence requirements.
