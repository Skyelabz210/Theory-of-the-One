# Theory of the One · N02 finite order-34 checkpoint

The replay starts from 4,268 literal third-order f coefficient readings at degree 4,267. The reference producer recovers signed modes by parity inversion and supplies their residues in Safe Basis order (2, 3, 5, 7, 11, 13). The decoder checks all 321 labels, including the 214 zero modes, and decodes the 1,926 lane residues in the signed interval [−1280, 1280]. The period of the observations is 30,030 and the window width is 2,560. The finite period calculation uses the decoded modes with the original factor 1/2. An independent signed-lattice enumeration checks every decoded mode.

`N02Finite.packet_period_eq` uses `decoded_theta_eq_consumer` at every height on the defining cusp ray. The integrated kernels agree pointwise, so the recovered periods are equal. `packet_endpoint_eq` inserts this period into the checked native endpoint and identifies its output with the direct translated boundary estimate under `Order34Native.SameSource`. `packet_endpoint_tail_4267` imports the strict 4/5 translated truncation theorem for all signed sources and packet cutoffs N34 ≥ 17 and N10 ≥ 5. The hypotheses retain packet authenticity and representative agreement.

The phase query uses the authentic 60,061 sister. It needs winding modulo 17 because 34/gcd(30030,34)=17. StarLift obtains that residue from the shell and sister and the fifth operator emits the order-34 phase. The reference ingress rejects an absent star, an adjacent-only reading, a wrong-source star and a same-value reading from another event. The unchecked wrong-source splice passes the gcd overlap and changes phase 0 to 8. A missing trailing zero-mode label also fails. The order-34 and order-10 phases independently agree with the direct residue oracle.

The finite Arb enclosure has center (−1.614746872691875, −2.023655325449928) and Euclidean radius 10⁻¹⁴. The independently fed direct evaluator and the packet evaluator use the same analytic Gaussian-moment formula. Their finite balls give absolute gap below 10⁻⁶⁵. The unchanged native endpoint takes the packet-derived period at its existing finite-period call and checks the three rounding allocations of 2×10⁻¹². Its terminating order-34 reference is an independent endpoint computation. All three signed centers match the A04 direct route at common denominator 10¹². The common certified radius is 4/5 + 6×10⁻¹² = 0.800000000006.

## Source and replay

Theory checkout `dc435e21b1fd216b8c17e4accb2ec6f9c8d075c6`, Lean 4.27.0-rc1 compiler `2fcce7258eeb6e324366bc25f9058293b04b7547`, Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`, python-flint 0.8.0, and mpmath 1.3.0. `inputs.sha256` pins the audited source files and A04's direct receipt. The preexisting A04 and A05 archives pin the earlier proof sources at `188aeb79622fe67f977327293eb6d133df54e72c`. The replay uses the tracked A05 proof sources at the new checkpoint along with unchanged order-34 paths.

From the extracted packet, run:

```sh
sha256sum -c SHA256SUMS
bash replay.sh /path/to/theory /path/to/lean/bin /path/to/python /path/to/new/receipts
```

Use the interpreter from the stated Python environment. The checked run reused the prepared pinned Mathlib and adapter dependency cache via `ORDER34_BASE_LEAN_PATH`, after building the selected finite core locally. It freshly compiled the three shadow modules, the three A05 evidence modules, the native phase and analytic tail dependencies, and the connector theorem with warnings as errors. `N02Finite.log` records transitive axioms and the two inherited endpoints. The script can instead ask Lake to prepare those base targets. The saved output is in `receipts/`.

This is an N02 finite reference checkpoint. Live acquisition and authenticated transport of packets and sisters remain implementation obligations. Trusted process object identity provides reference event binding. C05's all-degree crank input identity is outside the finite third-order f packet path.
