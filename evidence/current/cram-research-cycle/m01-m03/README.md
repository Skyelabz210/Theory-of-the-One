# Theory of the One · M01 and M03

Pinned Theory source **188aeb79622fe67f977327293eb6d133df54e72c**, with Std-only Lean **4.27.0-rc1**, compiler commit **2fcce7258eeb6e324366bc25f9058293b04b7547**. This checkpoint uses no Mathlib modules.

- M01 audits all 17 coefficient definitions and proves a common coefficient-prefix statement using the existing named source functions, without changing their indexing. It also proves the exact leading coefficient of every fifth-order summand. The independent source-indexed oracle checks 714 actual Lean coefficients and 187 summand edges.
- M03 proves the expanded squared-factor action, both inverse laws, the unique reciprocal, the two-lookback coefficient recurrence, and reduction of the inverse to a single doubled stride in characteristic two. The general hypotheses are positive stride and a commutative coefficient ring. A modulus-six example and a characteristic-four control exercise nonunits.
- PROOF.md provides the 17-row source crosswalk, convention discrepancies, exact scopes and matching classical proofs. Fixed-degree truncation is formal. Analytic evaluation errors, convergence at a cusp and radial limits require separate estimates.

## Replay

From a fresh extraction, with a local checkout containing the pinned revision and the pinned Lean binaries, run

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The script makes a detached disposable checkout, builds the six imported source targets and their dependencies, compiles the audit modules with warnings as errors, emits the named transitive axiom audit, and compares the generated coefficient CSV to the independent Python oracle. The archive includes the replay logs and CSV. The runtime controls are finite.

Next ready item is M02, the finite root-packet and coupled-anchor audit. Its input coefficient conventions are fixed here. M04 separately tracks signed coefficient reconstruction. P01 and C05 remain open at their previously identified all-degree steps.
