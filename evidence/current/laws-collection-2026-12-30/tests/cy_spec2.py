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
         "every H in 2..200 and every X in [-2H(H+1), 2H(H+1)) (signed): 10,827,192 pairs (H, X)", "zero exceptions and the printed pair count equals 10,827,192", "PASS", dict(lanes=[], family="none"),
         ["Proposition 1", "adjacent-anchor", "K-Elimination", "StarLift"]),
        ("CY1.2", "Predecessor anchor B = H - 1 (H >= 3): K = s_B - r (mod B) with s_B = X % B.",
         "every H in 3..200 and every X in [-2H(H-1), 2H(H-1)) (signed): 10,666,392 pairs (H, X)", "zero exceptions and the printed pair count equals 10,666,392", "PASS", dict(lanes=[], family="none"),
         ["predecessor", "Proposition 1", "star anchor"]),
        ("CY1.3", "The contract's star-anchor law at shell H: for A = c*H + e (e = +1 or -1, A >= 2), K = e*c*(r - s) (mod A); and the inverse of H is read by inspection: H * (-e*c) = 1 (mod A). At c = 1, e = +1, H = 36 this is the cylinder: 36 * 36 = 1,296 = 35 * 37 + 1.",
         "H in 2..40, c in 1..6, e in {+1, -1} with A >= 2 (467 triples), every X in [-2HA, 2HA) (signed): 3,719,344 pairs; the inspection law on all 467 triples",
         "zero exceptions, pair count 3,719,344, 467 triples, and gcd(H, A) = 1 on all of them", "PASS", dict(lanes=[11], family="none"), ["star anchor", "K-Elimination", "inspection", "StarLift"]),
        ("CY1.4", "(a) Update Law at the cylinder: if both readings (r = X mod H, s = X mod (H+1)) are stepped by the same integer v, each reduced mod its own modulus, then K re-derived as (r - s) mod (H+1) equals the oracle K(X + v) mod (H+1). "
                  "(b) The oracle's K = X // H changes by exactly one under a unit step iff r = H - 1, and by zero otherwise (the paper's 'only at r = 35' at H = 36).",
         "(a) H in 2..100, v in [-(2H+1), 2H+1], X in [-3H, 3H): 8,211,258 triples; (b) H in 2..100, X in [-3H, 3H): 30,294 pairs", "zero exceptions in both parts and both counts equal the numbers stated", "PASS", dict(lanes=[], family="none"),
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
         "the two configurations", "preflight returns without raising twice; R equal to the independent lcm; the printed setup is part of out.txt", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["coverage", "controls", "T05", "T03f"]),
        ("CY2.1", "The cylinder winding K36 = (X // 36) mod 37 is read three ways and all agree for signed X: (A) (s36 - s37) mod 37 from the two sister readings; (B) (s1332 // 36) from the sister 1332 reading (the division family: floor(X/d) mod b from a reading at d*b); (C) the integer oracle.",
         "X in the union of: 40,000 values -10^7 + 500*i (i = 0..39,999), every X in [-700, 700], and X = 36m + t, 37m + t, 1332m + t for |m| <= 40, t in {-1, 0, 1}; the printed count is the number of distinct X",
         "zero disagreements among the three reads at every X", "PASS", dict(lanes=[2, 3], family="none"), ["K-Elimination", "division", "floor(X/d)", "StarLift"]),
        ("CY2.2", "The contract's own overlapping-sister read at sister 1332 (d = gcd(30030, 1332) = 6, a = 222, m = 5005) gives K_M mod 222, where K_M = X // 30030 is the winding over the 30,030 shell.",
         "the same X (all inside the first rung)", "equal to the oracle (X // 30030) mod 222 at every X", "PASS", dict(lanes=[2, 3], family="none"), ["overlapping sister", "K mod a", "d = gcd"]),
        ("CY2.3", "Transduction (fifth operator) under configuration A: each target b with h_b = b / gcd(30030, b) covered by one reading returns X mod b exactly; each other target is refused by gate 3 with the message naming the sister to declare. "
                  "Predicted readable: all 18 divisors of 1,332, 73, 5, 7, 11, 13. Predicted refused: 2664 (declare a sister at 2664), 17, 19, 23, 29 (declare a sister at b).",
         "targets b in {1,2,3,4,6,9,12,18,36,37,74,111,148,222,333,444,666,1332, 73, 5, 7, 11, 13, 2664, 17, 19, 23, 29}; the X of CY2.1",
         "readable targets equal the oracle X mod b at every X; the refused set equals the predicted set; the declare-messages equal the stated numbers", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["transduction", "fifth operator", "readab"]),
        ("CY2.4", "Guard map. A reading of a cylinder sister shifted by +1, +36, +37 or +1332 (same source and event) is refused by exactly the gate that a model written from the contract's text predicts (first failing check in the order: SameSource, lane agreement, "
                  "lock with the shell reading mod d, pairwise locks mod gcd in the order of the readings, defect check). In configuration A sisters 36, 37 and 1332 lock one another (gcd 36, 37, 36) and sister 73 is locked by 365 and 584, "
                  "so every shift that changes a residue is refused by T05 before the defect check; in configuration B (no 1332) a changed reading of sister 37 meets no lock (gcd 1 with every other reading) and is refused by T03f. A shift that is 0 modulo the sister's modulus is no change and is admitted.",
         "sisters 36, 37, 73, 1332 (A) and 36, 37, 73 (B) x four shifts x 200 states X = -2*10^8 + 2,000,003*i (i = 0..199); the table (sister, shift, gate) is printed",
         "the actual gate equals the model's gate in all cells and states; no shifted reading that changes a residue is admitted; null shifts are admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T03f", "T05", "guard", "off-by-one", "defect"]),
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

