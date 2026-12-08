# Order-34 execution and quality gates

Scope: release the verified **trusted local plaintext** CRAM phase transport and analytic consumer. Do not treat the current encrypted symmetric evaluator as a producer of authenticated order-34 sisters. Do not change Safe Basis membership, add hosted CI, store K, or enable a scalar fallback.

| Gate | How to run or inspect | Pass criterion |
|---|---|---|
| G0 Source integrity | Verify archive SHA-256; record base, staged tree, and toolchain. | Both patches apply to the current Theory base; no earlier reconciliation is overwritten. V7 pins its reviewed source event change. |
| G1 Kernel and arithmetic | Theory: `sh tools/verify_order34_native.sh` with Lean 4.27.0-rc1, python-flint 0.8.0 and mpmath 1.3.0. Pin Mathlib with the adapter manifest. | Fatal warnings policy, ten named audits with dependencies confined to `propext`, `Classical.choice` and `Quot.sound`, all signed/mixed checks, independent center and budget agreement, radius < 1. |
| G2 Producer | V7: `cargo test --locked -p exact_transcendentals --lib --tests`; `cargo check --locked -p exact_transcendentals --no-default-features`. | All relevant tests pass, including full S6 x 17-class phase sweep, signed extremes, same-source translations and exact refusals. |
| G3 Emissions | V7: existing `scripts/check_no_floats_benches_and_tests.py --suite`, scanner unit tests, and explicit scan of the added Rust source, example and test. Inspect the producer's retained state. | No float contamination or hosted workflow change. Retained state is residue-only, except for event identity. No Garner or stored winding. |
| G4 Consumer | Build executable and run the command below from Theory root. | Three Rust phase pairs feed the actual Arb endpoint; same independent centers and budget, radius < 1. A malformed operation without a source produces no phase. |
| G5 Publication | Check the tested candidate tree against the PR head tree, record merge SHA, then re-fetch each main and inspect the expected files. | Confirm each repository independently; first v7, then Theory. Do not confuse a reference replay or docs-only merge with code landing. |

## Replay the producer-to-consumer path

Check out the NINE65 v7 [producer merge](https://github.com/Skyelabz210/NINE65_v7/commit/46243f8017a45627d8e62008227b9c6ab4d888ae) in a separate checkout:

```sh
cargo build --locked -p exact_transcendentals --example order34_phase
```

From the Theory of the One checkout, use the pinned Python packages and replace the example path with the binary you just built:

```sh
python adapters/MockThetaAnalytic/check_order34_nine65.py /path/to/v7/target/debug/examples/order34_phase
```

The required stream is one source at -1, followed by increments of 1 and 30,030. Expected phase pairs are (33,9), (0,0), and (8,0). Each certified radius must be 400000000003/500000000000, with center numerators as reported in the [technical white paper](order34-white-paper.md). The independent Lean/Arb checker remains a separate gate, not a substitute producer.

The default replay above uses degree 4,267. Pass `--degree 1617` for the same radius from 1,618 readings, or `--degree 145` for radius 0.981000000006 from 146 readings. The three degrees each have their own center coordinates. [Proof, receipts and timings](order34-reduced-prefix.md)

If the encrypted producer is the next target, locate its exact operation, an independently carried authenticated same-source sister, and the verifier at the actual consumer. Test both an equal-valued replay from an earlier epoch and an equal-valued foreign event. The wire or ciphertext-level gate is not applicable to this local release and is not marked passed.
