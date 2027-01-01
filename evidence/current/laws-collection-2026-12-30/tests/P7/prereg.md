# PREREG P7: Lane arithmetic of S6: Fibonacci entry points and Pisano periods, quadratic characters and splitting in the register's fields, group orders and primitive roots, and the arithmetic form of the lane roles (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no lanes or sisters are loaded through the contract module, so there is no cram_preflight.
Exact integers only: no floats, no random module, no Fermat inverse (no inverse is used; primitive roots are found by checking g^((p-1)/q) != 1 for each prime q | p - 1, which is an order test, not an inversion).
Helpers: S/tests/nt.py (primes_upto, jacobi, kronecker). One process. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P7.md; register records (statements read in full from workbench/t2): U04-prime-family:0031, :0138, :0144; U06-briefing-cascade:0015 to :0019;
U05-fifth2-offbyone:0025 to :0028, :0041; U02-register-V-VII:0006; core-laws-01:0011, :0012; and the results of this package's P2, P3 and P4 (tests/P2/result.json, P3/result.json, P4/result.json, all present).
**Not available in this session**: the skill text SKILL_prime_family_spacetime.md (the Fibonacci-entry table, the tiers and the 'stability / analyzability' sentence are known here through the brief's quotation); its
anchor re-read is P7.6 (BLOCKED). Lane roles ("2 and 5 parking, 7 bridge, 11 shadow, 13 boundary, lane 1 time") are the owner's labels: recorded as STATED, never computed.

## 1. Definitions
- F(0) = 0, F(1) = 1, F(n + 1) = F(n) + F(n - 1), exact big integers. alpha(p) = the least k >= 1 with p | F(k); Pisano pi(m) = the period of F mod m (the least k >= 1 with F(k) = 0 and F(k + 1) = 1 mod m).
- "Prime entry": F(alpha(p)) = p; otherwise "composite entry".
- Splitting of p in a quadratic field of fundamental discriminant D: Kronecker (D/p) = +1 split, -1 inert, 0 ramified. Fields: Q(sqrt 5) D = 5; Q(sqrt 10) D = 40; Q(sqrt 7) D = 28; Q(i) D = -4; Q(sqrt -3) D = -3.

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P7.1 Fibonacci entry and Pisano periods (brief P7.1; rids U04-prime-family:0138)
- **P7.1a** alpha(p) for p in S6: 3, 4, 5, 8, 10, 7, with F(alpha) = 2, 3, 5, 21 = 3 * 7, 55 = 5 * 11, 13; prime entry for 2, 3, 5, 13 and composite entry for 7 and 11 (the skill's table as the brief quotes it). Gate. Predicted PASS.
- **P7.1b** Pisano periods of the lanes: pi(2..13) = 3, 8, 20, 16, 10, 28, and pi(30,030) = 1,680 = lcm of the six (U04-prime-family:0138), computed both directly (iterating mod 30,030) and as the lcm. Gate. Predicted PASS.
- **P7.1c** Fibonacci numbers that are primes <= 100: {2, 3, 5, 13, 89}; 7 and 11 are not Fibonacci numbers. Gate. Predicted PASS. Printed: alpha(p), pi(p) and the factorization of F(alpha(p)) for every prime p <= 100.
- **P7.1d** alpha(p) divides p - (5/p) for every prime p <= 1,000 with p != 5 (Lagrange; MENTIONED, checked here), alpha(5) = 5; and pi(p) divides p - 1 when (5/p) = 1, 2(p + 1) when (5/p) = -1 (p != 2, 5). Gate. Predicted PASS.

### P7.2 Quadratic characters (brief P7.2; rids core-laws-01:0011, U02-register-V-VII:0006)
- **P7.2a** Kronecker (D/p) for p in S6 and D in {-1, 2, 3, 5, 6, 7, 10, 11, 13, -3, -4}, with p mod 4, 8, 12, 24: table printed. Gate (a spot check computed by hand): (5/p) = -1, -1, 0, -1, +1, -1 and (-3/p) = -1, 0, -1, +1, -1, +1 in lane order. Predicted PASS.
- **P7.2b** Splitting in the five fields, lane by lane, predicted (by hand, from the residues): Q(sqrt 5): inert, inert, ramified, inert, split, inert; Q(sqrt 10): ramified, split, ramified, inert, inert, split; Q(sqrt 7): ramified, split, inert, ramified, inert, inert;
  Q(i): ramified, inert, split, inert, inert, split; Q(sqrt -3): inert, ramified, inert, split, inert, split. Gate: all 30 entries. Predicted PASS.
- **P7.2c** The ramified lanes of the three presence fields (discriminants 5, 40, 28) are {5}, {2, 5}, {2, 7}: all dark lanes; 11 and 13 are unramified in all five fields. Gate. Predicted PASS.
  Recorded (core-laws-01:0011 "presence = l inert in Q(sqrt d)"): at the lanes, which of A, B, G each lane would carry by that reading (inert = present).

### P7.3 Groups and primitive roots (brief P7.3)
- **P7.3a** Lane table: group order p - 1 = 1, 2, 4, 6, 10, 12; factorizations 1, 2, 2^2, 2 * 3, 2 * 5, 2^2 * 3; the lanes dividing p - 1: {}, {2}, {2}, {2, 3}, {2, 5}, {2, 3}; smallest primitive root 1, 2, 2, 3, 2, 2. Gate. Predicted PASS.
- **P7.3b** phi(30,030) = 5,760 = 2^7 * 3^2 * 5, and the exponent of (Z/30,030)^* is lcm(1, 2, 4, 6, 10, 12) = 60 (so no element of order above 60, and some of order 60; checked by computing the order of every unit). Gate. Predicted PASS.
- **P7.3c** Roles recorded as STATED (no gate, no computation): 2 and 5 parking, 3 fabric and transport, 7 bridge, 11 shadow, 13 boundary, lane 1 time; tiers fabric {2, 3}, measurement {5, 7, 11}, boundary {13}.
  The node passes when the table is printed with every role marked STATED.

### P7.4 Arithmetic forms of the roles, by cross-reference (brief P7.4)
- **P7.4a** "13 provides capacity not structure": 13 is outside {5, 7, 11} (P2.2b PASS) and is the first prime with dim S_{p-1} > 0 (P3.3d PASS). Gate: both criteria read PASS in their result.json. Predicted PASS.
- **P7.4b** "11 shadow": 11 is the lane outside VSC(12) (P3.2a PASS) and 2,730 * 11 = M. Gate: P3.2a reads PASS. Predicted PASS.
- **P7.4c** "7 bridge": the brief writes "7 is the only lane that is both Ramanujan (5, 7, 11) and in the transport core". Computed here: {5, 7, 11} meet {3, 7, 11, 13} in {7, 11}, so as written it is two lanes, not one (F1).
  The exact form that singles out 7: {5, 7, 11} meet {3, 7, 11, 13} meet VSC(12) = {7} (11 is excluded from VSC(12)). Gate: the two intersections are {7, 11} and {7}, and (7, 11) is the cousin pair with both members in {5, 7, 11} (P4.4b PASS). Predicted PASS.

### P7.6 Source anchors
- **P7.6a** The skill's Fibonacci table and tier sentences re-read in the skill text. BLOCKED(the skill text is not present in this session).

## 3. Frictions known before the run
F1. P7.4c: "7 is the only lane both Ramanujan and transport" names two lanes as written ({7, 11}); the form with VSC(12) names 7 alone. Carried as a correction of the brief's wording.
F2. The 'stability is a prime phenomenon (F(4) = 3 gives rho = 3); analyzability is a composite phenomenon' sentence has no arithmetic form stated here; recorded as STATED.