T["CY3"] = dict(
    title="the local star pair (36, 37): exhaustive states, the P-1 witness, the first lift, and the four controls as analogues",
    kind=KIND_CRAM,
    frame_note=("CRAM run. The contract module is loaded unchanged and preflight (the agenda's five sisters) runs first with the four controls. The local star (36, 37) is then tested with an ANALOGUE: the contract's own source text with exactly two lines changed "
                "(S6 = (2, 3) and M = 36), executed in memory; the two changed lines are printed as a diff against the contract and the contract file is never written. The analogue is not the contract: shell 36 = 2^2 x 3^2 is not squarefree, "
                "so the contract's own run_controls cannot run on it and the four controls are written again for the analogue in CY3.6 from the contract's definitions. "
                "Starting offset: each written state X as given; no lane starts at 0 by choice. K reads: K_signed over the active pair; no transduction in this test. Hedge converted into a test: the contract's sentence "
                "'a wrong reading at P + 1 always shows at P - 1, whatever the sisters are' is tested for a shifted anchor reading with the witness as the only view. Derivation made before the run (written here so that the run can contradict it): "
                "with q = X // (P+1), a = X mod (P+1), a shifted anchor reading a' = a + d' (d' = a' - a, integers) gives the signed winding k' = q - d' + P*j with j in {-1, 0, 1}, and the defect at the witness is D = d' - 2j (mod P - 1); "
                "so a shifted anchor is admitted exactly when d' = 2j (mod P - 1). That happens only at the edge of the window: (A) d' = +(P - 1), q = largest inside k, a in {0, 1}; (B) d' = -2, q in {K - 1, K}, a >= 2; (C) d' = +2, q = -K, a <= P - 2 "
                "(K = P/2 - 1). The number of admitted single-shift mutants is then 2P at every rung (72 at P = 36). A shifted witness reading is always refused."),
    nodes=[
        ("CY3.0", "Preflight passes for the agenda's five sisters (260, 365, 584, 819, 242) and the four controls run and pass: the configuration the analogue is compared with.",
         "the configuration", "preflight returns without raising", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["controls", "T05", "T08b", "O8", "T03f"]),
        ("CY3.1", "Construction and fidelity of the analogue: (a) the analogue's source differs from the contract's source in exactly two lines (S6 and M); (b) the same loader run with the contract's own two values gives a module that agrees with the contract module on K_signed, boundary_X, the bound rung "
                  "and the gate that refuses each of 30 mutants (+1 on the 30,031 reading, +1 on the 30,029 reading, foreign splice of each, +1 on a lane reading), at 3,000 signed X from -10^15 to 10^15 (past the first lift).",
         "3,000 values X = -10^15 + 666,666,666,667*i (i = 0..2,999) and 30 mutants each", "exactly two differing lines, and zero disagreements", "PASS", dict(lanes=[], family="none"), ["star pair", "lift", "K_signed", "boundary"]),
        ("CY3.2", "Rung 0 of the cylinder is exact and exhaustive: for every X in [-648, 683] (the 1,332 states of one period) the readings (g, a) = (X mod 36, X mod 37) give signed((g - a) mod 37) = X // 36 and X = g + 36*K; "
                  "the analogue binds rung 0 for the 1,260 states with |K| <= 17 and rung 1 for the 72 states with |K| = 18 (the contract's window is -P//2 < K < P//2), and boundary_X returns X for all 1,332.",
         "all 1,332 states", "zero failures; 1,260 states at rung 0 and 72 at rung 1", "PASS", dict(lanes=[2, 3], family="none"), ["StarLift", "K-Elimination", "boundary", "signed"]),
        ("CY3.3", "The P-1 witness at rung 0 of the cylinder, tested as derived above: with the witness (35) as the only view, a shifted reading of the 37-anchor is admitted in exactly 72 of the 45,360 mutants (class A 2, class B 52, class C 18) and refused in all others; "
                  "the formula D = d' - 2j (mod 35) predicts admit or refuse correctly in all 45,360; a shifted reading of the 35-witness (shifts 1..34) is refused in all 42,840 mutants.",
         "every X in [-612, 647] (1,260 states) x anchor shifts 1..36 (45,360 mutants) and witness shifts 1..34 (42,840 mutants)", "admitted anchor mutants = 72 with the class sizes 2, 52, 18; formula correct in all 45,360; admitted witness mutants = 0",
         "PASS", dict(lanes=[], family="none"), ["witness", "P - 1", "wrong reading", "defect"]),
        ("CY3.4", "The first lift is exact and exhaustive: for every X in rung 1 of the cylinder (P = 1332, anchor 1333, witness 1331; k in [-665, 665], X in [-885,780, 887,111]) boundary_X recovers X; ingest binds rung 0 inside the rung-0 window and rung 1 outside it, "
                  "and the bound rung is the smallest whose window holds X (independent test); the number of distinct K values read exactly by the lifted pair is 1,331 = 11^3 = P - 1.",
         "all 1,772,892 states X in [-885,780, 887,111]", "zero failures; 1,260 states bound at rung 0 and 1,771,632 at rung 1; 1,331 distinct K values at rung 1", "PASS", dict(lanes=[11], family="none"), ["lift", "star pair", "P_t", "rung", "tower"]),
        ("CY3.5", "The P-1 witness at rung 1, same derivation: with the witness (1331 = 11^3) as the only view, the admitted anchor-shift mutants are exactly the classes A (2 states), B (1,996 states) and C (666 states), 2,664 = 2 x 1,332 in all, and every other shift is refused; "
                  "the formula D = d' - 2j (mod 1331) predicts admit or refuse correctly in every mutant tested.",
         "all 4,001 states with q = X // 1333 in {-665, -664, 664, 665} x every anchor shift 1..1,332 (5,329,332 mutants); plus the 20,147 states X = -885,780 + 88*i x shifts {1, 2, 3, 36, 37, 1331, 1332} (141,029 mutants)",
         "admitted = 2,664 with class sizes 2, 1,996, 666 at the edge states; zero admitted among the interior-sample mutants; formula correct in all", "PASS", dict(lanes=[11], family="none"), ["witness", "P - 1", "lift"]),
        ("CY3.6", "The four controls as analogues on the cylinder analogue (sisters 4, 9, 12, 18 overlapping with d = gcd(36, a), and 5, 7 coprime): T05 incompatible pair, T08b single-tray step (all trays step +1 except one, which stays), O8 foreign-source splice on the 37 reading, the 35 reading and the readings of 5 and 7, "
                  "T03f off-by-one (+1) on the same d = 1 readings and on the lifted-pair readings; every control is refused at the gate it targets, and the null mutants (shift by 36 on the shell reading, by 37 on the 37 reading) are admitted.",
         "200 states X = -612 + 6*i (i = 0..209, those inside rung 0) for T05, T08b, O8, T03f and the null mutants; 40 states beyond rung 0 for the lifted-pair readings", "all four controls refuse at the targeted gate, all null mutants admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T05", "T08b", "O8", "T03f", "negative control"]),
        ("CY3.7", "The same witness derivation at the contract's own star (P = 30,030, unchanged contract, cram_preflight already passed): with the single sister 30,030 (a reading equal to the shell reading, which passes the coverage gate and adds no defect information) the admitted anchor-shift mutants are exactly classes A (2), B (45,043), C (15,015), 60,060 = 2 x 30,030 in all; "
                  "with the agenda's five sisters (260, 365, 584, 819, 242) every one of these 60,060 mutants is refused; and the sister that refuses is the one the formula D_m = 30,030 * (d' - 30,031*j) mod m names.",
         "the 60,060 predicted states, plus 2,000 other states X = -4.5*10^8 + 450,000*i (i = 0..1,999) x shifts {1, 2, 30,029, 30,030}", "admitted = 60,060 with the class sizes 2, 45,043, 15,015 under the single sister; 0 admitted under the five sisters; no admitted mutant among the other states",
         "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["witness", "P - 1", "sisters", "wrong reading"]),
        ("CY3.8", "Two independent decoders of K agree inside every window: the anchor read signed((g - a) mod (P+1)) and the witness read signed((low - g) mod (P-1)) both equal X // P; and for even P the window holds exactly P - 1 values of K, so the witness alone decodes K one-to-one (35 values at P = 36, 1,331 at P = 1332, 30,029 at P = 30,030).",
         "every X of the rung-0 window of 36 (1,260), every X of the rung-1 window (1,772,892 states, the 1,260 rung-0 states included), and 100,000 states X = -4.5*10^8 + 9,000*i of the 30,030 window", "zero disagreements; the numbers of distinct K values are 35, 1,331 and 30,029", "PASS", dict(lanes=[11], family="none"), ["predecessor", "Proposition 1", "witness", "window"]),
    ],
    dag=[
        ("CY3-D1", "Hedge in the contract text: 'a wrong reading at P + 1 always shows at P - 1, whatever the sisters are'. Converted into CY3.3, CY3.5 and CY3.7 with a derived prediction.", "exhaustive edge tests and the closed-form classes",
         "classes A, B, C and the count 2P are reproduced exactly, or the differences are listed", "OPEN", "report to the owner as a qualifier (window edge, and sisters whose modulus divides P(P-1) add nothing); the owner decides whether the contract text needs it"),
        ("CY3-D2", "If the derived count differs from 2P, the derivation (not the contract) is wrong: list the admitted (X, shift) pairs not in classes A, B, C and re-derive", "the printed difference", "empty difference", "OPEN", "a follow-up test CY3b with the corrected derivation"),
        ("CY3-D3", "Sisters that close the exceptions: which moduli m make D_m nonzero on classes A, B, C at P = 30,030 (those with m not dividing 30,030 * 30,029)", "CY3.7 second part and the formula", "the refusing sister named for every mutant", "OPEN", "state as a design note for sister selection"),
    ],
    frictions=[
        "The analogue is the contract's own code with two constants changed (S6 = (2, 3), M = 36). It is trusted only as far as CY3.1 shows that the loader reproduces the contract when given the contract's own constants; it is not the contract and is not offered as a CRAM run of the Safe Basis.",
        "The contract's sentence says 'whatever the sisters are'. CY3.3 and CY3.5 use no other sister, which is the strictest reading; CY3.7 adds the agenda's sisters. The contract's four controls shift a reading by +1, which the witness always refuses; the edge classes need shifts of +-2 or +-(P-1), so they are outside what the four controls exercise. This is reported as a qualifier, not as a failure of the contract.",
        "The contract's window is -P//2 < K < P//2, which excludes K = +-P/2; for P = 36 the 72 states with K = +-18 are bound to rung 1 by ingest although a 37-anchor reading alone could still decode them.",
        "Shell 36 is not squarefree (2^2 x 3^2), so the contract's lanes 2 and 3 cover only the squarefree part of the shell; the shell reading itself is mod 36.",
    ],
)
