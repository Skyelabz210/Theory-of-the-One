"""Specification of the cylinder battery CY0..CY10 (the StarLift cylinder at the 36 | 37 star).
One source for three things: the preregistration text (written and hashed BEFORE any run), the node list a run.py must print, and the claims that
result.json carries.  Exact text only.  Part 1: CY0 to CY3.  Each node: (id, claim, window, gate, prediction, edge, laws) where `laws` are keywords
used afterwards to find the register records the node instances (record ids are looked up, never typed by hand)."""

FRAME = (
    "Owner's program: CRAM / Theory of the One. Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, closed (never reopened or questioned here).\n"
    "Frame (owner's message of 2026-12-31): the StarLift cylinder at the 36 | 37 star. Shell H = 36, adjacent anchor A = 37, X = 36K + r (0 <= r < 36), s = X mod 37, "
    "K = r - s (mod 37), joint period 1,332 = 36 x 37 = 11^3 + 1. Where a node says so the cylinder rides on the 30,030 tray as sister trays 36, 37, 73 and 1332 "
    "(the Safe Basis is not changed). Source documents: the owner's white paper 'StarLift: The Cylindrical Prime Spectrum' (30 December 2026; upload 4ceaf1a7, 12 pages), "
    "its verifier verify_starlift_prime_spectrum.py (upload 0f3b639a, sha256 49d0ff1bb1b710638304b358dcd992fbe53f478b00fb6c924cff8aa86106c503), and the corrected "
    "instance contract (AGENTS.md, 22 Dec 2026). Collected records of the paper are in shard U08-starlift-cylinder.\n"
    "Exact integers only: no floats, no `random` module, no Fermat inverses (inverses by pow(x, -1, m) only), no stored K or epoch, no X += step accumulation, no Garner or "
    "mixed radix. K is derived at the read.\n")

KIND_OFFLINE = "offline exact-integer batch"
KIND_CRAM = "CRAM run"

T = {}

