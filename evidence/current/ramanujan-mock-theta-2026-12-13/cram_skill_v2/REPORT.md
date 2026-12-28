# Ramanujan's mock theta functions through CRAM Operating Skill v2 and the v3.2 kernel (run 2026-12-25)

Kernel: `evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_2.py`, branch
claude/focused-maxwell-me2fw6 of Theory-of-the-One, head 280ef89. Exact integers throughout (A1). No Garner or mixed radix
was added by this run. Both fixes went into the repo on 26 Dec 2026 as `cram_contract_v3_2_signed.py` beside the v3.2 kernel
(pull request 20, merged into claude/focused-maxwell-me2fw6); this run gives the same output through that merged version.

Files in this folder:
- `prerun_checks.py`, output `prerun_checks_out.txt`: skill formulas against the kernel, and the skill's six pre-run checks.
- `mock_run.py`, output `mock_run_N1500.txt`, packets `packets_N1500.json`: the mock theta run (also `mock_run_N200.txt`).
- `depth_check_N6000.txt`: the packet classes rechecked to q^6000.
- `kernel/cram_contract_v3_2.py`: unmodified copy. `kernel/cram_contract_v3_2_signed.py`: copy with the two fixes below.
  `kernel/signed_patch.diff`: the diff between them, with the fixes of 26 and 27 Dec 2026 (`check_step_lift.py`). `static_gate_patch_out.txt`, `transduce_paths.txt`.

