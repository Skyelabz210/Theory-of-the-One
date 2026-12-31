# PREREG P8: Order 34 and the outer primes 17, 19, 23 (and 31, 37, 61, 71, 73): where they sit against S6; the Dresden sister 11,960 = 2^3 * 5 * 13 * 23 and the Dresden configuration; readability of the 426 fifth-operator targets (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **CRAM run with offline exact-integer parts**. P8.2 and P8.3 load the contract module (the repository's AGENTS.md at 4f1ea619, unchanged, read only) through
S/tests/cram_preflight.py, which prints the setup (primary, each sister with its d and guarded lanes, extension lanes, declared coprime registers, R, starting offsets, the reads this script runs) and runs the four mandatory
controls (T05, T08b, O8, T03f) before any reading; a failed control stops the run. Readings and transductions go only through State.ingest and State.transduce; no K is stored; no Garner, no mixed radix, no Fermat inverse
(the contract's own inverses are pow(m, -1, a)). P8.1 is offline arithmetic. Exact integers only, no floats. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P8.md; the corrected instance contract (skill text, 22 Dec 2026) and the contract module AGENTS.md (Config, covering, readable, sister_for, State.transduce, K_overlap,
run_controls read in full); tools/replay_contract_controls.py (the Dresden configuration: sisters 260, 365, 584, 819, 242, 11960, 36, 530; carried registers 23 and 37; extension lanes 17 and 19); the register records
(statements read in full from workbench/t2): U02-register-V-VII:0046; U03-fifth-operator:0131, :0141, :0142, :0169; U04-prime-family:0136; U05-fifth2-offbyone:0037, :0047, :0075, :0183, :0279, :0281, :0284; docs-reviews-01:0446, :0448;
and this package's N8 result (N8.2a: the order-34 boundary triple, PASS). The repository docs order34-native-transduction.md and its siblings exist at 4f1ea619 and were not re-read for this test beyond the records above.
**Not available in this session**: the uploads Arbitrary_Moduli_in_CRAM (832ec8eb), Prime_family_forced and the skill text; their anchor re-read is P8.6 (BLOCKED).

Contract wording used: the coprime primes 23 and 37 that the Dresden domain needs are declared as sisters with d = gcd(M, A) = 1 (the corrected contract: "declared explicitly"; AGENTS.md Config takes them in its sister list, and
its defect check covers d = 1 sisters). The extension lanes 17 and 19 ride on S6. Nothing is carried in State; every K is derived at the read.

## 1. Definitions
- Bright: p | some star number 6n(n - 1) + 1, equivalently p = +-1 mod 12 for p >= 5 (P5.2a checked the equivalence to 5,000); 2 and 3 dark.
- For a modulus a: d = gcd(M, a), reduced modulus a / d. For a target b: h_b = b / gcd(M, b); b is readable iff one reading's reduced modulus is divisible by h_b (AGENTS.md covering; no joining of two K classes).
- Targets T426 = 1..420 and 484, 1955, 2920, 11960, 37960, 60061 (U03-fifth-operator:0131).

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P8.1 The outer primes against S6 (brief P8.1; offline)
- **P8.1a** Table for 17, 19, 23, 31, 37, 61, 71, 73: p mod 12 and bright/dark, twin/cousin/sexy neighbours among S6 and the eight, alpha(p) (rank of apparition), p - 1 and p + 1 factorizations with the S6 lanes dividing each,
  and (5/p), (10/p), (7/p). Gate (by hand): bright = {23, 37, 61, 71, 73}, dark = {17, 19, 31}; alpha = 9, 18, 24, 30, 19, 15, 70, 37; lanes dividing p - 1: 17: {2}, 19: {2, 3}, 23: {2, 11}, 31: {2, 3, 5}, 37: {2, 3}, 61: {2, 3, 5},
  71: {2, 5, 7}, 73: {2, 3}. Predicted PASS.
