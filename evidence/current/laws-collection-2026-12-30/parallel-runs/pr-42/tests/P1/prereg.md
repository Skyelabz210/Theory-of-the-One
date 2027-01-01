# PREREG P1: Dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, and the lane footprints

Date (UTC): 2026-12-30.
S = /tmp/claude-0/s/331309591101/scratchpad (the scratch root; every path written as S/... below is under it).
Run kind: offline exact-integer batch (NOT a CRAM run: the script loads no S6 lane state, no sister and no K through the contract module; it is arithmetic over residues, primes and characters). The script prints this sentence at the top of out.txt.
Exactness: Python integers and Fractions only. No floats, no random module (no sampling anywhere: every sweep below is exhaustive over its stated window), no Fermat inverses (only pow(a, -1, m)), no `X += step` accumulation (S_n is evaluated by its formula at each n), no reconstruction of any kind, no stored K, no epoch or rollover counter. At most 2 processes.
Scope rule: the Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, is closed and is not questioned. The only internal split of 30,030 for the machine is 2,730 x 11. The factorization 210 x 143 tested below is a CLASSIFICATION of the six lanes by the star lattice (a CRT factorization of Z/30030 used as arithmetic only; it carries no K and no shell/anchor role). The packings of the nine-phase document ({6,35,143}, {10,21,143}) are tested as the owner's own packings; nothing here proposes a split.

## 0. Sources read in full before this file was written
- Brief S/work/briefs/P1.md; TESTSPEC; the corrected contract and its reference module (read, not loaded); helpers nt.py, cram_preflight.py (not used), prereg.py, check_result.py.
- Register text uploads_txt/76fe3f32 (Working laws ...): Part I L10; Part IV S1 to S10 and the table "The lattice against the lanes"; Part V X1 to X7; Part VI P8, P9; the correction tables. Prime_family_forced (uploads_txt/e64003ed) sections 2, 3.2, 3.3, 5. The skill text S/work/refs/SKILL_prime_family_spacetime.md.
- Register records (S/register/records.jsonl) cited as rids below; the repo's D9a node (evidence/current/open-nodes-2026-12-26/d9-codex-numbers/REPORT.md section 1.4, D9_extensions.py, D9_star_check.csv), read-only.
- Sibling briefs P2 to P8 (to avoid duplicating their windows; P8.1 reads "dark/bright by the P1 criterion").

