# N02 · Live corrected ordinary-crank observations at order 34

This local Theory-of-the-One checkpoint joins the corrected ordinary partition crank to the translated order-34 endpoint. A single trusted Python process issues the coefficient packet, binds the signed translation events, derives the winding class on demand and evaluates the endpoint with the decoded period. It invokes the existing Lean phase reader as a subprocess with the admitted shell and sister readings. The arithmetic route reads no saved packet or period. The independent comparisons run after the live endpoint is computed.

## Evidence

| Stage | Result |
|---|---|
| Source | E(q)³/E(q²)² for the ordinary parity crank with its −2q correction. The Euler-square weighting is applied afterward, separately on each of the six immutable Safe Basis lanes. |
| Literal control | Enumerated the 11,732 partitions of sizes 0 through 26. All six lanes agree at every checked degree. At mode 5 the raw singleton convention would produce −12, while the corrected source produces −20. |
| Packet | Degrees 0 through 4,267 supply 321 labeled modes, 107 nonzero, 1,926 residues. The boundary decoder uses [−1,280,1,280] and period 30,030. |
| Integration | The 107 normalized weights use the factor 1/2 in the FKTY integral. Both the live and literal-f finite periods lie in the complex disk of radius 10⁻¹⁴ around (−1.614746872691875, −2.023655325449928). Arb bounds their distance below 10⁻⁶⁵. |
| Native endpoint | At X=−1, 0, 30,030 the winding classes mod 17 are 16, 0, 1 and the phases mod 34 are 33, 0, 8. Each terminating reference lies in the reported disk of radius 0.800000000006. Exact center numerators and denominator are in `receipts/live.json`. |
| Proof | Five new named theorems compose C05 and the previous analytic consumer. The last theorem gives strict error <4/5 for all signed inputs satisfying the stated same-source and representative premises. See `receipts/axioms.log` for the actual signatures and transitive axiom output. |

The coefficient series is fixed; translation X is a separate input to the same observation run. Immutable objects issued by that run bind the packet and the appropriate primary/sister pair for each translation position. The ten negative controls include a missing mod-60,061 sister, a different source with the same primary, a stale equal-value packet or sister, changed normalization, incorrect labels, and a self-labeled replacement with plausible residues. They exercise the ingress used by the endpoint and fail before the Lean phase query. A residue-only splice at X=0 would emit phase 8. A lone adjacent M+1 sister also leaves 0 and 901,830,930 indistinguishable although their phases are 0 and 4. The mathematical width and provenance checks have different jobs.

## Replay

Use an accessible local clone containing commit `17995a3354fd6997ba53be1766095a36af53b360`, the official Lean 4.27.0-rc1 bin directory, and a prepared Theory tree containing the compiled unchanged MockThetaAnalytic prerequisites and its manifest-pinned Mathlib packages. The four earlier Std source blobs required from `de2f89a187d98135357261cf3bb07d42aa5656b6` are included verbatim in `prerequisites/`. Their Git blob IDs are checked before applying the two archived C05 patches from the pinned Theory tree. Use Python 3.12+ with python-flint 0.8.0 and mpmath 1.3.0. The parent directory of the new output must exist.

```sh
sha256sum -c SHA256SUMS
bash replay.sh /path/to/Theory-of-the-One /path/to/lean/bin /path/to/prepared/theory /path/to/arb/bin/python /path/to/new-output
```

The replay creates a disposable local clone, applies `consumer.patch`, builds the changed Lean dependency closure with warnings as errors, audits ten named results, runs the live endpoint and the existing endpoint entry point, then compares the recorded centers. It uses the existing pinned analytic and Mathlib caches, checking the source of reused local analytic modules. `build.log` distinguishes freshly compiled modules from reused analytic prerequisites. `classical.md` gives proofs of the same statements. The adapter changes for the disposable replay are included in `consumer.patch`. The existing repository adapter files are untouched by this evidence submission.

## Scope

This establishes the live, in-process N02 path for this named observable and its declared source. The theorem assumes signed representatives agree with the actual crank readings and that the translation readings come from the specified source. Local immutable object identity enforces the tested trusted-process binding. Authentication of records crossing a network or process boundary and a deployed NINE65 acquisition path remain open. The native phase subprocess trusts its caller. The replay does not establish a theorem about Python or FLINT bytecode, nor does the finite numerical disk replace the analytic theorem.

## Independent full-cutoff source control

Run `node full-literal-control.cjs`. This exact BigInt control evaluates the ordinary crank by number of ones, updating the positive-ones generating product as its threshold crosses each part size. The no-ones sector groups by largest part. It uses one truncated coefficient array per sector accumulator and quadratic arithmetic work at cutoff 4,267. The corrected product matches at all 4,268 degrees, and the Euler-square weighted result matches the signed-square vector **before** projection to mode labels. The independent 1,926 residue values then reproduce the live packet digest. The omitted-singleton control leaves a nonzero degree-3 term that projection alone would hide. This is an independent arithmetic control, not the live residue producer or an authentication test.