T["CY0"] = dict(
    title="replay of the owner's verifier, number by number against the paper",
    kind=KIND_OFFLINE,
    frame_note=("Offline exact-integer batch (a replay of the owner's own stdlib script plus comparisons). The script is run unmodified in a fresh empty directory with `python3 -I`; "
                "mutated copies (one change each) are run in their own directories. The paper's numbers below are typed here from the paper BEFORE the run and compared with the "
                "script's printed JSON receipt. Where the paper and the receipt differ only in a label (for example 'positive' / 'quadratic_residue') that is recorded as a label difference, not as a failed number."),
    nodes=[
        ("CY0.1", "The script file is the one the paper names: sha256 49d0ff1bb1b710638304b358dcd992fbe53f478b00fb6c924cff8aa86106c503 (printed in the paper's section 10, Reproducibility), 8,220 bytes, 198 lines.",
         "the uploaded file", "equal sha256, byte count and line count", "PASS", dict(lanes=[], family="none"), ["StarLift", "reproducib"]),
        ("CY0.2", "Static check of the owner's script: standard library imports only (collections, math, json), no float literal, no float function, no random, no time, no network, no file writes.",
         "the whole file (AST)", "no violation", "PASS", dict(lanes=[], family="none"), ["standard library", "verifier"]),
        ("CY0.3", "The script runs to completion (exit 0) in a fresh empty directory with python3 -I, prints one JSON object whose status is PASS and whose ranges are {prime_upper_inclusive 10,000,000; square_index_upper_inclusive 100,000; cubic_shell_upper_inclusive 1,000,000,000}, and a second run prints byte-identical output (determinism).",
         "two full runs", "rc 0 twice, status PASS, the three ranges, identical sha256 of the two outputs", "PASS", dict(lanes=[], family="none"), ["fails closed", "verifier"]),
        ("CY0.4", "Section 1 and 2 numbers: joint_states = 1332; cubic_solutions = [[1,2,1],[36,37,11]]; the 8 listed Mordell points all satisfy y^2 = x^3 + 80.",
         "receipt fields joint_states, cubic_solutions, verified_mordell_points", "exact equality; every point substituted again here", "PASS", dict(lanes=[11], family="none"), ["cubic", "Mordell", "Proposition 2"]),
        ("CY0.5", "Safe Basis spectrum table (paper page 5): log2(q) mod 36 = 1, 26, 23, 32, 30, 11 for q = 2, 3, 5, 7, 11, 13; anchor orders mod 37 = 36, 18, 36, 9, 6, 36; "
                  "Euler signs = -, +, -, +, +, -; joint orders mod 1332 = none, none, 36, 18, 6, 36; half-turns for 5, 7, 11, 13 = 73, 667, 1331, 73.",
         "receipt prime_orders", "every cell equal", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["Safe Basis spectrum", "prime spectrum"]),
        ("CY0.6", "Ordinary-prime control (page 6): 664,567 primes 37 < p <= 10^7; all 432 cells occupied; per-cell counts between 1,490 and 1,595; anchor quadratic signs 332,041 (positive) and 332,526 (negative).",
         "receipt prime_control", "equal counts; the receipt's labels quadratic_residue / quadratic_nonresidue are matched to the paper's positive / negative and a swap is recorded as a label difference",
         "PASS", dict(lanes=[], family="none"), ["ordinary prime", "432"]),
        ("CY0.7", "Twin products (page 6): 58,979 twin pairs 5 <= p < p+2 <= 10^7; exactly 18 winding phases, equal to {0,2,3,6,8,9,10,11,15,20,24,25,26,27,29,32,33,36}; phase 36 has 1,679 pairs; "
                  "the 17 two-root phases have between 3,292 and 3,464 pairs.",
         "receipt twin_products", "equal total, equal phase set, phase 36 count equal, two-root range equal", "PASS", dict(lanes=[], family="twin"), ["twin", "Proposition 4", "18-phase"]),
        ("CY0.8", "Four-prime square shells (page 7): the wheel leaves 2,005 candidates and 32 alignments for 1 <= k <= 100,000; the first four k are 1, 6, 629, 4489 with K mod 37 = 1, 36, 0, 33; "
                  "the fifth is k = 5854 with H = 1,233,695,376 and K mod 37 = 27.",
         "receipt square_shells", "equal counts, equal first four, fifth row equal", "PASS", dict(lanes=[5, 7], family="twin"), ["four-prime", "alignment", "square shell"]),
        ("CY0.9", "Depth (page 9): 1,036 exact dependent-tower digit checks (t = 0..6); adjacent-ladder 37-adic valuations [0,1,1,1,1,1].",
         "receipt depth_checks, adjacent_ladder_37_valuations", "exact equality", "PASS", dict(lanes=[], family="none"), ["depth", "37-adic", "tower"]),
        ("CY0.10", "The verifier fails closed: four mutated copies, one change each, are all refused (non-zero exit with AssertionError): (a) P = 1332 -> 1331; (b) the StarLift check (r-s) % A == k -> (r+s) % A == k; "
                   "(c) the Mordell point (4, 12) -> (4, 13); (d) len(hits)==32 -> len(hits)==33 (the slow one: the full sieve runs first).",
         "four mutant runs", "each mutant exits non-zero with AssertionError; an admitted mutant names a vacuous check", "PASS", dict(lanes=[], family="none"), ["fail", "verifier", "mutation"]),
    ],
    dag=[
        ("CY0-D1", "Any differing number between paper and receipt is a finding about the paper or the script, not a refutation of the law", "node CY0.4 to CY0.9 FAIL lines",
         "the differing quantity and both values printed", "OPEN", "ask the owner which of the two is intended; record both"),
        ("CY0-D2", "The script is a reference verifier with finite windows (10^7, 10^5, 10^9 for the cubic shells)", "extension tests CY6, CY8, CY9",
         "windows extended in the later tests", "OPEN", "run CY6 (10^8), CY8 (k <= 400,000), CY9 (c <= 10^7)"),
    ],
    frictions=[
        "The verifier is not a CRAM run: it loads the Safe Basis primes only as multipliers for the order table, and it never forms sister trays or lanes. It is replayed as the owner's own offline tool.",
        "Windows are finite (primes to 10^7, k to 100,000, cubic shells to 10^9). The paper says so; this replay does not widen them (the later nodes do).",
    ],
)

