"""Builds result.json (and connections/N3.jsonl) for test N3 from the numbers printed in out.txt. Not part of the registered run."""
import json, hashlib

T = "/tmp/claude-0/s/331309591101/scratchpad/tests/N3"
CONN = "/tmp/claude-0/s/331309591101/scratchpad/connections/N3.jsonl"
sha = hashlib.sha256(open(T + "/prereg.md", "rb").read()).hexdigest()

R = "U03-fifth-operator:"
Q = "U05-fifth2-offbyone:"

criteria = [
    dict(id="N3.1", rids=[R + "0110", R + "0025", R + "0022"], status="PASS",
         claim="Lossless coprime repacking: over x in [0,30030) the carrier tuples of {6,35,143} and of {10,21,143} are 30,030 distinct (0 collisions) and biject with the six-lane tuple; the non-coprime mutant {4,6,10} gives lcm = 60 distinct.",
         window="x in [0,30030), every address; mutants {4,6,10}, {6,10,143}, {6,35,13}",
         observed="[6,35,143]: 30,030 distinct of 30,030, 0 collisions, 30,030 of 30,030 cells hit, lane-from-carrier mismatches 0, 30,030 (carrier,lane) pairs; [10,21,143]: 30,030 distinct, 0 collisions, 30,030 of 30,030 cells hit; "
                  "MUTANT [4,6,10]: 60 distinct (lcm 60), 29,970 collisions, lanes 2,3,5 covered only; MUTANT [6,10,143]: 4,290 distinct (lcm 4,290), 25,740 collisions; MUTANT [6,35,13]: 2,730 distinct (lcm 2,730), 27,300 collisions",
         note="Each mutant count equals its lcm and is below 30,030; carrier gcd with M and hooked lanes printed (6:[2,3], 35:[5,7], 143:[11,13], 10:[2,5], 21:[3,7])."),
    dict(id="N3.2", rids=[R + "0110", R + "0022", Q + "0035", Q + "0036", Q + "0037", Q + "0182", Q + "0183"], status="PASS",
         claim="Meaning found and tested of '+1 internal closure vs -1 exterior exits (34 = 2*17, 142 = 2*71)': the +/-1 is per tray (c -> c+1, c-1). For {6,35,143} the +1 neighbours 7, 36, 144 stay inside {2,3,7}; the -1 neighbours are 5 (internal), 34 = 2*17 and 142 = 2*71 (exterior).",
         window="factorizations of the neighbours of 6, 35, 143, 10, 21; S6-smoothness of every n in [1,100000] by two methods",
         observed="[6,35,143]: +1 gives 7, 36 = 2^2*3^2, 144 = 2^4*3^2 (supports [2,3,7], closed inside S6); -1 gives 5, 34 = 2*17, 142 = 2*71 (exterior primes 17, 71; 2 of 3 trays exit); "
                  "[10,21,143]: +1 gives 11, 22, 144 (closed), -1 gives 9, 20, 142 (exterior prime 71 only; 1 of 3 trays exits); MUTANT tray set [26,33,35] (valid coprime repacking): +1 gives 27, 34, 36, closed = False; "
                  "S6-smooth numbers in [1,100000]: 1,848 by stripping and 1,848 by gcd saturation, 0 disagreements; 71 and 73 prime (73-71 = 2); 2M+1 = 60,061 = 17*3,533; 365 = 5*73; 584 = 2^3*73",
         note="FRICTION: 'the -1 side opens exterior gateways' overgeneralizes: 6-1 = 5 is internal (the source says so), and for {10,21,143} only 142 exits. The brief's two-reading hypothesis (tray product +1 / -1) is not what the sources mean; it is tested as N3.4."),
    dict(id="N3.3", rids=[R + "0022", Q + "0037", Q + "0183", Q + "0075", Q + "0100", R + "0110"], status="PASS",
         claim="The ten +/-1 neighbours {5,7,9,11,20,22,34,36,142,144} read through the contract: transduce(n) equals X mod n over the full joint period; the exits 34 and 142 need exterior sisters at 17 and 71 and are refused under CFG-A naming sister_for; the source anchor A = 60,061 = 2M+1 reads 34.",
         window="every state of one signed full joint period lcm(M, covering sister) per target (30,030 to 2,132,130 states), each ingested as a written x; CFG-Z shard: dense [-100000,100000), stride 10007*i for i in [-30000,30000), +/-(10^j+12345) for j = 9..57 step 3 (260,034 states)",
         observed="readable under CFG-A: 5, 7, 11, 22 (h = 1, period 30,030), 9 (sister 819, period 90,090), 20 (sister 260, period 60,060); refused at gate 3 under CFG-A with sister_for named: 34 (declare 17), 36 (declare 36), 142 (declare 71), 144 (declare 144); "
                  "transduce mismatches 0 on every full period: 34 under CFG-X(34) 510,510 states, 36 180,180, 142 2,132,130, 144 720,720; omit-winding mutant wrong on exactly P(h-1)/h states: 60,060 (n=9), 30,030 (n=20), 480,480 (n=34), 150,150 (n=36), 2,102,100 (n=142), 690,690 (n=144), 0 for h = 1; "
                  "CFG-Z (sister 60,061): readable(34) via covering 60,061, 260,034 states, transduce(34) mismatches 0, K_star(A,2,1) vs floor(x/M) mod 60,061 mismatches 0, omit-winding wrong on 226,468; shard covers 260,015 of the 1,803,631,830 joint period (144 per million)",
         note="Supports of the sisters the targets need: 9 -> {3}, 20 -> {2}, 36 and 144 -> {2,3} (S6-smooth, the +1 side) and 34 -> {17}, 142 -> {71} (exterior, the -1 exits). Not observed: the 60,061 anchor beyond the stated shard (T37's 10,001 sources to 10^150 are not reproduced; the shard reaches +/-10^57 with 34 large samples)."),
    dict(id="N3.4", rids=[R + "0110", Q + "0037", Q + "0183"], status="FAIL",
         claim="HYPOTHESIS reading B (the brief's alternative): the tray product +1 = 30,031 closes inside S6 and the tray product -1 = 30,029 leaves S6.",
         window="arithmetic on 30,031, 30,029 and 60,061, two smoothness methods",
         observed="30,031 = 59*509, S6-smooth False (half a fails); 30,029 is prime, exterior True (half b holds); 2M+1 = 60,061 = 17*3,533",
         note="FAIL of this hypothesis only. What holds: product-1 = 30,029 is an exterior prime, and the contract declares both 30,031 (A_ADJ) and 30,029 (A_LOW) as star readings outside S6 on purpose. Not observed: any +1 closure of the product inside S6. The sources' meaning is per tray (N3.2, N3.3), where the +1 closure holds. Next test: owner confirms the per-tray meaning (DAG N3-D6)."),
    dict(id="N3.5", rids=[R + "0025", R + "0110"], status="PASS",
         claim="All coprime repackings of S6 are lossless (203 set partitions, 90 with three carriers); deleting prime 13 from its carrier gives exactly 30030/13 = 2,310 distinct tuples in every partition; the closure census is recorded.",
         window="all 203 partitions of S6, x in [0,30030) each (exhaustive)",
         observed="203 partitions by generation and 203 by the Bell triangle; 90 three-carrier by generation and 90 by the Stirling recurrence; lossless 203 of 203; delete-13 control: 203 of 203 give 2,310 distinct; RECORDED: every +1 neighbour S6-smooth in 53 of 203 (three-carrier 10 of 90), both source triples among them; "
                  "exterior primes met on the -1 side include 17 (30 carriers), 19 (39), 71 (15), 23 (12), 29 (7), 30,029 (1)",
         note="Census numbers are recorded, not predicted by the gate."),
    dict(id="N3.6", rids=[R + "0022", R + "0025", R + "0110"], status="PASS",
         claim="Tri-trays as declared carriers inside the contract: CFG-T1 {6,35,143} and CFG-T2 {10,21,143} pass the coverage gate, admit every state of [-30030,30030), and refuse every +1 carrier mutant at T05; incomplete carrier sets are refused at the coverage gate with the independently computed missing lanes.",
         window="x in [-30030,30030) per configuration (60,060 states); mutants on x in [0,30030) x 3 carriers per configuration",
         observed="T1 and T2: coverage union [2,3,5,7,11,13], reduced moduli [1,1,1], R = 901,800,899 = 30,031*30,029; admitted 60,060 of 60,060 each (120,120 total); carrier +1 mutants refused 90,090 per configuration (180,180 total), admitted 0, refused at a gate other than T05: 0; "
                  "coverage-gate controls refused 6 of 6 with the independent missing sets: [4,6,10] missing [7,11,13]; [6,35] [11,13]; [6,143] [5,7]; [35,143] [2,3]; [10,21] [11,13]; [6,35,13] [11]",
         note=None),
    dict(id="N3.7", rids=[R + "0111", R + "0112", Q + "0056", R + "0090"], status="PASS",
         claim="Test 3B through preflight: coverage of {260,365,584,819,242} on M = 30,030 is S6; joint reduced capacity R = 9,636; period L = M*R = 289,369,080; the product of the reduced moduli is not the capacity; dropping a sister is refused exactly when it leaves a lane unhooked.",
         window="CFG-A preflight; every shell residue g in [0,30030) with k in [0,9636); kernel over k in [0,9636] and over the product-R mutant window",
         observed="coverage union [2,3,5,7,11,13]; reduced moduli [2,73,292,3,11]; R = lcm = 9,636 (by hand 4*3*11*73 = 9,636); L = 289,369,080 = lcm(M,260,365,584,819,242); brute force: 30,030 of 30,030 shell residues give exactly 9,636 distinct reading tuples; "
                  "kernel count 1 (k = 0 only), k = 9,636 divisible by all five; MUTANT R = product of reduced moduli 1,406,856: kernel count 146 (not 1); drops: 260, 365, 584 admitted (coverage holds), 819 refused missing [3,7], 242 refused missing [11], all matching the independent computation; cfg.R = 8,689,753,462,764",
         note="FRICTION: the document's R = 9,636 and L = 289,369,080 are the five-sister values; the contract's cfg.R also folds in the star readings and equals 9,636 x 30,031 x 30,029 = 8,689,753,462,764."),
    dict(id="N3.8", rids=[R + "0113", R + "0111"], status="PASS",
         claim="Pairwise sister locks of the five-sister schedule listed and compared with the document's list (mod 4, mod 9, mod 13, mod 5, mod 2, mod 73).",
         window="all 10 pairs, two gcd implementations",
         observed="10 pairs; nontrivial 6: (260,365)=5, (260,584)=4, (260,819)=13, (260,242)=2, (365,584)=73, (584,242)=2; multiset [2,2,4,5,13,73]; distinct lock moduli [2,4,5,13,73]; own Euclid gcd and math.gcd agree on all 10; "
                  "document list [4,9,13,5,2,73]: 5 entries occur, mod 9 absent; locks mod 5, 13, 2 are implied by the sister-versus-shell locks (modulus divides M), mod 4 and mod 73 are independent of them (brute force agrees with the rule)",
         note="FRICTION: the document's mod 9 occurs only with 1332 (gcd(819,1332) = 9); the five sisters give a second mod 2 (260,242 and 584,242)."),
    dict(id="N3.9", rids=[R + "0113", R + "0090", R + "0093"], status="PASS",
         claim="Schedule plus 1332: the distinct lock set equals the document's {2,4,5,9,13,73}; R(six) = 356,532 and L(six) = 10,706,655,960; hook signatures equal the recorded baseline lists and are pairwise distinct.",
         window="CFG-B preflight; all 15 pairs; brute force on 16 deterministic shell residues g = 1877*j mod 30030 (j = 0..15), k in [0,356532)",
         observed="15 pairs, nontrivial 10; distinct locks [2,4,5,9,13,73] equal to the document's set; R(six) = 356,532, L(six) = 10,706,655,960 (= 37 x 289,369,080); brute force 16 of 16 g give exactly 356,532 distinct tuples; "
                  "hook signatures {2:[260,584,242,1332], 3:[819,1332], 5:[260,365], 7:[819], 11:[242], 13:[260,819]} equal to the baseline lists and all six distinct; the five sisters alone give lanes 3 and 7 the same signature [819]; contract cfg.R = 321,520,878,122,268",
         note="The brute force is a sample of 16 of 30,030 shell residues (stated); the all-g statement for five sisters is N3.7."),
    dict(id="N3.10", rids=[R + "0113", R + "0111"], status="PASS",
         claim="Every pairwise sister lock and every sister-versus-shell lock holds on every address of a full period; constant shifts break exactly the locks whose modulus they miss.",
         window="x in [0,289,369,080) (the full period L of CFG-A), all addresses, 290 chunks; per-pair full periods lcm(A_i,A_j) for the 10 nontrivial CFG-B pairs",
         observed="289,369,080 addresses: violations 0 on all 11 locks (6 pair locks, 5 shell locks), kernel count 1; MUTANT 584+4 breaks only (365,584) mod 73 at 289,369,080 addresses; MUTANT 584+146 breaks only (260,584) mod 4 at 289,369,080 addresses; blind MUTANT 584+292 breaks no lock (0 violations); "
                  "per-pair tables for 10 CFG-B pairs, every shift 0..g: violations equal the period when g does not divide the shift and 0 when it does (all exact)",
         note="A pair lock depends on x only mod lcm(A_i,A_j), which divides L(six), so the per-pair full-period tables also cover the six-sister schedule; the single sweep over all 10,706,655,960 six-sister addresses was not run."),
    dict(id="N3.11", rids=[R + "0113", R + "0093"], status="PASS",
         claim="The contract refuses lock-breaking mutants at gate 4 (T05) naming the pair; with the pairwise gate ablated the defect gate T03f still refuses them; with both ablated they are admitted; the blind-spot shifts are refused only by T03f.",
         window="CFG-A and CFG-B; every isolating single-reading shift (found by brute force) on 8 deterministic states x = 7919*j - 30000; own admit copy validated on a battery first",
         observed="copy faithful: 374 cases (366 refused) CFG-A and 430 cases (422 refused) CFG-B, disagreements 0; CFG-A isolating shifts 219 ((260,584) mod 4: 3, (365,584) mod 73: 216), 1,752 mutated states: real admit refuses at T05 naming the pair 1,752, pairwise-off refused at T03f 1,752, both-off ADMITTED 1,752; "
                  "CFG-A blind shifts 13: real contract refuses at T03f 104, defect-off copy admits 104; CFG-B isolating 292 ((365,584) mod 73: 216, (819,1332) mod 9: 76), 2,336 states: real T05 2,336, pairwise-off T03f 2,336, both-off admitted 2,336; CFG-B blind shifts 47: real T03f 376, defect-off admitted 376",
         note="The 8 states per mutant are a stated sample; the contract file is never edited, the ablation is a copy in run.py."),
    dict(id="N3.12", rids=[R + "0111", R + "0090"], status="PASS",
         claim="Contract admission over a shard of the full period of CFG-A: unmutated states are admitted, injected foreign-source and +1 mutants are refused.",
         window="shard x = 97*i for i in [0,2,983,187) of the 289,369,080 addresses, plus dense [-60060,60060); injected every 10,007th state",
         observed="2,983,187 states admitted (share 2,983,187/289,369,080 = 10,309 per million, about 1.03 percent of L), dense window 120,120 admitted; injected mutants 598, refused 598, admitted 0",
         note="This is a shard, not the full period; the full-period lock statement is carried by N3.10 (all 289,369,080 addresses). Extension to the full period is DAG N3-D9."),
    dict(id="N3.13", rids=[Q + "0034", Q + "0184"], status="PASS",
         claim="The 77 x 143 shared-quotient pullback: exactly 1,001 of 11,011 residue pairs (u mod 77, v mod 143) satisfy u = v mod 11, and lcm(30,1001) = 30,030.",
         window="all 11,011 pairs; image of x in [0,1001); coprime control (35,143) over x in [0,5005)",
         observed="11,011 pairs, compatible mod 11: 1,001; image of x in [0,1001): 1,001 distinct, equal to the compatible set; lcm(77,143) = 1,001; lcm(30,1001) = 30,030; coprime control: 5,005 of 5,005 pairs all compatible (the 1,001 is specific to gcd 11)",
         note=None),
    dict(id="N3.14", rids=[R + "0085", R + "0071", Q + "0072", R + "0114"], status="PASS",
         claim="Composite floor drop identity floor(X/d) mod b = (X mod (d*b)) // d for all signed X and d, b >= 1 with no gcd condition; the brief's mutant (X mod b)//d fails.",
         window="d, b in [1,40], X in [-3db,3db): 4,034,400 triples (979 coprime pairs, 621 shared-factor pairs), floor semantics, oracle by sign and magnitude",
         observed="4,034,400 triples (2,369,142 coprime-pair, 1,665,258 shared-pair): identity violations 0 (oracle vs native floor semantics disagreements 0); MUTANT M1 (X mod b)//d fails on 3,773,640 (coprime 2,211,816, shared 1,561,824); "
                  "MUTANT M2 ((X mod d)*b)//d, the misparse of 'X mod d.b', fails on 3,837,600; MUTANT M3 truncating remainder fails on 2,012,400, all with X < 0 (2,012,400) and none with X >= 0 (0)",
         note="Theorem 4 in one source is stated for X >= 0; the signed claim of the Phase 3 text is the one tested (FRICTION)."),
    dict(id="N3.15", rids=[R + "0085", R + "0049", R + "0071"], status="PASS",
         claim="The identity at large X (up to 2^256) and the two dispatcher routes: the unit-inverse route exists exactly on the gcd 1 pairs; the lift route covers all pairs.",
         window="100,000 triples from an integer LCG (seed 20261230), |X| up to 2^256, d, b in [1,10^6]; all 1,600 pairs d, b in [1,40] with X in [-3db,3db)",
         observed="100,000 triples (|X| > 2^250 in 98,415): identity violations 0, native floor disagreements 0; MUTANT M1 fails on 99,999; unit inverse pow(d,-1,b) defined for 979 pairs and raises ValueError for 621 (gcd > 1: 621 expected); "
                  "unit-inverse route compared on 2,369,142 triples, mismatches 0; lift route (X mod (d*b))//d compared on 4,034,400 triples, mismatches 0",
         note="So the identity (lift route) is the only route on the 621 shared-factor pairs."),
    dict(id="N3.16", rids=[R + "0114", Q + "0047", Q + "0077"], status="PASS",
         claim="Readability classification through the contract of the pairs (d,b): contract equals the independent single-sister rule under CFG-A and CFG-C; every pair is listed readable or not readable (none dropped); 484 is refused under CFG-A.",
         window="F2: all 39 ordered divisor pairs with d*b in {77,143,242,484,260,365}; F1: b in that set and d in [1,40] (240 pairs); 213 distinct products",
         observed="contract equals the independent rule on 213 products under CFG-A and CFG-C, disagreements 0; F2: 39 pairs, 30 readable under CFG-A, 9 not readable (all n = 484), shared-factor pairs 11 (6 readable, 5 not), all 39 readable under CFG-C; "
                  "F1: 240 pairs, 83 readable under CFG-A (76 distinct products), 157 not readable, 92 with gcd > 1 (10 of them readable), pooled rule would admit 120 (pooled-only 37), 98 readable under CFG-C; CFG-A State.transduce(484) refused: 'no single sister resolves target 484 (h = 22); declare a sister at 484'",
         note="The pooled rule is recorded, not gated. Readable per target: 77 and 143 (h = 1, direct), 242 (sister 242), 260 (260), 365 (365)."),
    dict(id="N3.17", rids=[R + "0114", R + "0085", R + "0071"], status="PASS",
         claim="The 30 readable F2 pairs are exact over each target's full joint period: (transduce(n) // d) equals floor(x/d) mod b with X never reconstructed; omit-winding and wrong-sister mutants fail.",
         window="CFG-A, n in {77,143,242,260,365}, one signed full period P = lcm(M, covering sister) each: 30,030, 30,030, 330,330, 60,060, 2,192,190 states, every divisor pair of n",
         observed="30 readable pairs, 0 mismatches over each full period: n=77 (30,030 states, 4 pairs), n=143 (30,030, 4), n=242 (330,330 states, 6 pairs, 2 with gcd > 1, 1,981,980 comparisons), n=260 (60,060, 12 pairs, 4 shared), n=365 (2,192,190 states, 4 pairs, 8,768,760 comparisons); "
                  "(x mod n)//d mismatches 0; omit-winding mutant wrong at n-level on 0 (77), 0 (143), 300,300 (242), 30,030 (260), 2,162,160 (365) = P(h-1)/h exactly; wrong-sister mutants: 242 read via 365 wrong on 165,165, 260 via 242 wrong on 30,030, 365 via 242 wrong on 1,861,860",
         note="Because each target's reading is periodic in x with period P, one full signed period is exhaustive for all integers x."),
    dict(id="N3.18", rids=[R + "0114", Q + "0077", Q + "0047"], status="PASS",
         claim="Target 484: refused under CFG-A (single-sister rule, though the pooled rule says readable); under CFG-C (sister 484) exact over the full period for all 9 divisor pairs; the wrong-sister read is shown admitted.",
         window="CFG-C, one signed full period lcm(30030,484) = 660,660 states, 9 divisor pairs (5 with gcd > 1)",
         observed="pooled rule: h = 22 divides R(five) = 9,636; contract under CFG-A refuses 484 (declare a sister at 484); CFG-C: readable, covering 484, 660,660 states x 9 pairs = 5,945,940 comparisons, transduce mismatches 0, pair mismatches 0, (x mod n)//d mismatches 0; shared-factor pairs (2,242), (11,44), (22,22), (44,11), (242,2); "
                  "omit-winding wrong on 630,630 (= P(h-1)/h); wrong-sister 242 (reduced 11, h = 22) admits 330,330 wrong values",
         note="FRICTION: the Winding Engine row for 484 says coupled sisters 4 and 121 (pooled); the contract needs one reading whose own reduced modulus covers h. The coupled sisters 4 and 121 themselves were not declared in this run (DAG N3-D3)."),
    dict(id="N3.19", rids=[R + "0114", R + "0085"], status="PASS",
         claim="Extension family F1 on a stated shard: for every readable pair (d,b) with b in {77,143,242,484,260,365}, d in [1,40], (transduce(n)//d) equals the oracle; omit-winding fails for every product with h > 1.",
         window="shard of 210,154 states: dense [-60060,60060) (120,120), stride 9,973*i for i in [-45000,45000) (90,000), +/-(10^j+12345) for j = 9..57 step 3 (34); CFG-A",
         observed="83 readable pairs over 76 distinct products; 17,442,782 pair comparisons, mismatches 0, transduce(n) vs X mod n mismatches 0; coverage by period: 30,030 / 60,060 / 90,090 fully covered (EXHAUSTIVE, 36 products), 330,330 covered 177,411 (537,072 per million), 2,192,190 covered 205,201 (93,605 per million), 8,768,760 covered 208,873 (23,820 per million) (SHARD, 40 products); "
                  "omit-winding mutant fails on 56 of 56 products with h > 1 and is invisible on the 20 with h = 1",
         note="Claims only what the shard covers: 40 products are shard-only; full-period extension is DAG N3-D5."),
    dict(id="N3.20", rids=[R + "0114", R + "0071"], status="PASS",
         claim="Zero X reconstruction: no sweep calls boundary_X or K_signed; the lazy K reads are residue-only; a deliberate boundary_X call moves the counter (positive control).",
         window="all transduction sweeps of N3.3, N3.17, N3.18, N3.19 on a probe subclass of State; static scan of run.py",
         observed="before the control: boundary_X 0, K_signed 0; lazy-K reads K_overlap 22,208,828 and K_star 260,034; PROBE-CONTROL: one deliberate boundary_X() moved the counters to boundary_X 1 and K_signed 1, returned 123,456 = the written value; static scan: 1 attribute call, line 1241, labelled PROBE-CONTROL",
         note=None),
    dict(id="N3.21", rids=[R + "0085", R + "0049", Q + "0084", Q + "0072"], status="BLOCKED(T31 ledger and Rust source absent, windows of the source counts not stated)",
         claim="The source's own counts: 26,064 shared-factor cases; 695,364 shared-factor triples of which 24,342 exact-division; 1,789,314 exhaustive checks across 111 pairs; 105,760 refusals of 190,368 shared-factor cases.",
         window="own windows only: d, b in [1,40], X in [-3db,3db) and X in [0,db); the F2 and F1 families",
         observed="stated 26,064 / 695,364 / 24,342 / 1,789,314 over 111 pairs / 105,760 of 190,368; own counts: 621 shared-factor ordered pairs, 1,665,258 shared-factor triples over [-3db,3db) of which 78,804 have d | X, 277,543 over [0,db) of which 13,134 have d | X, F2 39 pairs (11 shared), F1 240 pairs (92 shared); none of the stated counts equals any own count",
         note="What holds: nothing is contradicted; the counts are simply not reproducible. Not observed: the source windows (range of d, b, X; which cases) are not stated, and the T31 ledger entry and the Rust files are not in the repository. Next test: obtain the windows (DAG N3-D1, N3-D2)."),
]

