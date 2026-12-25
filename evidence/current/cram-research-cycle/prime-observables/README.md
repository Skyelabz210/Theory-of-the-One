# Prime observables: the fixed-capacity step-2050 breakthrough

## What the machine now does

On the original three-plane integer pulse, at prime 11, the imported chart crosses the former output-2050 refusal without increasing register capacity, replaying the prefix, rounding the represented state, or reconstructing physical fractions. **Both profiles certify every output through step 2062, crossing 431 scale-bump collisions.** Both first refuse output 2063 in this configuration. Later configurations move the first refusal to [2076](../cram-fluid-loop/step-2063-source-digit-trade/README.md) and to [2109](../cram-fluid-loop/step-2076-compact-shape/README.md), after 440 collisions.

| Fixed nominal center width | Requested field/contrast width | Former first refusal | Last certified output | Depth at the new refusal |
|---:|---:|---:|---:|---:|
| 252 | 6 | 2050 | 2062 | 5 |
| 390 | 144 | 2050 | 2062 | 143 |

The forward run carries four balanced center registers, a scale tag, and a small correlation basis (at most 16 entries mod 11⁴, tangent scratch mod 11⁵). The wider 910-digit forward reference is offline: it supplies no digit to the producer, does not rewind, and finishes at width 407. Its independent implementation matched 24,756 field coordinates, 8,248 pressure contrasts (1,724 at poles), and 4,128 full enclosure checks. Both profiles' trace and receipt hashes matched the supplied artifacts byte for byte. The parametrized sweep producer also matched both prime-11 traces line for line.

## Why the repair works

The stored center is a chosen integer representative, **not** a reconstructed fluid value. If normalized density is ρ=B+d, B=10,000·11^e, and v₁₁(ρ)=r, evaluate the representative's unit as

    ρ/11^r = d/11^r + 10,000·11^(e−r)       when e≥r.

The division of d is exact in that case. When e<r, divide the exact balanced representative sum instead. Reduce the *quotient*, not the numerator at the target width followed by silent loss. Compute the center image at the same ring capacity. Any additional uncertainty belongs to the physical-state enclosure, not to evaluation of an already selected center.

The guard has an inductive structure. The current state lies in the center plus a scaled residue submodule with a declared isotropic tail. Under fixed valuation tags, the derivative sends its generators and tail into the next scaled module. The exact quadratic remainder bound adds a new isotropic tail. A common factor shared by the resulting generators increases the certified depth; a missing factor does not. Compacting the generating columns preserves that module, while dropping directions beyond the shape modulus retains an explicit tail. The march refuses if the valuation or the requested depth is not certified. [Source, exact formula, and reproduction](bundle/README.md).

That change first improves certified depth at step 8. At input 2049 it has preserved the additional plane-2 density digit needed after division by 11. The exact 11-way old-packet alias shows the digit is necessary at both tested widths. The independent [older finite-source certificate](../cram-fluid-loop/step-2050/README.md) addresses a different question: how much information a 320-digit seed contains, not what an online chart can preserve.

## Why it matters for other observables

This is a reusable distinction between the source digits an operation needs, a chosen representative's evaluable image, and what the packet proves about the true image. See the [classical prime-power and full-pressure proofs](PROOFS.md): sharp source widths for signed unit monomials, the dyadic extra bit, and sharp independent-fiber pressure bounds that detect derivative cancellation rather than charge for every formal denominator. A nonfluid p=5 example shows both the exponent precision gain and precise one-digit failure controls. These statements do not certify arbitrary correlated fibers or find undeclared primes.

Start with [the prime-number mining results](PRIME_MINING.md): exact single- and paired-pole valuations for the first balanced ensemble, and a batched mask separating present, absent and unreadable denominator primes.

The [exact return-clock proofs](prime-orbits/README.md) distinguish period-3 and period-10 paired pole returns on one matched symmetric trajectory, and prove later poles are excluded for specific prime-13 seeds. The [same-packet proof at 2063](../cram-fluid-loop/step-2063/README.md) identifies exactly one missing source digit in the earlier fixed-capacity chart.

The [multi-prime sweep sources and raw results](sweeps/README.md) include prime and seed controls. Their N-sweeps vary digit capacity, not spatial grid size. A horizon stop and a precision refusal are different results. The current proof scope is the grouped row; the experiments imply neither a universal law across primes nor a continuum result.

## Individual pressures at output 2,063

On the carried enclosure at input 2,062, the two pressure contrasts have different sharp precisions. With a six-digit field packet, the plane-0 minus plane-2 contrast has five common digits and the plane-1 minus plane-2 contrast has seven. The corresponding widths are 143 and 145 in the larger profile. The ordinary full-state chart still first refuses output 2,063.