Configuration for the mock theta run (Claude's choice, his to correct): Safe Basis intact; sisters 12, 10, 22, 34, 14, 26
(the skill's packet moduli and two more to cover 7 and 13; coverage {2, 3, 5, 7, 11, 13}); carried 60061 = 2M + 1;
extension lanes 17, 19; tower rungs taken from |a(n)| at each ingest. The kernel's own demo config carries 36 and 37;
this run uses neither.

## 1. Check each formula and gate in the pasted skill against the v3.2 kernel's code

| Skill item | Kernel | Verdict |
|---|---|---|
| S6, M = 30,030, split 2,730 x 11, A_ADJ = 30,031 | lines 20-25 | match |
| Tower P_0 = M, A_t = P_t + 1, P_t+1 = P_t A_t | Config, lines 121-128 | match |
| G1 (integers >= 2, extension primes outside S6, no duplicates, carried coprime to M) | Config, lines 88-106 | match |
| "G1 then G3 with no G2" | G2 exists: the A1 integer gate in Reading, ingest and step_add ("gate 2 (A1): non-integer value") | skill omits G2; add it |
| G3 coverage with hooks on 2 and 11 | lines 108-115 | match; the separate hook check for 2 and 11 can never fire once full coverage passes (harmless dead line) |
| violations() non-masking | lines 374-425 | match |
| T05 (s_i = g mod d, pairwise mod gcd) | lines 388-402 | match; pairwise lock runs over sisters, carried rails are held by T03f |
| O8 on every tray including S7 and tower | line 385 | match |
| T03f D_a = (r_a - r_A - A_ADJ (kappa mod a)) mod a, kappa = (g - r_A) mod M | lines 421-424 | match; equals X mod a on 51,672/51,672 checks across the adjacent window |
| T09 (g + M k_adj) mod p, or cur_r mod p with tower | lines 404-420 | match |
| sheet11 k = 6 (s_11 - r_0) mod 11 | line 521 | match, 30,030/30,030 |
| PhaseLock22, 77/143 pullback, SD-11 squares | not in v3.2 | formulas hold: 22/22; 11,011 pairs -> 1,001; squares {0, 1, 3, 4, 5, 9} |
| Bijective ops A, S, M, Q, N, _ (H_shadow = 0) | ALPHABET_12, RING_CORE_OPS | wrong in the skill text for Q: squaring is 2-to-1 on units (image 2, 3, 4, 6, 7 of 3, 5, 7, 11, 13). Fix: list Q with the representative/branch ops, not the bijective ones |
| step_add on all trays; T08b | lines 435-458 | match |
| Dispatcher, Undefined passthrough | lines 197-275 | match |
| heal_b8, 70 hypotheses | lines 283-329 | match; 1 + 69 = 70 |
| K_star = (g - adj) mod A_ADJ; general star (e c (g - A_reading)) mod A | line 476 | match; equals floor(X/M) on 4,985/4,985 for A = cM +- 1 (c = 1, 2, 3, 5) |
| transduce: readable iff h_b divides R; X mod b = (g mod b + (M mod b)(q mod b)) mod b | lines 489-518 | match. When no single tray has h dividing its K period, the kernel joins K residues across trays with an incremental combine (k_acc + mod_acc t, lines 502-516). The skill names this "CRT-combine". In this run only target 68 took that path (h = 34 from 17 and 2); every other target read off one tray |
| boundary_X only at a boundary; tower for X >= M A_ADJ | lines 523-527 | match, with the off by one below |
| check_static_compliance rejects floats, true division, garner/mixed_radix/dyncrt, Fermat, prime-power lanes, K/epoch counters, X += step, standalone sisters, lane-wrap triggers | lines 62-81 | off by one: it rejects float literals, float(), bare names garner/mixed_radix/dyncrt/fermat_inv and pow(x, m - 2, m). It admits 1/2, def garner(), lib.garner(), X += step, self.K = 0 and pow(a, 9, 11) |
| Order 34: A = 60,061 = 2M + 1 = 17 x 3,533, h_34 = 17, M mod 34 = 8, q_17 = ((-2 (s - r)) mod A) mod 17, phase_34 = (r + 8 q_17) mod 34 | carried 60061 through K_overlap; K_star with c = 2 | match: skill phase == kernel transduce(34) == X mod 34 on 6,014/6,014 sources, including signed X, X past M x 60,061 and |X| near 10^100 |
| Tropical wall D = -2K - b, b = D mod 2, K mod 11 = -(D + b) 6 mod 11 | not in v3.2 | holds, 2,000/2,000 |

### Fixes, said plainly

1. Off by one, signed and large sources. v3.2 admit() refuses an honest source X = -1 ("gate 4 (T09): extension lane 17 fault
   detected ... also fired: T03f"), and refuses every X past M x A_ADJ when no tower is set. Cause: T09 and T03f compare the
   extension and sister lanes with the window representative in [0, W), which differs from X mod p for a signed source.
   Ramanujan's coefficients are signed. Fix in the local copy: `Config(signed=True)` reads every source through the centered
   representative in [-W/2, W/2) (W = M x A_ADJ or the top tower rung), and the harness takes the tower rung count from |X|
   at each ingest. With signed=False every line runs as v3.2 does.
2. Off by one, static gate. Fix in the local copy: the banned names are also caught as def, class, attribute and import
   names; true division '/' is rejected; X += step and stored K, epoch, rollover or winding attributes are rejected. Both
   kernels pass the patched gate; floor division stays admitted. pow(a, 9, 11) is still admitted (a literal exponent can't
   be told from an ordinary power without knowing the modulus).
3. Skill text: list G2; move Q out of the bijective ops.

## 2. Run the skill's six pre-run checks on the kernel

1. Static AST gate on the kernel: PASS (probe results in section 1, fix 2).
2. run_controls on the full config, on carried=(), and on the kernel's own config: 30,030/30,030 distinct tuples; T05,
   T08b and O8 each fire their own tag; 2,062/2,062 T03f mutants rejected, with T09 shown alongside (no masking); oracle
   agreement on every readable target (4, 17, 34, 68, 12, 60061 on the full config; 60061 drops out with carried=()).
3. step_add admitted; a single-tray mutant fires O8, T03f, T05.
4. K_star == floor(X/M), sheet11 == floor(g/2730), boundary_X == X with no stored K: 60,060/60,060 over every K in [0, 30,030).
5. transduce == X mod b on readable targets: 52,715/52,715 (X >= 0 on v3.2, X < 0 on the signed copy); 8, 9, 25, 49, 23
   refused by gate 3; an inconsistent sister fires T05 and T03f.
6. Dispatcher: D by 0 on lane 11 returns Undefined(passthrough), lane 2 parked; heal_b8 345/345; for X >= M x A_ADJ
   v3.2 without a tower refuses at ingest, v3.2 with 3 rungs reads X >= 0 exactly and refuses -10^25, the signed copy reads all.

## 3. Run new mock theta tests through the kernel as the skill describes

All 19 functions: third order f, phi, psi, chi; Watson's omega, nu; fifth order f0, phi0, psi0, chi0, F0, f1, phi1, psi1,
chi1, F1; seventh order (i), (ii), (iii). Coefficients from Ramanujan's Eulerian forms (`../mock.py`), depth q^0..q^1500.

- Integer reciprocal recurrence (alpha_0 = 1, alpha_k = -sum [q^j]D alpha_(k-j)): f and F0 rebuilt term by term this way
  equal the Eulerian build through q^600.
- Every coefficient ingested once as its own source (source = the function, event = n): 28,519/28,519 admitted.
- Reads through transduce for b = 2, 3, 4, 5, 7, 11, 13, 17, 34, 68: every read equals a(n) mod b, all 19 functions.
- Order-34 read: the skill's star read from 60061 and the read from the 34 sister both equal a(n) mod 34 on every coefficient
  of every function. The record's endpoint asks for N34 >= 17 and N10 >= 5: all 34 phases and all 10 phases are occupied for
  16 of the 19 functions; chi (31 of 34), omega (26), nu (27), seventh order (iii) (32) leave some order-34 phases empty to q^1500.
- boundary_X == a(n) on every coefficient. Coefficients reach 29 digits (omega); the tower took 0, 2 or 3 rungs as each source
  needed, chosen at ingest.
- Degree-residue packets by d mod L, L in 6, 10, 12, 22, 34, 30, 66, targets mod 2, 3, 4, 5, 7, 11, 13, 17:
  - nu: a(10n + 8) = 0 mod 5. Holds to q^6000 (600/600). The refinement 30 -> 5 does not keep it (a(5n + 3) is not constant
    mod 5); the class lives at 10.
  - omega and nu mod 2: their zero classes are their sparse odd sets (omega odd only at 3n + 2 = 2k^2, nu only at
    3n + 1 = k^2, from the Dec 13 run) seen through each L. Under 22 -> 11 and 34 -> 17 every nu class is inherited (10/10, 16/16).
  - Four classes that held to q^1500 fail by q^6000 and are not laws: omega a(66n + 25) mod 4 (2 of 91 nonzero),
    F1 a(66n + 16), a(66n + 27) mod 2 (3 of 91 odd each), psi a(66n + 61) mod 2 (5 of 90 odd).
- The 5n + 4 seam 11,959 -> 11,960, one step on every tray: K stays 0 and sheet11 stays 4; the six lanes go from
  (1, 1, 4, 3, 2, 12) to (0, 2, 0, 4, 3, 0); phase_34 goes 25 -> 26; mod 5 goes 4 -> 0. Over every 5n + 4 -> 5n + 5 step
  below 6M, sheet11 moves on 66 of 36,037 steps (where the shell crosses a multiple of 2,730) and holds on the rest.
  Claude's reading: at this seam the handoff is in the lanes, not in K or the sheet.

## 4. What the runs show, and the next steps

- The skill's formulas match the kernel, with the two off-by-one points (signed sources, static gate) and the Q line in the
  skill text. Both kernel points are fixed in the local copy and tested.
- Through the machine, every Ramanujan function is read exactly at every degree, with signed values of any size, at targets
  that include the order-34 phase, from one ingest per coefficient and K read only where asked.
- Not run here: the analytic order-34 endpoint itself (the interval integral in the record's Arb replay). The phases it
  consumes are now read through the machine for all 19 functions, not only f.

Next steps:
1. Put the signed-window and static-gate fixes into the kernel in the repo (they are in `kernel/signed_patch.diff`).
2. Feed the order-34 and order-10 phase packets of the other 18 functions into the record's endpoint.
3. Ask the record's question on omega, nu and seventh order (iii) where order-34 phases stay empty: which phases stay empty
   as the depth grows.
