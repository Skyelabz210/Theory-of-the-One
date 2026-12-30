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
| [FlankSpacetime](FlankSpacetime.lean) | 38 |
| [UniversalKElimination](UniversalKElimination.lean) (imports only) | 0 |
| **Total** | **619** |

Counts from the 29 December 2026 run of `python3 check_proofs.py --lean lean`: 43 files, status PASS (581 in 42 files on 26 December, before `FlankSpacetime`).

`FlankSpacetime` holds the flank operator laws: the inverse of the shell on both flanks of any multiple and the one-subtraction reads; the two flank readings as the coordinates `g + K` and `g - K` inside the window; the wave law on flank fields; the carry wrap as the source of the winding, for every positive shell and every signed source; the ring potential, scaled to integers; the divergence theorem on the line; the coin walk with coin (4/5, 3/5), scaled by 5; the carry chain's complement-invariant circulations for three and four summands; and where `M^2 - 1` vanishes on the flanks of a multiple. [Record and checks](../../evidence/current/updated-winding-cone-lift-2026-12-29/flank-operator-laws/REPORT.md)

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

## Hygiene action items (CRAM_HYGIENE_REPORT.md, pass 1, 2026-12-17)

Each item mirrors the numbered entry in [CRAM_HYGIENE_REPORT.md](../../CRAM_HYGIENE_REPORT.md). Items marked applied were done in that pass; the rest wait for the owner.

