# N3 preregistration: Phase 3, distributed composites of broken-up primes (tri-tray, schedule, composite floor drop)

Owner's program: CRAM / Theory of the One. Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, closed (never reopened or questioned here).
Source: section 5 (Phase 3: Tests 3A, 3B, 3C) of upload 2b252e83-5th_operator_dec_30.txt (lines 366-380), with sections 1.2, 2.2, 2.3 of the same upload,
d55a71ce-5th_2.txt (section 2.2, Theorem 4, table row 484) and 8471fae9-Off_by_one.txt (section 2.2). Register rids: U03-fifth-operator:0022, 0025, 0048, 0049, 0071, 0085,
0090, 0093, 0110, 0111, 0112, 0113, 0114; U05-fifth2-offbyone:0034-0037, 0056, 0072-0074, 0084, 0182-0184.

## 0. Frame

**Run kind: CRAM run.** The script loads S6 and sisters through the corrected contract module (AGENTS.md reference, read only, never edited) and calls
`cram_preflight.preflight(...)` for every configuration it uses, BEFORE any data. Preflight prints the setup and runs the four negative controls T05, T08b, O8, T03f.
The parts that are pure arithmetic (tuple counting, the floor-drop identity, gcd lists) are labelled "arithmetic" in the output; they sit inside the same CRAM run.
Exact integers only: no floats, no `random` module (a 64-bit integer LCG, seed 20261230, where pseudo-random numbers are needed), no Fermat inverses (the only inverse used is
`pow(d, -1, b)`, extended Euclid, and only where the node says so), no stored K or epoch, no `X += step` accumulation, no Garner or mixed-radix reconstruction.
numpy int64 (venv python, `# venv`) is used only for counting sweeps over residues; every modulus is below 2**20, every address is below 2**31, and every packed counting key stays below 2**62 (largest: six moduli, about 1.5e16), so no int64 overflow is possible (the packing is a counting aid; no value is reconstructed from it).
One process. The Safe Basis is closed: every "drop a sister or carrier" below is a NEGATIVE CONTROL that shows what it guards, never a candidate basis.

**Ledger friction (stated once).** The test ids the source cites (T21, T07s, T31, T05, T06, T37 ...) refer to a ledger that is not in this repository, and the Rust sources named
(lifted_transduction.rs, rns_fhe.rs) are not in it either. Each statement is therefore tested directly, not through its ledger id.

**Configurations** (each gets a preflight before any data; contract coverage gate runs when `Config` is built):
CFG-A = sisters (260, 365, 584, 819, 242); CFG-B = CFG-A + (1332); CFG-C = CFG-A + (484); CFG-T1 = (6, 35, 143); CFG-T2 = (10, 21, 143);
CFG-X(n) = CFG-A + (sister_for(n),) for the neighbour targets that CFG-A cannot read (N3.3); CFG-Z = CFG-A + (60061).

**Oracles used (independent of the code under test).**
(O-fl) floor(X/d) by sign and magnitude: q = |X| // d, and q = -q - 1 if X < 0 and d does not divide X, else q = -q (non-negative floor division only); then q mod b by the same rule.
(O-g) own Euclid gcd and own lcm from it, compared with `math.gcd`/`math.lcm`. (O-r) the single-sister readability rule rebuilt from scratch from the sister moduli.
(O-t) brute-force sets of residue tuples. (O-s) S6-smoothness by trial division, against smoothness by gcd saturation.

**Mapping to the brief.** Brief N3.1 (Test 3A) = nodes N3.1 to N3.6; brief N3.2 (Test 3B) = N3.7 to N3.13; brief N3.3 (Test 3C) = N3.14 to N3.21.

## 1. Design-time arithmetic (exploration only; files in tests/N3/_explore, not part of the registered run)

