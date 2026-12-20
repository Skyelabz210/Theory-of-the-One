# A01 / A02 — third-order \(f\) completion replay

This packet uses the actual convergent infinite completion on the upper half-plane. It contains the named Lean audit, a statement-matched classical proof, a small checked period lemma, and exact and numerical controls. It also includes a separate C05 derivation of the signed-crank convolution and finite Lean checks.

- Theory of the One — Skyelabz210/Theory-of-the-One at 188aeb79622fe67f977327293eb6d133df54e72c. The read-only main reference was the same SHA.
- Lean — leanprover/lean4:v4.27.0-rc1, compiler 2fcce7258eeb6e324366bc25f9058293b04b7547.
- Mathlib — 3bdc7047b97538f795b725dc0713c28c0f53ed10. The manifest and all installed Git revisions are checked.
- The proof scripts in this packet are separate from the pinned checkout. No repository modifications are needed.

## Evidence

| File | Scope |
|---|---|
| PROOF.md | Matching classical proofs for \(\xi_{1/2}M_f=4\Theta\), the projection and the identically-zero iff. Includes the classical named modularity and growth results and the normalization bridge. |
| NamedAudit.lean, named-audit.log | Prints the literal normalization and infinite correction, all key statements and seven transitive axiom sets. |
| PeriodOne.lean, PeriodOne.log | Checked period 1 for the scaled literal completion. |
| hash-comparison.txt | Old receipt comparison and live dependency pins. All 15 recorded core inputs match. The 71 matching adapter inputs include every recorded Lean module and the dependency manifest. The changed Lake configuration and five later residue files are listed explicitly. |
| UnionAudit.lean, UnionAudit.log | Fresh transitive axiom union across 2,074 kernel declarations (1,783 theorems). Uses Lean's own traversal with a shared visited set. |
| exact_checks.py, exact-controls.log | Integer sector and C05 controls including the reverse-sign test, small partition enumeration and 161 signed-crank convolution coefficients. |
| C05.md, CrankFiniteAudit.lean, CrankFiniteAudit.log | Classical Euler-square convolution, degree-one correction and exact checked Lean controls. The formal quintuple-product step remains open. |

## Replay

Use Python 3.11 or later, a clean checkout at the pinned commit, and the pinned Lean and Lake on PATH. Install the manifest dependencies in that checkout by the usual Lake dependency setup. A pinned Mathlib cache can accelerate the replay. The verification run copied the existing matching dependency cache into the isolated checkout, checked all Git revisions, and built the adapter modules there.

From the extracted directory:

    sha256sum -c SHA256SUMS
    bash replay.sh /absolute/path/to/pinned/theory/checkout
    bash replay.sh /absolute/path/to/pinned/theory/checkout --full

The replay with --full performs the repository verifier's clean rebuild of the named MockThetaAnalytic library and prints its complete kernel audit. The separate PrimaryResidueTower library is outside that verifier's named proof scope. Run lake --rehash --wfail build from the adapter directory to also check the default targets. After a full build, run lake env lean -DwarningAsError=true on the extracted UnionAudit.lean to reproduce the independent whole-library axiom union. To reproduce the numerical controls with mpmath 1.3.0, run the pinned checkout's tools/check_analytic_shadow.py with Python 3 and --dps 65.

## Scope and next task

A01 and A02 cover the upper-half-plane differential and projected statements. The zero-shadow statement quantifies over all positive heights, while the six other projections have a nonzero witness somewhere. The package records which modular transformation, second-order harmonicity and all-cusp growth statements come from classical proofs. It leaves the separately tracked cusp-chart formalization intact. The next ready A-series audit is A03, compensated cusp values at −1 and i. The C05 Lean continuation is the exact weighted quintuple-product specialization.

This repository copy retains the replay scripts and proof receipts; verbose build traces and duplicated upstream verification JSON are not committed. The later A03/F01 packet records the completed official per-declaration audit.