C = lambda rid, lanes=None, family=None, basis="COMPUTED", test="", result="", window="": dict(
    rid=rid, edge={k: v for k, v in (("lanes", lanes), ("family", family)) if v}, basis=basis, test=test, result=result, window=window)

W_TRAY = "x in [0,30030) exhaustive"
connections = [
    C(R + "0110", lanes=["2", "3", "5", "7", "11", "13"], test="N3.1", result="holds: tray product 30,030 repacks losslessly into {6,35,143} and {10,21,143}: 30,030 distinct tuples each, 0 collisions, bijection with the six-lane tuple", window=W_TRAY),
    C(R + "0025", lanes=["2", "3", "5", "7", "11", "13"], test="N3.5", result="holds: all 203 coprime repackings of S6 are lossless (203 of 203); deleting prime 13 gives 2,310 distinct in all 203", window="all 203 partitions, x in [0,30030)"),
    C(R + "0022", lanes=["2", "3"], family="tray carrier 6 (gcd with M = 6)", test="N3.6", result="holds: carrier 6 hooks lanes 2 and 3; CFG-T1 admits 60,060 of 60,060 states; carrier +1 mutants refused at T05", window="x in [-30030,30030); mutants on [0,30030)"),
    C(R + "0022", lanes=["5", "7"], family="tray carrier 35 (gcd with M = 35)", test="N3.6", result="holds: carrier 35 hooks lanes 5 and 7; dropping it leaves lanes 5,7 unguarded (6,143 missing [5,7])", window="x in [-30030,30030); mutants on [0,30030)"),
    C(R + "0022", lanes=["11", "13"], family="tray carrier 143 (gcd with M = 143)", test="N3.6", result="holds: carrier 143 hooks lanes 11 and 13; dropping it leaves 11,13 unguarded ([6,35] missing [11,13])", window="x in [-30030,30030); mutants on [0,30030)"),
    C(R + "0025", lanes=["2", "5"], family="tray carrier 10 (second repacking {10,21,143})", test="N3.6", result="holds: carrier 10 hooks lanes 2 and 5; CFG-T2 admits 60,060 of 60,060; +1 mutants refused", window="x in [-30030,30030); mutants on [0,30030)"),
    C(R + "0025", lanes=["3", "7"], family="tray carrier 21 (second repacking {10,21,143})", test="N3.6", result="holds: carrier 21 hooks lanes 3 and 7; [10,21] alone is refused missing [11,13]", window="x in [-30030,30030); mutants on [0,30030)"),
    C(R + "0110", lanes=["7", "11", "13"], family="negative control: non-coprime carriers {4,6,10}", test="N3.1", result="holds as a negative control: {4,6,10} guards only lanes 2,3,5 and gives 60 distinct tuples of 30,030 (lanes 7, 11, 13 unguarded); coverage gate refuses with missing [7,11,13]", window=W_TRAY),
    C(Q + "0036", lanes=["2", "3", "7"], family="+1 side of the tri-tray stays internal", test="N3.2", result="holds: 6+1 = 7, 35+1 = 36 = 2^2*3^2, 143+1 = 144 = 2^4*3^2 have supports inside {2,3,7}; for {10,21,143} the +1 supports are {2,3,11}", window="neighbours of the carriers; S6-smoothness of n in [1,100000] by two methods"),
    C(Q + "0037", lanes=["2"], family="exterior star-anchor prime 17 (order-34 exit, A = 60,061 = 2M+1)", test="N3.3", result="holds: 34 = 2*17 needs sister_for = 17: refused under CFG-A, exact over 510,510 states under CFG-X(34); with the source anchor 60,061 (CFG-Z) 34 is read exactly on a 260,034-state shard and K_star(A,2,1) = floor(x/M) mod 60,061 with 0 mismatches", window="full period 510,510; CFG-Z shard 260,034 states covering 144 per million of the period 1,803,631,830"),
    C(Q + "0183", lanes=["2"], family="exterior star-anchor prime 71, twin-prime partner of 73", test="N3.3", result="holds: 142 = 2*71 needs sister_for = 71: refused under CFG-A, exact over 2,132,130 states under CFG-X(142); 71 and 73 are both prime and differ by 2", window="full period 2,132,130 states"),
    C(Q + "0037", lanes=["5", "2"], family="twin: 73 (twin partner of 71) factors 365 = 5*73 and 584 = 2^3*73", test="N3.2", result="holds: 365 = 5*73, 584 = 2^3*73; 73 prime, 71 prime, 73-71 = 2", window="arithmetic"),
    C(R + "0113", lanes=["5", "2"], family="lock modulus 73 between sisters 365 and 584 (73 does not divide M)", test="N3.10", result="holds: the (365,584) lock mod 73 holds on all 289,369,080 addresses, is independent of the shell locks, and a 584+4 shift breaks only it (at 289,369,080 addresses)", window="x in [0,289,369,080)"),
    C(R + "0111", lanes=["2", "5", "13"], family="sister 260 (gcd with M = 130)", test="N3.7", result="holds: 260 hooks lanes 2,5,13; dropping it alone leaves coverage intact (admitted)", window="CFG-A preflight; five single-sister drops"),
    C(R + "0111", lanes=["5"], family="sister 365 (gcd with M = 5)", test="N3.7", result="holds: 365 hooks lane 5; dropping it alone leaves coverage intact (260 also hooks 5)", window="CFG-A preflight; five single-sister drops"),
    C(R + "0111", lanes=["2"], family="sister 584 (gcd with M = 2)", test="N3.7", result="holds: 584 hooks lane 2; dropping it alone leaves coverage intact", window="CFG-A preflight; five single-sister drops"),
    C(R + "0111", lanes=["3", "7"], family="sister 819 (gcd with M = 273): the only sister hooking lanes 3 and 7", test="N3.7", result="holds: dropping 819 is refused at gate 3 with missing [3,7] (it hooks 3, 7, 13)", window="CFG-A preflight; five single-sister drops"),
    C(R + "0111", lanes=["11"], family="sister 242 (gcd with M = 22): the only sister hooking lane 11", test="N3.7", result="holds: dropping 242 is refused at gate 3 with missing [11] (it hooks 2 and 11)", window="CFG-A preflight; five single-sister drops"),
    C(R + "0093", lanes=["2", "3"], family="sister 1332 (gcd with M = 6) separates lanes 3 and 7", test="N3.9", result="holds: with 1332 the six lane hook signatures are pairwise distinct and equal the baseline lists; the five sisters alone give lanes 3 and 7 the same signature [819]", window="CFG-B preflight; 15 pairs"),
    C(R + "0113", lanes=["2"], family="pair lock mod 4 = 2^2 (260,584; 260,1332; 584,1332)", test="N3.8", result="holds: (260,584) mod 4 in the five-sister schedule; independent of the shell locks (4 does not divide M); a 584+146 shift breaks only it at all 289,369,080 addresses", window="all 10 pairs; full period L"),
    C(R + "0113", lanes=["3"], family="pair lock mod 9 = 3^2 (819,1332)", test="N3.9", result="not observed with the five sisters: mod 9 occurs only with 1332 (gcd(819,1332) = 9); with 1332 the CFG-B lock set equals the document's {2,4,5,9,13,73}", window="all 15 CFG-B pairs"),
    C(R + "0113", lanes=["13"], family="pair lock mod 13 (260,819)", test="N3.8", result="holds: gcd(260,819) = 13, implied by the shell locks (13 divides M)", window="all 10 pairs"),
    C(R + "0113", lanes=["5"], family="pair lock mod 5 (260,365)", test="N3.8", result="holds: gcd(260,365) = 5, implied by the shell locks (5 divides M)", window="all 10 pairs"),
    C(R + "0113", lanes=["2"], family="pair lock mod 2 (260,242; 584,242)", test="N3.8", result="holds: two pairs give mod 2 (the document's list has one mod 2 and one mod 9 where the five sisters give two mod 2)", window="all 10 pairs"),
    C(Q + "0034", lanes=["11"], family="77 and 143 share lane 11 (shared-quotient pullback 1,001)", test="N3.13", result="holds: 1,001 of 11,011 pairs compatible mod 11; image of x in [0,1001) equals the compatible set; lcm(30,1001) = 30,030", window="all 11,011 pairs"),
    C(R + "0085", family="composite floor drop identity floor(X/d) mod b = (X mod (d*b)) // d (Theorem 4, T31)", lanes=["2", "11"], test="N3.14", result="holds: 0 violations in 4,034,400 exhaustive triples (621 shared-factor pairs included) and 100,000 big-X samples; mutants M1, M2, M3 fail on 3,773,640 / 3,837,600 / 2,012,400", window="d, b in [1,40], X in [-3db,3db); 100,000 LCG triples up to 2^256"),
    C(R + "0049", family="dispatcher routes: unit-inverse route (gcd 1) and lift route", test="N3.15", result="holds: pow(d,-1,b) defined on 979 pairs and ValueError on 621; unit-inverse route and lift route agree with the oracle on every defined pair (2,369,142 and 4,034,400 triples)", window="d, b in [1,40], X in [-3db,3db)", lanes=["2", "11"]),
    C(R + "0114", lanes=["2", "11"], family="shared-factor floor-drop pairs (gcd 2, 11, 22)", test="N3.17", result="holds: 0 mismatches over the full joint periods for the readable shared-factor pairs of 242 (330,330 states) and 260 (60,060 states); omit-winding mutant wrong on exactly P(h-1)/h", window="full signed periods under CFG-A"),
    C(Q + "0077", lanes=["2", "11"], family="target 484 (gcd with M = 22): row 'coupled sisters 4 and 121'", test="N3.18", result="holds in part: under the single-sister contract rule 484 is refused under CFG-A (pooled rule would admit: 22 divides 9,636) and exact over 660,660 states x 9 pairs once a sister 484 is declared; the coupled sisters 4 and 121 were not declared here (DAG N3-D3)", window="CFG-A refusal; CFG-C full period 660,660"),
    C(R + "0090", family="star readings A_ADJ = 30,031 and A_LOW = 30,029 inside cfg.R", lanes=["2", "3", "5", "7", "11", "13"], test="N3.7", result="holds: contract cfg.R for CFG-A = 8,689,753,462,764 = 9,636 x 30,031 x 30,029; the baseline names A_ADJ only while the contract also carries A_LOW", window="CFG-A preflight"),
    C(Q + "0100", lanes=["2", "3"], family="36 = 35+1 hinge shell", test="N3.3", result="holds: 36 = 2^2*3^2 is S6-smooth (+1 closure) but needs sister_for(36) = 36 (h = 6): refused under CFG-A, exact over 180,180 states under CFG-X(36); the claim about 37 is not tested here", window="full period 180,180 states"),
    C(R + "0110", lanes=["2", "3", "5", "7", "11", "13"], family="reading B: star pair (M, M+1) and (M, M-1) as the +1 / -1 of the tray product", basis="HYPOTHESIS", test="N3.4", result="fails at: 30,031 = 59*509 is not S6-smooth (the +1 closure half); 30,029 is prime (the -1 exterior half holds)", window="arithmetic on 30,031 and 30,029"),
]

