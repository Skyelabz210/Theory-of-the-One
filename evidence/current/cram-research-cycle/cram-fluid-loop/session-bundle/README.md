# CRAM Fluid complete replay bundle

`CRAM-Fluid-Complete.zip` is the byte-identical bundle exported from the fluid proof session. It contains 222 files including its checksum manifest: the prototype and native shear controls, the Lean winding proof and smaller-grid replay, the production \(32^3\) tests, the \(128^3\) experiments, and the two continuum certificate outcomes. The exact source revisions and replay commands are documented in `CRAM-Fluid/README.md` inside the archive.

From this directory, run `sha256sum -c SHA256SUMS` before extraction, then `sha256sum -c SHA256SUMS` inside the extracted `CRAM-Fluid/` directory. The continuum acceptance is for the stated initial datum, not a general Navier–Stokes regularity result. This archive is separate from the no-rounding factored pressure checkpoint.

[Independent replay of this bundle, 14 and 17 December 2026](INDEPENDENT_REPLAY_2026-12-14.md): every receipt regenerated and identical, including the Lean proof.
