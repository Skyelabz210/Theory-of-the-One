"""Specification of the cylinder battery, part 2: CY1 to CY3 (the StarLift cylinder at the 36 | 37 star).
Same format as cy_spec.py: each node is (id, claim, window, gate, prediction, edge, laws); each DAG entry is (id, claim, test, gate, status, next).
The text below is hashed when a test is registered (tests/prereg.py register <CY>); after that it is never edited."""

KIND_OFFLINE = "offline exact-integer batch"
KIND_CRAM = "CRAM run"

T = {}

T["CY1"] = dict(
    title="adjacent-anchor winding law for every shell H, star anchors c*H +- 1, the joint step, observation fibres and readability at 36 | 37",
    kind=KIND_OFFLINE,
    frame_note=("Offline exact-integer batch. K-Elimination is the owner's already tested law and is applied here, not re-tested: nodes CY1.1 to CY1.3 are oracle-fidelity checks of the K reads that the later nodes use "
                "(the cylinder is one shell H among 2..200; nothing in them needs A = H + 1 to be prime). Every check compares a residue-side formula with the integer oracle (floor division), for signed X. "
                "CY1.4(b) describes where the oracle's K moves; it is not a carry trigger used by any CRAM path (the contract forbids lane-wrap triggers); CY1.4(a) is the Update Law at the cylinder: both readings step by the same integer and K is re-derived."),
    nodes=[
        ("CY1.1", "Proposition 1 of the paper: for A = H + 1 and X = H*K + r (K = X // H, r = X % H), s = X % A satisfies K = r - s (mod A). Prime or composite A alike.",
         "every H in 2..200 and every X in [-2H(H+1), 2H(H+1)) (signed): 10,827,192 pairs (H, X). Vacuity guard: two mutants of the identity are run on the same window, (m1) the opposite orientation K = s - r and (m2) s read mod H + 2 instead of H + 1, and each must disagree with the oracle at one pair or more",
         "zero exceptions, the printed pair count equals 10,827,192, and each mutant disagrees at one pair or more (the printed disagreement counts are recorded)", "PASS", dict(lanes=[], family="none"),
         ["Proposition 1", "adjacent-anchor", "K-Elimination", "StarLift"]),
        ("CY1.2", "Predecessor anchor B = H - 1 (H >= 3): K = s_B - r (mod B) with s_B = X % B.",
         "every H in 3..200 and every X in [-2H(H-1), 2H(H-1)) (signed): 10,666,392 pairs (H, X). Vacuity guard: the mutant K = r - s (the adjacent orientation applied at the predecessor) is run on the same window and must disagree with the oracle at one pair or more",
         "zero exceptions, the printed pair count equals 10,666,392, and the mutant disagrees at one pair or more", "PASS", dict(lanes=[], family="none"),
         ["predecessor", "Proposition 1", "star anchor"]),
        ("CY1.3", "The contract's star-anchor law at shell H: for A = c*H + e (e = +1 or -1, A >= 2), K = e*c*(r - s) (mod A); and the inverse of H is read by inspection: H * (-e*c) = 1 (mod A). At c = 1, e = +1, H = 36 this is the cylinder: 36 * 36 = 1,296 = 35 * 37 + 1.",
         "H in 2..40, c in 1..6, e in {+1, -1} with A >= 2 (467 triples), every X in [-2HA, 2HA) (signed): 3,719,344 pairs; the inspection law on all 467 triples. Vacuity guard: the mutants (m1) K = c*(r - s) (the sign e dropped) and (m2) K = e*(r - s) (the factor c dropped) are run on the same window and each must disagree at one pair or more",
         "zero exceptions, pair count 3,719,344, 467 triples, gcd(H, A) = 1 on all of them, and each mutant disagrees at one pair or more", "PASS", dict(lanes=[11], family="none"), ["star anchor", "K-Elimination", "inspection", "StarLift"]),
        ("CY1.4", "(a) Update Law at the cylinder: if both readings (r = X mod H, s = X mod (H+1)) are stepped by the same integer v, each reduced mod its own modulus, then K re-derived as (r - s) mod (H+1) equals the oracle K(X + v) mod (H+1). "
                  "(b) The oracle's K = X // H changes by exactly one under a unit step iff r = H - 1, and by zero otherwise (the paper's 'only at r = 35' at H = 36).",
         "(a) H in 2..100, v in [-(2H+1), 2H+1], X in [-3H, 3H): 8,211,258 triples; (b) H in 2..100, X in [-3H, 3H): 30,294 pairs. Vacuity guard: (m1) the single-tray step, in which the 37-reading is not stepped (the cylinder form of the contract's T08b), and (m2) the step law 'K changes iff r = H - 2' are run on the same windows and each must disagree at one triple or pair or more",
         "zero exceptions in both parts, both counts equal the numbers stated, and each mutant disagrees at one triple or pair or more", "PASS", dict(lanes=[], family="none"),
         ["Update Law", "unit step", "carry", "K changes", "lane-wrap"]),
        ("CY1.5", "Observation fibres at 36 | 37: O(X) = (X mod 36, X mod 37) has period 1,332; K mod 37 is a function of O; K itself is not (K(X + 1332) = K(X) + 37); and X mod b is a function of O exactly for the 18 divisors b of 1,332.",
         "X in [-3000, 3000), b in 1..3000 (a dictionary from O to X mod b is built for every b)", "the set of b for which X mod b is a function of O equals {1,2,3,4,6,9,12,18,36,37,74,111,148,222,333,444,666,1332}; K mod 37 is a function of O; K(X + 1332) - K(X) = 37 for every X in the window",
         "PASS", dict(lanes=[2, 3], family="none"), ["fibre", "observation", "constant on its fibres", "depth and precision"]),
        ("CY1.6", "The contract's readability rule carried to the cylinder (shell 36, one anchor 37 with d = gcd(36, 37) = 1): a target b is readable iff h_b = b / gcd(36, b) divides 37, that is h_b is 1 or 37; this set equals the 18 divisors of 1,332 found by the fibre test of CY1.5.",
         "b in 1..3000", "the two sets are equal and have 18 members", "PASS", dict(lanes=[2, 3], family="none"), ["readab", "h_b", "transduction", "fifth operator"]),
        ("CY1.7", "The paper's warning that saturating subtraction is invalid, quantified: over the 1,332 states X in [0, 1332), max(0, r - s) differs from the class (r - s) mod 37 exactly at the states with r < s, and there are 666 of them (exactly half); at the other 666 the two agree.",
         "the 1,332 states", "the set of states where they differ equals the set with r < s; both counts equal 666", "PASS", dict(lanes=[], family="none"), ["saturating", "signed", "ring subtraction"]),
    ],
    dag=[
        ("CY1-D1", "An identity failure in CY1.1 or CY1.3 is not expected; if one occurs it is an implementation error to find first", "rerun with the first failing (H, X) printed", "the failing pair printed", "OPEN", "fix the harness, then rerun under a new id (CY1b)"),
    ],
    frictions=[
        "CY1.5 and CY1.6 answer 'readable' for the two residues (36, 37) alone. Inside the 30,030 tray more targets are readable because the other lanes exist; CY2 measures that on the same X.",
        "K-Elimination is the owner's tested law; CY1.1 to CY1.3 are not offered as a new proof of it, only as a check that the implementation used here reads K correctly at 36 | 37 and at its neighbours.",
    ],
)