## 1. Definitions (fixed here)
- S_n = 6n(n-1)+1 for integers n (the register's range is n >= 1: 1, 13, 37, 73, 121, 181, 253, 337, ...). S is an integer polynomial, so S_n mod m depends only on n mod m; the integers n = 1..m (equally 0..m-1) form a complete residue system, hence {S_n mod m : n >= 1} = {S_n mod m : n in [0, m)} and "m divides some S_n with n >= 1" is decided exactly by the full period. S_{1-n} = S_n.
- A prime p is BRIGHT if p divides some S_n (n >= 1) and DARK if it divides none (register definition, rid U01-register-I-IV:0088).
- For a prime p: R(p) = #{n in [0,p) : p | S_n} (root count) and I(p) = #{S_n mod p : n in [0,p)} (image size); least(p) = the least n >= 1 with p | S_n.
- Criterion C12: p is bright iff p mod 12 is 1 or 11 (claimed as S4 for p >= 5; the brief states it for all primes).
- Kronecker character chi(p) = (12/p) from nt.kronecker (reciprocity algorithm, independent of any scan): +1 split, -1 inert, 0 ramified in Q(sqrt 3).
- Sheet index (rid docs-root-01:0076, quoted from the contract, NOT imported): for x in [0, 30030), k(x) = 6*((x mod 11) - (x mod 2730)) mod 11, with 6 = pow(2730, -1, 11); the claim is k(x) = floor(x/2730).
- "Pure" tray: every prime of the tray has the same class. Perfect matching of S6: a split of the six lanes into three pairs (15 of them).

## 2. Source slips found while reading (FRICTION, listed BEFORE the run; each is verified or exhibited by computation in the run, and the test continues)
F1. The brief names S_n "star (centered hexagonal) numbers". 6n(n-1)+1 = 1, 13, 37, 73, 121 are the star numbers (centered 12-gonal numbers: k*n(n-1)/2 + 1 at k = 12); the centered hexagonal numbers are 3n(n-1)+1 = 1, 7, 19, 37, 61, 91 (k = 6). The register's own formula and list are used. The centered hexagonal sequence H_n is run as a negative control (it has a different dark/bright split of S6).
F2. Prime_family_forced section 3.2 (rid U04-prime-family:0035) writes "2,730 = -1 (mod 11)" and "k = (r - s) mod 11". 2,730 = 11*248 + 2, so 2,730 = 2 (mod 11); the sheet index is k = 6(s - r) mod 11, as the next sentence of the same section (rid U04-prime-family:0036), the contract (docs-root-01:0076) and U05-fifth2-offbyone:0027 (2,730^-1 = 6 mod 11) say. The slip formula is run as a mutant.
F3. d55a71ce (rid U05-fifth2-offbyone:0040) lists "primes p = +-5 (mod 12) (including 2, 3, 5, 7, 17, 19, 29, 31)" as dark. 2 and 3 are not = +-5 (mod 12); they divide 12 and are dark by S1 (S_n = 1 mod 12). The dark set is {2, 3} union {p = 5, 7 mod 12}.
F4. D9_star_check.csv (repo) has its header columns 6 and 7 in the opposite order to the values written in them (the values are: least n, then yes/no). It is read by position.
F5. Two role vocabularies for the same lanes: the register's lattice table (U01-register-I-IV:0108) calls 2 "parking", 3, 5, 7 "guts", 11 "shadow", 13 "boundary"; the directive's tiers are fabric {2,3}, measurement {5,7,11}, boundary {13} with parking {2,5}. They are different groupings; no gate here depends on a label; P1.7 crosses each grouping with dark/bright separately.
F6. Prime_family_forced Proposition 5.2 (rid U04-prime-family:0055) says every cousin pair (p, p+4) beyond (3,7) has "p = 3 (mod 6)"; p = 3 (mod 6) means 3 | p, so it holds for no pair beyond (3,7). The true form is p = 1 (mod 6), i.e. the midpoint p + 2 = 3 (mod 6). Checked exhaustively in P1.7 (friction check, not a P1 claim).

## 3. Nodes

### P1.1 Dark/bright classification of every prime p < 200,000 (S4 and the brief's claim)
Window: all 17,984 primes p < 200,000, each by the FULL period n in [0, p) (no early exit, no sampling), about 1.7 x 10^9 evaluations of S_n mod p; shard: 2 processes over blocks of primes, merged by prime; the run prints the number of primes covered and the share of the claimed total (expected 17,984 of 17,984 = 100%). If the time budget forces a smaller window, a prefix of primes p < L is run and L is printed; the status is then stated for L only.
Gates (PASS needs all of a to g):
 a. Oracle first: the sieve gives pi(10^3) = 168, pi(10^4) = 1,229, pi(10^5) = 9,592, pi(2 x 10^5) = 17,984 (reference constants) and agrees with trial division on every integer below 3,000; the first terms of S_n equal the register's list 1, 13, 37, 73, 121, 181, 253, 337 and the identities S_n = 12*T_(n-1) + 1 and 2S_n + 1 = 3(2n-1)^2 hold for n = 1..3000 (the register's window); the root formula n = (6 +- r)*12^-1 with r^2 = 12 (mod p) (r found by search) gives the same root sets as the scan for every bright prime below 2,000.
 b. Classification: scan class (R(p) > 0) equals criterion C12 for every prime of the window: 0 exceptions. The primes 2 and 3 are shown explicitly (S_n mod 2 = 1 for n = 0, 1; S_n mod 3 = 1 for n = 0, 1, 2; R = 0; not = +-1 mod 12): dark.
 c. Independent route: chi(p) = +1 iff bright, -1 iff p = +-5 (mod 12), 0 iff p in {2,3}: 0 exceptions; and Jacobi (3/p) = +1 iff bright for every odd prime p >= 5.
 d. Structure (S3 at c = 0): for p >= 5, R(p) = 2 if bright and 0 if dark, and I(p) = (p+1)/2; for p = 2 and 3, R = 0 and I = 1: 0 exceptions.
 e. Counts: the number of primes in each class (p = 2; p = 3; p = 1, 5, 7, 11 mod 12) printed for p < 10^5 and p < 2 x 10^5; bright = n(1) + n(11); dark = 2 + n(5) + n(7); the classes add to the window size.
 f. Mutants (each must be REFUSED, meaning it disagrees with the scan on at least one prime; discrepancy counts printed): M1 "bright iff p = 1 mod 12" (discrepancy count must equal the number of primes = 11 mod 12 exactly); M2 "bright iff p >= 5" (must equal n(5) + n(7) exactly); M3 "bright iff p = +-1 mod 8"; M4 "bright iff p = 1 mod 4"; M5 "bright iff p = +-1 mod 12 or p in {2,3}" (must equal exactly 2); M6 the scan truncated to n in [0, 60) (counts bright primes whose least root is >= 60); M7 the centered hexagonal numbers H_n = 3n(n-1)+1 scanned for p < 3,000 against the star scan.
 g. Equivalent control (must be ADMITTED, shown equal): scanning the register's range n in [1, p] instead of [0, p) gives the same R(p) for every prime p < 30,000: 0 differences.