These were computed before this preregistration while planning. The registered run must reproduce them with its own code; a difference is a bug to find, not a result.
- Neighbours of {6,35,143}: +1 gives 7, 36 = 2^2 3^2, 144 = 2^4 3^2 (primes inside {2,3,7}); -1 gives 5 (internal), 34 = 2.17, 142 = 2.71 (exterior primes 17, 71).
  Neighbours of {10,21,143}: +1 gives 11, 22, 144; -1 gives 9, 20, 142 (only 142 is exterior).
- 30,031 = 59 x 509 (not S6-smooth); 30,029 is prime; 60,061 = 2M + 1 = 17 x 3,533; 71 and 73 are twin primes; 365 = 5 x 73; 584 = 2^3 x 73.
- 203 set partitions of S6 into coprime carriers (Bell 6), 90 of them with three carriers (S(6,3)); 53 of 203 have every +1 neighbour S6-smooth; 10 of the 90 three-carrier ones do,
  both source triples among them; {6,35,143} and {10,39,77} and {2,77,195} have two exterior -1 exits each.
- Five-sister gcds: (260,365)=5, (260,584)=4, (260,819)=13, (260,242)=2, (365,584)=73, (584,242)=2, all other pairs 1. Distinct locks {2,4,5,13,73}. With 1332 = 2^2 3^2 37:
  (260,1332)=4, (584,1332)=4, (819,1332)=9, (242,1332)=2, (365,1332)=1; distinct locks {2,4,5,9,13,73}.
- Reduced moduli a/gcd(M,a): 2, 73, 292, 3, 11 (1332 gives 222). R(five) = lcm = 9,636 = 4.3.11.73; M.R = 289,369,080; R(six) = 356,532; M.R(six) = 10,706,655,960.
  The contract's `cfg.R` also folds in the star readings 30,031 and 30,029, so for CFG-A it is 8,689,753,462,764 = 9,636 x 30,031 x 30,029 (not the document's 9,636).
- Isolating shifts (one reading moved by a constant so that exactly one pairwise lock breaks and every sister-versus-shell lock holds): CFG-A: 584 by 146 (mod 4 with 260), 584 by 4 (mod 73 with 365),
  260 by 130, 365 by 5; CFG-B: 584 by 4, 365 by 5 (mod 73), 1332 by 12, 819 by 273 (mod 9). Locks mod 2, 5, 13 are implied by the sister-versus-shell locks; mod 4, 9, 73 are independent of them.
- Readability (single-sister rule): under CFG-A targets 77, 143, 242, 260, 365 are readable and 484 (h = 22, `sister_for(484)` = 484) is not. 39 ordered divisor pairs (d,b) with d.b in {77,143,242,484,260,365},
  11 of them with gcd(d,b) > 1. Extension family b in T, d in [1,40]: 240 pairs, 83 readable under CFG-A, 92 with gcd > 1, 10 both; 76 distinct readable products; the pooled rule (h divides 9,636) would admit 120.
- Per-target joint periods lcm(M, covering sister): 77 and 143 30,030; 260 60,060; 242 330,330; 365 2,192,190; 484 with a declared sister 484 660,660.
- Counting facts: 40 x 40 ordered pairs, 979 coprime, 621 not; the identity window has 6.820^2 = 4,034,400 triples.

## 2. Nodes

Each node reports PASS, FAIL, BLOCKED(reason) or NOT_RUN(reason) for its own claim only. A FAIL names what holds, what is not observed in the window, and the next test; it is never a refutation of the program or of S6.
Mutants and negative controls listed under a node must be SHOWN failing (or, for a missing-guard control, SHOWN admitted); a node whose mutant does not fail is a FAIL of the test itself.

### 3A. Tri-tray (brief N3.1)

