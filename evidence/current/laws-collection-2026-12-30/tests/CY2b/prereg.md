# PREREG CY2b: follow-up to CY2.2: a valid mutant for the K_overlap guard at sister 36 (written before run.py exists)

Run kind: CRAM run.

Owner's program: CRAM / Theory of the One. Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, closed (never reopened or questioned here).
Frame (owner's message of 2026-12-31): the StarLift cylinder at the 36 | 37 star. Shell H = 36, adjacent anchor A = 37, X = 36K + r (0 <= r < 36), s = X mod 37, K = r - s (mod 37), joint period 1,332 = 36 x 37 = 11^3 + 1. Where a node says so the cylinder rides on the 30,030 tray as sister trays 36, 37, 73 and 1332 (the Safe Basis is not changed). Source documents: the owner's white paper 'StarLift: The Cylindrical Prime Spectrum' (30 December 2026; upload 4ceaf1a7, 12 pages), its verifier verify_starlift_prime_spectrum.py (upload 0f3b639a, sha256 49d0ff1bb1b710638304b358dcd992fbe53f478b00fb6c924cff8aa86106c503), and the corrected instance contract (AGENTS.md, 22 Dec 2026). Collected records of the paper are in shard U08-starlift-cylinder.
Exact integers only: no floats, no `random` module, no Fermat inverses (inverses by pow(x, -1, m) only), no stored K or epoch, no X += step accumulation, no Garner or mixed radix. K is derived at the read.

CRAM run. Follow-up of CY2, whose node CY2.2 failed one gate because its registered vacuity guard was wrong for sister 36 (my preregistration error, recorded in CY2/result.json): at sister 36 the factor pow(M/d, -1, a) is pow(5005, -1, 6) = 1, so leaving it out changes nothing. Here the guard at sister 36 is a mutant that does differ from the true read: the factor replaced by -1 (that is 5 mod 6). Configuration A of CY2 (sisters 260, 365, 584, 819, 242, 36, 37, 73, 1332) is loaded through the unchanged contract module and cram_preflight.preflight runs the four controls first. Starting offset: each written state X as given. K is derived at the read.

## Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

- **CY2b.1** K_overlap at sister 36 equals (X // 30030) mod 6 at every X (no inverse is needed there: M/d = 5005 = 1 mod 6, so the factor is 1), and the mutant with the factor replaced by -1 (5 mod 6) disagrees with the oracle exactly at the X whose K_M = X // 30030 is not 0 or 3 mod 6 (because -q = q mod 6 only for q = 0 or 3), with the count of such X taken independently from the oracle. Window: the 41,870 X of CY2.1 (all inside the first rung). Gate: zero exceptions to K_overlap = oracle; pow(5005, -1, 6) = 1; the set of X where the mutant disagrees equals the set of X with (X // 30030) mod 6 not in {0, 3}; that set is not empty. Predicted PASS.

## DAG (hedges and open questions turned into tests)


## Frictions known before the run

- The mutant is a different one from the registered guard of CY2.2; CY2.2 keeps its recorded FAIL.

## Output format

First line names the run kind. Every node prints `== <id> ==`, its window, `GATE <label> ok|MISMATCH | got | want`, `observed:` and `RESULT <id> PASS|FAIL|NOT_RUN(...)`; exit status 1 iff a node is FAIL. result.json is assembled from the printed RESULT lines (mkresult.build), so no number in it is typed by hand.