Stated-number cross-checks (printed side by side; a difference becomes a FRICTION line and does NOT change the status of P1.1): (i) the register's S4 range (primes <= 2,000: 303 primes, no exception) and the counts implied by S8 and its correction table for the 301 primes 5..2,000: 146 bright (46 + 100) and 155 dark (= +-5 mod 12); (ii) the repo's D9a table for the 299 primes <= 10,000 of D9_star_check.csv: 157 bright and 142 dark, and each row's class, least n, yes/no and star index equal the recomputed ones (the rows with p > 10,000 are compared on class only, against the scan when p < 200,000, otherwise against C12 and chi, and are reported as outside the scan window).
PREDICTED: 0 exceptions in b, c, d; all f discrepancy identities as stated; g 0 differences; the stated numbers in (i) and (ii) agree.
Recorded, not predicted: the class counts of e; cumulative bright and dark counts and the bright share as exact Fractions at x = 100, 1,000, 10^4, 10^5, 2 x 10^5; least(p) for the first 20 bright primes; the discrepancy counts of M3, M4, M6, M7.

### P1.2 gcd(S_n, 210) = 1 for every n, and the residues of S_n mod 2, 3, 5, 7
Window: n in [0, 210) (the full period of S_n mod 210), proof by periodicity (Section 1) checked by S_n mod 210 = S_(n mod 210) mod 210 for n in [-1000, 1000]; residue sets from n in [0, p) for p = 2, 3, 5, 7, 11, 13; S1 over n in [1, 36]; S2 over n in [-1000, 1000].
Gates (PASS needs all):
 a. gcd(S_n, 210) = 1 for all 210 classes: 0 violations; periodicity check: 0 mismatches.
 b. Residue sets: mod 2 {1}, mod 3 {1}, mod 5 {1,2,3}, mod 7 {1,2,3,6} (sizes 1, 1, 3, 4: the register's "1 of 2, 1 of 3, 3 of 5: 1, 2, 3, 4 of 7: 1, 2, 3, 6"); 0 is not attained at 2, 3, 5, 7; S_n mod 210 takes exactly 12 distinct values (1 x 1 x 3 x 4) of the 48 unit classes.
 c. S1: S_n = 1 (mod 12) for all n; S_n mod 36 is 1 or 13 and equals 13 iff n = 2 (mod 3); S2: 2S_n + 1 = 3(2n-1)^2 and 6S_n = (6n-3)^2 - 3 for n in [-1000, 1000] (a degree-2 identity is fixed by 3 points).
 d. Mutants (REFUSED: at least one n in [0, 210) with gcd != 1; counts printed): T_n = 6n(n-1); U_n = 6n(n-1) + 5; V_n = S_n + 6; H_n = 3n(n-1) + 1 (centered hexagonal).
PREDICTED: a 0 violations; b as stated and 12; T_n violates at 210 of 210.
Recorded, not predicted: violation counts of U_n, V_n, H_n.

### P1.3 Lanes 11 and 13 (bright): root classes, multiplicity, and the 2,730 x 11 foliation
Window: n in [0, p) for p = 11, 13; n in [0, 30030) and x in [0, 30030) for the foliation.
Gates (PASS needs all of a to d; part e is recorded):
 a. Roots: 11 | S_n iff n = 5 or 7 (mod 11); 13 | S_n iff n = 2 or 12 (mod 13) (the register's table); residues attained {0,1,2,4,5,7} (6 of 11) and {0,1,4,6,8,11,12} (7 of 13); 121 = S_5 = 11^2; 13 = S_2; no prime below 11 is bright (the first bright prime is 11), least(11) = 5, least(13) = 2.
 b. Multiplicity over one period: the residue c = (p-1)/2 has exactly one preimage n = 1/2 mod p (n = 6 for p = 11, n = 7 for p = 13) and every other attained residue exactly 2; the residue 0 has the two preimages n and 1-n. Over n in [0, 30030): #{11 | S_n} = 5,460 = 2 x 2,730; #{13 | S_n} = 4,620 = 2 x 2,310; #{143 | S_n} = 840 = 4 x 210.
 c. Foliation formula: pow(2730, -1, 11) = 6 and k(x) = floor(x/2730) for all 30,030 x (0 mismatches). Mutants REFUSED: k1 = (r - s) mod 11 (the slip F2; must disagree at exactly 27,300 points, agreeing only on sheet 0), k2 = 6(r - s) mod 11, k3 = 2(s - r) mod 11 (each at least one mismatch; counts printed).
 d. Image of the lattice in the foliation: {S_n mod 30030 : n in [0, 30030)} has exactly 504 = 1 x 1 x 3 x 4 x 6 x 7 distinct values, occupying 504 distinct cells (r, k) of the 30,030; exactly 84 distinct shell residues r = x mod 2730 (1 x 1 x 3 x 4 x 7), each carrying 6 cells; for every attained r the sheets hit above r form the translate A - 6r (mod 11) of A = 6 x {0,1,2,4,5,7} = {0,1,2,6,8,9}; exactly 84 values have S_n = 0 (mod 11) (1 x 1 x 3 x 4 x 7).
 e. Mutants for a and d (REFUSED by the same comparisons): claimed root sets {5,6} for 11 and {2,11} for 13; a residue set with one element changed; H_n has no root at 11 (the empty set differs from {5,7}).
Recorded, not predicted (the owner's question "is 0 mod 11 hit by S_n only on sheets of a fixed class?" is answered by the numbers, with no interpretation forced): the count of the 504 values on each of the 11 sheets; the count of the 84 values with s = 0 on each sheet and the set of sheets they occupy; whether that set is all 11 sheets; membership of each such sheet in SD-11 = {0,1,3,4,5,9}, the squares mod 11 (rid U04-prime-family:0078; printed as a fact only, together with the split of the occupied sheets into residues {1,3,4,5,9}, non-residues {2,6,7,8,10} and 0).

### P1.4 M = 210 x 143, the exhaustive CRT bijection, and the coprime splits of the dark tray
Window: x in [0, 30030); all 16 ordered factorizations of 210; all 15 perfect matchings of S6; the successor table for the three type-2+2 splits.
Gates (PASS needs all):
 a. The scan-dark lanes of S6 are {2,3,5,7} with product 210 and the scan-bright lanes {11,13} with product 143; 210 x 143 = 30,030; gcd(210, 143) = 1.
 b. x -> (x mod 210, x mod 143) takes 30,030 distinct values of the 30,030 cells (a bijection; no reconstruction is performed: injective on a finite set of equal size), and for every x each lane residue is read from its own tray (x mod 210 gives x mod 2, 3, 5, 7; x mod 143 gives x mod 11, 13): 0 mismatches.
 c. Splits: the ordered factorizations 210 = a*b with gcd(a, b) = 1 number 16 (all of them, since 210 is squarefree), 14 nontrivial, 7 unordered (4 of type 1+3: {2,105}, {3,70}, {5,42}, {7,30}; 3 of type 2+2: {6,35}, {10,21}, {14,15}); for each of the 7 the tri-tray (a, b, 143) has 30,030 distinct triples of 30,030 cells.
 d. The owner's trays {6,35,143} and {10,21,143} are two of the three type-2+2 trays; among the 15 perfect matchings of S6 exactly 3 are dark/bright-pure and they are {6,35,143}, {10,21,143}, {14,15,143}; each pure matching has 2 free trays (gcd(S_n, tray) = 1 for all n) and the bright tray 143, on which the lattice meets a zero divisor for 44 of the 143 classes n mod 143 (4/13); each of the 12 mixed matchings has exactly 1 free tray and 2 hit trays.
 e. Successors (computed over S6-smoothness, "internal" = all prime factors in S6): {6,35,143}: +1 gives 7, 36 = 2^2*3^2, 144 = 2^4*3^2, all internal over {2,3,7}; -1 gives 5 (internal), 34 = 2*17 and 142 = 2*71 (external); 71 and 73 are twin primes; 60,061 = 2M+1 = 17*3,533. The same table is printed for {10,21,143} and {14,15,143} (not stated by the source).
 f. Mutants (REFUSED, fewer than 30,030 tuples; counts printed): {4,6,10} (the source's Test 3A mutant), {6,10,143}, {10,14,143}, {6,15,143}; and the classification built on H_n (bright {7,13}) makes 0 of the 2 owner trays pure.
PREDICTED: 16, 14, 7, 4, 3; 3 pure of 15; 44 of 143; tuple counts 60, 4,290, 10,010, 4,290 for the four mutants.
Recorded, not predicted: 2,730 = 210 x 13 (the anchor lane 11 is bright; the shell carries all dark lanes and the bright lane 13); the number of distinct pairs (S_n mod 210, S_n mod 143) over n in [0, 30030), with the prediction 504 = 12 x 42 (equal to the P1.3 image size).

### P1.5 The primes 17..97 and the named outer primes (the brief's HYPOTHESIS, tested)
Window: the 19 primes in [17, 97].
Gates (PASS needs all):
 a. For each prime: scan class = C12 class = chi class; 9 bright (23, 37, 47, 59, 61, 71, 73, 83, 97) and 10 dark (17, 19, 29, 31, 41, 43, 53, 67, 79, 89).
 b. The brief's statements: the first four bright primes after 13 are 23, 37, 47, 59; the first six dark primes after 13 are 17, 19, 29, 31, 41, 43; 17 and 19 (the B8 extension lanes) are dark; 23 (the Dresden outer rim, 23 = 11 mod 12) is bright. For each bright prime the least n >= 1 and the witness S_n with its factorization (23 | S_7 = 253 = 11*23; 37 = S_3; 73 = S_4).
 c. Mutants (REFUSED): classes by p mod 4 (bright iff 1 mod 4) and by p mod 6 (bright iff 1 mod 6) differ from the scan on at least one prime of the table (counts printed).
Recorded, not predicted: the full table (p, p mod 12, class, least n, witness); the first 20 bright and first 20 dark primes after 13.

### P1.6 Law X3 (840) and the dark primes up to 13
Window: p in S6; the scales 24, 60, 120, 168.
Gates (PASS needs all):
 a. lcm(24, 60, 120, 168) = 840 = 2^3*3*5*7 and lcm(24, 120, 168) = 840 (L10); the primes dividing 840 are {2,3,5,7}; the dark primes up to 13 by the SCAN are {2,3,5,7} (equal sets); the primes up to 13 not dividing 840, {11,13}, are exactly the bright ones.
 b. chi(p) for p in S6 is 0, 0, -1, -1, +1, +1 for 2, 3, 5, 7, 11, 13: 2 and 3 divide 12 (ramified), 5 and 7 are inert in Q(sqrt 3), 11 and 13 split ("partly structural, since 2 and 3 divide 12 and 5 and 7 are inert").
 c. Mutants (REFUSED): lcm(24, 60, 120) = 120 (prime set {2,3,5}) and lcm(24, 168) (prime set {2,3,7}) differ from the dark set.
Recorded: nothing beyond the printed sets.

### P1.7 (extension; arithmetic only, derived from P1.1) Dark/bright against the owner's groupings of S6 and the pair families
Window: the groupings fabric {2,3}, measurement {5,7,11}, boundary {13}, transport core {3,7,11,13}, parking {2,5}, Ramanujan set {5,7,11}, register roles guts {3,5,7}, B8 extension {17,19}, rim {23}, star-number primes {37,73} (S_3 and S_4); twin (p, p+2), cousin (p, p+4), sexy (p, p+6) pairs with the larger member < 200,000; Sophie Germain pairs (p, 2p+1) with 2p+1 < 200,000.
Gates (PASS needs all):
 a. The (dark, bright) count of each grouping by the scan equals the count by C12; the counts are (2,0), (2,1), (0,1), (2,2), (2,0), (2,1), (3,0), (2,0), (0,1), (0,2) in the order listed.
 b. Twin pairs: no pair is mixed (every twin pair, (3,5) included, is dark-dark or bright-bright); beyond (3,5), p = 5 mod 6 and p + 1 = 0 mod 6 (Proposition 5.1 form). Cousin pairs beyond (3,7): every pair is mixed (one dark, one bright), p = 1 mod 6 for all and p = 3 mod 6 for none (F6). Sexy pairs with p >= 5: every pair is mixed. Sophie Germain pairs with p >= 5: the safe prime 2p+1 is = 11 (mod 12), always bright; the exceptions are exactly (2,5) and (3,7), whose safe primes 5 and 7 are dark.
 c. Mutant (REFUSED): classification by p mod 4 (bright iff 1 mod 4) produces mixed twin pairs and same-class cousin pairs; counts printed.
Recorded, not predicted: the number of pairs of each family and the four class patterns (dark-dark, dark-bright, bright-dark, bright-bright) with the lower member first.

## 4. DAG nodes (the hedges, converted; written to result.json)
P1-D1 beyond the window: "bright iff p = +-1 mod 12 for every prime" is tested for p < 200,000 by scan and by chi; for all p it is the quadratic-reciprocity form of S2 (p | S_n iff 3 is a square mod p, p >= 5). Gate: pass = 0 exceptions in the window; fail = any prime with scan != C12. Next: run the same script on [200,000, L) in shards.
P1-D2 carried-prime brightness: the open question core-laws-01:0033 and the register's P9 hypothesis ("the link between the lattice and the Codex is a hypothesis"). The classes of 17, 19, 23 are arithmetic (P1.5); no mechanism that reads a class is stated. Status PENDING; next: obtain the intended mechanism and preregister its gate, or run the register's D9 test (not part of P1).
P1-D3 sheet structure: P1.3 d gives the exact cell table; whether the sheets of star numbers carry meaning is not claimed. Status PENDING; next: test any sheet-class claim the owner states against the 504-cell table (period 30,030 in n).
P1-D4 the third pure packing {14,15,143}: not used in the nine-phase document; next: run its +1/-1 closure comparison in the Test 3A family.

## 5. Kill criteria and reading rules
A failed gate is reported as "what holds, what is not observed in the window, next test", never as a refutation. A mutant that is ADMITTED where it must be refused makes the gate (not the law) FAIL and is reported as a weak gate. Source-number differences are FRICTION lines.