dag = [
    dict(id="N3-D1", claim="The ledger tests cited by the sources (T21, T07s, T31, T05, T06, T37) and the Rust files lifted_transduction.rs and rns_fhe.rs can be reproduced.",
         test="Obtain the ledger entries or the sources and rerun each cited count with the window the source states.",
         inputs="counts printed in N3.21: 26,064; 695,364; 24,342; 1,789,314 over 111 pairs; 105,760 of 190,368; also T37 (10,001 sources to 10^150)",
         gate="pass: every stated count reproduced with its own stated window; fail: a reproduced count differs (report both numbers)",
         status="BLOCKED", next="ask the owner for the ledger entries or the Rust sources; until then every statement is tested directly (N3.14 to N3.19)"),
    dict(id="N3-D2", claim="The stated T31 counts (695,364 shared-factor triples, 24,342 exact-division, 1,789,314 checks over 111 pairs, 105,760 of 190,368 refusals) come from a definable (d,b,X) window.",
         test="Find the window (range of d, b, X and which cases) for which the count equals the stated number, then recount it exactly.",
         inputs="own counts: 621 shared-factor pairs for d, b in [1,40]; 1,665,258 shared triples over [-3db,3db) with 78,804 d | X; 277,543 over [0,db) with 13,134 d | X",
         gate="pass: a stated window reproduces a stated count exactly; fail: no window the source states does",
         status="BLOCKED", next="owner states the windows; do not fit a window to the numbers after the fact"),
    dict(id="N3-D3", claim="The Winding Engine row for 484 (coupled sisters 4 and 121, pooled R = lcm(2,11) = 22) is read by the contract without a sister at 484.",
         test="Declare sisters 4 and 121 (with the five-sister schedule), preflight, and check cfg.readable(484) and State.transduce(484) against the single-sister rule.",
         inputs="CFG-A; sisters 4 (reduced 2) and 121 (reduced 11); target 484, h = 22",
         gate="pass: the contract refuses 484 and names sister_for(484) = 484 (neither 4 nor 121 covers h = 22 alone); fail: the contract admits 484 from the pair (then the no-join rule must be re-read)",
         status="PENDING", next="run as a registered test N3b if the owner wants the doc row settled; N3.16 and N3.18 already show the pooled rule and the contract differ on CFG-A. Unregistered exploration (tests/N3/_explore/e10.py, not evidence): with sisters 4 and 121 declared next to the five (preflight passes, reduced moduli [2,73,292,3,11,2,11]) cfg.readable(484) is False and State.transduce(484) raises gate 3 readability naming sister_for(484) = 484, while the pooled lcm 9,636 is divisible by 22"),
    dict(id="N3-D4", claim="The pairwise T05 lock gate is redundant with the T03f defect gate for single-reading constant shifts, and the blind-spot shifts are caught only by T03f.",
         test="Ablation copy of admit(): pairwise gate off, then pairwise and defect gates off, on every isolating and blind shift of CFG-A and CFG-B (N3.11).",
         inputs="CFG-A: 219 isolating, 13 blind shifts; CFG-B: 292 isolating, 47 blind shifts; 8 states each",
         gate="pass: pairwise-off refused at T03f for all, both-off admitted for all, blind shifts refused only at T03f; fail: any deviation",
         status="PASS", next="two-reading joint shifts (two sisters moved so that every pairwise lock still holds) are not tested; next test N3c if wanted"),
    dict(id="N3-D5", claim="The F1 shard and the 60,061 anchor shard extend to the full joint periods with 0 mismatches.",
         test="Shard deterministically over the full periods 330,330, 2,192,190, 8,768,760 (F1, 40 products shard-only) and 1,803,631,830 (CFG-Z), in runs under 20 minutes each.",
         inputs="N3.19 coverage: 177,411 of 330,330; 205,201 of 2,192,190; 208,873 of 8,768,760; N3.3 CFG-Z 260,015 of 1,803,631,830",
         gate="pass: 0 mismatches over every full period; fail: first mismatching x",
         status="PENDING", next="period 8,768,760 is about 2 minutes of ingest per pass; the 1,803,631,830 period is about 3.5 hours and needs shards"),
    dict(id="N3-D6", claim="Reading B (the brief's alternative): the tray product +1 = 30,031 closes inside S6 and product -1 = 30,029 leaves.",
         test="Factor 30,031 and 30,029 and test S6-smoothness by two methods (N3.4).",
         inputs="30,031 = 59*509; 30,029 prime; 60,061 = 17*3,533",
         gate="pass: both halves hold; fail: the +1 half fails",
         status="FAIL", next="owner confirms that the sentence means per-tray +/-1 (N3.2, N3.3 hold for that meaning); reading B is retired as a reading of the sources"),
    dict(id="N3-D7", claim="The document's R = 9,636 and L = 289,369,080 and the contract's cfg.R differ only by the two star readings 30,031 and 30,029.",
         test="Compare the five-sister lcm with cfg.R of CFG-A (N3.7).",
         inputs="R(five) = 9,636; cfg.R = 8,689,753,462,764",
         gate="pass: cfg.R = 9,636 x 30,031 x 30,029 exactly; fail: any other relation",
         status="PASS", next="state in the report which R the Phase 3 text means (sisters alone: 9,636); the contract's number also folds in the star readings A_ADJ and A_LOW"),
    dict(id="N3-D8", claim="The contract runs both star readings A_ADJ = 30,031 and A_LOW = 30,029, while the baseline text of rid 0090 names A_ADJ only.",
         test="Read cfg.R and the preflight R of every configuration (N3.7, N3.9).",
         inputs="CFG-A R = 8,689,753,462,764; CFG-T1 R = 901,800,899 = 30,031 x 30,029",
         gate="pass: every configuration's R contains both 30,031 and 30,029; fail: a configuration without one of them",
         status="PASS", next="name A_LOW in the baseline description if the owner wants the two texts to match"),
    dict(id="N3-D9", claim="Contract admission of every state of the full period of CFG-A.",
         test="Ingest and admit all 289,369,080 addresses in shards under 20 minutes each.",
         inputs="N3.12 shard 2,983,187 states (10,309 per million); N3.10 covers the lock statement over all addresses by arithmetic",
         gate="pass: 0 refusals of unmutated states over all 289,369,080; fail: first refused address",
         status="PENDING", next="about 35 minutes of ingest in total; shard it as 3 to 4 deterministic runs"),
]

