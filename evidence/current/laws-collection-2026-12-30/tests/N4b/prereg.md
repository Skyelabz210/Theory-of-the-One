# PREREG N4b: corrected V1 and the single-gate guard map (follow-up of N4.1g), written after N4's out.txt was read

Date (UTC): 2026-12-30. Owner: Anthony Diaz. Kind: **CRAM run** (loads S6 and the sister schedule through the corrected contract module, HEAD AGENTS.md
@ 4f1ea6198712233ea602472cf4925887bbb9adc7, sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea, read only; starts with
cram_preflight.preflight(...) which prints the setup and runs the four controls T05, T08b, O8, T03f before any data and refuses the run if one fails).
Exact integers only, no floats, no random module (integer LCG), no stored K, no Garner, no Fermat inverse. One process.

## Why a new test id (the rule: a registered prereg is never edited)
N4.1g (registered in tests/N4/prereg.md) claimed: "with the three T05 sister-lock gates switched off (view locks, pairwise locks, lifted lock) and T03f on, every
single-tray +-1 mutant is still refused, all by T03f". tests/N4/out.txt (lines 170, 186, 191) shows 468 of 137,052 such mutants admitted, all of them the 30031
reading at lifted states (adj:30031 lifted 468/468 admitted, every other class 0 admitted). The claim must change, so this is a new id with its own prereg.
The mechanism was visible in the contract code and should have been predicted: at a lifted state the defect check runs on the star pair (star[0], star[1]) with views
(sisters, extension lanes, 30029, star[2:]); the original 30031 reading is not among them and is guarded only by the T05 gate "lifted shell out of lock mod 30031".
Honest status of this file: the predictions below are derived from reading admit() and from N4's printed tables, so they are NOT blind with respect to N4's windows.
What is blind: the windows below are fresh (new LCG seed, new magnitudes up to rung 8, lift edges of rungs 3-5 which N4 did not visit), the single-gate-on and
single-gate-off replicas for each gate separately were not run in N4, and the model equalities in N4b.2 / N4b.3 are exact cell-by-cell comparisons that can fail.

## 1. Setup
MAIN: sisters (260, 365, 584, 819, 242, 1332, 23, 37), extension lanes (17, 19). Trays per state: 6 overlapping sisters, 23, 37, 17, 19, 30031 (adj), 30029 (low) = 12;
at a lifted state also star[0] (P_t), star[1] (P_t + 1), star[2] (P_t - 1) = 15. P_0 = M, P_(t+1) = P_t (P_t + 1) (the contract's lift law), rung t = the first P_t with
-P_t // 2 < x // P_t < P_t // 2, exactly the rule of State.ingest; "unlifted" = rung 0.
Written states carry (source "src", event 0). A mutant = exactly one tray's reading shifted by +1 or -1 (value reduced mod the tray's own modulus), tags unchanged.
Gate replica (my copy of admit() in the same order and with the same texts, one switch per gate): bind (O8), lanes (S6 lane vs shell, T05), A = view locks
(sister s = r mod d, T05), B = pairwise locks (T05), C = lifted lock (T05, "lifted shell out of lock mod 30030 / 30031"), F = defect check (T03f).
Oracle (independent of every gate): a state is admissible iff every reading equals x mod its modulus and all tags are equal.

## 2. Windows (all fresh; sizes and per-rung counts are printed)
- XA: LCG s <- (6364136223846793005 s + 1442695040888963407) mod 2^64, seed 424242, x = ((s >> 20) mod 1800000001) - 900000000, 1,500 states (about half are at rung 1).
- XB: deep: x = sign 10^n and x = sign (10^n + r_n) (r_n = successive LCG outputs, seed 99, reduced mod 10^9), n in (9, 12, 15, 18, 21, 27, 33, 40, 50, 60, 70, 80, 100, 120, 140,
  150, 200, 250, 280, 300, 400, 500, 570, 600, 800, 1000, 1140, 1200, 1500, 2000, 2280), both signs: 31 x 4 = 124 states. By the contract's rung rule (computed by
  integer arithmetic before this file was written) these reach rungs 1..8 with 3, 4, 4, 4, 4, 4, 4, 4 magnitudes respectively (n = 9, 12, 15 at rung 1; 18-33 at 2;
  40-70 at 3; 80-140 at 4; 150-280 at 5; 300-570 at 6; 600-1140 at 7; 1200-2280 at 8).
