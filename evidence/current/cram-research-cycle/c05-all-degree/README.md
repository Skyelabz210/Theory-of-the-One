# C05 · All-degree crank-to-shadow identity

Lean proves `CrankCompose.ordinary_crank_signed_square` for every natural degree n and cutoff J≥n. See `classical.md` for the mathematical proof, or read the exact types and transitive axioms in `fresh-replay.log`.

## Reproduce

The source base is Theory-of-the-One PR #9 commit `de2f89a187d98135357261cf3bb07d42aa5656b6`. This bundle contains the original prerequisite ZIP, byte-for-byte, and the incremental composition patch. The replay applies the original ZIP’s `c05-quintuple.patch` before `c05-compose.patch`.

Use Python 3.12+, Git, the official Lean 4.27.0-rc1 bin directory, and the built adapter dependency directories at their locked revisions. From the unpacked bundle run

```bash
python3 -I verify.py --repo /path/to/Theory-of-the-One --bin /path/to/lean-4.27.0-rc1/bin --packages /path/to/MockThetaAnalytic/.lake/packages
```

The verifier creates a fresh temporary tree from the pinned revision and checks both patches. It rebuilds the 19 core dependencies, the prior Jacobi and quintuple modules, the four composition modules and the two additional Mathlib dual-number dependencies with warnings treated as errors. It validates 41 prior and 15 new named axiom reports. No external calls are needed after obtaining the pinned toolchain and dependency cache.

The integer replays cover 321 coefficient degrees and enumerate 11,732 ordinary partitions. The additional finite-ring replay checks 3,360 nilpotent evaluations and includes explicit wrong-sign and missing-nilpotence controls. The theorem itself has no degree limit. This is a targeted local build of the coefficient proof.

## Files

* `c05-compose.patch` adds the four proof modules, named audit, exact finite-ring replay and classical proof.
* `c05-quintuple-checkpoint.zip` is the preserved prerequisite at SHA-256 `cb1dfa75250e9a739423c94a7392709a3e9e56596a7a330184dc43fa6e2ff6d5`.
* `files/` contains the new sources for direct inspection. `SHA256SUMS` covers the contents of this bundle.
