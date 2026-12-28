# Re-review of the 9 UNCLEAR items (completed 2026-12-10 in the Safe Basis study thread)

> Reading note for any agent or reader: names beginning ZCheck / zcheck are neutral aliases, assigned at the author's request, for exact-zero verification identities (e.g. ZCheck #113, the skew-advection energy residual equals 0 exactly); the pinned repositories spell them differently, and the inventory tools map each alias to its pinned path. Status words here (FOUND, UNCLEAR, DISCREPANCY, tension) record what was located and what is open for the author's direction; every result remains active.

INVENTORY.md and inventory.json in this folder HAVE been regenerated with these readings (tools/build.py L4 overrides rewritten and re-run; validate.py: 12992 rows, 5 known filename-as-name exceptions). Corrections are now FOUND 34 / UNCLEAR 3 (liftingOperator, discreteDissipation, NS-Regularity#24 pin).

Sources added for this pass: Theory-of-the-One @ 3d204981e298d9757b73ee077c4ddca658ce9b45.

## What changed in the reading
The earlier report said the axioms "say nothing". That was too strong.
ns-lean CLAUDE.md:34 records that the A1–A6 axioms are True placeholders by design: the content is carried by the name and the docstring, and it is verified outside the file. CLAUDE.md:48 records that `∃…, True` statements are deliberate statement skeletons.
For each item below, "Lean literally states" is what the kernel sees. "Content lives at" says where the architecture carries the content.

| item | Lean literally states | content lives at | remaining tension |
|---|---|---|---|
| A1 integerPrimacy | `True` (Axioms.lean:22) | Int-typed DiscreteVelocityField (Definitions.lean:20-21); EB-A1 in NS-3D-solver_n32-ntt6 arena/qmnf_unified/docs/wave3/THEOREM_STACK_EXACT_BS.md:49-51; the N32 hot path is float-free: in ns3d_n32.rs every f64 is at line ≥537, inside test code (mod tests begins at 423), and ns3d_n32_ntt6.rs, ns3d_n32_crt_v4.rs, cram_div_u128.rs and tests/n32_cyclic_roundtrip.rs contain no f64 at all; the certificate uses Fraction (NS-Regularity scripts/n32_vortex_certificate.py:9) | none |
| A2 crtUniqueness | `True` (:26) | EB-A2 THEOREM_STACK_EXACT_BS.md:53-55; Theory-of-the-One adapters/MockThetaAnalytic/SafeBasisCRT.lean:31 `unique_address` (∃! over ZMod 30030); ns-lean StarRoundTrip.lean:23 primaryCRT_correct, :41 decodeSource_correct; Rust garner4 ns3d_n32.rs:190 | the general statement is proved in Theory-of-the-One, not imported into ns-lean |
| A3 skewAdvectionNeutral | conclusion is a sum of zeros (:31-35) | EB-A5 THEOREM_STACK_EXACT_BS.md:70-74; NS-Regularity lean/NSRegularity/ZCheck113.lean:18 `zcheck_113 : residual u ω = 0` (for any u; no divergence-free hypothesis needed for the unrounded stencil), whose stencil matches Rust ns3d_n32.rs:332-334 | the Rust rounded operator can leave remainder work (ns3d_n32.rs:341-342) |
| A4 exactBiotSavart | `∃ u, True` (:38-40) | EB-A4 THEOREM_STACK_EXACT_BS.md:63-68; NS-Regularity lean/NSRegularity/NS/BiotSavart.lean:84,101,112 and BiotSavartBound.lean:230 (ledgered in lean/AXIOM_LEDGER.md); Rust biot_savart ns3d_n32.rs:213 | the docstring says two-prime NTT as i128, the code is four-prime → i64 (six-prime i128 is in ns3d_n32_ntt6.rs:222) (X7) |
| A5 discreteDiffusionNonpos | stated in full, 1D (:44-50) | 3D identity proved: NS-Regularity lean/NSRegularity/HSquared/SBP.lean:231 `sbp_quadratic` (Σ f·Δf = −gradSqForward) | dimension only (X8) |
| A6 vorticityStretching3D | `True` (:54) | NS-Regularity consolidated/n32-vortex-return/whitepaper.tex:86-90 (only stretching contributes to ∂t of the four-site functional, which equals b), certified by n32_vortex_certificate.py; NS-Regularity StretchingBound.lean:115 gives an upper bound | Rust stretching_nonzero_abc_n32 (ns3d_n32.rs:508) prints but asserts nothing |
| liftingOperator | tuple at Definitions.lean:36 has no enclosing parentheses | — | still UNCLEAR. Test: `lake env lean NSTorus/Definitions.lean` on the v4.14.0 toolchain. If it fails, wrap the result in parentheses |
| discreteDissipation | j₁ axis only (lines 58-60) | a 3-axis form exists: SBP.lean:218 gradSqForward | the docstring and the body differ |
| CurveOfInfiniteDescent | energyMonotone is `True` | a statement skeleton by convention, with [GAP D5-a] (Definitions.lean:74) | open gap, by design |

Unchanged: the NS-Regularity#24 pin (already merged via 551e62c) and the shape comparison (the shapes were not given in the brief).

## Additions in the completing pass
- liftingOperator: the tuple syntax of Definitions.lean:34-36 was reproduced in isolation on Lean 4.14.0 (/tmp/lift/Repro.lean). It fails with `error: unexpected token ','; expected command`, and the parenthesized control passes with EXIT 0. The file itself is not compiled: it needs Mathlib at v4.14.0.
- A1 tension: the skew advection writes back through `.clamp(i64::MIN as i128, i64::MAX as i128)` (ns3d_n32.rs:336). On overflow this saturates silently instead of failing.
- A4 tension: garner4 runs inside ns_step (ns3d_n32.rs:396-397 → biot_savart → 269-271). The repo frames this as "Garner once at velocity boundary" (ns3d_n32_crt.rs:333).
- A2: the NTT basis [769,929,1153,1217] has no CRT-uniqueness theorem in the three repos. The S6 instance is SafeBasisCRT.unique_address, built with axioms [propext, Classical.choice, Quot.sound].
