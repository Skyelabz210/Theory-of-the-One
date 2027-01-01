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