frictions = [
    "The ledger test ids the sources cite (T21, T07s, T31, T05, T06, T37) and the Rust sources (lifted_transduction.rs, rns_fhe.rs) are not in the repository; every statement was tested directly.",
    "The brief's two-reading hypothesis for '+1 internal closure vs -1 exterior exits' (tray product +1 = 30,031 closing inside, tray product -1 = 30,029 leaving) is not what the sources mean; the +/-1 is per tray (6, 35, 143 -> 7, 36, 144 and 5, 34, 142). Reading B tested as a HYPOTHESIS and fails (30,031 = 59*509).",
    "'The -1 side opens exterior gateways' overgeneralizes: 6-1 = 5 is internal (the source says so), and for {10,21,143} only 142 = 2*71 is exterior (9 and 20 are internal).",
    "The document's R = 9,636 and L = 289,369,080 are the five-sister values; the contract's cfg.R for CFG-A is 8,689,753,462,764 = 9,636 x 30,031 x 30,029 (it folds in the star readings 30,031 and 30,029).",
    "The document's lock list (mod 4, 9, 13, 5, 2, 73) has 6 entries; the five-sister schedule gives {2,2,4,5,13,73}: mod 9 occurs only with 1332 (gcd(819,1332) = 9), and the document list equals the CFG-B lock set exactly.",
    "Target 484: the Winding Engine row reads it from coupled sisters 4 and 121 (pooled rule, 22 divides 9,636); the contract needs one reading whose own reduced modulus covers h = 22 (no join, A2), so 484 is refused under CFG-A and exact once a sister 484 is declared.",
    "The T31 counts (26,064; 695,364; 24,342; 1,789,314 over 111 pairs; 105,760 of 190,368) have no stated window and are not reproducible here.",
    "Theorem 4 in d55a71ce is stated for X >= 0; the Phase 3 text and the brief say all signed X. The signed claim holds (4,034,400 exhaustive triples, 100,000 big-X samples); a truncating remainder fails exactly on X < 0 (2,012,400 triples).",
    "The baseline configuration (rid 0090) names A_ADJ = 30,031 only; the contract also carries A_LOW = 30,029, the witness orientation.",
    "'X mod d.b' is read as X mod (d*b); read as (X mod d)*b it is wrong on 3,837,600 of 4,034,400 triples.",
    "The one-process sweep over the six-sister full period L(six) = 10,706,655,960 was not run; every pair lock depends on x only mod lcm(A_i,A_j), which divides it, and the per-pair full-period tables are exact (N3.10).",
]

