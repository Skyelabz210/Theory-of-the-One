# Universal exact-observation and K-Elimination package

Standalone CRAM observation proofs and the exact mock theta coefficient bridge. Pin: `leanprover/lean4:v4.27.0-rc1`. No Mathlib dependency.

The proof package covers coefficient construction, residue packets, cylinder
observation, and finite transforms for the four original third-order series
and all ten fifth-order and three seventh-order series in the original list.
It also proves finite character sums on signed partition statistics modulo 11
and evaluates a new seventh-order weighted crank sum using authentic S8 readings.
The execution receipt identifies the exact source and compiler, and the audit
lists the transitive axioms of every theorem.
[Formalization review](../../docs/reviews/2026-11-20-profinite-mock-theta-formalization.md)
· [Seventh-order constructions](../../docs/reviews/2026-11-20-seventh-order-mock-theta.md)
· [Fifth-order constructions](../../docs/reviews/2026-11-20-fifth-order-mock-theta.md)
· [Crank and shadow eleven](../../docs/reviews/2026-11-20-crank-shadow-eleven.md)
· [Execution receipt](../../evidence/current/profinite-mock-theta/execution.json)
· [Proof audit](../../evidence/current/profinite-mock-theta/verification.json)

### Ordinary crank parity and the unary shadow

The [ordinary coefficient theorem](CrankParityProduct.lean) identifies the signed partition sum minus the degree-one correction with the finite crank Euler product at every sufficient cutoff. [CrankShadowRecurrence.lean](CrankShadowRecurrence.lean) proves that matching its Euler-square weight to the signed unary shadow is equivalent to a triangular integer divisor recurrence. [CrankWeightedEuler.lean](CrankWeightedEuler.lean) reduces the equality to one product identity at every nilpotent precision, and the Mathlib package proves that identity: [`all_degree_crank_shadow` and `ordinary_crank_signed_square`](../../adapters/MockThetaAnalytic/CrankComposeFinal.lean) hold in every degree. [Proof](../../docs/reviews/c05/quintuple-composition.md) · [Recurrence and replay](../../docs/reviews/c05/shadow-recurrence.md)

### Dresden carrier proofs

For signed days `x = r + 65*k`, subtract the chart's day sign from the
source's day sign in `Fin 20`, using a common epoch. The four theorems in
[DresdenLifts.lean](DresdenLifts.lean) specialize
`UniversalLift.phase_difference`. Their respective gaps 0, 5, 10 and 15
are equivalent to `k % 4` being 0, 1, 2 and 3. The executable `carrier?`
accepts only the two signs and returns `none` for incompatible pairs.

