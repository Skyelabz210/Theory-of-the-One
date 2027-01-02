# StarLift and temporal blueprint — Lean formalization

Lean toolchain: `leanprover/lean4:v4.27.0-rc1`, matching `lean-toolchain`.
Build from this directory with `lake build +Temporal.BlueprintChecks` or
`lake build` for all project roots. Definitions and theorems are in the
blueprint's `StarLift/Adjacent.lean`, `StarLift/Nonunit.lean`,
`StarLift/Decoding.lean` and `Temporal/ShadowEntropy.lean` layout, under the
existing `formal/universal` project root. `Temporal/BlueprintChecks.lean`
provides selected gates and negative controls.

The three StarLift modules expose the requested theorem names by applying the
existing kernel-checked `KElimination.StarLift` theorems. The nonunit query
explicitly requires the common divisor, divisibility hypotheses, authentic
same-source readings and an inverse certificate. Exact decoding requires the
stated half-open window; no unbounded coordinate is reconstructed from fixed
finite readings.

The temporal module defines a chart as `(phase, winding)` with phase in
`[0,M)`. Its source-coordinate `encode` and `decode` are used to specify and
prove the model, not claimed as a CRAM hot-path implementation. The clean
successor and predecessor are inverse on the entire chart, including signed
windings. Theorems prove the two signed unit-carry rules. `fiberPoint` proves
that the phase fiber restricted to winding `0 ≤ k < L` is exactly represented
by `Fin L`, with injectivity and surjectivity. Discarding winding is shown
non-injective when at least two windings are admitted. These are statements
about sets and functions; no probability distribution or Shannon entropy is
assumed. The exact `log₂ L` entropy requires conditional uniformity and has not
been formalized here.

Blueprint claims requiring correction or extra assumptions:

* The clean successor does not map an arbitrary finite interval to itself. The
  bijection proven is on the full signed chart; on finite windows it is a
  bijection onto the shifted window. Periodic wrap is another model.
* Increment by one is not a ring homomorphism: it sends zero to one. The
  carried step is an invertible translation, not a ring homomorphism.
* `ΔK ∈ {0,1}` is proved for a **unit forward step**. Arbitrary steps can
  cross several shells; the file includes a three-shell counterexample.
* `{4,6,10}` has joint period 60 and collisions on a 120-state interval;
  non-coprimality by itself does not imply collision on every shorter lap.
* A singleton fiber condition means injectivity on the image, while a
  bijection also requires surjectivity onto the specified codomain. Fiber
  multiplicity and entropy require an explicitly specified domain and measure.
* Garner conversion can be bijective. Quotient discard is non-injective on the
  stated fiber, but a conversion's name alone does not prove information loss.
* A cyclic anchor residue wraps and cannot be globally monotonically decreasing
  in the ordinary integer order. The model does not prove a physical arrow,
  a thermodynamic law, or a grid-independent Navier–Stokes estimate.

T28 checks a composite anchor; T29 proves the general star winding identity;
T33 proves the signed nonunit query at 260 and 365 for every signed input;
T34 proves the adjacent inverse at every rung. The last two BlueprintChecks
counterexamples prevent extrapolating unit-step and ring-homomorphism claims.
The Lean axiom reports are printed by `BlueprintChecks`: the inherited theorems
use the standard Lean axioms reported there, and no `sorry` is introduced.