- **P8.1b** (17, 19) is the first twin pair above 13, and (11, 13), (17, 19) are consecutive twin pairs. None of the eight is in {5, 7, 11} (P2.2b PASS: no other prime l <= 101 has a rate-1 class). Gate: both, the second by reading P2's result.json. Predicted PASS.
- **P8.1c** U02-register-V-VII:0046: the Dresden numbers 260, 365, 584, 780, 819, 11960, 18980 factor over {2, 3, 5, 7} and {13, 23, 73}, and 13, 23, 73 are bright. Gate. Predicted PASS.

### P8.2 The Dresden sister and configuration (brief P8.2; CRAM run)
- **P8.2a** 11,960 = 2^3 * 5 * 13 * 23; d = gcd(M, 11,960) = 130 (lanes 2, 5, 13); reduced modulus 92 = 4 * 23; 23 enters only through the reduced modulus (23 does not divide 130). Also 11,960 = 46 * 260 = 920 * 13 (U04-prime-family:0136). Gate. Predicted PASS.
- **P8.2b** Preflight of the Dresden configuration: sisters (260, 365, 584, 819, 242, 11960, 36, 530, 23, 37), extension (17, 19). Gate: coverage = S6 with lanes 2 and 11 hooked, and the four controls T05, T08b, O8, T03f all ran and passed
  (preflight raises otherwise). Printed: each sister's d, lanes and reduced modulus, and R. Predicted PASS.
- **P8.2c** Readability of T426 under the Dresden configuration: the readable set printed (count among 1..420 and the six named targets). Gate (by hand from the reduced moduli 2, 73, 292, 3, 11, 92, 6, 53, 23, 37, 17, 19, 30031, 30029):
  2920, 11960 and 37960 are readable (h = 292, 92, 292); 484 (h = 22), 1955 (h = 391 = 17 * 23) and 60061 (h = 60061) are not. Predicted PASS. Also: for every readable target b, State.transduce(b) equals X mod b for the 4,096 sources
  X = 0..2,047 and 2,048 LCG values in [0, 10^12) (x_(k+1) = (6364136223846793005 x_k + 1442695040888963407) mod 2^64, x_0 = 1, X = x mod 10^12), each State built by State.ingest(cfg, X, "p8", k) and admitted; and every unreadable target is refused
  with the gate-3 message naming sister_for(b). Gate: 0 disagreements, every refusal names sister_for(b). Predicted PASS.

### P8.3 Order 34 and the targets 2p (brief P8.3; CRAM run)
- **P8.3a** gcd(30030, 34) = 2, h_34 = 17. On the five-sister schedule (260, 365, 584, 819, 242) transduce(34) is refused naming sister_for(34) = 17; with extension lane 17 declared, or with sister 34 declared, it is accepted and equals X mod 34
  on the 4,096 sources of P8.2c. Gate. Predicted PASS (this repeats, in this test's own run, the configurations N8 used).
- **P8.3b** 22 = 2 * 11 is in-basis: gcd(30030, 22) = 22, h = 1, transduce(22) = X mod 22 with no sister. Gate. Predicted PASS.
- **P8.3c** Table for b = 2p, p prime <= 50, on the five-sister schedule: h_b, readable, sister_for(b). Gate: readable exactly for p in S6 (h = 1); for the other nine primes h = p, not readable, sister_for = p. Predicted PASS.
- **P8.3d** docs-reviews-01:0448: "the universal order-34 query is recoverable exactly when 17 | H" (H the quotient resolution). Checked on configurations: five sisters (R without 17), five sisters + extension 17, five + 34, five + 60061, five + 51:
  readable(34) is True exactly when 17 | R. Gate. Predicted PASS.

### P8.6 Source anchors
- **P8.6a** Arbitrary_Moduli_in_CRAM and the skill text re-read for the outer-prime statements. BLOCKED(the uploads are not present in this session).

## 3. Frictions known before the run
F1. The corrected contract calls 23 a "declared carried/dependent register"; AGENTS.md has no separate carried slot, so 23 and 37 are declared as d = 1 sisters (as tools/replay_contract_controls.py's Dresden configuration does with its CARRIED list).
    Nothing is stored in State beyond the readings themselves.
F2. 484 (h = 22) is not readable under the Dresden configuration although 242 is a sister: 242's reduced modulus is 11, which gives K mod 11, not K mod 22. A sister at sister_for(484) = 22 * 2 * 11 = 484 reads it.