T["CY1"] = dict(
    title="adjacent-anchor winding law for every shell H, star anchors c*H +- 1, observation fibres and readability at 36 | 37",
    kind=KIND_OFFLINE,
    frame_note=("Offline exact-integer batch. Proposition 1 of the paper is an identity between adjacent moduli; it needs no primality. It is tested for every shell H in a range (36 is one of them), for signed X, "
                "in the contract's star-anchor form K = e*c*(r - s) mod A for A = c*H + e, and for the predecessor anchor H - 1."),
    nodes=[
        ("CY1.1", "Proposition 1: for A = H+1, K = X // H, r = X % H, s = X % A satisfy K = r - s (mod A). Prime or composite A alike.",
         "every H in 2..200, every X in [-2H(H+1), 2H(H+1)) (signed)", "zero exceptions; the count of (H, X) pairs is printed", "PASS", dict(lanes=[], family="none"), ["Proposition 1", "adjacent-anchor", "K-Elimination", "StarLift"]),
        ("CY1.2", "Predecessor anchor B = H-1 (H >= 3): K = s_B - r (mod B) with s_B = X % B.",
         "every H in 3..200, every X in [-2H(H-1), 2H(H-1)) (signed)", "zero exceptions", "PASS", dict(lanes=[], family="none"), ["predecessor", "Proposition 1", "star anchor"]),
        ("CY1.3", "The contract's star-anchor law at shell H: for A = c*H + e (e = +1 or -1), K = e*c*(r - s) (mod A); at c = 1, e = +1 and H = 36 this is the 36 | 37 cylinder.",
         "H in 2..40, c in 1..6, e in {+1,-1}, A >= 2, every X in [-2HA, 2HA) (signed)", "zero exceptions", "PASS", dict(lanes=[11], family="none"), ["star anchor", "K-Elimination", "e*c", "StarLift"]),
        ("CY1.4", "A unit step changes K by exactly one at r = H-1 and by zero elsewhere (no lane-wrap carry is needed to say where K moves).",
         "H in 2..100, X in [-3H, 3H)", "zero exceptions", "PASS", dict(lanes=[], family="none"), ["unit step", "carry", "K changes"]),
        ("CY1.5", "Observation fibres at 36 | 37: O(X) = (X mod 36, X mod 37) has period 1,332; K mod 37 is a function of O; K itself is not (K(X+1332) = K(X) + 37); "
                  "and X mod b is a function of O exactly for the 18 divisors b of 1,332.",
         "X in [-4000, 4000), b in 1..3000", "the set of b for which X mod b is a function of O equals the divisors of 1,332 {1,2,3,4,6,9,12,18,36,37,74,111,148,222,333,444,666,1332}", "PASS", dict(lanes=[2, 3], family="none"), ["fibre", "observation", "constant on its fibres", "depth and precision"]),
        ("CY1.6", "The contract's readability rule at 36 | 37: a target b is readable iff h_b = b / gcd(36, b) divides 37 (so h_b is 1 or 37); this set equals the divisors of 1,332 found by brute force in CY1.5.",
         "b in 1..3000", "the two sets are equal", "PASS", dict(lanes=[2, 3], family="none"), ["readab", "h_b", "transduction", "fifth operator"]),
        ("CY1.7", "The paper's warning that saturating subtraction is invalid is quantified: over X in [0, 1332), the number of states with r < s equals the number of states where max(0, r - s) differs from the true class (r - s) mod 37.",
         "the 1,332 states", "the two counts are equal and printed; the signed difference is exact on all 1,332", "PASS", dict(lanes=[], family="none"), ["saturating", "signed", "ring subtraction"]),
    ],
    dag=[
        ("CY1-D1", "A bad A in CY1.1 or CY1.3 would be an identity failure; none is expected, so a failure is an implementation error to find first", "rerun with the failing (H, X) printed", "the failing pair printed", "OPEN", "fix the harness, then rerun"),
    ],
    frictions=[
        "CY1.5 and CY1.6 read 'readable' two ways: the fibre test is about functions of the two residues (36, 37) alone; inside the 30,030 tray more targets are readable because other lanes exist. CY2 measures both on the same X.",
    ],
)