recorded = [
    "partition census: every +1 neighbour S6-smooth in 53 of 203 partitions (10 of 90 three-carrier); the exterior primes met on the -1 side with the number of carriers each (17: 30, 19: 39, 71: 15, ..., 30,029: 1) are printed in out.txt",
    "isolating single-reading shifts: CFG-A 219 ((260,584) mod 4: 3, (365,584) mod 73: 216); CFG-B 292 ((365,584) mod 73: 216, (819,1332) mod 9: 76); blind shifts CFG-A 13, CFG-B 47",
    "F1 shard coverage: 36 products exhaustive (periods 30,030, 60,060, 90,090), 40 shard-only (330,330: 537,072 per million; 2,192,190: 93,605 per million; 8,768,760: 23,820 per million)",
    "pooled-only products (readable by the pooled rule, refused by the contract): 37 of 240 F1 pairs; the whole of n = 484 among F2",
    "wall-clock: 250,280 ms for the whole run (preflights 1,778 ms)",
]

result = dict(
    tid="N3",
    title="N3: Phase 3, distributed composites of broken-up primes (tri-tray, schedule, composite floor drop)",
    run_kind="CRAM run",
    prereg_sha256=sha,
    criteria=criteria,
    recorded=recorded,
    connections=connections,
    dag=dag,
    frictions=frictions,
)
json.dump(result, open(T + "/result.json", "w", encoding="utf-8"), indent=1, ensure_ascii=True)
with open(CONN, "w", encoding="utf-8") as f:
    for c in connections:
        row = dict(tid="N3", **c)
        f.write(json.dumps(row, ensure_ascii=True) + "\n")
print("written", len(criteria), "criteria,", len(connections), "connections,", len(dag), "dag nodes, prereg", sha[:16])
