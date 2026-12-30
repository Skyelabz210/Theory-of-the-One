# December studies: lane 11, Stirling transport, Prime Family Compendium checks, fluid alignment and the NS inventory

> Reading note: status words in this folder (confirmed, does not yet match, open, UNCLEAR, DISCREPANCY) are check states, not verdicts. Every result stays active and open for the author's direction.

This folder brings the December 2026 study work into the repository. Everything here was made between 8 and 16 December 2026 and is dated by its own files. No existing proof, kernel or evidence file changes.

| Folder | Contents | Start at |
|---|---|---|
| `lane-11/` | Lane 11 in the Safe Basis: recomputed claims, saturation tables, sector theorems in Lean, typed-context and sister-depth tests in Rust, the fluid chart's pole condition, and the exact unfused N=32 ABC run | [LANE-11-DOSSIER.md](lane-11/LANE-11-DOSSIER.md) |
| `stirling/` | Stirling numbers S(n,k): bijective proof, exact residue transport on nine trays, the prime-power reading variant, and the 8-page manuscript | [README.md](stirling/README.md) |
| `monotone-differentiation/` | Monotone functions are differentiable almost everywhere, with an exact Cantor-function computation | [README.md](monotone-differentiation/README.md) |
| `prime-family-compendium/` | Exact checks of the 29 November 2026 compendium: 50 of 50 computable claims confirmed | [VERIFICATION.md](prime-family-compendium/VERIFICATION.md) |
| `fluid-prime-power/` | Exact check of Theorem 9.1 of the step-2063 fluid paper, and its alignment with the machine contract | [CLASS-P-alignment.md](fluid-prime-power/CLASS-P-alignment.md) |
| `ns-inventory/` | Line-pinned inventory of ns-lean, NS-Regularity and NS-3D-solver_n32-ntt6, with the tools that build it | [INVENTORY.md](ns-inventory/INVENTORY.md) |
| `notes/` | A reading of CRAM from the proofs, and two dated verification notes from 8 December | [cram-understanding.md](notes/cram-understanding.md) |

## Replay on 28 December 2026

Run from this layout with Python 3 and numpy. Fourteen scripts reproduce their recorded outputs exactly (reading-note header lines excluded):

- `lane-11/`: `lane11_recompute.py`, `phase3c_full.py`, `ssc.py`, `exact_ns/abc_nl_cert.py`, `dag/invariant_map_check.py`, `dag/t3_t7_firstfill.py`
- `stirling/`: `stirling_transport.py`, `answer_bijection_check.py`, `prime-power-variant/stirling_prime_power.py`, `submission/verify_manuscript.py`
- `monotone-differentiation/cantor_exact.py`, `prime-family-compendium/verify.py`, `prime-family-compendium/verify_sources.py`, `fluid-prime-power/verify_fluid_t91.py`

`cargo test` in `lane-11/dag/rust` passes 7 of 7.

Not replayed on 28 December; the recorded outputs are included as they were:

- The Lean files (`SD11Sectors.lean`, `StirlingPrimePower.lean`).
- The 20-step evolution and readout: `python3 abc_evolve.py 24`, then `abc_readout.py`.
- The N=32 solver tests in `lane-11/dag/ns_tests`, which need a checkout of the solver with the diagnostic patch.
- The pole traces (`t5_poles.py`, `t5b_mirror.py`, `t5b_trace.py`), which need `pchart.py` from the Prime11 sweep archive, and `t5_linear.py`.
- The inventory tools, which need the three pinned checkouts.

## Edits made when the folder was assembled

- Import and scratch paths follow each file's own place, and five loop bounds that used `** 0.5` use `math.isqrt`.
- `Stirling.lean` and `StirlingSmoke.lean` are not duplicated; links go to `formal/universal`, where they are already on `main`. `lean_build_output.txt` is the receipt of the original 13 December build, so two helper lemmas appear there under their earlier names.
- `lane-11/LANE-11-DOSSIER.md`, `prime-family-compendium/VERIFICATION.md`, `notes/cram-understanding.md` and the Stirling READMEs had workspace paths, links or audience notes adjusted. No result changed.
- From the review of pull request 32: `winding` in `lane-11/dag/rust/src/lib.rs` forms its product in `u128`, with a wide-moduli test added; the ×4 orbit check in `lane11_recompute.py` compares only against the computed orbit; the golden-root note in `t5b_mirror.py` names the p = 5 repeated root. Recorded results are unchanged.

## Open points

- `notes/original-seventeen-disk-2026-12-08.md` describes the module `OriginalSeventeenDisk.lean` (sha256 `b842d032…`). The module's source is neither in this repository nor in the files this folder was assembled from. Next step: locate the original by that hash, or rebuild it from the method in the note, and run it through `verify_analytic.py`.
- `lane-11/dag/T6_n32_abc_output.txt` and `ns-inventory/` cite pinned commits of the solver repositories. Those repositories have moved since; the pins are recorded in the files.

`SHA256SUMS` lists every file in this folder except itself.
