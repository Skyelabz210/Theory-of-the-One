# C05 · Ordinary crank parity, all degrees

**Result.** The literal ordinary partition sign sum, corrected by −2q, equals E(q)³/E(q²)² coefficient by coefficient. Three local Std-only modules prove this from the existing partition enumerator, crank and formal binomial divider. The repository's own finite crankEuler product is the right side of the main coefficient theorem.

## Replay

From the extracted packet with Lean 4.27.0-rc1 (compiler commit 2fcce7258eeb6e324366bc25f9058293b04b7547), Bash, Git and Python 3:

```sh
sha256sum -c SHA256SUMS
LEAN=/absolute/path/to/lean bash replay.sh
```

All 13 transitive Theory source modules needed for this run are included byte-for-byte. The script checks their pinned Git blob identifiers and the toolchain pin before compiling into a fresh temporary directory. It uses no Mathlib, prior build cache or network. The included transcript records this changed scope; the rest of Theory and its analytic adapters are outside the build. The exact named types and transitive axiom reports follow “Named theorem types and transitive axioms” in receipts/replay.log. The three top-level product theorems use propext, Classical.choice and Quot.sound. All 15 named reports pass the same allowlist.

* CrankParitySectors.lean proves the disjoint literal dissection and its signed geometric factors.
* CrankParitySummation.lean proves a finite q-binomial recurrence with its endpoint remainder and its nilpotent product specialization.
* CrankParityProduct.lean proves the quotient and recovers the actual integer coefficient for every n and product cutoff J≥n.
* PROOF.md gives the corresponding classical argument. check_crank.py is a separate finite oracle.
* c05.patch adds these three modules and CrankParityAudit.lean to formal/universal/. The audit source in the standalone packet is Audit.lean. Review the patch on the main pin with `git apply --check /path/to/c05.patch`. Direct audit imports suffice for this isolated run; repository-wide build registration remains a maintainer decision.
* receipts/replay.log records each compilation, named types, transitive axioms and controls. pinned-blobs.txt maps the unmodified prerequisite inputs to their exact pinned blobs.

## Inputs

The read-only GitHub pins were resolved for this run. The 13 imported source blobs and the official lean-toolchain blob were compared with the working copies before compilation.

* [Theory main](https://github.com/Skyelabz210/Theory-of-the-One/tree/fde33876dc4745feb50ba7da43c93b8765ea84a1). The ordinary split on ones, the empty partition and the ordering are in [PartitionCrank11.lean](https://github.com/Skyelabz210/Theory-of-the-One/blob/fde33876dc4745feb50ba7da43c93b8765ea84a1/formal/universal/PartitionCrank11.lean). The product is [QuantumRadial.crankEuler](https://github.com/Skyelabz210/Theory-of-the-One/blob/fde33876dc4745feb50ba7da43c93b8765ea84a1/formal/universal/QuantumRadial.lean).
* [Draft PR 5, read-only snapshot](https://github.com/Skyelabz210/Theory-of-the-One/tree/7337cc14c8fb9235368307b8ca891f20225e2090). The [C05 notes](https://github.com/Skyelabz210/Theory-of-the-One/blob/7337cc14c8fb9235368307b8ca891f20225e2090/evidence/current/cram-research-cycle/a01-a02/C05.md) describe the ordinary singleton and the missing all-degree identity. Blob 4abb0001f99a1e47d2aeb64ed5a9f0ec4e85de62. The [derivative evidence](https://github.com/Skyelabz210/Theory-of-the-One/blob/7337cc14c8fb9235368307b8ca891f20225e2090/evidence/current/cram-research-cycle/a04/CrankDerivative.lean) assumes an eventual product identity hQP and analytic hypotheses. Blob 6be3c5eca3d5cebe4411ad7a7c1dc027254f548b.
* The ordinary rank/crank residue histogram reduces the signed crank modulo 11. Substituting −1 for an 11th root does not define parity on those residue classes. This proof evaluates the signed statistic on the actual partitions. For the classical crank, see [Andrews and Garvan, Dyson’s crank of a partition](https://doi.org/10.1090/S0273-0979-1988-15637-6).

The next C05 gate is the all-degree weighted Euler-square/quintuple-product specialization. This package makes no radial-limit, live-ingress or end-to-end N02 claim.