T["CY2"] = dict(
    title="the cylinder as sister trays 36, 37, 73, 1332 of the 30,030 tray, under the unchanged contract",
    kind=KIND_CRAM,
    frame_note=("CRAM run. The script loads S6 and sisters through the corrected contract module (AGENTS.md, read only) and calls cram_preflight.preflight for the configuration BEFORE any data: it prints the setup "
                "and runs the four controls T05, T08b, O8, T03f. Sisters: the agenda's five (260, 365, 584, 819, 242) plus the cylinder's 36, 37, 73, 1332. Sister 36 and sister 1332 overlap the tray (d = 6, lanes 2 and 3); "
                "sisters 37 and 73 are coprime (d = 1) and are guarded by SameSource binding and the defect check. Starting offset: each written state X as given (signed), no lane starts at 0 by choice. K reads: the cylinder K from sisters 36 and 37, "
                "the overlapping-sister K at 1332, transductions to the targets listed. No carried register."),
    nodes=[
        ("CY2.0", "Preflight passes for sisters (260, 365, 584, 819, 242, 36, 37, 73, 1332): coverage holds, lanes 2 and 11 are hooked, and all four controls run and pass.",
         "the configuration", "preflight returns without raising; the printed setup is part of out.txt", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["coverage", "controls", "T05", "T03f"]),
        ("CY2.1", "The cylinder winding K36 = (X // 36) mod 37 is read three ways and all agree for signed X: (A) (s36 - s37) mod 37 from the two sister readings; (B) (s1332 // 36) mod 37 from the sister 1332 reading; (C) the integer oracle.",
         "X on a grid of 40,000 values in [-10^7, 10^7] plus every X in [-700, 700] and X = 36m, 37m, 1332m, each with offsets -1, 0, +1 for |m| <= 40", "zero disagreements", "PASS", dict(lanes=[2, 3], family="none"), ["K-Elimination", "division", "floor(X/d)", "StarLift"]),
        ("CY2.2", "The contract's own overlapping-sister read at sister 1332 (d = 6, a = 222, m = 5005) gives K_M mod 222 where K_M = X // 30030 (the winding over the 30,030 shell).",
         "X on the same grid inside the first rung (|K_M| < 15,015)", "equal to the oracle (X // 30030) mod 222 for every X", "PASS", dict(lanes=[2, 3], family="none"), ["overlapping sister", "K mod a", "d = gcd"]),
        ("CY2.3", "Transduction to the cylinder's targets b in {4, 9, 36, 37, 73, 74, 111, 148, 222, 333, 444, 666, 1332, 2664} and to b in {5, 7, 11, 13, 17, 19, 23, 29}: every target the configuration calls readable "
                  "returns X mod b exactly; every unreadable target is refused by gate 3 (fail closed). All 18 divisors of 1,332 are readable.",
         "the same X grid", "readable targets equal the oracle; unreadable targets raise ContractViolation naming readability; the divisor claim holds", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["transduction", "fifth operator", "readab"]),
        ("CY2.4", "Guard map of the cylinder sisters: a reading of sister 36, 37, 73 or 1332 shifted by +1, +36, +37, +1332 (same source) is refused by exactly the gate the contract assigns: sister 37 and 73 only by the defect check (T03f); "
                  "sisters 36 and 1332 (d = 6) by the lock (T05) when the shift is not 0 mod 6 or mod 36 and otherwise by T03f; a shift that is 0 mod the sister's modulus is no change and is admitted.",
         "200 states per (sister, shift) pair, the table of refusing gates is printed", "the table equals the one stated here; no shifted reading that changes the residue is admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T03f", "T05", "guard", "off-by-one", "defect"]),
        ("CY2.5", "X and X + 1332 have identical readings on sisters 36, 37 and 1332 but are separated by lanes 5, 7, 11 and 13 and not by lanes 2 and 3 (1332 = 4 x 9 x 37).",
         "5,000 values of X", "lanes 2 and 3 never differ; lanes 5, 7, 11, 13 always differ", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["identical readings", "X+1332", "different integer windings"]),
    ],
    dag=[
        ("CY2-D1", "If CY2.0 fails coverage for the combined set, the failing gate names the missing lane; sisters are then re-declared, never the Safe Basis", "the preflight output", "the named gate", "OPEN", "add the sister the gate names (sister_for)"),
    ],
    frictions=[
        "The contract's text fixes the star pair at (30,030, 30,031). A star at (36, 37) is not in that text. Here (36, 37) enters only as two sister readings of the 30,030 tray (36 with d = 6, 37 with d = 1), which the contract allows; "
        "the local star pair (36, 37) with its own lift is tested in CY3 as an analogue, labelled as such.",
        "Shell 36 = 4 x 9 carries prime powers; as a sister that is allowed (sisters take arbitrary moduli), while lanes of the primary tray stay the primes 2 and 3.",
    ],
)