- XC: lift edges of rungs 3, 4, 5: x = sign (P_t (P_t // 2 + k) + e), t in (3, 4, 5), k in -2..2, e in -1, 0, 1, both signs: 90 states.

## 3. Pass/fail nodes. A FAIL is reported as what holds, what is not observed, and the next test, never as a refutation of the contract.

**N4b.0 Preconditions.** (a) preflight(MAIN) passes, printed first, fail-closed. (b) every authentic state of XA, XB, XC is admitted by State.ingest and boundary_X() == x
(predicted 0 refused, 0 mismatches). (c) replica with every gate on equals State.admit (verdict and text) on every mutant of N4b.1..N4b.4 (predicted 0 disagreements),
and oracle vs contract false_admit = 0, false_reject = 0. (d) each of the rungs 1..8 holds at least 4 states of XB (predicted from the arithmetic above: 12, 16, 16, 16, 16, 16, 16, 16).

**N4b.1 Corrected V1 (T05 gates A, B, C off, F on).** On the single-tray +-1 mutants of the 12 trays (and the 3 star trays at lifted states) of all windows: refused
100% except adj:30031 at lifted states, which is admitted 100%. Predicted admitted = 2 n_lifted exactly (n_lifted = number of lifted states, printed), 0 admitted at
unlifted states, every refusal labelled T03f. Gate: observed admitted count == 2 n_lifted, the admitted set is exactly adj:30031 at lifted states, all other mutants refused by T03f.

**N4b.2 Single-gate map, cell by cell.** Model from the moduli and the shift only (no reading is consulted); delta = +-1; a = the tray's modulus:
  vis_A(t) = t in views and delta mod gcd(M, a) != 0;  vis_B(t) = t in views and exists another view j with delta mod gcd(a, a_j) != 0;
  vis_C(t) = lifted and ((t = adj and delta mod 30031 != 0) or (t = star[0] and (delta mod 30030 != 0 or delta mod 30031 != 0)));
  vis_F(t) = (t in views and delta mod a != 0) or (t = adj and unlifted) or (t in (star[0], star[1]) and lifted).
  views = sisters, extension lanes, 30029, and star[2:] at lifted states.
For each gate G in A, B, C, F: "alone_G" (only G on among A, B, C, F; bind and lanes on but silent for these mutants) refuses a mutant iff vis_G, on every mutant of every window
(predicted 0 disagreements, four gates, printed per class and lifted/unlifted). "without_G" (G off, the other three on) admits exactly the mutants whose only refusing gate is G.
Predicted sole-guard table (mutants admitted by without_G):
  without_F: sis:23, ext:17, low:30029 at all states; adj:30031 at unlifted states; star[1] at lifted states; ext:19 and star[2] at lifted states except rungs 4 and 8;
             never the six overlapping sisters, never sis:37, adj lifted, star[0]. (T03f is the only guard of those readings.)
  without_C: adj:30031 at lifted states and nothing else. (The lifted-shell lock is the only guard of that reading at lifted states.)
  without_A: nothing admitted. without_B: nothing admitted. (Every mutant seen by A or B is also refused by F, and by the other T05 gate or F.)
Gate: alone_G == vis_G on all mutants for all four G (0 disagreements), and the admitted classes of without_F, without_C, without_A, without_B equal the predicted lists above.

**N4b.3 Attribution of the first refusing gate and its text, for every mutant of the full contract.** From the moduli alone:
  view trays (sisters, extension lanes, 30029, star[2]): if vis_A: exactly "gate 4 (T05): sister {a} out of lock mod {gcd(M, a)}"; else if vis_B: exactly
  "gate 4 (T05): sisters {m_i} and {m_j} out of lock mod {gcd(m_i, m_j)}" for the first pair (i < j in the view order sisters, extension lanes, 30029, star[2]) that contains the
  tray and has delta mod gcd != 0; else exactly "gate 4 (T03f): defect D_{a} != 0".
  adj: unlifted -> a message starting "gate 4 (T03f): defect D_"; lifted -> exactly "gate 4 (T05): lifted shell out of lock mod 30031".
  star[0] -> exactly "gate 4 (T05): lifted shell out of lock mod 30030"; star[1] -> a message starting "gate 4 (T03f): defect D_".
Gate: observed text equals predicted on 100% of the mutants of all windows (n/n printed). Sub-claim (rung arithmetic): the only (rung t in 1..8, view modulus m) with gcd(m, P_t - 1) > 1
is (t = 4, m = 19) and (t = 8, m = 19) (P_t mod 19 runs 10, 15, 12, 4, 1, 2, 6, 4, 1 for t = 0..8; computed by integer arithmetic before this file was written), so ext:19 and star[2]
mutants have T05 labels exactly at rung-4 and rung-8 states (the pairwise lock between 19 and P_t - 1), and T03f labels at all other rungs. The run prints the full table of (t, m)
pairs it finds by its own gcd loop and the per-rung label counts for ext:19 and star[2].

**N4b.4 Sole guards beyond the single-tray value shifts.** (i) tag-only mutants (authentic value, tag (foreign, 0)) on every tray: refused 100% by exactly "gate 4 (O8): SameSource / event binding failed";
with bind off alone (all other gates on) admitted 100% (O8 is the only guard of provenance). (ii) one S6 lane p shifted by +-1 (p in 2, 3, 5, 7, 11, 13): refused 100% by exactly
"gate 4 (T05): lane {p} disagrees with the shell reading"; with lanes off alone admitted 100% (no other gate reads an S6 lane). Gate: counts equal n/n in each case, over XA only.

**N4b.5 Power of the comparison (mutants of my own model that must fail).** (W1) a model without vis_C disagrees with alone_C on at least one mutant (predicted exactly the adj and star[0]
mutants at lifted states). (W2) a model with vis_F(adj) = True at lifted states (the N4.1g assumption) disagrees with alone_F on exactly 2 n_lifted mutants. (W3) a model whose view list omits star[2]
disagrees with the contract's text on every ext:19 and star[2] mutant at rung-4 and rung-8 states (4 states per sign per magnitude as printed). Gate: all three counts > 0 and W2 == 2 n_lifted.

## 4. Recorded, not predicted
Which view the T03f text names for adj, star[0], star[1] mutants; per-rung state counts of XA; counts per tray class in the sole-guard table beyond the class lists; timings.

## 5. Output
out.txt keeps everything; final block `NODE <id> <PASS|FAIL> | <observed>`; exit 0 if all PASS else 1. Next test on a FAIL: N4c with its own prereg.