- [x] [1] STALE | formal/universal/README.md — Theorem-count table totalled 382 (set in 69cc919, 2026-12-05); the 2026-12-17 run compiles 457 because Stirling 51, CrankParitySectors 10, CrankParitySummation 2, CrankParityProduct 5, CrankShadowRecurrence 7 and the 0-theorem aggregator were missing. Table rows and total corrected. The table was redone on 25 December 2026, when four files joined the check and CrankWeightedEuler was added: 498 theorems in 39 files.
- [ ] [2] README | formal/universal/README.md — The 'What the checked package establishes' paragraph omits ReferenceChange and WindingEngine, and describes only the adjacent-anchor part of StarLift's 13 theorems. Proposed: name both modules; replace the StarLift sentence with 'proves both subtraction orientations at an adjacent anchor, the negative query at a general anchor with a public inverse, the nonunit negative query after exact defect division, the public-window negative decode, and kernel equality under a valid inverse certificate.' Owner decides.
- [ ] [3] STALE | evidence/PUBLICATION_SHA256SUMS.txt — Undated snapshot of 2026-11-15 (b4c4172). Not moved. Proposed: first line '# Publication snapshot of 2026-11-15 (b4c4172); not a current-tree manifest.' (sha256sum -c ignores # lines) and 'Retrieved 2026-11-15' scoping in docs/SOURCES.md:3. The historical copy stays untouched. Owner decides.
- [ ] [4] README | adapters/CRAMMockThetaBridge/README.md — IntegerSpecialization and StarLift exist here and in NINE65_v7 lean4/CRAMUniversal, with the same declaration namespaces. Proposed: one provenance sentence in formal/universal/README.md. The canonical copy is the owner's call (docs/SOURCE_RECONCILIATION.md:9 records this package as 'Source imported with pinned toolchain'). NINE65_v7 is not modified.
- [ ] [6] WIRING | formal/universal/UniversalKElimination.lean — The aggregator reaches every Lake root through imports except Stirling, HM02Coefficients, the three PrimeObservable modules and the smoke helper FifthOrderSmokeCommon (25 December 2026), so 'import UniversalKElimination' omits their 84 theorems. All of them are audited by check_proofs.py. Owner decides: add the imports, or say in the README that they are separate roots. Not changed.
- [ ] [7] FLAG-ELIMINATION | formal/universal/Stirling.lean — Lines 8-9 are an assistant-authored meta note (af81176, assistant trailer). Flagged only; owner decides.
- [ ] [8] STALE | formal/universal/Stirling.lean — Lines 20 and 196 refer to an external 'problem' statement that is not in the repository; the header (lines 11, 33) numbers the sections inconsistently with the file's four sections. Proposed: '(the selection-sum definition of h_r(1,…,k))' at line 20, '(the selection-sum definition of h_r)' at line 196, 'sections 1–3' at line 11 and 'section 4' at line 33. Owner decides.
- [ ] [9] WIRING | formal/universal/StirlingSmoke.lean — The smoke only prints values and cannot fail, no script or README runs it, and its header comment misdescribes three of four lines. Proposed: convert each line to an assertion in the house style (expect helper) and add it to tools/verify_profinite_mock_theta.py. Not changed.
- [ ] [10] README | formal/universal/README.md — No README section describes Stirling.lean (the working-tree count row is the only mention). Proposed: a short 'Stirling numbers of the second kind' section naming S(n,k) = h_{n-k}(1..k), the finite-difference form and the residue transport. Owner decides wording.
- [ ] [11] STALE | formal/universal/README.md — Receipt links at lines 16-17 are undated but record the 2026-12-07 run (base 02f0e8a, 406 declarations, before Stirling). Proposed: date the links '(7 Dec 2026, base 02f0e8a, 406 declarations, before Stirling)'. Owner decides.
- [ ] [13] STALE | formal/universal/{ExactObservation.lean:81, CoupledAnchors.lean:4, StarLift.lean:7, WindingEngine.lean:7, IntegerSpecialization.lean:339} — Doc comments call a program, an anchor list, a requested residue, the target lanes and the residue views 'finite'; each object is a Lean list or any positive modulus. Proposed rewordings, e.g. 'A program, given as a list of operations, preserves…' and 'Exact resolution of arbitrary lists of positive anchor moduli.' Doc comments only; owner decides.
- [ ] [14] STALE | formal/universal/WindingEngine.lean:97 — Docstring says 'including shared-prime powers'. Proposed: 'including targets that share factors with the primary'. Owner decides.
- [ ] [15] WIRING | formal/universal/check_proofs.py:84 — The audit regex counts lines that begin with 'theorem'. Checked by grep on 2026-12-17. Receipt README notes the scope. Proposed: count and query private theorems too, or document the exclusion. Not changed.
- [ ] [16] CI/DEPS/AGENT | formal/universal/check_proofs.py:126 — The named subtotals (bridge_modules, closure_modules, crank_shadow_declarations) were not extended for the four 7 Dec crank modules or Stirling; they count only in the grand total, and tools/verify_profinite_mock_theta.py copies only crank_shadow_declarations. Proposed: add subtotals. Not changed.
- [ ] [17] WIRING | tools/verify_winding_engine.sh — Runs check_proofs.py, the Mathlib PrimaryResidueTower target, its audits and the integer controls, but no smoke program. Proposed: add OrderTest to a script; record the date of the next full tools/verify_profinite_mock_theta.py run (done 2026-12-17: 457 declarations, 44,196 assertions, exit 0).
- [ ] [18] README | formal/universal/README.md — The runner list at lines 40-46 omits the crank-parity check that tools/verify_profinite_mock_theta.py executes; root README.md:131-145 repeats the gap. Proposed: add 'python3 -I ../../tools/check_crank_parity.py' to both lists. Owner decides.
- [ ] [19] STALE | docs/ARCHITECTURE.md:47 — Calls the 2026-11-16 run (130 declarations) the 'fresh' receipts without a date. Proposed: date it. The current count is 498 (2026-12-25). Owner decides.
- [ ] [20] STALE | formal/universal/FifthOrderSeries.lean:3 — Module docstring predates the seventh-order module that now imports it. Proposed: add the seventh-order scope. Owner decides.
- [ ] [21] README | formal/universal/FifthOrderSmokeCommon.lean — Described as shared by the two fifth-order groups, but SeventhSmoke.lean also imports it; the README never says why a theorem-free module is a Lake root outside check_proofs.py. Proposed: README sentence and docstring fix.
- [ ] [22] README | formal/universal/CrankParityProduct.lean — The only audited module without a /-! … -/ module docstring. Proposed: add one.
- [ ] [23] FLAG-ELIMINATION | formal/universal/CrankParityProduct.lean:118 — Private lemma restates CrankParitySummation.lean:18 'pow_mul'; the identical 'expect' helper appears in five smoke sources (MockThetaSmoke:24, MockThetaShadowSmoke:14, QuantumRadialSmoke:15, CrankShadowSmoke:13, FifthOrderSmokeCommon:10). Flagged as duplicates only; owner decides whether to share them.
- [ ] [24] WIRING | formal/universal/CrankShadow11.lean:9-10 — Cites a file in 'NINE65's' repository without a version or commit, ambiguous between NINE65_v7 and v8. Proposed: name the repository and commit. Owner decides.
- [ ] [25] CI/DEPS/AGENT | adapters/CRAMMockThetaBridge/lakefile.toml:13 — Consumes formal/universal by git pin (c59b985), while MockThetaAnalytic uses the live tree by path, so the two packages see different snapshots. Flagged. No change.
- [ ] [26] CI/DEPS/AGENT | .agents/skills/cram-mock-theta-bridge/references/proof-map.md — Predates the 7 Dec crank-parity modules; line 55 tells readers to measure an 11-adic valuation with prime-power moduli 11^e, which the owner's 2026-12-15 'not used' list excludes. Flagged for the owner's review; the file is his committed agent-context file and is not edited.