T["CY3"] = dict(
    title="the local star pair (36, 37): exhaustive states, the P-1 witness, the first lift, and the four controls as analogues",
    kind=KIND_CRAM,
    frame_note=("CRAM run. The contract module is loaded unchanged and preflight (the agenda's five sisters, S6) runs first with the four controls. The local star (36, 37) is then tested with an analogue class Cyl(P0) "
                "written for this test (shell P, anchor P+1, witness P-1, signed K, windows -P//2 < K < P//2, lift P' = P*(P+1)) that follows the contract's State line by line. The analogue is validated first: Cyl(30030) must agree with the "
                "contract's State on K_signed, boundary_X and rung binding for the same X, and must refuse the same off-by-one and foreign-splice mutants of the 30,031 and 30,029 readings. Only then is Cyl(36) used. "
                "Starting offset: each written state X as given; no lane starts at 0 by choice. K reads: K_signed over the active pair; no transduction in this test."),
    nodes=[
        ("CY3.0", "Preflight passes for the agenda's five sisters and the four controls run and pass (the configuration the analogue is compared with).",
         "the configuration (260, 365, 584, 819, 242)", "preflight returns without raising", "PASS", dict(lanes=[2, 3, 5, 7, 11, 13], family="none"), ["controls", "T05", "T08b", "O8", "T03f"]),
        ("CY3.1", "Fidelity of the analogue: Cyl(30030) and the contract's State agree on K_signed, boundary_X and the rung P for the same X, and refuse / admit the same mutants (+1 on the 30,031 reading, +1 on the 30,029 reading, "
                  "foreign-source splice of either).",
         "3,000 signed X across the first rungs (|X| up to 10^12) and 30 mutants per X", "zero disagreements", "PASS", dict(lanes=[], family="none"), ["star pair", "lift", "K_signed", "boundary"]),
        ("CY3.2", "Rung 0 of the cylinder is exact and exhaustive: for every X in [-648, 683] (the 1,332 states of one period) the reading (g, a) = (X mod 36, X mod 37) gives K_signed = signed((g - a) mod 37) and X = g + 36*K.",
         "all 1,332 states", "zero failures", "PASS", dict(lanes=[2, 3], family="none"), ["StarLift", "K-Elimination", "boundary", "signed"]),
        ("CY3.3", "The contract's claim that the other orientation P-1 is the witness ('a wrong reading at P+1 always shows there, whatever the sisters are') holds at the cylinder: for every X in the contract's exact window "
                  "(|K| <= 17, X in [-612, 647]) and every shift delta in 1..36 of the 37-reading, the defect check on the witness reading (X mod 35) refuses; and for every shift 1..34 of the 35-reading it refuses too.",
         "1,260 states x 36 shifts, and 1,260 x 34 shifts (no other sister present)", "number of admitted mutants = 0; if not 0 the admitted (X, delta) pairs are listed and classified", "OPEN",
         dict(lanes=[], family="none"), ["witness", "P - 1", "wrong reading", "defect"]),
        ("CY3.4", "The first lift is exact and exhaustive: for every X in rung 1 of the cylinder (P = 1332, A = 1333, witness 1331; |K| <= 665) boundary_X recovers X; ingest binds rung 0 inside the rung-0 window and rung 1 outside it; "
                  "the number of K values the lifted pair reads exactly is P - 1 = 1,331 = 11^3.",
         "all 1,772,892 states X in [-886,... , 886,...] of rung 1", "zero failures; the rung chosen by ingest is the smallest rung whose window holds X", "PASS", dict(lanes=[11], family="none"), ["lift", "star pair", "P_t", "rung", "tower"]),
        ("CY3.5", "The witness at rung 1: 20,000 states spread over the rung-1 window (every 88th) x 40 shifts of the 1333-reading and of the 1331-reading are all refused; the window edges (|K| = 665) are tested with every shift 1..60.",
         "sample as stated, plus edges", "admitted mutants = 0 (else listed)", "OPEN", dict(lanes=[], family="none"), ["witness", "P - 1", "lift"]),
        ("CY3.6", "The four controls as analogues on Cyl(36) with sisters 4, 9, 12, 18 (overlapping, d = gcd(36, a)) and 5, 7 (coprime, declared): T05 incompatible pair, T08b single-tray step, O8 foreign-source splice on the 37 and 5 and 7 readings, "
                  "T03f off-by-one defect; every one is refused, and the null mutants (shift by 36*37 on 37, by 36 on the shell reading) are admitted.",
         "200 states per control", "all controls refuse, all null mutants admitted", "PASS", dict(lanes=[2, 3], family="none"), ["T05", "T08b", "O8", "T03f", "negative control"]),
    ],
    dag=[
        ("CY3-D1", "If CY3.3 or CY3.5 admits some mutants, they are (X, delta) pairs at the window edge or with a shift that wraps the anchor reading; classify them and test whether any other declared sister catches them", "list of admitted pairs", "classification printed", "OPEN",
         "then the owner decides whether the contract text 'whatever the sisters are' needs the window edge named"),
    ],
    frictions=[
        "Cyl is an analogue written for this test, not the contract. It is trusted only as far as CY3.1 shows it agrees with the contract at P0 = 30,030.",
        "CY3.3 tests the pair (36, 37) with the witness 35 alone. The contract's sentence says 'whatever the sisters are'; the nodes here use no other sister, which is the strictest reading.",
    ],
)
