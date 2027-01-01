# Preregistration, run 1: where each tool on the do-not list breaks the machine, and which gates composites meet

Written 2026-12-30 before run.py was run. Exact integers only. Atoms = the Safe Basis primes {2,3,5,7,11,13}, each in its own lane; M = 30030.
The atoms are the control row. Every do-not tool appears only as the object under test, in one declared slot. The machine's own path uses none of them.
Builds on, and does not repeat: laws collection N1 (atom removal), N2 (prime powers as compute modulus and as sister), N3 (203 repackings, schedule), N4/N4b (four controls), N5 (locks);
walkthrough 01_prime_powers (fibre and carry counts). First pass do_not_gates.py (coordinator session) is the starting point; its quoted counts are rechecked where a node needs them.
The readings marked [reading] below are Claude's.

## Method: one slot, one patch
The contract module (AGENTS.md, sha256 in out.txt) is loaded as written for the control. For each tool the same source is loaded with ONE declared text patch that puts the tool in its slot.
Slots: TRAYS (what the primary lanes are), INV (the inverse inside the overlapping-sister read), DIGITS (lanes hold mixed radix digits), FUSE (a target or a new lane read from the fused primary value alone).
Two builds of a changed primary: "shell kept" (only the lanes change, M = 30030 and its gates stay as set) and "shell rebuilt" (S6 itself replaced, so M, flanks and coverage are recomputed).
Sisters: SCH = 260,365,584,819,242,1332 and the corrected lift's seats 5 x 30029 and 13 x 30031.

## Gates as set (source)
A address 30,030 distinct (agenda baseline, T21). B coverage (contract gate 3). C admission of genuine states (contract gate 4, no false refusal). D T05 incompatible pair. E T08b one tray stepped alone.
F O8 foreign splice. G T03f off by one. H single-tray fault of the primary refused (T32). I transduction to a target (T06). J boundary read. K sheet 2730 x 11 (T04).
L inverse right on every unit AND refusing non-units (T05 Fermat table). M reversibility: every nonzero reading keeps fibre 1 (T33). N ring law on + and x (INV-2). O no synthetic register write (A2).
P core degree at most 2 (T11). Q single-fault healing with lanes 17, 19 (T10, d_min = 3). R both flank reads of K, inverse by inspection (T02, cone lift report 24, 29). S root orders (field layer).

## Nodes and predictions
R1 control: atoms pass A to K through the contract with SCH + seats.
R2 packings: all 203 coprime packings of the atoms, in the TRAYS slot, shell kept: every run_controls passes; genuine states refused 0; single-tray faults admitted 0; transduction and boundary read exact.
   Fail-control: packing without 13 ({6,35,11}) and the non-coprime {6,10,143} must lose addresses (2310 and 4290 distinct).
R3 coverage asked atom by atom: 203 of 203 pass. Asked tray by tray (some sister's gcd holds the whole tray): fewer; count recorded. [reading] coverage is met because the atoms are what is counted.
R4 prime power p^2 in the TRAYS slot, shell kept: genuine states refused; nearest failing sources X = -1 below zero and X = 30030 above; admitted exactly when K = 0 mod p, so (p-1)/p of windings are refused.
R5 prime power, shell rebuilt on pM: coverage refuses 25, 49, 169 by name and accepts 4, 9, 121 (they sit inside 260, 819 and 242). Where accepted, the four controls pass. The break is then node R8, not admission.
R6 DynCRT swap 13->17, 11->19, 2->23: shell kept: genuine states refused, nearest X = -1 and 30030, admitted only when K*M = 0 mod q; shell rebuilt: coverage refuses naming 17, 19, 23.
   Growing by a lane fused from the primary: 17 = (X mod M) mod 17 refused unless K = 0 mod 17. The same lane read from the source: 0 refused.
R7 mixed radix digits in the lanes: first genuine source refused is X = 1. Fuse as transduction: wrong exactly when K*M is nonzero mod b; nearest X = 30030 (17: 0 given, 8 true) and X = -1.
R8 per tray, every m = 2..400 and all 63 divisors of M above 1 (brute force where m <= 1001):
   every nonzero reading invertible iff m prime; "undo on what is left" (some v with u*v*u = u for every u) iff m squarefree; prime powers p^2 miss it at exactly p-1 readings.
   Repeating one multiplier: squarefree trays lose once and never again; p^2 loses twice (p readings, then 1). [reading] this is what separates composites from prime powers.
R9 Fermat x^(m-2): right on every unit for the 6 atoms and for 0 of the 57 composite divisors; non-units are answered, not refused, on all 6 atoms (lane 2 gives 1 as the inverse of 0, the others 0); extended Euclid refuses all.
   In m = 2..1200 the passes are the primes and the numbers 561 and 1105. In the INV slot: the schedule reads through 584 and 1332 go wrong; seat 5 x 30029 stays right (30029 is prime); seat 13 x 30031 goes wrong.
   Bare star read at c = 1: Fermat right on both signs because the inverse is +1 or -1; at c = 2, 60061 wrong. So the corrected seating shows at c = 1 what the bare lift hides.
R10 mixed radix as state: digit-by-digit addition right on 84,324,240 of 901,800,900 ordered pairs (3*6*15*28*66*169). Multiplication, writes that are not the source reading, digits changed by one wrong lane: recorded, exhaustive.
R11 minimum number of units that differ between two sources in [0,30030): atoms + 17, 19: 3. Packings keep 3 iff the two largest units multiply to at most 323 = 17*19, that is no tray above 17: 6 of 203.
   Packing + the two flanks instead of 17, 19: 3 or more on 202 of 203, the exception the single fused tray 30030. Packing + SCH + seats on the whole common range M(M-1): 203 of 203.
   Two methods: exhaustive over differences, and lcm of what remains after removing any two units.
R12 seats d x (cM + e), all 64 divisors d, c = 1,2,8,27, both signs: the inverse of M/d is -e*c*d by inspection on 512 of 512. Seats alone meet coverage on 729 of 4096 ordered pairs (their union is all six atoms).
   A foreign reading passes a seat's lock 1 time in d. Prime power seats 4,9,25,49,121,169: by-inspection value is not the inverse on the full reduced modulus, 0 of 48 right.
   Contract runs: his seats 5 and 13 with SCH pass; his seats alone refused naming 2,3,7,11; seats 165 and 182 alone pass all four controls.
   Control row, the older one-sided lift: only 30031, bare: a wrong primary value is refused by nothing in the lift itself (0 of 35 faults); both bare flanks: 35 of 35 by disagreement.
R13 length of an exact transform on tray m (w with every w^i - 1 a unit): gcd of (p-1) over the atoms of m, for all 63 divisors with m <= 1001 by brute force; p^2 keeps p-1.
R14 functions on tray 6 that keep lanes 2 and 3 separate: 108 of 46,656; every polynomial map x -> ax+b and x -> x*x + ax + b on tray 6 is among them.
R15 least degree of a polynomial equal to the inverse on the units: atoms p-2 (3,5,9,11 for 5,7,11,13); on composites the largest atom decides: 6 -> 1, 10 -> 3, 14 -> 5, 15 -> 3, 35 -> more than 2.

## Kill conditions
Any control that must fail and passes; any packing refused by a contract gate; any count differing from a prediction is reported as a miss with its cause, never adjusted.