T["CY2"] = dict(
    title="the cylinder as sister trays 36, 37, 73, 1332 of the 30,030 tray, under the unchanged contract",
    kind=KIND_CRAM,
    frame_note=("CRAM run. The script loads S6 and sisters through the corrected contract module (AGENTS.md, read only) and calls cram_preflight.preflight for the configuration BEFORE any data: it prints the setup "
                "and runs the four controls T05, T08b, O8, T03f. Configuration A: sisters (260, 365, 584, 819, 242, 36, 37, 73, 1332), the agenda's five plus the cylinder's four. Configuration B: the same without 1332. "
                "Sisters 36 and 1332 overlap the tray (d = 6, lanes 2 and 3); sisters 37 and 73 are coprime (d = 1). Starting offset: each written state X as given (signed); no lane starts at 0 by choice. "
                "K reads: the cylinder winding from sisters 36 and 37, from sister 1332 by the division family, and the contract's overlapping-sister read at 1332; transductions to the targets listed. No carried register."),
    nodes=[
        ("CY2.0", "Preflight passes for configuration A and for configuration B: coverage holds (the union of guarded primes is S6, lanes 2 and 11 are hooked), all four controls run and pass, and the printed readability R equals the lcm of the reduced moduli computed here (including 30,031 and 30,029).",
         "the two configurations", "preflight returns without raising twice; R equals the independent lcm in both configurations, and that value is 321,520,878,122,268 for both (adding 1332 changes nothing: 222 divides the lcm already); the printed setup is part of out.txt", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["coverage", "controls", "T05", "T03f"]),
        ("CY2.1", "The cylinder winding K36 = (X // 36) mod 37 is read three ways and all agree for signed X: (A) (s36 - s37) mod 37 from the two sister readings; (B) (s1332 // 36) from the sister 1332 reading (the division family: floor(X/d) mod b from a reading at d*b); (C) the integer oracle.",
         "X in the union of: 40,000 values -10^7 + 500*i (i = 0..39,999), every X in [-700, 700], and X = 36m + t, 37m + t, 1332m + t for |m| <= 40, t in {-1, 0, 1}; the number of distinct X is 41,870. Vacuity guard: the opposite orientation (s37 - s36) mod 37 is run on the same X and must disagree with the oracle at one X or more",
         "41,870 distinct X, zero disagreements among the three reads at every X, no refusal at ingest, and the mutant disagrees at one X or more", "PASS", dict(lanes=[2, 3], family="none"), ["K-Elimination", "division", "floor(X/d)", "StarLift"]),
        ("CY2.2", "The contract's own overlapping-sister read K_overlap at each cylinder sister gives K_M mod a, where K_M = X // 30030 is the winding over the 30,030 shell: sister 36 (d = 6, a = 6), sister 37 (d = 1, a = 37), sister 73 (d = 1, a = 73) and sister 1332 (d = gcd(30030, 1332) = 6, a = 222, m = 5005).",
         "the same 41,870 X (all inside the first rung). Vacuity guard: the same read with the factor pow(M/d, -1, a) left out is run for each of the four sisters and must disagree with the oracle at one X or more",
         "equal to the oracle (X // 30030) mod a at every X for all four sisters, and each mutant disagrees at one X or more",
         "PASS", dict(lanes=[2, 3], family="none"), ["overlapping sister", "K mod a", "d = gcd"]),
        ("CY2.3", "Transduction (fifth operator) under configuration A: each target b with h_b = b / gcd(30030, b) covered by one reading returns X mod b exactly; each other target is refused by gate 3 with the message naming the sister to declare. "
                  "Predicted readable: all 18 divisors of 1,332, 73, 5, 7, 11, 13. Predicted refused: 2664 (declare a sister at 2664), 17, 19, 23, 29 (declare a sister at b).",
         "targets b in {1,2,3,4,6,9,12,18,36,37,74,111,148,222,333,444,666,1332, 73, 5, 7, 11, 13, 2664, 17, 19, 23, 29}; the X of CY2.1. Vacuity guard: for the refused target 2664 (h = 444) the formula is applied anyway with q = K mod 222 read from sister 1332 (the winding class it does not hold) and must disagree with the oracle at one X or more",
         "readable targets equal the oracle X mod b at every X; the refused set equals the predicted set; the declare-messages equal the stated numbers; the forced reading of 2664 disagrees at one X or more", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["transduction", "fifth operator", "readab"]),
        ("CY2.4", "Guard map. A reading of a cylinder sister shifted by +1, +36, +37 or +1332 (same source and event) is refused by exactly the gate that a model written from the contract's text predicts (first failing check in the order: SameSource, lane agreement, "
                  "lock with the shell reading mod d, pairwise locks mod gcd in the order of the readings, defect check). In configuration A sisters 36, 37 and 1332 lock one another (gcd 36, 37, 36) and sister 73 is locked by 365 and 584, "
                  "so every shift that changes a residue is refused by T05 before the defect check; in configuration B (no 1332) a changed reading of sister 37 meets no lock (gcd 1 with every other reading) and is refused by T03f. A shift that is 0 modulo the sister's modulus is no change and is admitted. Predicted table (each cell over 200 states): configuration A, 16 cells: T05 in 11, admitted in the 5 null cells (36 with +36 and +1332; 37 with +37 and +1332; 1332 with +1332); "
                  "configuration B, 12 cells: T05 in 6 (36 with +1 and +37; 73 with +1, +36, +37, +1332), T03f in 2 (37 with +1 and +36), admitted in the 4 null cells (36 with +36 and +1332; 37 with +37 and +1332). "
                  "In mutants: A 3,200 = 2,200 T05 + 1,000 admitted; B 2,400 = 1,200 T05 + 400 T03f + 800 admitted.",
         "sisters 36, 37, 73, 1332 (A) and 36, 37, 73 (B) x four shifts (+1, +36, +37, +1332) x 200 states X = -2*10^8 + 2,000,003*i (i = 0..199); the table (sister, shift, gate) is printed",
         "the actual gate equals the model's gate in all cells and states, the totals equal the predicted ones, no shifted reading that changes a residue is admitted, and null shifts are admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T03f", "T05", "guard", "off-by-one", "defect"]),
        ("CY2.5", "X and X + 1332 have identical readings on sisters 36, 37 and 1332 and on lanes 2 and 3 (1332 = 4 x 9 x 37), and are separated by lanes 5, 7, 11 and 13 (1332 mod 5, 7, 11, 13 = 2, 2, 1, 6).",
         "5,000 values X = -10^7 + 4,001*i (i = 0..4,999)", "lanes 2 and 3 and sisters 36, 37, 1332 never differ; lanes 5, 7, 11, 13 always differ", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["identical readings", "X+1332", "different integer windings"]),
    ],
    dag=[
        ("CY2-D1", "If CY2.0 fails coverage for a configuration, the failing gate names the missing lane; sisters are then re-declared, never the Safe Basis", "the preflight output", "the named gate", "OPEN", "add the sister the gate names (sister_for)"),
    ],
    frictions=[
        "The contract's text fixes the star pair at (30,030, 30,031). A star at (36, 37) is not in that text. Here (36, 37) enters only as two sister readings of the 30,030 tray (36 with d = 6, 37 with d = 1), which the contract allows; "
        "the local star pair (36, 37) with its own lift is tested in CY3 as an analogue, labelled as such.",
        "Shell 36 = 4 x 9 carries prime powers. As a sister that is allowed (sisters take arbitrary moduli); the primary lanes stay the primes 2 and 3.",
        "The contract says a coprime sister is guarded by SameSource and the defect check. When an overlapping sister shares its prime (37 with 1332, 73 with 365 and 584) the pairwise lock refuses first; CY2.4 shows both cases, it does not question the contract.",
    ],
)