| Requested profile | Guaranteed digits of C₀₂ | Guaranteed digits of C₁₂ | Hidden plane-0 density digit on the trajectory |
|---|---:|---:|---:|
| 252 center digits, 6 field digits | 5 | 7 | 1 |
| 390 center digits, 144 field digits | 143 | 145 | 4 |

The incoming scale exponent is 502 and the density orders are (1, 0, 0). Plane 0 loses a digit when its density is divided by 11. The other two densities are units, and the scale increase multiplies both of their pressures by 11. The six-digit packet reads C₁₂ as 12,816,936 modulo 11⁷, which reduces to 416,009 modulo 11⁶. The independently evolved original seed gives C₀₂ as 717,905 modulo 11⁶.

For sharpness, vary the first stored enclosure column, whose leading entries in balanced coordinates are (1, 0, 7, 0). The eleven alternatives agree on all available fields. Advancing its parameter by one changes C₀₂ by 5 at place 11^(w−1) and changes C₁₂ by 9 at place 11^(w+1), modulo the next power in each case. The proof applies to states admitted by the chart's enclosure. Whether a tighter forward representation can retain enough information for the full state remains open here. [White paper, section “Which pressure survives the first refused output?”](../../../../.agents/skills/cram-fluid-prime-power/references/white-paper.pdf) · [Editable source](../../../../.agents/skills/cram-fluid-prime-power/references/white-paper.tex)

The project skill reads a selected pair from a declared packet. The independent polynomial replay checks the original pulse against both full chart prefixes, then enumerates the local witnesses. [Skill and example](../../../../.agents/skills/cram-fluid-prime-power/SKILL.md) · [Replay](replay_packet.py) · [Recorded results](../../../../.agents/skills/cram-fluid-prime-power/assets/prime11-step2063.json)

## Checked Lean boundary

Six Lean theorems now prove signed center normalization, source phase to quotient, the exact alias criterion and background invisibility. [Center module](../../../../formal/universal/PrimeObservableCenter.lean) · [Invisibility module](../../../../formal/universal/PrimeObservableInvisibility.lean) · [Pinned build and axiom report](lean-axioms.txt). Two more [Lean-checked tie lemmas](tie-lemmas/README.md) prove the normalized dyadic extra bit is sharp and one of two unit increments is sufficient at an odd tie. The full local pressure precision theorem and the end-to-end chart replay remain distinct from those machine-checked lemmas.

## Reproduce and continue

From this directory:

1. `(cd bundle && python3 verify.py && sha256sum -c SHA256SUMS)` (regenerates the two omitted uncompressed traces).
2. `(cd sweeps && CRAM_BUNDLE=../bundle CRAM_P=11 python3 -IB sweep.py gate)`.
3. `node replay.cjs` for the independent local precision and alias tests.

The [original archives](archives/) preserve the uploads unchanged. Their SHA-256 digests are in [archive manifest](archives/SHA256SUMS); the extracted sweep tree excludes Python caches. Additional exact commands and status are in [the research queue](research-queue.json). No full-project or hosted CI run is claimed.
## Prime depth and authentic source costs

- The [second](depth-three-clock/README.md) and [third](depth-four-clock/README.md) prime-11 lifts give exact depth thresholds on the named reflected source. Depth at least three occurs at `104+363k`, and depth at least four at `1556+3993k`. One-short controls distinguish the raw density and momentum packets from the small normalized clock.
- A [nonsymmetric one-survivor reset](single-winner-return/README.md) forces the next pole at 11 or 29 but does not determine which pressure terms survive there. Prime 13 has a pole-free leading component after entry.
- An [authentic acquisition comparison](source-acquisition/README.md) prices the source reads for the same first-collision observable, including the shared coarse packet. The fixed unequal-width composite beats the adaptive sequence on this fixture. Residue agreement cannot authenticate mislabeled sources or classify primes outside the declared support.

The [18 matched prime panels](matched-prime-panel/README.md) independently compare admitted states and pressure pairs. At the prime-29 refusal, one pressure contrast is sharply readable to 9 digits while the other is sharply readable to 5 on the same cap-252 packet.

The [all-width reflected depth tower](depth-tower/README.md) proves eventual spacing and checks the authenticated entries for depths five and six. The [next-pole support read](return-support/README.md) separates two-side, all-three and center-only pressure support under explicit local tags and proves a same-packet refusal when both central lanes saturate.

## Prime-11 reset reads and local pressure widths

[Four authentic saturated returns](saturated-reset/README.md) separate sides-only, all-three, and center-only using four to six digits already present in their reset packets. [The two-axis pressure bound](pressure-two-axis/README.md) gives a classical simplification of the sharp local width, with six pinned Lean support declarations and an independent exact replay.