The labels F25 (Eb/Ben), F26 (Caban/Etznab), F27 (Ik/Akbal) and F28
(Manik/Lamat) follow the [published day-sign transcription](https://repository.si.edu/server/api/core/bitstreams/e0d663b1-4b1d-4041-b8e9-f042d86946dc/content#page=45).
The source relation is a mathematical premise. The named equivalences do
not establish historical intent or recover a count of complete 260-day turns.

From `formal/universal`, run `lake build DresdenLifts` to compile the four
proofs and their dependencies. The full package audit also checks their axioms.

From the repository root, run the complete verification:

```sh
python3 tools/verify_profinite_mock_theta.py --lean lean
```

Alternatively, from this directory:

```sh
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

The audit compiles project imports in a fresh temporary directory and checks
each theorem's dependencies against `propext`, `Classical.choice`, and
`Quot.sound`. The runner also builds the package and executes the smoke
modules. `ClosureSmoke` covers 1,809 comparison/divmod/GCD pairs and four
controls. `MockThetaSmoke` checks all four third-order coefficient sequences and three
relations from Watson through degree 40. `FifthZeroSmoke` covers the five
zero-subscript series and checks the relations in Ramanujan's letter at the same degrees.
`FifthOneSmoke` covers the five one-subscript series, their two initial
geometric summands, and Watson's shifted relation through degree 41.
`SeventhSmoke` verifies the three seventh-order sequences through degree 40,
checks their cutoffs, and tests Garvan's Euler-weighted relations.
`CrankShadowSmoke` checks ordinary crank bins through four sizes of the form
$11k+6$, the signed-rank parity coefficients through degree 40, finite-field
characters, and the S6 and S8 readouts. `MockThetaShadowSmoke` checks the
integer-exponent normalization of $f$, the signed unary theta coefficients
through degree 625, and their degree packets modulo 11. `QuantumRadialSmoke`
checks terminating even-order boundary products and the two-variable
rank/crank specialization at eleven against cyclotomic calculations.

| Module | Theorems checked |
|---|---:|
| [ExactObservation](ExactObservation.lean) | 9 |
| [UniversalLift](UniversalLift.lean) | 15 |
| [DresdenLifts](DresdenLifts.lean) | 7 |
| [RingReadout](RingReadout.lean) | 16 |
| [IntegerSpecialization](IntegerSpecialization.lean) | 28 |
| [CostedReadout](CostedReadout.lean) | 7 |
| [ReferenceChange](ReferenceChange.lean) | 3 |
| [CoupledAnchors](CoupledAnchors.lean) | 19 |
| [ResidueAlgorithms](ResidueAlgorithms.lean) | 6 |
| [ResiduePrimitives](ResiduePrimitives.lean) | 14 |
| [StarLift](StarLift.lean) | 13 |
| [ResidueSeries](ResidueSeries.lean) | 29 |
| [ProfiniteObservations](ProfiniteObservations.lean) | 21 |
| [WindingEngine](WindingEngine.lean) | 8 |
| [CoefficientObservations](CoefficientObservations.lean) | 4 |
| [MockTheta](MockTheta.lean) | 24 |
| [MockThetaPhi](MockThetaPhi.lean) | 11 |
| [MockThetaPsi](MockThetaPsi.lean) | 14 |
| [MockThetaChi](MockThetaChi.lean) | 14 |
| [FifthOrderSeries](FifthOrderSeries.lean) | 7 |
| [MockThetaFifthZero](MockThetaFifthZero.lean) | 13 |
| [MockThetaFifthOne](MockThetaFifthOne.lean) | 15 |
| [MockThetaSeventh](MockThetaSeventh.lean) | 17 |
| [PartitionCrank11](PartitionCrank11.lean) | 11 |
| [CrankShadow11](CrankShadow11.lean) | 9 |
| [CrankCharacter11](CrankCharacter11.lean) | 10 |
| [MockThetaShadow](MockThetaShadow.lean) | 18 |
| [QuantumRadial](QuantumRadial.lean) | 20 |
| [Stirling](Stirling.lean) | 51 |
| [CrankParitySectors](CrankParitySectors.lean) | 10 |
| [CrankParitySummation](CrankParitySummation.lean) | 2 |
| [CrankParityProduct](CrankParityProduct.lean) | 9 |
| [CrankShadowRecurrence](CrankShadowRecurrence.lean) | 7 |
| [CrankWeightedEuler](CrankWeightedEuler.lean) | 4 |
| [HM02Coefficients](HM02Coefficients.lean) | 25 |
| [PrimeObservableCenter](PrimeObservableCenter.lean) | 4 |
| [PrimeObservableInvisibility](PrimeObservableInvisibility.lean) | 2 |
| [PrimeObservableTie](PrimeObservableTie.lean) | 2 |
| [SquaresStep](SquaresStep.lean) | 12 |
| [ShellExhaustion](ShellExhaustion.lean) | 16 |
| [LaneLock](LaneLock.lean) | 55 |
| [UniversalKElimination](UniversalKElimination.lean) (imports only) | 0 |
| **Total** | **581** |

Counts from the 26 December 2026 run of `python3 check_proofs.py --lean lean`: 42 files, status PASS.

The original compiler receipt and log are retained in `../../evidence/historical/formal/`. Read the root architecture contract before interpreting proof variables as runtime state.

## The mock theta connection

`MockTheta` constructs $f$ from the squared factors $\prod_{j=1}^n(1+q^j)^2$.
`MockThetaPhi` uses binomial division at each even stride $2j$ with sign
$+1$. `MockThetaPsi` starts at $n=1$ and divides by $1-q^{2j-1}$.
`MockThetaChi` proves the coefficient action of
$(1-x+x^2)(1+x)=1+x^3$ and uses it to divide by each trinomial at $x=q^j$.
For all four series, `squareSum_stable` and the named support theorems
show that indices $n<K$ suffice at degree $d<K^2$.

`CoefficientObservations` combines `ResidueSeries` packets with the
compatible points and target admission in `ProfiniteObservations`.
Each series has a named finite root evaluation. The anchor specializations
are `mockTheta_from_coupled_anchors`, `phi_from_coupled_anchors`,
`psi_from_coupled_anchors`, and `chi_from_coupled_anchors`. The anchors
supply the period through their LCM/GCD resolution. Evaluation uses the
complete distribution of coefficient packets at that period.

The selected primary is 30030. The exact coefficient bridge for the analytic
shadow of $f$ supplies the coefficients for a separate [Mathlib analytic package](../../adapters/MockThetaAnalytic/README.md). Its proof scope and the published completion appear in the
[analytic review](../../docs/reviews/2026-11-20-third-order-analytic-shadow.md).
The [quantum radial review](../../docs/reviews/2026-11-20-quantum-radial.md)
connects the finite endpoint and packet machinery to published radial limits. The seventh-order constructions complete the original
seventeen named series. Earlier
source and execution records are available for each proof package.
[First $f$ receipts](https://github.com/Skyelabz210/Theory-of-the-One/tree/853ed937d0fa3545683d668e72f6439b599529b5/evidence/current/profinite-mock-theta) · [$f$, $\phi$ receipts](https://github.com/Skyelabz210/Theory-of-the-One/tree/769b724802ba1fd2e042718ac2dbc95b79d6fed1/evidence/current/profinite-mock-theta)
· [Zero-subscript checkpoint](https://github.com/Skyelabz210/Theory-of-the-One/blob/a028a794b0eccdac35281b09dae825455d0ea73e/evidence/current/profinite-mock-theta/execution.json)
· [16 November audit](../../evidence/current/lean/execution.json)

## What the checked package establishes

`ExactObservation` proves recoverability on the image of an observation and conditional semantic composition. `UniversalLift`, `RingReadout` and `IntegerSpecialization` construct the algebraic readouts. `CoupledAnchors` computes exact LCM/GCD ambiguity periods and target criteria. `StarLift` proves signed adjacent-anchor identities. `CostedReadout` counts operations in a declared expression language.

`ResiduePrimitives` discharges the abstract arithmetic obligations in `ResidueAlgorithms` using actual paired-residue operations. State has only main/anchor readings; winding is computed on demand. Concrete divmod and GCD are proved for natural inputs below the public frame capacity `M*A`; positive divisors may share factors with the observer moduli. Division uses repeated subtraction. Signed query theorems, nonunit-anchor readouts and the single-subtraction adjacent expression do not by themselves replace that concrete API or algorithm.

The [14-section manuscript coverage map](../../docs/reviews/2026-11-16-formal-coverage.md) identifies exact, partial and absent matches. Source binding, dynamic admission, full heterogeneous scheduling, and application-specific refinement belong to the integration work described in [the machine contract](../../docs/ARCHITECTURE.md).
