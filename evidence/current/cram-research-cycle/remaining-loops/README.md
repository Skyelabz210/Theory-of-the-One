# CRAM proof and research checkpoints

This packet records nine scoped CRAM research checkpoints. Its replay is pinned to [Theory draft PR #5 at 507b0328](https://github.com/Skyelabz210/Theory-of-the-One/tree/507b0328421f44f58ec750edf098cefe1dd5f6df), which already includes P04, C05 and N02. These are review artifacts, not changes to the published main branch.

## Results

| Ticket | Result | Decisive check |
|---|---|---|
| P01 | New unconditional Lean proof of Euler’s signed pentagonal recurrence for the repository’s literal partition list, in every degree. | The signed Franklin cancellation and the finite product identity discharge the premise left open in the earlier P01 evidence. An independent multiplicity computation agrees through degree 512. |
| F02 | Rebuilt the general, adjacent and overlapping winding theorems with Euclidean division for signed sources. | The winding is queried modulo `A/gcd(M,A)`. Shifting by one entire joint period preserves both readings. |
| F03 | New signed-window theorem for an arbitrary finite list of positive moduli, with the first positive alias period. | The window includes its left endpoint. Adding the joint LCM gives the first repeated address. Tested 320 source/window combinations, including sources beyond 80 decimal digits in magnitude. |
| F04 | Reconciled generalized CRT compatibility with the source/operation/phase/epoch contract. | Exactly 1,001 of 11,011 pairs for 77 and 143 are compatible. Identical values can be issued in four different contexts. The reference identity check refuses each foreign event. |
| C03 | Rebuilt the ordinary-crank cancellation theorem at size six. Seventh-order coefficients enter the weighted sum as inputs. | The three coefficients are 0, 2 and 3. All ten nontrivial crank characters vanish for each in the same field. |
| C04 | Rebuilt the paired S8 character theorem for an authentic signed update. | The literal partition path and the paired path both give 15 modulo 23 for the F2 fixture. Reversing the singleton’s orientation gives 8. |
| R01 | New necessary-and-sufficient degree bound for recovering arbitrary polynomials over a field from distinct samples in that field. | Three distinct eighth roots separate all 4,913 polynomials of degree at most two over F₁₇. Two yield 289 signatures. |
| R02 | Rebuilt the LCM resolution theorem and derived the exact finite rational-phase criterion. | Seven sister schedules and nine rational phases give 28 covered cases and 35 explicit collisions. Inconsistent overlaps are rejected separately. |
| N01 | Compared the named claims with identifiable prior art. | Formal q-series, CRT partition identities, finite character theory and analytic completions have different hypotheses. The Burke lead and a specific original Iwasawa attribution remain unidentified. See [the source audit](PRIOR_ART.md). |

[Classical proofs and exact hypotheses](PROOF.md) · [Compiler and axiom receipt](receipts/audit.json) · [Exact replay output](receipts/exact.log)

## Reproduce

The two executables require Python 3.10+ and Git. The proof build also requires the pinned Lean 4.27.0-rc1 release (commit `2fcce7258eeb6e324366bc25f9058293b04b7547`) and the external Mathlib package cache for the repository’s `adapters/MockThetaAnalytic/lake-manifest.json`. Its Mathlib git revision is `3bdc7047b97538f795b725dc0713c28c0f53ed10`. A prepared adapter directory must have the external packages and their built `.lake/build/lib/lean` trees. To prepare the cache with the project's pinned toolchain, run `lake exe cache get` from that adapter. No other proof package is required for the exact Python checks.

Run from the extracted evidence directory, with the repository checked out at the PR commit above. The output directory must be new or empty.

```sh
python3 -I check_exact.py
python3 -I build.py "$THEORY_REPO" "$LEAN_BINARY" "$ADAPTER_WITH_CACHE" "$EMPTY_BUILD_DIR"
```

The compiler rebuilds the project modules in dependency order. It reads compiled libraries from the external package cache. It checks upstream project sources against their Git blobs and records every compiled source hash. It appends the reviewed Franklin suffix to an exact copy of the original adapter module in the build directory, where the private Ferrers diagram lemmas are in scope. The checkout itself may remain read-only. The build prints the actual axiom reports and writes `audit.json`; the audit rejects any named dependency outside Lean’s three standard axioms. The existing Std-only core keeps its dependency boundary.

The outer ZIP includes `review.patch`, this evidence directory and a SHA-256 manifest. Run `sha256sum -c SHA256SUMS` at the extracted root. To place the indexed evidence in the repository, the patch can be checked with `git apply --check /path/to/review.patch` at the pinned revision. The patch and the standalone directory carry the same proof sources. The existing production solver, cryptographic acquisition and full analytic machinery are outside this build.
