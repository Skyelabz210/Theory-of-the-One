# The do-not list against the gates as set: where each tool breaks the machine, and which gates composites meet (30 December 2026)

Exact integers only. Atoms are the Safe Basis primes {2, 3, 5, 7, 11, 13}, each in its own lane, M = 30,030. The atoms are the control row.
Every tool on the list was used only as the object under test, put into one declared slot of the contract module (AGENTS.md, sha256 8d52b69b...cf1ea) by a text patch; the machine's own path used none of them.
Sisters in every run: the schedule 260, 365, 584, 819, 242, 1332 and the corrected lift's seats 5 x 30029 and 13 x 30031 (cone-lift report sections 24 and 29), never trays 36, 37, 73.
Two runs, each preregistered before it ran: run1 (tools and composites, 62 of 64 predictions met) and run2 (Ramanujan's partition statements, 41 of 42 met). Exact output in run1/out.txt and run2/out.txt.
Built on, not repeated: laws collection N1 (atom removal), N2 (prime powers as compute modulus and as sister), N3 (203 repackings, the schedule), N4 and N4b (the four controls), N5 (locks); walkthrough 01_prime_powers.
Readings marked [reading] are Claude's.

## 1. The table

Gates as set. A: 30,030 distinct addresses. B: coverage. C: genuine states admitted. D to G: the four controls T05, T08b, O8, T03f. H: single-tray fault of the primary refused. I: transduction exact. J: boundary read exact. K: sheet 2,730 x 11.
L: inverse right on every unit and refusing non-units. M: every nonzero reading has an inverse in its tray (field). N: every reading can be undone on what is left of it (u v u = u has a solution). O: no register write that is not the source's reading (A2). Q: single-lane healing with 17, 19 (distance 3). R: flank read with the inverse by inspection.

| Row | A | B | C | D-G | H | I, J, K | L | M | N | O | Q | R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Atoms (control) | 30,030 | pass | 0 of 60,060 refused | pass | 0 of 350 admitted | exact | pass (Euclid refuses 0 on 6 of 6) | pass | pass | pass | distance 3 | 512 of 512 seats |
| 202 composite packings as primary trays | 30,030 each | pass counted by atoms (203 of 203); by whole trays 26 of 203 | 0 refused | 203 of 203 pass | 0 of 368,550 admitted | 0 wrong | pass with Euclid | **break**: only the atoms pass (1 of 203) | pass on all 63 divisors of M | pass | 6 of 203 keep distance 3 with 17, 19; 202 with the two flanks; 203 with schedule and seats | pass |
| Composite trays as sisters (schedule) | | pass | | pass (N3, N4, N5) | | exact | | | | | | |
| Composite divisors d as flank seats d x (cM ± 1), c = 1, 2, 8, 27 | | 729 of 4,096 seat pairs alone; seats 5, 13 alone refused, missing 2, 3, 7, 11 | | pass (165 and 182 alone; 30,030 and 30,030; 5 and 13 with schedule) | | | | | | | | inverse -e c d by inspection, 512 of 512 |
| Prime power p² in a primary lane, shell 30,030 kept | 30,030 | pass | **break**: refused at X = -1 and X = 30,030; admitted only when K = 0 mod p | not reached | | | | **break** | **break**: p - 1 readings | | | |
| Prime power, shell rebuilt on pM | | 25, 49, 169 refused naming the square; **4 and 121 refused by the lane-2 and lane-11 hooks** | 9: pass | 9: pass | | | | **break** | **break** (9: readings 3, 6) | | own range pM: 4, 9 keep 3; 25 to 169 drop to 2 | |
| Prime power as sister (N2) | | pass, depth p, guards lane p only | pass | pass | | exact | | | | | | |
| Prime power p² as flank seat | | | | pass (25 and 169 with schedule) | | exact | | | | | | **cost**: by inspection right on 0 of 48; Euclid needed |
| Fermat x^(m-2) in the inverse slot | | | | **caught by the contract's own oracle** (transduction to 37 at X = -15,000) | | **break**: reads through 584, 1332 and seat 13 x 30031 wrong on 193, 190, 195 of 199 | atoms: right on units, **0 answered instead of refused** (lane 2 returns 1); composites: 0 of 57 right | | | | | bare star: right at c = 1 on both signs, wrong at c = 2 (60,061) |
| Mixed radix digits held as lane state | one-to-one label | | **break**: refused at X = 1 | | | | | | | **break**: 388,954 of 450,450 writes | | |
| Garner fuse as a read (target from the fused value alone) | | | | | | **break**: wrong exactly when K·M ≠ 0 mod b; first at X = 30,030 | | | | | | |
| DynCRT swap 13 → 17, 11 → 19, 2 → 23 | | rebuilt: refused naming 17, 19, 23 | shell kept: **break**, refused at X = -1 and 30,030; admitted only when K = 0 mod q | | | | | | **break** backward: up to 13 readings per state from the new lanes alone | | | |
| DynCRT grow by a lane fused from the primary | | | **break**: refused unless K = 0 mod 17 | | | | | | | | | |
| Same new lane 17 read from the source | | | 0 of 601 refused | | | | | | | | | |
| Ramanujan's ladder δ = 5^a 7^b 11^c as sister | | pass | pass | pass | | exact on every term | | | | | | |
| Ramanujan's ladder as primary lane (atom replaced) | | | **break**: 154 of 800 partition sources admitted at 25, 59 of 408 at 49, 12 of 165 at 121, 0 of 58 at 343 | | | | | | | | | |
| Ramanujan's ladder as flank seat δ x (M ± 1) | | | | pass | | exact | | | | | | squarefree δ (5, 7, 11, 35, 385): by inspection; 25, 49, 121, 343: Euclid |

Blank cells: the gate does not apply to the row, or it was already settled in the record named in the row.

## 2. Each break: the smallest case, why, and what still works up to it

**Prime power in a primary lane (shell kept).** Smallest: lane 2 → 4, source X = -1. The shell reads 30,029; lane 4 holds 3; the shell says 1. The source X = 30,030: lane 4 holds 2, the shell says 0. Why: the primary checks each lane against the shell, and the shell holds p once, so p² sees the winding: lane p² = shell + (K·M mod p²), zero exactly when K = 0 mod p. So (p - 1)/p of windings are refused. What still works: every source with K = 0 mod p (the first lap, 30,030 of 30,030); the sister lock mod gcd(M, p²) = p agrees at every source. [reading] As a sister the same modulus is fine (N2), because there it is read, not checked against the shell.

**Prime power, shell rebuilt.** Coverage refuses 25, 49, 169 by name. 4 and 121 are refused by the hooks on lanes 2 and 11 by name: the branch the laws collection (N4.4b) recorded as never reached fires exactly when lane 2 or lane 11 is replaced by its square. 9 is accepted and all four controls pass. The break for 9 sits in the tray itself: readings 3 and 6 cannot be undone on what is left (3·v·3 is 0 or 0 mod 9 for every v, never 3), and repeating multiplication by 3 loses twice (9 readings, then 3, then 1). On the squarefree trays a repeated multiplier loses once and never again: 399 of 399 trays m = 2..400 follow "at most one loss iff squarefree".

**Fermat in the inverse slot.** Smallest: tray 6, x = 5: 5⁴ mod 6 = 1, the inverse is 5. On the atoms it is right on every unit, and for 0 it hands back 1 (lane 2) or 0 (lanes 3 to 13) without refusing; extended Euclid refuses 0 on all six. On m = 2..1,200 it is right on every unit exactly for the primes and for 561 and 1,105. In general x^(m-2) is the inverse on every unit exactly when x^(m-1) = 1 on every unit, that is when m is prime or a Carmichael number (Korselt's criterion); the next one is 1,729 = 7 x 13 x 19, checked right on all its units. In the machine's read it is wrong through the sisters whose reduced modulus is not prime: 584 (292), 1332 (222), seat 13 x 30031 (30,031 = 59 x 509). The contract's own oracle stops it (transduction to 37 disagrees at X = -15,000). On the bare star at c = 1 it hides: the inverse is +1 or -1 and any odd power returns it; at c = 2 it is wrong on 60,061. So the corrected seating 13 x 30031 shows at c = 1 what the bare lift hides. Kind: brings primality back (works only where the reduced modulus is prime or a Carmichael number), and on composite trays breaks the read silently in the lane, loudly at the oracle.

**Mixed radix digits as state.** Smallest: X = 1. Lanes read (1, 1, 1, 1, 1, 1), digits are (1, 0, 0, 0, 0, 0). Only 22 of 30,030 sources have digits equal to their lane readings. 1 + 1 digit by digit gives (0, 0, 0, 0, 0, 0); 2 has digits (0, 1, 0, 0, 0, 0). Over all 901,800,900 ordered pairs, digit-by-digit addition is right on 84,324,240 and multiplication on 308,846. Building the digits writes 450,450 registers over the lap, 388,954 of them not the source's reading. One wrong lane changes digits [0, 360,360, 300,300, 180,180, 120,120, 60,060, 30,030] times by count 0..6, total 2,462,460 over 1,051,050 faults; a lane reading changes by 1. What still works: the digits are a one-to-one label and read once at the boundary they give X right on 30,030 of 30,030.

**Garner fuse as a read.** Smallest: X = 30,030, target 17: the fused value gives 0, the source reads 8; X = -1 gives 7 against 16. Wrong exactly when K·M ≠ 0 mod b, on every sampled winding (210 of 210 classified). What still works: K = 0, and every target dividing M.

**DynCRT.** Smallest: swap 13 → 17, X = -1: lane 17 holds 16, the shell gives 30,029 mod 17 = 7. Admitted only when K = 0 mod 17. Backward: from the new lanes alone one state meets up to 13 different lane-13 readings; the swap is reversible only because sisters 260, 819 and 13 x 30031 still hold lane 13. Growing by a lane fused from the primary is refused unless K = 0 mod 17; the same lane read from the source is refused 0 of 601 times. [reading] The break is the fuse, not the added lane.

## 3. Composites: which gates they meet, and what the atoms underneath are doing

- All 203 packings pass A to K with 0 genuine states refused, 0 wrong reads and 0 of 368,550 single-tray faults admitted, through the unchanged contract. Coverage passes because it is counted by atoms: asked tray by tray (some sister's gcd holds the whole tray) only 26 of 203 pass.
- The field gate M separates them: 1 of 203. On the 30,030 tray 24,269 of 30,029 nonzero readings have no inverse; each is a reading where some atom lane reads 0. [reading] The composite's non-units are the atoms' zeros, seen together.
- Gate N (undo on what is left) holds on all 63 divisors of M: the squarefree composites keep every reading recoverable on its own support. Prime powers lose exactly p - 1 readings, the multiples of p.
- Healing: with 17 and 19, a packing keeps distance 3 only when no tray is above 17 (6 of 203: the atoms and (2,7,11,13,15), (3,5,11,13,14), (3,7,10,11,13), (5,6,7,11,13), (11,13,14,15)). Smallest loss: (6, 35, 143) confuses 0 and 1,938 on 2 units. With the two flanks in place of 17, 19 the packings heal 202 of 203 (the one fused tray 30,030 confuses 0 and 30,029); with the schedule and both seats, 203 of 203 over the whole common range M(M - 1).
- Field layer: an exact transform on a tray needs every w^i - 1 to be a unit; its longest length is gcd of (p - 1) over the atoms inside, 49 of 49 divisors up to 1,001 (6, 10, 14, 22, 26: length 1; 65: 4; 91: 6). The least degree of a polynomial equal to the inverse on the units is set by the largest atom inside (6 → 1, 10 → 3, 15 → 3, brute force; 35 → 5, 143 → 11, 30,030 → 11 by the lane law).
- Maps on tray 6 that keep lanes 2 and 3 separate: 108 of 46,656; every polynomial map of degree up to 2 is among them; x → x // 2 is not.

## 4. Ramanujan's partition statements as rows (his 1919 and 1920 texts, read in full)

- His proof of (1) and (2) turns on (2μ+1)² + 2(ν+1)² = 0 (mod 5) and (2μ+1)² + (2ν+1)² = 0 (mod 7) forcing both terms to vanish. Per tray: the first form vanishes only at zero on lanes 5, 7 and 13; the second on 3, 7 and 11 (my prediction left 7 out of the first; -2 = 5 is not a square mod 7, my slip). On 25, 49, 121, 169 and 9 the solutions are exactly the pairs of multiples of p: every nonzero solution is a reading that powers to 0. On squarefree composites the solution count is the product of the lane counts (35: 9 = 3 x 3). [reading] His step uses the atom as a field; on a prime power it holds only up to the readings that power to 0.
- His conjecture, every δ on the ladder added as a sister on the intact Safe Basis: every partition source admitted, transduction exact on every term, and zero on every term for 5 to 625, 7, 49, 11 to 1,331, 35, 385. At 343: 32 of 58; 2,401: 0 of 8; 1,715: 6 of 12. 13 divides p(13n + 6) for 21 of 200 n below 2,600 (the source's count).
- Why 7 drops at the third power, read through the sister: on all 58 terms lane 7 reads 0 and the reading mod 49 is 0. The fifth operator gives X mod 343 = (r mod 343 + 189 q) mod 343 with q = K mod 49 and 189 = M mod 343 = 27 x 7. The 26 failing readings are 245, 294, 196: nonzero multiples of 49, readings that power to 0 in tray 343. The least 7-adic valuation on 7^b is 1, 2, 2, 3, 3 for b = 1..5, the record's floor(b/2) + 1; on 5^b it is b (to 5⁵), on 11^b it is b (to 11³). His record's two-depth relation p(343m + 243)/49 = 5 p(7m + 5)/7 (mod 7) holds on 58 of 58. At lane 5 the next digit p(125m + 99)/125 mod 5 is forced to 0 only when m = 4 mod 5 (that is the 625 rung); at lane 7 the digit p(49m + 47)/49 mod 7 takes all seven values in every class of m. [reading] The 7 shift lives in the winding class q, not in the lane; this matches his record's reading of the shifted coefficient as a piece of the fifth operator, and is not a slip.
- As primary lanes the same moduli break admission whatever the congruence does: 154 of 800 sources admitted at 25, 59 of 408 at 49, 12 of 165 at 121, 0 of 58 at 343 (admitted exactly when K·M = 0 mod δ).
- As flank seats δ x 30029 and δ x 30031 the four controls pass and the read is exact on every term; the inverse by inspection holds for 5, 7, 11, 35, 385 and not for 25, 49, 121, 343.
- Lanes 2, 3, 13 (and 17, 19, 23): no class of n where p(n) is always 0 for n < 20,000; zero rates near 1/q (lane 2: 504 and 506 per mille; lane 3: 332, 344, 325; lane 13: 60 to 115). On the three congruence progressions every residue of 2, 3 and 13 appears (5n + 4: lane 2 reads 0 on 2,099 and 1 on 1,901). Moduli m up to 60 with a class m | p(mn + c) for every n < 12,000: exactly 5, 7, 11, 25, 35, 49, 55, as his 1920 note says. [reading] Lanes 2, 3 and 13 keep reading partitions independently of the 5, 7, 11 congruences; they carry no congruence and lose nothing.

## 5. What breaks, what only costs, what brings primality back

- Breaks the system: a prime power in a primary lane (admission, from the first winding); DynCRT swap or a fused new lane (admission, and reversibility from the new lanes alone); mixed radix digits as state (admission at X = 1, the ring law, lane independence); a Garner fuse used as a read (wrong from the first winding); Fermat inside the read on a composite sister or seat (wrong reads, stopped by the contract's own oracle).
- Costs only: a prime power as sister or seat (depth p, one lane guarded, the inverse no longer by inspection); composite packings (healing with 17, 19 lost on 197 of 203, regained by the flanks or the seats; transform length and inverse degree follow the atoms).
- Brings primality back: Fermat (right on every unit only when m is prime or a Carmichael number: 561 and 1,105 below 1,200, then 1,729); the field gate (only the atoms); Ramanujan's proof step (only where the lane is a field and the form has no nonzero zero).

## 6. What each result opens, as tests

| Node | Claim | Test | Gate | Status |
|---|---|---|---|---|
| D1 | The lane-2 and lane-11 hooks are the gates that catch 4 and 121 as atoms | Replace each atom by every multiple k p (k = 2..30) in a rebuilt shell and record which gate refuses first | Each refusal names a gate as set | PENDING |
| D2 | Tray 9 passes admission and the four controls when the shell is rebuilt; the break is the two losses under repetition | Run multiplication by 3 twice through the contract on shell 3M and read the sheet, the healing and transduction to 27 | Report where the second loss first shows | PENDING |
| D3 | The contract's oracle stops Fermat through 1332 at target 37; a per-sister oracle would name 584, 1332 and seat 13 x 30031 directly | Per-sister oracle in a copy of run_controls | Each wrong sister named | PENDING |
| D4 | The 7 shortfall is a reading that powers to 0, carried in q = K mod 49 | p(n) mod 7^7 by the recurrence to n = 10^6; least valuation on 7^b for b = 6, 7 and the two-depth relation one rung higher | floor(b/2) + 1 at b = 6, 7; relation exact | PENDING |
| D5 | 13 has the first form's zero-only property and still no congruence | Ramanujan's own route at 13: the coefficient of x^{13n} in the product his section 2 uses, with the exponents for 13 | A residue table of the coefficients | PENDING |
| D6 | Lanes 2, 3, 13 read partitions independently of the 5, 7, 11 progressions | Exact joint counts (p mod 2, p mod 13) on each progression against the product of marginals, as exact fractions | Recorded | PENDING |
| D7 | Healing of the fused tray 30,030 is restored by one seat | Add one seat d x (M ± 1) to (30030,) with the flanks and find the least d giving distance 3 | Distance 3 | PENDING |

## 7. Files

run1/ (prereg.md, prereg.sha256, run.py, out.txt, result.json, contract_AGENTS.md); run2/ (the same, Ramanujan rows). The first pass (do_not_gates.py, do_not_out.txt) and ramanujan/ (ramanujan_ladder.py and its output) agree with these runs where they overlap.
After the automated review of PR 43: run1 R12 now builds the p² seat p²(cM ± 1) explicitly and tests the by-inspection value against its reduced modulus p(cM ± 1) (the count is unchanged, 0 of 48), and the one-sided count is measured (the 30031 lock mod gcd(M, 30031) = 1, 0 of 70,000 refused) instead of written; run1 was rerun and its output is identical apart from the script's hash. Run1 attempt 1 stopped at R2 on a string-quoting bug in build(); the prereg was not changed; logged in run1/prereg.sha256. Nothing is pushed: the branch waits on the owner's yes.