**N3.1 Lossless coprime repacking (arithmetic).** Claim: over x in [0,30030) the carrier tuples (x mod c) for c in {6,35,143} and for c in {10,21,143} are 30,030 distinct (0 collisions) and hit
every cell of Z_6 x Z_35 x Z_143 (resp. Z_10 x Z_21 x Z_143); the six-lane tuple (x mod p, p in S6) is a function of the carrier tuple and the pairing is a bijection (30,030 of 30,030).
Mutants (must give fewer): {4,6,10} (brief; expected exactly lcm = 60, so 29,970 collisions), {6,10,143} (expected lcm = 4,290), {6,35,13} (expected lcm = 2,730). Each mutant count is compared with its lcm.
Oracle: brute-force set (O-t) against lcm built from (O-g). Gate PASS: both coprime triples 30,030 distinct and bijective, every mutant count equals its lcm and is below 30,030. FAIL: any other count (reported).
Recorded: collision counts; which lanes of S6 the mutant {4,6,10} covers (expected 2,3,5; lanes 7,11,13 unguarded).

**N3.2 Meaning of "+1 internal closure vs -1 exterior exits" (arithmetic, STATED meaning).** Meaning established from the sources (uploads 2b252e83 lines 78-87, d55a71ce section 2.2, 8471fae9 section 2.2; rids 0022, 0182, 0183, 0036, 0037):
the +/-1 refers to each tray separately: tray c goes to c+1 and c-1. Claim: for {6,35,143} the +1 neighbours are 7, 36, 144 with prime supports inside {2,3,7} (closure), the -1 neighbours are 5, 34, 142 with 5 internal and
34 = 2.17, 142 = 2.71 exterior (primes 17, 71 outside S6); for {10,21,143}: +1 gives 11, 22, 144 (closed), -1 gives 9, 20, 142 (only 142 exterior).
Companions: 71 and 73 both prime and twin; 60,061 = 2M+1 = 17.3,533 with both factors prime; 365 = 5.73; 584 = 2^3.73.
Friction recorded: the sentence "the -1 side opens exterior gateways" overgeneralizes: 6-1 = 5 is internal (the source says so in the same paragraph).
Mutant: the tri-tray {26,33,35} (a valid coprime repacking) must be reported NOT closed (its +1 neighbour 34 = 2.17). Oracle: trial-division factoring against gcd-saturation smoothness (O-s) on every n in [1,100000], counts printed.
Gate PASS: every listed factorization and support equals the computed one, the closure predicate is true for both source triples and false for the mutant, the two smoothness methods agree. FAIL otherwise.

