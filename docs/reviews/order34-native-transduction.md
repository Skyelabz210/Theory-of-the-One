# The fifth operator at the translated order-34 endpoint

> The reference replay and pins below are historical. The follow-on [NINE65 producer-to-consumer path](order34-execution.md) runs the actual Rust producer inside its trusted plaintext scope.

For every signed source, an authentic six-lane primary observation and its same-event sister modulo **60061** suffice for the order-34 phase. The finite approximation uses **4,268 coefficient readings** through degree 4,267. Its analytic truncation error is **strictly below 4/5**. The executable certificate adds three rounding allowances of 2/10¹², giving radius **0.800000000006**. [Lean endpoint and public hypotheses](../../adapters/MockThetaAnalytic/checks/Order34Native.lean) · [Arb replay](../../adapters/MockThetaAnalytic/check_order34_native.py)

### From the event to the phase

1. Read the intact lanes 2, 3, 5, 7, 11, 13 at one event. Their unique canonical shell is $r=X\bmod 30030$. Lean uses the existing inverse CRT equivalence. The reference producer uses a public table of the same 30,030 tuples only at this query boundary. The coefficient prefix for the analytic integral is the separate authentic prefix of third-order f. [CRT equivalence](../../adapters/MockThetaAnalytic/SafeBasisCRT.lean)
2. From the bound observation $s=X\bmod 60061$, the executable Lean definition calls the published signed query with multiplier −2 because $60061=2M+1$. Reduce its result mod 17 on demand. For target 34, the fifth operator consumes the shell view, this winding class, and $M\bmod 34=8$. Target 10 divides M and requires zero additional winding precision. [Signed reader and ordered tray proof](../../adapters/MockThetaAnalytic/checks/Order34Readout.lean) · [General transduction contract](../../formal/universal/WindingEngine.lean)
3. Shift each order-10 packet by the native exponent, divide its order-10 character out, combine with the recovered period, multiply the numerator by the native order-34 character, and divide by the FKTY order-34 scale. `endpoint_eq` proves equality with the earlier analytic endpoint for every prefix and N10. `translated_tail` specializes to the authentic prefix, N34 ≥ 17 and N10 ≥ 5. The direct signed parity/mod-17 route and the terminating order-34 value enter comparisons only. [Original translated endpoint](../../adapters/MockThetaAnalytic/ShadowPeriod.lean) · [Inherited tail](../../adapters/MockThetaAnalytic/checks/Order34Kernel.lean)

### Where source identity enters

Lean starts at `SameSource X v s`, which says the six-lane signature and the 60061 reading come from the designated signed X. The fifth operator needs equality of winding classes at the **reduced** target period. In particular, K mod 17 suffices for target 34. For two sources differing by M·60061 those readings coincide while K changes by 60061, which is 17 modulo 34. Supplying K mod 17 as if it were the exact K mod 34 would exceed the evidence.

The Theory revision is `e8cddbf9cf3c85867794f32e17ee538eb6921be2`, with analytic prerequisite tree `c359d1641ebd56056cd0a0d25c3404dfefc28f78`. On the inspected NINE65 main, `Anchor::decompose` takes the adjacent A=M+1 with a checked nonnegative window. `LiftEvidence` carries a lane, modulus and normalized residue. The Rust contract delegates source binding and asks for K mod the target. No producer supplying the bound signed 60061 observation to this endpoint was found on these pins. [Adjacent producer](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/exact_transcendentals/src/cram_anchor.rs) · [Rust fifth operator and evidence contract](https://github.com/Skyelabz210/NINE65_v7/blob/f92b521b48978ae3be089f5addaa9c62efd72461/crates/exact_transcendentals/src/lifted_transduction.rs)

The single-source reference producer issues immutable in-process reading objects in one acquisition at the identity operation and phase. Admission checks object identity against that issuance before passing canonical integers to the Lean reader. The event retains residue objects only. The signed input appears again in a separate test oracle. The source and epoch guarantee ends at the trusted process boundary. A live, serialized or encrypted ingress needs its own binding evidence.

### Exact controls

| Experiment | Result |
|---|---|
| Signed fixtures −1, 0, 30030 | q17 = 16, 0, 1. The order-34 exponents are 33, 0, 8. The order-10 exponents are 9, 0, 0. Each Arb center agrees on both integer grid coordinates with the independent replay. |
| Splice the 30030 sister into the 0 event | Both primary tuples are zero. Admission rejects the foreign sister; bypassing admission produces the wrong order-34 exponent 8. A separate issuance of the same value also fails the identity check. |
| Omit 60061 or substitute only M+1 | The order-34 request refuses. Sources 0 and M(M+1) both read (0,0) on the primary and the adjacent sister, yet require order-34 exponents 0 and 4. |
| Ordered targets [34, 7066, 4, 34, 10] | The star supplies winding classes modulo 17 and 3533. The mod-4 sister supplies winding mod 2 through the existing shared-factor query. At sources 0 and M·60061 only the third target changes, from 0 to 2. Removing sister 4 refuses this mixed request. |

The ordered-tray identity is proved for every signed integer with genuine sisters. Ten signed test inputs, including magnitudes above 10¹⁰⁰, additionally exercise the compiled definitions through Lean's executable entry point. The Arb interval calculation and Lean kernel audit have separate receipts.

### Replay

Apply the prerequisite order-34 integration diff and then this increment on the pinned Theory revision. Use Lean 4.27.0-rc1, the adapter manifest's Mathlib revision `3bdc7047b97538f795b725dc0713c28c0f53ed10`, Python ≥3.10, python-flint 0.8.0 and mpmath 1.3.0. With Mathlib cached, run `sh tools/verify_order34_native.sh` at the repository root. `PYTHON` can point to a virtual environment's interpreter. `ORDER34_BASE_LEAN_PATH` optionally supplies the already-built, pinned base imports. The script compiles the four previous tail modules and both new proof modules from source, imports the public theorems for a fresh named audit, reruns both numerical routes, and compares their centers and budgets.