T["CY2b"] = dict(
    title="follow-up to CY2.2: a valid mutant for the K_overlap guard at sister 36",
    kind=KIND_CRAM,
    frame_note=("CRAM run. Follow-up of CY2, whose node CY2.2 failed one gate because its registered vacuity guard was wrong for sister 36 (my preregistration error, recorded in CY2/result.json): at sister 36 the factor pow(M/d, -1, a) is pow(5005, -1, 6) = 1, so leaving it out changes nothing. "
                "Here the guard at sister 36 is a mutant that does differ from the true read: the factor replaced by -1 (that is 5 mod 6). Configuration A of CY2 (sisters 260, 365, 584, 819, 242, 36, 37, 73, 1332) is loaded through the unchanged contract module and cram_preflight.preflight runs the four controls first. "
                "Starting offset: each written state X as given. K is derived at the read."),
    nodes=[
        ("CY2b.1", "K_overlap at sister 36 equals (X // 30030) mod 6 at every X (no inverse is needed there: M/d = 5005 = 1 mod 6, so the factor is 1), and the mutant with the factor replaced by -1 (5 mod 6) disagrees with the oracle exactly at the X whose K_M = X // 30030 is not 0 or 3 mod 6 (because -q = q mod 6 only for q = 0 or 3), with the count of such X taken independently from the oracle.",
         "the 41,870 X of CY2.1 (all inside the first rung)", "zero exceptions to K_overlap = oracle; pow(5005, -1, 6) = 1; the set of X where the mutant disagrees equals the set of X with (X // 30030) mod 6 not in {0, 3}; that set is not empty", "PASS", dict(lanes=[2, 3], family="none"),
         ["overlapping sister", "K mod a", "inverse", "StarLift"]),
    ],
    dag=[],
    frictions=["The mutant is a different one from the registered guard of CY2.2; CY2.2 keeps its recorded FAIL."],
)