**N3.3 The +/-1 neighbours read through the contract (COMPUTED extension of the meaning).** For the ten neighbour targets n in {5,7,9,11,20,22,34,36,142,144}: h = n/gcd(M,n), `sister_for(n)`, `cfg.readable(n)` under CFG-A against the
independent rule (O-r); a target that CFG-A cannot read is read under CFG-X(n) (which must pass preflight); `State.transduce(n)` against X mod n over the FULL joint period lcm(M, covering sister), signed window [-P//2, P-P//2),
every state ingested as a written x (exhaustive; periods 30,030 to 2,132,130). The prime support of the sister each target needs: expected S6-smooth for every +1 neighbour (36 and 144 need sisters 36 and 144), exterior for the -1 exits (34 needs a sister divisible by 17, 142 by 71).
Source example: the exterior anchor A = 60,061 (CFG-Z) makes 34 readable (h = 17 divides 60,061); `transduce(34)` and the lazy star K (`K_star(A, 2, 1)` against floor(x/M) mod 60,061) are checked on a stated shard: dense window [-100000,100000), stride window 10,007.i for i in [-30000,30000), and x = s.(10^j + 12,345) for j in {9,12,...,57}, s = +/-1; covered share of the 1,803,631,830 joint period printed.
Controls: under CFG-A `transduce(n)` must be REFUSED at gate 3 readability naming `sister_for` for every neighbour CFG-A cannot read (design-time: 34, 36, 142, 144); the omit-winding mutant (X mod n taken as the shell reading g mod n) must fail on a counted set for every neighbour with h > 1 (and be invisible for h = 1, shown).
Gate PASS: readability equals (O-r) everywhere, 0 mismatches over every full period and the shard, refusals shown, omit-winding mutant fails with the counted sets. Recorded: the table of n, h, sister_for, covering sister, period, mismatches.

**N3.4 HYPOTHESIS reading B (the brief's alternative): "tray product +1 = 30,031 closes inside S6, tray product -1 = 30,029 leaves" (arithmetic).** The sources do not mean this (N3.2); the brief asked for it as a HYPOTHESIS test because the sentence is not self-explanatory.
Claim under test: 30,031 is S6-smooth AND 30,029 has an exterior prime. Computed with (O-s). Gate PASS: both halves hold. FAIL: the first half fails (design-time expectation: 30,031 = 59.509 is exterior, 30,029 is prime).
A FAIL is the status of this hypothesis only; what holds is that product-1 = 30,029 is exterior; what is not observed is any +1 closure of the product. The contract itself places both products outside S6 on purpose (A_ADJ = 30,031, A_LOW = 30,029 are star readings, declared like any exterior sister).

**N3.5 All coprime repackings (arithmetic, COMPUTED context).** Enumerate every set partition of S6 (restricted-growth generation) and count it a second way (Bell triangle; Stirling recurrence for the three-block count): expected 203 and 90. For each partition (carriers = block products) the tuple map on [0,30030) is injective (0 collisions in all 203).
Negative control per partition: delete prime 13 from its carrier (a carrier equal to 13 disappears): the distinct count must be exactly 30030/13 = 2,310 in all 203 (shows what lane 13 guards).
Recorded, not predicted by the gate: how many partitions have every +1 neighbour S6-smooth (design-time 53 of 203; three-carrier 10 of 90), the exterior primes met on the -1 side, and whether {6,35,143} and {10,21,143} are among the closed three-carrier ones.
Gate PASS: both counting methods agree on 203 and 90, 203 of 203 lossless, 203 of 203 mutants give 2,310, both source triples are +1-closed. FAIL: first violation reported.

**N3.6 Tri-trays as declared carriers inside the contract (CRAM).** CFG-T1 and CFG-T2 build (coverage gate: union of primes of gcd(M,a) = S6, lanes 2 and 11 hooked; every reduced modulus is 1, so the only winding carried is by the star readings, R expected 901,800,899).
Window: every x in [-30030, 30030) is ingested and admitted (60,060 states per configuration). Mutants: each carrier's reading moved by +1, for every x in [0,30030): refused at gate 4 (T05), 3 x 30,030 mutants per configuration, 0 admitted.
Coverage-gate negative controls (each must raise at gate 3 with the missing set computed independently): (4,6,10) missing 7,11,13; (6,35) missing 11,13; (6,143) missing 5,7; (35,143) missing 2,3; (10,21) missing 11,13; (6,35,13) missing 11.
Gate PASS: 120,120 admissions, 180,180 refused mutants, 0 admitted mutants, every coverage control refused with exactly the independent missing set. Recorded: each carrier's gcd with M and the lanes it hooks.

### 3B. Schedule {260,365,584,819,242} (brief N3.2)

**N3.7 Coverage, joint reduced capacity R, period L (CRAM).** Through preflight(CFG-A): guarded primes = S6; reduced moduli 2, 73, 292, 3, 11; R = lcm = 9,636 (also 4.3.11.73 by hand); L = M.R = 289,369,080 (also lcm(M,260,365,584,819,242)).
Brute-force oracle for R: for EVERY shell residue g in [0,30030), the number of distinct reading tuples (x mod 260, x mod 365, x mod 584, x mod 819, x mod 242) over x = g + 30030.k, k in [0,9636) must be 9,636 (30,030 of 30,030 g).
Kernel check: among x = 30030.k, k in [0,9636) the number divisible by all five sisters is 1 (k = 0), and k = 9,636 is divisible by all, so the period is exactly L.
Mutants: R taken as the product of the reduced moduli (1,406,856) must put the kernel count over [0, M.1,406,856) at 146, not 1 (product is not the capacity); single-sister drops, all five: dropping 242 must be refused at gate 3 with missing [11], dropping 819 with missing [3,7], and the other three drops must be admitted (what each sister guards; the independent coverage computation must agree for all five).
Friction recorded: the document's R and L are for the five sisters alone; the contract's `cfg.R` for CFG-A is 8,689,753,462,764 = 9,636 x 30,031 x 30,029 (it also folds in the star readings).
Gate PASS: every equality above, the product mutant fails, drops refused/admitted exactly as the independent computation says, `cfg.R` = 9,636 x 30,031 x 30,029.

**N3.8 Pairwise sister locks of the five-sister schedule (arithmetic).** All 10 pairs gcd(A_i,A_j) listed, computed by (O-g) and by `math.gcd` (agree on all 10). Claim recorded: nontrivial locks (260,365)=5, (260,584)=4, (260,819)=13, (260,242)=2, (365,584)=73, (584,242)=2; distinct lock moduli {2,4,5,13,73}.
Comparison with the document's list (mod 4, mod 9, mod 13, mod 5, mod 2, mod 73): five entries occur, mod 9 does not (6 listed entries against 6 nontrivial pairs; the computed multiset {2,2,4,5,13,73} has the second mod 2 where the document has mod 9).
FRICTION: the document's list needs 1332 (gcd(819,1332) = 9). Which of the locks are inherited from the sister-versus-shell locks (a lock modulus g that divides M: mod 2, 5, 13) and which are independent of them (g not dividing M: mod 4, 73, and mod 9 once 1332 is present) is computed and recorded.
Gate PASS: the computed list equals the independent derivation (two gcd implementations agree, 6 nontrivial pairs, distinct set {2,4,5,13,73}) and the document comparison is printed with the missing entry named. FAIL: any disagreement of the two gcd implementations.

**N3.9 Schedule plus 1332 (CRAM + arithmetic).** CFG-B through preflight; all 15 pairs listed; the nontrivial ones; distinct lock set must equal the document's set {2,4,5,9,13,73} exactly. R(six) = 356,532 and L(six) = 10,706,655,960 by formula, and brute force
on 16 deterministic shell residues g_j = 1877.j mod 30030 (j = 0..15): distinct reading tuples over k in [0,356532) must be 356,532 each (sampled, 16 of 30,030 g, stated).
Hook signatures (COMPUTED connection): for each lane p, the set of sisters of CFG-B whose gcd with M contains p; compare with the baseline's recorded lists (rid U03-fifth-operator:0093: lane 2 {260,584,242,1332}, 3 {819,1332}, 5 {260,365}, 7 {819}, 11 {242}, 13 {260,819}); all six pairwise distinct with 1332, and
for the five-sister schedule lanes 3 and 7 share the signature {819} (recorded: 1332 is what separates them).
Gate PASS: set equality with the document's list, formula = brute force on all 16 g, the signatures equal rid 0093 and are pairwise distinct. FAIL: reported with the first difference.

**N3.10 Every pairwise lock holds on every address of a full period (arithmetic, numpy int64).** Window: x in [0, L), L = 289,369,080, all addresses, chunked. Per address 11 lock checks: the 6 nontrivial pair locks (x mod A_i - x mod A_j divisible by gcd) and the 5 sister-versus-shell locks (x mod A_i - x mod M divisible by gcd(M,A_i)); and the kernel count (all six residues zero) = 1.
Expected violations: 0 for each of the 11 locks.
Mutants over the same full window (constant shift of one sister's reading): 584 by 4 (must break only the (365,584) mod 73 lock, at all L addresses); 584 by 146 (only (260,584) mod 4, at all L addresses); blind-spot shift 584 by 292 (a multiple of 4, 73 and 2, so no lock breaks: 0 violations on all 11 locks; the locks cannot see it; N3.11 shows the defect gate does).
Per-pair full periods lcm(A_i,A_j) for CFG-B (all 10 nontrivial pairs): for every shift delta in [0,g] the violation count equals the period length when g does not divide delta and 0 when it does (exact check of "a constant shift breaks a lock iff it is not a multiple of the lock modulus").
Gate PASS: zero violations on the unmutated sweep for all 11 locks, kernel count 1, mutant counts exactly as stated, per-pair table exact. FAIL: first violated lock and address reported.

**N3.11 The contract refuses lock-breaking mutants; what each gate guards (CRAM, mutants + ablations).** Isolating shifts are found by brute force (every sister, every delta in [1,A_i), keep those that break exactly one pairwise lock and no sister-versus-shell lock) for CFG-A and CFG-B and counted (design-time cross-reference in section 1).
For every isolating mutant, on 8 deterministic states (x = 7919.j - 30000, j = 0..7): the real `State.admit()` must refuse at gate 4 (T05) with the message naming the broken pair and its modulus.
Own copy of `admit()` (in this directory, never the contract) with per-gate switches, first validated as FAITHFUL against `State.admit()` (same accept or refuse and same message) on a battery of unmutated and mutated states incl. two states beyond the first rung.
Ablations: pairwise gate off -> every isolating mutant is still refused, now at (T03f) (redundancy recorded); pairwise and defect gates both off -> every isolating mutant is ADMITTED (the expected-admitted negative control, shown admitted). Blind-spot shift (584 by 292): real contract refuses at (T03f); copy with the defect gate off ADMITS it.
Gate PASS: all real refusals at T05 with the right pair, copy faithful on the whole battery, ablation outcomes exactly as stated (counts printed). FAIL: first deviation.

**N3.12 Contract admission over a shard of the full period (CRAM).** CFG-A: every x = 97.i for i in [0, ceil(L/97)) (2,983,187 states, exact share printed of the L addresses), plus the dense signed window [-60060, 60060); each ingested and admitted.
Positive control for the shard: a foreign-source splice and a +1 mutant on one reading, injected every 10,007th state, must be refused (counted, 0 admitted). Gate PASS: 0 refusals of unmutated states, all injected mutants refused. The full-period statement is carried by N3.10 (all addresses), not by this shard.

**N3.13 The 77 x 143 shared-factor carrier pair (arithmetic).** Source (rids U05-fifth2-offbyone:0034, 0184): exactly 1,001 of 11,011 residue pairs (u mod 77, v mod 143) satisfy u = v mod 11, and lcm(30, 1001) = 30,030.
Count all 11,011 pairs; compare with the image of x in [0,1001) under x -> (x mod 77, x mod 143): injective and equal to the compatible set. Mutant (no lock): coprime carriers (35,143) must show all 5,005 pairs compatible (no lock), so a count of 1,001 is specific to gcd 11.
Gate PASS: 1,001 compatible of 11,011, image equals compatible set, lcm(77,143) = 1,001, lcm(30,1001) = 30,030, coprime control 5,005 of 5,005.

### 3C. Composite floor drop (brief N3.3)

Notation. "X mod d.b" is read as X mod (d.b). Floor semantics throughout (Python `//` and `%` on signed integers). Source versions differ: Theorem 4 in d55a71ce is stated for X >= 0; the Phase 3 text and the brief say all signed X (FRICTION, the signed claim is the one tested).

**N3.14 Identity, exhaustive (arithmetic).** For every d, b in [1,40] and every X in [-3db, 3db) (4,034,400 triples; 979 coprime pairs and 621 shared-factor pairs reported separately): floor(X/d) mod b == (X mod (d.b)) // d, with the left side computed by (O-fl).
Mutants (each must fail on a counted nonempty set, counts printed by class): M1 (X mod b) // d (the brief's); M2 ((X mod d).b) // d (the misparse of "X mod d.b"); M3 truncating remainder (sign-magnitude remainder, C style) // d, expected to fail only for X < 0 (0 failures for X >= 0, counted).
Gate PASS: 0 violations of the identity in 4,034,400 triples, all three mutants fail, M3 has 0 failures on X >= 0. FAIL: the first violating triple and the count.

**N3.15 Identity at large X, and the two dispatcher routes (arithmetic).** (i) 100,000 triples from the integer LCG (seed 20261230): X signed up to 2^256 in magnitude, d and b in [1,10^6]; identity must hold in all, M1 must fail on a counted set.
(ii) Routes for all 1,600 pairs d, b in [1,40]: the unit-inverse route ((X mod b) - (X mod d)) . d^-1 mod b with `pow(d, -1, b)` must exist exactly on the gcd 1 pairs (979 defined, 621 raise ValueError), and on every defined pair equal floor(X/d) mod b for every X in [-3db, 3db) (O-fl); the lift route (X mod (d.b)) // d equals it on all 1,600 pairs. So the identity is the only route on the 621 shared-factor pairs.
Gate PASS: 0 failures of the identity in 100,000 samples, M1 fails, route counts 979 / 621, 0 route disagreements.

**N3.16 Readability classification through the contract (CRAM).** Family F2 (primary): all ordered divisor pairs (d,b) with d.b = n for n in {77,143,242,484,260,365} (39 pairs, gcd(d,b) > 1 flagged). Family F1 (extension): b in that set, d in [1,40] (240 pairs).
For every distinct product n: `cfg.readable(n)` under CFG-A and CFG-C against the independent single-sister rule (O-r) and against the pooled rule of docs/WINDING_ENGINE.md (h divides R of the five sisters, recorded not gated). Every pair is listed readable or not readable (not readable = reported, never dropped), with its gcd class.
Expected-refused control: under CFG-A, `State.transduce(484)` must raise at gate 3 readability and name the declared sister `sister_for(484)` = 484.
Gate PASS: contract equals (O-r) for every product under both configurations and the refusal for 484 is shown. Recorded: counts of readable and not readable pairs, per family and per gcd class, and the pooled-only products.

**N3.17 F2 readable pairs are exact over each target's full joint period (CRAM).** For every n in {77,143,242,260,365} (CFG-A): all states x in the signed window of one full period P = lcm(M, covering sister) (30,030; 30,030; 330,330; 60,060; 2,192,190) are ingested as written states and, for EVERY divisor pair (d,b) of n,
(`State.transduce(n)` // d) is compared with the oracle floor(x/d) mod b (O-fl) and with (x mod n) // d. Because each target's reading is periodic with period P, one full signed period is an exhaustive check for all integers x. gcd(d,b) > 1 pairs are counted separately.
Mutants (must fail, counted): omit-winding (shell reading only: g mod n for X mod n) fails for h > 1 on exactly P.(h-1)/h states for the X mod n comparison (design-time: 300,300 for 242; 30,030 for 260; 2,162,160 for 365) and is invisible for h = 1 (77, 143: 0, shown);
wrong-sister (read n = 365 through sister 242, n = 242 through sister 365, n = 260 through sister 242) fails on a counted nonempty set.
Gate PASS: 0 mismatches for all 30 readable pairs (pair-level) and for the n-level comparison, omit-winding counts equal P.(h-1)/h, wrong-sister mutants fail. Recorded: per-pair comparison counts.

**N3.18 Target 484 (CRAM).** Under CFG-A 484 is refused (N3.16) although the pooled rule says readable (22 divides 9,636): the contract's no-join rule (A2) governs. Under CFG-C (sister 484, d = 22, reduced modulus 22, preflight first): `cfg.readable(484)` true, covering sister 484, P = lcm(30030,484) = 660,660;
all 660,660 states of the signed period, all 9 divisor pairs (5 with gcd > 1), 0 mismatches against (O-fl). Wrong-sister control (read 484 through sister 242, reduced 11, h = 22): admitted wrong answers on a counted set (what a missing readability guard lets through, shown admitted).
Friction recorded: the Winding Engine row for 484 says "coupled sisters 4 and 121" (pooled) while the contract needs one reading whose own reduced modulus covers h. Gate PASS: 0 mismatches in 660,660 x 9, wrong-sister control admits wrong values (count > 0).

**N3.19 Extension family F1 on a stated shard (CRAM, shard).** Pairs (d,b), b in {77,143,242,484,260,365}, d in [1,40], with n = d.b readable under CFG-A. Shard: dense window [-60060, 60060) (120,120 states), stride window x = 9,973.i for i in [-45000, 45000) (90,000 states), and x = s.(10^j + 12,345), j in {9,12,...,57}, s = +/-1 (34 states).
For every readable pair: (`transduce(n)` // d) against (O-fl). The covered share of each distinct n's period (number of distinct classes of x mod P hit, over P, as an exact fraction) is printed; products whose period the shard covers fully are marked EXHAUSTIVE, the rest SHARD.
Mutant: omit-winding must fail for every product with h > 1 (counted). Gate PASS: 0 mismatches in the shard, omit-winding fails for all h > 1 products. This node claims only what the shard covers; a full-period extension is a DAG node.

**N3.20 Zero X reconstruction (CRAM).** All transduction sweeps (N3.3, N3.17, N3.18, N3.19) run on a subclass of `State` that counts calls to `boundary_X`, `K_signed` (the two methods that form signed X or signed K) and also counts `K_overlap` and `K_star` (lazy K reads, residues only).
Static scan of run.py (regex for an attribute call `.boundary_X(` or `.K_signed(`): exactly one match, the line labelled PROBE-CONTROL (the probe subclass wraps the contract's methods by stored function reference, so its own source contains no such attribute call). Positive control: one deliberate `boundary_X()` call must raise the counter from 0 to 1.
Gate PASS: boundary_X = 0 and K_signed = 0 across all sweeps, the positive control moves the counter, the static scan finds exactly the one control line; `K_overlap` count printed.

**N3.21 The source's own counts (BLOCKED expected).** Stated counts: 26,064 shared-factor cases (Winding Engine), 695,364 shared-factor triples with gcd(d,b) > 1 of which 24,342 are exact-division triples with d dividing X (T31; upload 8471fae9 lines 191-195), 1,789,314 exhaustive checks across 111 pairs (d,b) (FPD, T31), 105,760 refusals of 190,368 shared-factor cases (rns_fhe.rs, upload 2b252e83 line 162).
Their windows and ledgers are not in the repository. The run prints the counts of its own stated windows next to them (d,b in [1,40]: 621 shared-factor ordered pairs, shared-factor triples over [-3db,3db), the F2 and F1 counts) and states that none of the source windows is defined.
Status BLOCKED(T31 ledger and Rust source absent, windows not stated); a DAG node asks for the window.

## 3. Connections (COMPUTED, written after the run; basis never strengthened)

tray product 30,030 -> all six lanes (N3.1, N3.6); each tray carrier's gcd with M -> the lanes it hooks: 6 -> {2,3}, 35 -> {5,7}, 143 -> {11,13}, 10 -> {2,5}, 21 -> {3,7} (N3.1, N3.6); each schedule sister's gcd with M -> hooked lanes: 260 -> {2,5,13}, 365 -> {5}, 584 -> {2}, 819 -> {3,7,13}, 242 -> {2,11}, 1332 -> {2,3}, 484 -> {2,11} (N3.7 to N3.9, N3.18);
exterior exit primes 17 and 71 (family: exterior star-anchor primes) with the 71-73 twin pair (N3.2); the +1 closure support {2,3,7} (N3.2); 77 and 143 sharing lane 11 (N3.13); shared-factor pairs of the floor drop hooking lanes 2 and 11 (N3.17, N3.18). The reading-B edge is a HYPOTHESIS edge with its FAIL recorded (N3.4).

## 4. DAG nodes created from hedges (written to result.json)

Ledger absent (T21, T07s, T31, T05, T06); T31 window counts; pooled versus single-sister readability for 484; lock redundancy of the pairwise T05 gate versus the T03f defect gate; extension of the F1 shard and the 60,061 shard to full periods; reading B; the document's R versus the contract's R.

## 5. What is recorded, not predicted

Collision counts of mutants other than {4,6,10}; the partition census (53 of 203, 10 of 90, exterior primes met); the count of isolating shifts per configuration; mutant failure counts in N3.14 to N3.19 other than those stated; the F1 shard coverage fractions; the pooled-only products; wall-clock times;
which of the document's counts can or cannot be reproduced.
