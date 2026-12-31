# PREREG CY3b: follow-up to CY3.7: the corrected gate on which sister refuses the edge-class mutants at P = 30,030 (written before run.py exists)

Run kind: CRAM run.

Owner's program: CRAM / Theory of the One. Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, closed (never reopened or questioned here).
Frame (owner's message of 2026-12-31): the StarLift cylinder at the 36 | 37 star. Shell H = 36, adjacent anchor A = 37, X = 36K + r (0 <= r < 36), s = X mod 37, K = r - s (mod 37), joint period 1,332 = 36 x 37 = 11^3 + 1. Where a node says so the cylinder rides on the 30,030 tray as sister trays 36, 37, 73 and 1332 (the Safe Basis is not changed). Source documents: the owner's white paper 'StarLift: The Cylindrical Prime Spectrum' (30 December 2026; upload 4ceaf1a7, 12 pages), its verifier verify_starlift_prime_spectrum.py (upload 0f3b639a, sha256 49d0ff1bb1b710638304b358dcd992fbe53f478b00fb6c924cff8aa86106c503), and the corrected instance contract (AGENTS.md, 22 Dec 2026). Collected records of the paper are in shard U08-starlift-cylinder.
Exact integers only: no floats, no `random` module, no Fermat inverses (inverses by pow(x, -1, m) only), no stored K or epoch, no X += step accumulation, no Garner or mixed radix. K is derived at the read.

CRAM run. Follow-up of CY3, whose node CY3.7 failed one gate through my own wording: the gate sentence 'the refusing sister is 260 each time' was written over all 68,060 mutants, while the claim sentence (and the facts) say 260 for the 60,060 class mutants only. The unchanged contract module is loaded by cram_preflight.preflight (agenda configuration: sisters 260, 365, 584, 819, 242) and the four controls run first. Honest status of this node: the split of the 8,000 other mutants ({260: 4,000, 365: 4,000}) was printed by CY3.7 before this node was written, so it restates a corrected gate and is not a blind prediction; what is new is the per-shift form of the prediction, worked out by hand from the formula D_m = P*(d' - (P+1)*j) mod m and then computed by a formula-only script (no contract code) before registering. Starting offset: each written state X as given; K is derived at the read.

## Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

- **CY3b.1** Under the agenda's five sisters (260, 365, 584, 819, 242, in this order, then the witness 30,029 as the contract's last view) every one of the 68,060 mutants of CY3.7 is refused at a defect, and the refusing sister is the first view in that order whose modulus does not divide 30,030*(d' - 30,031*j) (d' = a' - a, j the wrap of the signed kappa): 260 for all 60,060 class mutants; and for the 8,000 others 260 for the shifts 1 and 30,030 and 365 for the shifts 2 and 30,029 at every one of the 2,000 states. A mutant that lists the views in the order 365, 260, 584, 819, 242, 30,029 names a different sister than the contract at 64,060 of the 68,060 mutants (the 60,060 class mutants and the 4,000 sample mutants with the shifts 1 and 30,030). Window: the 60,060 class pairs (X, shift) of CY3.7, classes A 2, B 45,043, C 15,015, and the 8,000 pairs X = -4.5*10^8 + 450,000*i (i = 0..1,999) x shifts {1, 2, 30,029, 30,030}. Gate: 0 admitted; the refusing sister parsed from the contract's message equals the formula's first non-zero view in all 68,060; counts {260: 60,060} for the class mutants and {(1, 260): 2,000, (30,030, 260): 2,000, (2, 365): 2,000, (30,029, 365): 2,000} for the others; the reordered mutant differs at 64,060. Predicted PASS.

## DAG (hedges and open questions turned into tests)


## Frictions known before the run

- CY3.7 keeps its recorded FAIL; CY3b.1 adds the corrected gate. The class split is the same one CY3.7 printed, so this node cannot count as independent confirmation of it.

## Output format

First line names the run kind. Every node prints `== <id> ==`, its window, `GATE <label> ok|MISMATCH | got | want`, `observed:` and `RESULT <id> PASS|FAIL|NOT_RUN(...)`; exit status 1 iff a node is FAIL. result.json is assembled from the printed RESULT lines (mkresult.build), so no number in it is typed by hand.