T["CY3"] = dict(
    title="the local star pair (36, 37): analogue of the contract, its controls, exhaustive states, the P-1 witness classes, the first lift",
    kind=KIND_CRAM,
    frame_note=("CRAM run. The contract module is loaded unchanged and cram_preflight.preflight runs first with the four controls (configuration: the agenda's five sisters). The local star (36, 37) is then tested with an ANALOGUE: the contract's own source text with exactly two lines replaced "
                "(S6 = (2, 3) and M = 36), executed in memory; the two replaced lines are printed and the contract file is never written. The analogue is not the contract: shell 36 = 2^2 x 3^2 is not squarefree, the contract's Config demands lane 11 (which M = 36 does not have) "
                "and its run_controls demands 30,030 distinct primary tuples, so neither can run at M = 36; the analogue is built with a minimal stand-in for Config (sisters and extension lanes only) and its four controls are written again in CY3.2 from the contract's definitions and run BEFORE any analogue data is read. "
                "Starting offset: each written state X as given; no lane starts at 0 by choice. K reads: K_signed over the active pair, boundary_X at the I/O boundary; no transduction in this test. "
                "Hedge converted into a test: the contract's sentence 'a wrong reading at P + 1 always shows at P - 1, whatever the sisters are'. Derivation made before the run, written here so that the run can contradict it. "
                "Write X = (P+1)*q + a (0 <= a <= P) and shift the anchor reading to a' = a + d' (d' = a' - a as integers, d' != 0). The defect check uses kappa = signed((g - a') mod P) = q - d' + P*j with j in {-1, 0, 1} (j is fixed by the signed window [-P/2, P/2 - 1]); "
                "a view of modulus m then reads D_m = P*(d' - (P+1)*j) (mod m). For the witness m = P - 1 this is D = d' - 2j (mod P - 1), so a shifted anchor is admitted by the witness alone exactly when d' = 2j (mod P - 1); inside the window that happens only at its edge: "
                "(A) d' = +(P - 1), q = K_max, which needs a in {0, 1}; (B) d' = -2, q in {K_max - 1, K_max}, which needs a >= 2; (C) d' = +2, q = -K_max, which needs a <= P - 2; here K_max = P/2 - 1 and the window holds the K in [-K_max, K_max]. "
                "The class sizes are 2, 3P/2 - 2 and P/2, so 2P in all (72 at P = 36, 2,664 at P = 1,332, 60,060 at P = 30,030). A shifted witness reading is always refused (D = its shift, not 0 mod P - 1). "
                "At the lifted rung the contract's state keeps the base witness (35) as a second view besides the new witness (1,331); D_35 = 2*(d' - 3j) (mod 35) is not 0 on any of the 2,664 states of the witness-only classes, so the natural state is predicted to admit none of them; "
                "to see the witness of the lifted rung alone the base reading is replaced by a reading mod 1 (no information, a degenerate view the contract's data structure accepts); that substitution is a device of this test and is printed as such."),
    nodes=[
        ("CY3.0", "Preflight passes for the agenda's five sisters (260, 365, 584, 819, 242) and the four controls run and pass: the configuration the analogue is compared with.",
         "the configuration", "preflight returns without raising", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["controls", "T05", "T08b", "O8", "T03f"]),
        ("CY3.1", "Construction and fidelity of the analogue: (a) its source differs from the contract's source in exactly two lines (the S6 line and the M line), and the line count is the same; (b) the same in-memory loader run on the UNCHANGED source gives a module that agrees with the contract module "
                  "on K_signed, boundary_X, the bound rung and the outcome (the gate that refuses, or admission) of every single-reading mutant (+1, and a foreign-source splice, on each reading present: the six lanes, the shell, the 30,031 and 30,029 readings, each of the five sisters, and each reading of the lifted star when there is one).",
         "3,000 values X = -10^15 + 666,666,666,667*i (i = 0..2,999) and the 34 values s*10^n (n = 9, 12, ..., 57, that is 17 exponents; s = +1, -1; the contract's own list), 3,034 values in all; the number of mutants compared is printed",
         "exactly two differing lines and equal line counts, and zero disagreements in the K reads, the boundary read, the rung and the outcome of every mutant", "PASS", dict(lanes=[], family="none"), ["star pair", "lift", "K_signed", "boundary"]),
        ("CY3.2", "The four controls on the analogue (shell 36, sisters 4, 9, 12, 18 overlapping with d = 4, 9, 12, 18, and 11, 13 coprime to 36 and to the witness 35), run before any other analogue data: "
                  "T05, a +1 on each overlapping sister, is refused at (T05); T08b, every tray stepped by +1 (step_add) except one overlapping sister which stays, is refused at (T05); "
                  "O8, a foreign-source splice on the 37 reading, the 35 reading and the readings of 11 and 13, is refused at (O8); T03f, +1 on the same four readings (nothing else locks them), is refused at (T03f); "
                  "+1 on each reading of the lifted star (1,332, 1,333 and 1,331 readings; 40 states beyond rung 0) is refused at gate 4 (T05 or T03f, as in the contract's own control); the null mutants (shift by 36 on the shell reading, by 37 on the 37 reading) are admitted.",
         "210 states X = -612 + 6*i (i = 0..209, all inside rung 0) for T05 (840 mutants), T08b (840), O8 (840), T03f (840) and the null mutants (420); 40 states X = 7,000 + 21,001*i (i = 0..39, beyond rung 0) for the lifted pair (120 mutants)",
         "every control mutant is refused at the stated gate (T05 840, T08b 840, O8 840, T03f 840, lifted pair 120 in all) and all 420 null mutants are admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T05", "T08b", "O8", "T03f", "negative control"]),
        ("CY3.3", "Rung 0 of the cylinder is exact and exhaustive: for every X in [-648, 683] (the 1,332 states of one period) the readings g = X mod 36 and a = X mod 37 give signed((g - a) mod 37) = X // 36 and X = g + 36*K; "
                  "the analogue binds rung 0 for the 1,260 states with |K| <= 17 and rung 1 for the 72 states with |K| = 18 (the contract's window is -P//2 < K < P//2), and boundary_X returns X for all 1,332.",
         "all 1,332 states", "zero failures; 1,260 states bound at rung 0 and 72 at rung 1", "PASS", dict(lanes=[2, 3], family="none"), ["StarLift", "K-Elimination", "boundary", "signed"]),
        ("CY3.4", "The P - 1 witness at rung 0 of the cylinder, with the witness (35) as the only view: a shifted reading of the 37-anchor is admitted in exactly 72 of the 45,360 mutants (class A 2, class B 52, class C 18) and refused in all others; "
                  "the formula D = d' - 2j (mod 35) predicts admission or refusal correctly in all 45,360; the independent model of the defect check (written from the contract's text, no contract code) gives the same verdict as the analogue on every mutant; "
                  "a shifted reading of the 35-witness (shifts 1..34) is refused in all 42,840 mutants.",
         "every X in [-612, 647] (1,260 states) x anchor shifts 1..36 (45,360 mutants) and witness shifts 1..34 (42,840 mutants)", "admitted anchor mutants = 72 with class sizes 2, 52, 18; formula correct in all 45,360; model equal to the analogue in all 88,200 mutants; admitted witness mutants = 0",
         "PASS", dict(lanes=[], family="none"), ["witness", "P - 1", "wrong reading", "defect"]),
        ("CY3.5", "The first lift is exact and exhaustive: for every X in rung 1 of the cylinder (P = 1,332, anchor 1,333, witness 1,331; K in [-665, 665]) boundary_X recovers X; ingest binds rung 0 exactly when |X // 36| <= 17 and rung 1 otherwise "
                  "(an independent test of 'the smallest rung whose window holds X'); the number of distinct K values read by the lifted pair is 1,331 = 11^3 = P - 1.",
         "all 1,772,892 states X in [-885,780, 887,111]", "zero failures; 1,260 states bound at rung 0 and 1,771,632 at rung 1; 1,331 distinct K values", "PASS", dict(lanes=[11], family="none"), ["lift", "star pair", "P_t", "rung", "tower"]),
        ("CY3.6", "The P - 1 witness at rung 1. (S1) the natural analogue state, with views 35 and 1,331: every anchor-shift mutant at the edge is refused (0 admitted of 5,329,332), and so are the sample mutants (0 of 141,029). "
                  "(S2) the witness 1,331 isolated (the base reading replaced by a reading mod 1, a device of this test): the admitted mutants are exactly the classes A (2 states), B (1,996) and C (666), 2,664 = 2 x 1,332 in all at the edge states, and in the sample exactly those that the class definitions contain; "
                  "the independent model gives the S2 verdict on every mutant; the formula D = d' - 2j (mod 1,331) is correct in every mutant tested.",
         "all 4,001 states with q = X // 1,333 in {-665, -664, 664, 665} x every anchor shift 1..1,332 (5,329,332 mutants per scenario); plus the 20,147 states X = -885,780 + 88*i (i = 0..20,146) x shifts {1, 2, 3, 36, 37, 1331, 1332} (141,029 mutants per scenario)",
         "S1 admitted 0 and 0; S2 admitted 2,664 with class sizes 2, 1,996, 666 at the edge, and the sample's admitted set equals the class-predicted set; model equal to the analogue in all S2 mutants; formula correct in all", "PASS", dict(lanes=[11], family="none"), ["witness", "P - 1", "lift"]),
        ("CY3.7", "The same classes at the contract's own star (P = 30,030, unchanged contract, preflight run first for each configuration): with the single sister 30,030 (a reading equal to the shell reading, which passes the coverage gate and adds no defect information) the witness 30,029 is the only informative view "
                  "and the admitted anchor-shift mutants include the 60,060 = 2 x 30,030 predicted ones: class A (2), B (45,043), C (15,015); with the agenda's five sisters (260, 365, 584, 819, 242) every one of these 60,060 mutants is refused, "
                  "at the defect of the first sister in the configuration's order whose modulus does not divide 30,030 x 30,029 (here 260), as the formula D_m = 30,030*(d' - 30,031*j) mod m says; completeness of the three classes at 30,030 is not tested here (the window has 9 x 10^8 states): it rests on the algebra, which CY3.4, CY3.6 and CY3.9 test exhaustively at P = 36 and P = 1,332 and for every even P up to 100.",
         "the 60,060 predicted (X, shift) pairs, and 2,000 other states X = -4.5*10^8 + 450,000*i (i = 0..1,999) x shifts {1, 2, 30,029, 30,030} (8,000 mutants), under both configurations",
         "under the single sister all 60,060 predicted mutants are admitted (classes 2, 45,043, 15,015) and none of the 8,000 other mutants; under the five sisters none of the 68,060 is admitted and the refusing sister is 260 each time", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["witness", "P - 1", "sisters", "wrong reading"]),
        ("CY3.8", "Two independent decoders of K agree inside every window: the anchor read signed((g - a) mod (P+1)) and the witness read signed((low - g) mod (P-1)) both equal X // P; and for even P the window -P//2 < K < P//2 holds exactly P - 1 values of K, so the witness alone decodes K one-to-one (35 values at P = 36, 1,331 at P = 1,332, 30,029 at P = 30,030).",
         "every X of the rung-0 window of 36 (1,260), every X of the rung-1 window (1,772,892 states, the 1,260 included), and the 100,000 states X = -4.5*10^8 + 9,000*i (i = 0..99,999) of the 30,030 window (through the contract module)",
         "zero disagreements; the window sizes counted from the definition are 35, 1,331 and 30,029; the distinct K values seen are 35 and 1,331 in the two exhaustive windows", "PASS", dict(lanes=[11], family="none"), ["predecessor", "Proposition 1", "witness", "window"]),
        ("CY3.9", "The class sizes at every even shell by an independent model (the defect check written from the contract's text, no contract code): for every even P in 4, 6, ..., 100, over every X of the window and every shift 1..P, the admitted single-anchor-shift mutants with the witness P - 1 as the only view are exactly 2P, "
                  "split into classes of sizes 2, 3P/2 - 2 and P/2 by (d', q, a) as defined above; at P = 36 the model's admitted set equals the analogue's set of CY3.4.",
         "even P from 4 to 100 (49 values); X over the window of each P; shifts 1..P; the number of mutants examined is the sum over P of (P - 1)*P*P, which is 12,833,296",
         "for all 49 values of P the admitted count is 2P with the class sizes (2, 3P/2 - 2, P/2), 12,833,296 mutants are examined, and the P = 36 sets are equal", "PASS", dict(lanes=[], family="none"), ["witness", "P - 1", "even shell"]),
    ],
    dag=[
        ("CY3-D1", "Hedge in the contract text: 'a wrong reading at P + 1 always shows at P - 1, whatever the sisters are'. Converted into CY3.4, CY3.6, CY3.7 and CY3.9 with a derived prediction.", "exhaustive edge tests and the closed-form classes",
         "classes A, B, C and the count 2P are reproduced exactly, or the differences are listed", "OPEN", "report to the owner as a qualifier (window edge; sisters whose modulus divides P(P-1) add nothing; the lifted rung is protected by the base witness); the owner decides whether the contract text needs it"),
        ("CY3-D2", "If the derived count differs from 2P, the derivation (not the contract) is wrong: list the admitted (X, shift) pairs not in classes A, B, C and re-derive", "the printed difference", "empty difference", "OPEN", "a follow-up test CY3b with the corrected derivation"),
        ("CY3-D3", "Which sisters close the exceptions at P = 30,030: those with m not dividing 30,030 * 30,029", "CY3.7 and the formula", "the refusing sister named for every mutant", "OPEN", "state as a design note for sister selection"),
        ("CY3-D4", "What the base witness adds at the lifted rung (CY3.6 S1 against S2): the pair of witnesses 35 and 1,331 together refuse what each leaves open", "CY3.6", "S1 admits none while S2 admits 2,664", "OPEN", "state as a design note; a general statement for every lift is the algebra D_m = P(d' - (P+1)j) mod m for each view m"),
    ],
    frictions=[
        "The analogue is the contract's own code with two lines replaced (S6 = (2, 3), M = 36), plus a stand-in for Config. It is trusted only as far as CY3.1 shows that the loader reproduces the contract when given the contract's own constants; it is not the contract and is not offered as a CRAM run of the Safe Basis.",
        "The contract's sentence says 'whatever the sisters are'. CY3.4 and CY3.6 (S2) use no other informative view, which is the strictest reading; CY3.7 adds the agenda's sisters. The contract's four controls shift a reading by +1, which the witness always refuses; the edge classes need shifts that make d' = +-2 or +-(P - 1), so they are outside what the four controls exercise. This is reported as a qualifier, not as a failure of the contract.",
        "The contract's window is -P//2 < K < P//2, which excludes K = +-P/2; for P = 36 the 72 states with K = +-18 are bound to rung 1 by ingest although the 37-reading alone could still decode them.",
        "Shell 36 is not squarefree (2^2 x 3^2), so the contract's lanes 2 and 3 cover only the squarefree part of the shell; the shell reading itself is mod 36.",
        "The mod-1 reading of CY3.6 (S2) is a device that removes the base witness from the view set; the contract's own state always keeps it, so S1 (the natural state) is the case that matters for the contract.",
    ],
)

