# Dresden carrier readout for exact pressure denominator tags

Source: [DresdenLifts.lean at fde33876](https://github.com/Skyelabz210/Theory-of-the-One/blob/fde33876dc4745feb50ba7da43c93b8765ea84a1/formal/universal/DresdenLifts.lean). The four cases are four outputs of one UniversalLift decoder with a stride of 65 and observation modulus 20. The proof checks the four transcribed pairs as fixture inputs. It does not prove the provenance of the signs or a historical fluid connection. This transfer is a new classical specialization and BigInt replay (run `node replay.cjs`), not a new Lean kernel check.

## Same operator, different frame

For authentic same-source x=r+Mk and source reading s=x mod A, take g=gcd(M,A). Then gap=(s−r) mod A is divisible by g, and gap/g≡(M/g)·k mod (A/g). The two-reading decoder rejects an off-stride gap, otherwise multiplies by the inverse of M/g mod A/g. Division by g is exact. It returns only k mod (A/g), and compatible observations alone do not establish provenance. This is the same normalized phase subtraction used for the Dresden 0, 5, 10, 15 gaps.

With M=30030, use A=24 for the four-class reader (g=6; gaps 0, 6, 12, 18); use A=18 for the three-class reader (g=6); their overlap is respected by the A=72 register. In all three cases M≡6 mod A, so there is no inverse multiply in the readout. A=72 observes k mod 12. With retained tag b=x mod 6=r mod 6, the Euclidean quotient component (x−b)/6 has class ((r−b)/6+k) mod 12. This is an exact split, not a rounded representation of x/6: the fraction b/6 remains in the state. A shift by 12*M aliases, and off-stride inputs are refused. If the consumer already has the authentic raw x mod 72, it can compute the same small quotient class directly; this is not a new information source.

## Apply it to what the rounded pressure test lost

Use the original nonlinear two-step pressure fixture and its [degree-tagged unaltered mock theta packet](../mock-theta-lift/README.md). Its degree-2 denominator tag is 12·60003·59997·60000, with exponents 7 at prime 2 and 5 at prime 3. Decode the same signed cleared numerator modulo 2^7 and 3^5 using fixed, honestly generated packet observations. Under the M frame these are shared-factor sisters with normalizing inverse constants 23 mod 64 and 50 mod 81. Recover each pressure *valuation* from the small reading, without reconstructing the full numerator or dividing by a nonunit. For residue zero modulo p^e the conclusion is only that all e denominator powers can cancel; otherwise the exact valuation below e is visible. A numerator factor p^t can be removed exactly by dividing its compatible residue and lowering the modulus by p^t; keep the uncancelled denominator powers in the tag.

For (three density deviations; three momentum coordinates), the remaining denominator powers are:
- Prime 2: (5,5,4; 5,5,1).
- Prime 3: (3,3,3; 2,3,3).

Every coordinate still needs both fractional factors. Removing these tags, or pretending the nonunit divisions yield integers, repeats the original representation error. This test substitutes the carrier architecture for a specific observation in the no-rounding pipeline; it does not claim to evolve the whole fluid from these two observers. When downstream consumers only need cancellation or a quotient class, keep the true tagged data and send just that readout. Compare cost with direct sister-only readout and full boundary reconstruction on longer trajectories.
