# Mod-22 readout for the odd quadratic Dirichlet character

The fixed primary {2,3,5,7,11,13} already observes n modulo 22 for every signed source n. The experiment uses its parity and mod-11 lanes to produce both the primitive character χ modulo 11 and the character ψ that it induces modulo 22. The period of ψ as a function on integers is 22. Its conductor is 11.

| Observable | Primitive χ | Induced ψ |
|---|---:|---:|
| Zeroth moment Σw(a) | 0 | 0 |
| First moment Σa·w(a) | −11 | −44 |
| Second moment Σa²·w(a) | −121 | −968 |
| L(0), by the Hurwitz special value | 1 | 2 |
| Square of the Gauss sum at a primitive additive phase | −11 | −11 |

The extra factor at L(0) comes from deleting the even terms, since χ(2)=−1. The primitive and induced Gauss sums themselves agree at compatible positive phases. At additive frequency two the induced sum still equals the primitive sum at frequency one, although ψ(2)=0. This distinguishes induction of a character from the frequency law for a primitive character.

`routed_experiment` composes the primary read with the two exact Bernoulli numerators and both Gauss sums. Its premise specifies the authentic parity and 11 readings for each signed source. `completion_mask` imports the actual normalized third-order f projection theorem and identifies the sectors where the differential shadow of the projection vanishes as χ=+1. The coefficient weights still depend on the unary lattice: roots 1 and 23 have the same mod-22 reading and opposite-signed weights.

## Evidence

- [Proofs, normalization and controls](PROOF.md) explains every audited statement, including the classical analytic step.
- [Named audit and statements](Audit22.lean) lists the Lean declarations. [Build transcript](receipts/lean.log) gives their actual types and printed axioms. [Machine receipt](receipts/receipt.json) records the source hashes and axiom sets.
- [Independent exact replay](replay.py) uses integer arithmetic and rational Bernoulli values. It compares phase packets by polynomial division in the 10-dimensional cyclotomic basis. [Output](receipts/exact.log)
- Baseline is [Theory main at a22121a7](https://github.com/Skyelabz210/Theory-of-the-One/tree/a22121a76928ad361c9dfc333c6b1db7348b7dd6). The [existing mod-34 checkpoint on draft PR 5](https://github.com/Skyelabz210/Theory-of-the-One/tree/be4c9b70aaffe0e62f1145397701a4db3cfdd4cc/evidence/current/cram-research-cycle/dirichlet-34) uses a different prime and an even quadratic character. Only its evidence record was inspected for this comparison.
- The proof compiles with Lean 4.27.0-rc1, commit `2fcce7258eeb6e324366bc25f9058293b04b7547`. The adapter's Mathlib revision is `3bdc7047b97538f795b725dc0713c28c0f53ed10`. Route22 uses the repository's Std-only core. The other proof modules use the existing Mathlib adapter outside the core.

## Replay

Check out main at the exact baseline above. Supply Python 3.10+, Git, the pinned Lean binary, and an adapter directory with the external Mathlib packages and their compiled libraries at the pinned revisions. The published manifest is `adapters/MockThetaAnalytic/lake-manifest.json`; with the pinned Lean toolchain the project's `lake exe cache get` prepares an external package cache. Run from this evidence directory with a new or empty build output directory.

```sh
python3 -I replay.py
python3 -I verify.py "$THEORY_REPO" "$LEAN_BINARY" "$ADAPTER_WITH_CACHE" "$EMPTY_OUTPUT"
```

The runner verifies the main revision and upstream project source blobs, rebuilds the project imports with warnings as errors, and checks the named transitive axiom reports. The kernel checks the finite character laws, square identities and projected ξ equivalence. The evaluation of the analytically continued L-functions uses the cited Hurwitz theorem in the classical proof. Provenance beyond the trusted local issuer remains a separate engineering contract.

The final section of [the proof](PROOF.md) gives an explicit common point where all five projected completions are nonzero. The replay calibrates every impulse/frequency pair and checks the integer input contract.