T["CY3b"] = dict(
    title="follow-up to CY3.7: the corrected gate on which sister refuses the edge-class mutants at P = 30,030",
    kind=KIND_CRAM,
    frame_note=("CRAM run. Follow-up of CY3, whose node CY3.7 failed one gate through my own wording: the gate sentence 'the refusing sister is 260 each time' was written over all 68,060 mutants, while the claim sentence (and the facts) say 260 for the 60,060 class mutants only. "
                "The unchanged contract module is loaded by cram_preflight.preflight (agenda configuration: sisters 260, 365, 584, 819, 242) and the four controls run first. "
                "Honest status of this node: the split of the 8,000 other mutants ({260: 4,000, 365: 4,000}) was printed by CY3.7 before this node was written, so it restates a corrected gate and is not a blind prediction; what is new is the per-shift form of the prediction, "
                "worked out by hand from the formula D_m = P*(d' - (P+1)*j) mod m and then computed by a formula-only script (no contract code) before registering. "
                "Starting offset: each written state X as given; K is derived at the read."),
    nodes=[
        ("CY3b.1", "Under the agenda's five sisters (260, 365, 584, 819, 242, in this order, then the witness 30,029 as the contract's last view) every one of the 68,060 mutants of CY3.7 is refused at a defect, and the refusing sister is the first view in that order whose modulus does not divide 30,030*(d' - 30,031*j) (d' = a' - a, j the wrap of the signed kappa): "
                    "260 for all 60,060 class mutants; and for the 8,000 others 260 for the shifts 1 and 30,030 and 365 for the shifts 2 and 30,029 at every one of the 2,000 states. "
                    "A mutant that lists the views in the order 365, 260, 584, 819, 242, 30,029 names a different sister than the contract at 64,060 of the 68,060 mutants (the 60,060 class mutants and the 4,000 sample mutants with the shifts 1 and 30,030).",
         "the 60,060 class pairs (X, shift) of CY3.7, classes A 2, B 45,043, C 15,015, and the 8,000 pairs X = -4.5*10^8 + 450,000*i (i = 0..1,999) x shifts {1, 2, 30,029, 30,030}",
         "0 admitted; the refusing sister parsed from the contract's message equals the formula's first non-zero view in all 68,060; counts {260: 60,060} for the class mutants and {(1, 260): 2,000, (30,030, 260): 2,000, (2, 365): 2,000, (30,029, 365): 2,000} for the others; the reordered mutant differs at 64,060",
         "PASS", dict(lanes=[2, 5, 13, 3, 7, 11], family="none"), ["witness", "P - 1", "sisters", "wrong reading", "defect"]),
    ],
    dag=[],
    frictions=["CY3.7 keeps its recorded FAIL; CY3b.1 adds the corrected gate. The class split is the same one CY3.7 printed, so this node cannot count as independent confirmation of it."],
)
