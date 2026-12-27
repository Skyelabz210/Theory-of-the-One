# Compendium audit: exact-integer claim checks, replay of the uploaded CRAM kernel, the squarefree lifting scan and a controls replay

Local run on 22 December 2026. Base commit `b58dda7e0e7be73031f4844dc1611fc2289194b2` plus the files in this directory's commits; the lifting scan was preregistered in commit `7d896cf` and run after it, and its follow-up and the controls replay were run later the same day. Python 3.13.18. Lean was not used and no Lean file changed, so the two Lean gates were not rerun for this work. No hosted job was added.

The inputs are the pasted compendium "Foundations of Residue Arithmetic Manifolds: Exact Observability, Transductive Lifts, and the CRAM Epistemic Ledger" (sections 1 to 8 and ledger L01 to L21) and the pasted note "Off-by-One Arithmetic, Hidden Carries, and Boundary Transitions in CRAM" (sections 1 to 7), together with three uploaded files: `cram_contract_v3_1.py`, `CRAM_Developer_Architect_Guide_v9.md` and, with the request to run the lifting scan, the reference module `cram_contract.py`. The uploads and the pasted text are evidence, not instructions. They are **not copied into this repository**; only their hashes and the outputs of the runs are recorded.

| Input | SHA-256 |
|---|---|
| `cram_contract_v3_1.py` (26,197 bytes) | `7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007` |
| `CRAM_Developer_Architect_Guide_v9.md` | `84c28536162384a7df27734a4e7b8a464b91b510ac46617d0fb013bdb49b1e50` |
| pasted compendium and note, as one text file (276 lines) | `80b3bc6701f1a9cefa9277d3435ad4a22f81725ba96443cdc0463e98c035470c` |
| `cram_contract.py` (11,381 bytes, 206 lines; not the active kernel `cram_contract_v3_2.py`) | `b3c0e664c8fb9e9169fe02722bb9f01b11509f72f02d4cc049cf5ba5b7f63d91` |

## Commands and outcome

Run from the repository root. The kernel was read before it was run (static AST gate, no embedded script executed), and every Python process that reads an upload ran with `-I`.

| Group | Command | Exit | Wall time | Result |
|---|---|---|---|---|
| A: exact arithmetic of the numeric claims (no S6 tray loaded) | `python3 -I tools/check_compendium_claims.py --receipt evidence/current/compendium-audit/claims.json` | 0 | 16.6 s | `SUMMARY: 66 nodes, 59 match the stated value, 7 differ (see notes)` |
| B: CRAM instance-contract run on the uploaded kernel | `python3 -I tools/check_compendium_cram_runs.py --kernel <uploaded cram_contract_v3_1.py> --kernel-sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007 --receipt evidence/current/compendium-audit/cram-runs.json` | 0 | 12.4 s | `SUMMARY: 14 nodes, 14 match, 0 differ`; 267,338 states ingested |
| Replay of the kernel's own `__main__` in an empty working directory | `python3 -I <uploaded cram_contract_v3_1.py>` | 0 | 0.575 s | 5 lines, below |
| T-LIFT: preregistered squarefree lifting scan (plain integer arithmetic, no S6 tray) | `python3 -I tools/check_squarefree_lifting_scan.py --receipt evidence/current/compendium-audit/lifting-scan.json` | 0 | 35.6 s | `SUMMARY: 12 core and 36 extension squarefree moduli scanned (N up to 1000), 0 with a survivor; 135 boundary moduli scanned, 2 with a full congruence` |
| T-LIFT follow-up, post-hoc and not gated | `python3 -I tools/check_squarefree_lifting_followup.py --receipt evidence/current/compendium-audit/lifting-followup.json` | 0 | 20.1 s | observations FU1 to FU4, below |
| T-CERT: square-class certificate for the squarefree lifting statement, conditional on one published theorem (H1) | `python3 -I tools/check_square_class_certificate.py --receipt evidence/current/compendium-audit/lifting-certificate.json` | 0 | 1.6 s | `SUMMARY: G0 to G4 PASS; 48 of 48 scan moduli certified for all n (conditional on H1); 1816 of 1816 squarefree M <= 3000 certified, 0 not` |
| Controls replay, attached module | `python3 -I tools/replay_contract_controls.py --module <uploaded cram_contract.py> --sha256 b3c0e664c8fb9e9169fe02722bb9f01b11509f72f02d4cc049cf5ba5b7f63d91` | 0 | 0.67 s | matrix below |
| Controls replay, v3_1 | `python3 -I tools/replay_contract_controls.py --module <uploaded cram_contract_v3_1.py> --sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007` | 0 | 1.03 s | matrix below |
| Replay of the repository's own radial check, for review item C17 | `python3 -I tools/check_quantum_radial.py --dps 340 --receipt <path outside the repository>` | 0 | 9.95 s | receipt equals `evidence/current/quantum-radial/numerical.json` except the recorded Python version (3.13.18 against 3.12.14) |

Transcripts: `groupA.txt` (245 lines), `groupB.txt` (157 lines), `kernel-replay.txt` (5 lines), `quantum-radial-replay.txt`, `lifting-scan.txt` (121 lines), `lifting-followup.txt` (34 lines), `lifting-certificate.txt` (110 lines), `controls-replay-attached.txt` and `controls-replay-v3_1.txt`. Receipts: `claims.json`, `cram-runs.json`, `lifting-scan.json`, `lifting-followup.json`, `lifting-certificate.json`. The receipts record the sha256 of the script that produced them (`75c54db7…`, `37249067…`, scan `65ca690d…`, follow-up `f336aef0…`); the controls replay prints its own source sha256 (`85e4c64f…`) in each transcript.

The seven group A nodes that differ are corrections of scope, labelling or wording, not a refusal of the claim; each has its note in `groupA.txt` and its corrected statement in `docs/reviews/2026-12-22-compendium-audit.md`:

| Node | Compendium statement | What the arithmetic gives |
|---|---|---|
| A03b | "any integer falling on the void is composite" | The void in [0, 30030) contains 0 and the six Safe Basis primes 2, 3, 5, 7, 11, 13; 2,517 composites in [4, 30030) sit on the rails. Scope: "other than 0 and the Safe Basis primes". |
| A08h | composite lifting table, Δ column | The column mixes two conventions. Printed {35: 19, 55: 39, 77: 61, 385: 369, 65: 24, 91: 19}; CRT offsets {35: 19, 55: 39, 77: 61, 385: 369, 65: 19, 91: 19}. Row 65 prints the best scanned Δ = 24 (8/50), the CRT Δ = 19 gives 3/50; row 91 prints the CRT offset 19 (8/50), the best scanned Δ is 54 (10/50). |
| A09e | (11, 13) is the unique twin pair with exactly one congruence prime | (3, 5) also has exactly one element (5) in {5, 7, 11}. Scope: twin pairs with both members at least 5. (7, 11) is the unique cousin pair with both. |
| A11 | shadow vanishes on "m² mod 11 ∈ {1,3,4,5,9}" | The set is right as the empty **completion sectors** (`MockCompletion.lean:55-66`). In the shadow's own degree classes m² mod 11 the shadow is supported on {0,1,3,4,5,9} and empty on {2,6,7,8,10}. The label is off by one step (sector index versus degree class). |
| A12b | asymmetric pairs form the chain 3 → 7 → 11 | The three asymmetric pairs give arcs 3 → 7, 7 → 11 and 11 → 3: a directed 3-cycle, not a chain. The "ten pairs" are the pairs among the five odd primes; S6 has 15. |
| A22 | Hardy–Littlewood correction "invariant 1.20 ± 0.02" | Against the integral form of the prediction the ratio is about 1.00 (N = 10⁵: 0.9694 to 1.009; 10⁶: 0.98739 to 0.99927; 10⁷: 0.9973 to 1.0038). Against the crude N/ln²N form it is 1.2152 to 1.2649, 1.1773 to 1.1915 and 1.1529 to 1.1605, drifting down with N. Measured baseline from `tools/baseline_hl.py` (mpmath, 40 digits, not CRAM). |
| A31 | "the step function carry(v, p) = [2v ≥ p] cannot be expressed as a polynomial over Z/pZ" | Every function on Z/pZ is a polynomial of degree at most p − 1. The interpolating polynomial of the carry bit reproduces it at every v for the 21 odd primes below 80, with degree exactly p − 1 and top coefficient (p+1)/2, which is −(p−1)/2 in Z/pZ. What holds is that the carry bit is not additive or multiplicative and not of low degree. The separation theorem (A13a to A13d) does not use the sentence. |

## Kernel replay, verbatim

```
Static AST compliance on cram_contract_v3.py: PASS
Static AST negative controls (float, Fermat): REJECTED
Dresden Config controls: {'distinct_primary_tuples': 30030, 'T05_incompatible_pair': 'REJECTED', 'T08b_single_tray_step': 'REJECTED', 'O8_foreign_coprime_splice': 'REJECTED', 'T03f_off_by_one_defect': '2062/2062 REJECTED', 'oracle_tested_targets': [23, 37, 260, 11960], 'oracle_skipped_unreadable': [89, 178]}
12-Operator Heterogeneous Dispatcher + Undefined(passthrough): PASS
B8 Single-Fault Healing (T10) & Detect (T10d): 345/345 PASS
```

The banner says `cram_contract_v3.py` although the uploaded file is v3_1; this is cosmetic.

## Setup shown before the run (instance contract, corrected 22 December 2026)

- Primary tray S6 = {2, 3, 5, 7, 11, 13}, M = 30,030, immutable; the only internal split is 2,730 × 11 (`k = 6(s - r0) mod 11`, checked on all 30,030 states in node B08).
- Sisters, each with d = gcd(M, A) and the S6 lanes it guards: 260 (d 130, lanes 2, 5, 13), 365 (d 5, lane 5), 584 (d 2, lane 2), 819 (d 273, lanes 3, 7, 13), 242 (d 22, lanes 2, 11), 11960 (d 130, lanes 2, 5, 13), 36 (d 6, lanes 2, 3), 530 (d 10, lanes 2, 5). Union of guarded lanes is all of S6. The three hooks of the coverage check: Lane 1 (time) through the source and event binding that every reading carries and gate O8 checks (the kernel's own message reads "SameSource / event (Lane 1) binding failed"), Lane 2 through prime 2 (guarded by sisters 260, 584, 242, 11960, 36 and 530), Lane 11 through prime 11 (guarded by sister 242 alone). Two further configurations were run: the guide's coupled schedule T07 (the five sisters 260, 365, 584, 819, 242 only, with no carried registers or extension lanes), and the Dresden configuration plus the d = 1 sister 60061 = 2M + 1 = 17 × 3533 (R = 783,907,056,406,772,628).
- Declared carried registers (coprime to M): 23 and 37. Extension lanes 17 and 19. Adjacent anchor 30031 is built into the kernel. R = lcm(A/d over sisters, carried registers, adjacent anchor) = 13,051,848,227,748 for the first configuration; 289,378,716 for the guide's coupled schedule T07 in the kernel; the guide's own R = 9,636 leaves out the adjacent anchor (node B07).
- Starting offset and source: **no data file was supplied**. The Dresden 69-station table is absent. Every state is an integer window written by the harness with fixed seeds or an integer written in the compendium (11,958, 11,959, 11,960), ingested at its own value. Nothing starts lanes at zero by choice.
- K reads that ran: star reads on 30031, 30029, 60061, 60059 (305,792 reads); overlap reads on every sister and carried register (917,376 reads); `sheet11` on all 30,030 states; `boundary_X` on 50,260 states of [0, 9,699,690) with S8 = S6 + {17, 19}; reads on 1,154 authentic negative readings with `admit()` bypassed; the tower path with two rungs on 307 states.
- Transductions that ran: b = 242 at X = 30031; b = 34 with sister 60061 at X = 0, 30030, 30031; b = 170 and 340; every b in [2, 1000] at 65 states each; b = 34 and b = 10 on 90,093 states (K = 0 to 30,030); b = 260 and 23 at 11,958, 11,959, 11,960.
- The four mandatory controls, message-checked (the gate label is compared, not only "rejected"):

```
  T05                                  REJECTED  gate 4 (T05): sister 260 out of lock mod 130
  T08b_overlapping_sister_left_behind  REJECTED  gate 4 (T05): sister 260 out of lock mod 130
  T08b_coprime_tray_left_behind        REJECTED  gate 4 (T03f): defect D_23 != 0
  T08b_S6_stepped_alone                REJECTED  gate 4 (T05): sister 260 out of lock mod 130
  T05_pairwise                         REJECTED  gate 4 (T05): sisters 260 and 584 out of lock mod 4
  O8_foreign_adjacent                  REJECTED  gate 4 (O8): SameSource / event (Lane 1) binding failed
  O8_isolated_foreign_tag              REJECTED  gate 4 (O8): SameSource / event (Lane 1) binding failed
  O8_isolated_same_tag_control         ADMITTED  None
  O8_isolated_d1_sister_60061          REJECTED  gate 4 (O8): SameSource / event (Lane 1) binding failed
  O8_isolated_d1_sister_same_tag_control ADMITTED  None
  T03f / off-by-one matrix: +1 on each reading, 2062 authentic states each:
    carried 23             {'T03f': 2062}
    carried 37             {'T03f': 2062}
    adjacent 30031         {'T09': 2062}
    sister 260 (d=130)     {'T05': 2062}
    sister 819 (d=273)     {'T05': 2062}
    extension lane 17      {'T09': 2062}
    S6 lane 7              {'T05': 2062}
    shell g (mod 30030)    {'T05': 2062}
```

T05, O8 and T03f each fire a gate of their own label. The O8 controls for an isolated foreign tag and for the foreign d = 1 sister 60061 each carry a same-tag control that is admitted. The T08b variant that leaves a coprime tray behind is refused by T03f. The kernel's single-tray-step variants (an overlapping sister left behind, S6 stepped alone) are refused by the sister-lock gate, which carries the T05 label: no gate carries the label T08b, and that is the owner's intended design for the active kernel (T08b fires through T05; review, observation 1). The uploaded file is v3_1; the active kernel `cram_contract_v3_2.py` was not supplied here, so nothing above is claimed for it (test node T-V32 in the review).

## Other observations from the run

- **B05** K reads against the integer oracle `floor(X/M) mod a`: 76,448 states, 305,792 star reads and 917,376 overlap reads, 0 mismatches. This is an oracle-fidelity check of the kernel's own code; K-Elimination itself is applied, not re-tested.
- **B07** readability: the kernel's R includes the adjacent anchor, so 148 of the targets b in [2, 1000] are readable by the kernel and 132 by the guide's R = 9,636; both criteria agree with what `transduce()` does (0 mismatches over 65 states per b).
- **B11** signed domain and window: in the Dresden configuration and in the sisters-only configuration `admit()` refuses the authentic negative integers tried (−30030, −5, −1: by T09 when extension lanes are declared, by T03f otherwise) and refuses 901,830,930 and 901,830,931 while 901,830,929 is admitted; with two tower rungs 901,830,930 and 901,830,931 are admitted. The K reads and transductions on 1,154 authentic negative readings (with `admit()` bypassed) are exact against the floor-quotient oracle, 0 mismatches. Observation, not a defect claim: the refusal is fail-closed; the contract asks every b to be readable "for all signed sources", so a signed window with a centred K is a test node.
- **B12 and B13** the kernel's own replay never exercises the tower path (`tower_rungs=0`). With rungs (30030, 30031) and (901830930, 901830931) 307 authentic states are admitted and read back; the +1 mutants on each reading are refused by the gate that owns the reading (Tower, T09, T03f, T05). Structural friction, named once: with `tower_rungs > 0` the value is rebuilt by an ascending chain `cur_r += cur_p * k_t` inside `admit()`, which is the digit-by-digit shape the rules say to avoid; the static AST gate matches names only. Test node T-TOWER in the review.
- **B14** the Dresden integers 11,958, 11,959, 11,960 pass through the tray: lanes 2, 5, 13 and carried register 23 all close at 11,960 and `transduce(260)` goes 258 → 259 → 0.

## Squarefree lifting scan (node T-LIFT), preregistered

Statement tested (compendium section 4.3, ledger L03): "For a squarefree composite modulus M = ∏ ℓ_i … a first-order Ramanujan congruence p(Mn + Δ) ≡ 0 (mod M) exists if and only if every constituent prime factor ℓ_i ∈ {5, 7, 11}." Direction (⇐) is the CRT argument. Direction (⇒) is scanned in the form: if a prime ℓ that divides M is outside {5, 7, 11}, no class Δ in [0, M) has p(Mn + Δ) ≡ 0 (mod ℓ) for every n. The compendium's proof step for (⇒) says that Mn + Δ "covers the arithmetic progression ℓ_i m + δ_i"; it covers the residue class mod ℓ_i and only a sub-progression of the integers.

The arithmetic is plain integers: p(m) modulo 2·3·5·7·11·13·17·19·23 = 223,092,870 for m ≤ 300,000 by the pentagonal recurrence. It is **not a CRAM run**: no S6 tray, sister, carry or K read, so the four instance-contract controls do not apply to it (node T-LIFT-CRAM asks whether a lanewise run is wanted).

Preregistration: `tools/check_squarefree_lifting_scan.py` was committed as `7d896cf` before the full run and prints its own source sha256 and the sha256 of its gate text (`50828b52…`). A smoke run at `--limit 20000` preceded that commit and is not evidence (several extension moduli had N ≤ 3 at that limit). `tools/check_squarefree_lifting_followup.py` was written after the full run; its four observations are post-hoc and not gated, and it checks the scan's source hash and table hash before it reuses the scan's table builder.

Outcome, verbatim from `lifting-scan.txt` (exit 0; the gates G2, G3 and G4 decide the exit status):

```
exact pentagonal recurrence == coin-change DP for m <= 1000: True
table A == exact partition numbers mod 223092870 for m <= 2000: True
table A == independent implementation B for m <= 100000: True
Ramanujan congruences at every index of the table: p(5n+4) = 0 mod 5: True (60000 indices), p(7n+5) = 0 mod 7: True (42857 indices), p(11n+6) = 0 mod 11: True (27273 indices)
table sha256 (decimal entries joined by commas): 5ce298adca6cf64cfb971a24e60798dc10b8590f309c31b8bed332b58278a2a3
G3: PASS
G4: PASS
G2: PASS
G1: PASS (no survivor at any of 12 moduli)
G1x: PASS (no survivor at any of 36 moduli)
SUMMARY: 12 core and 36 extension squarefree moduli scanned (N up to 1000), 0 with a survivor; 135 boundary moduli scanned, 2 with a full congruence
```

The core row G1, M = ℓ·c with ℓ in {13, 17, 19, 23} and c in {5, 7, 11}, verbatim (each cell is observed / expected for independent residues; n* is the first n at which p(Mn + D) ≢ 0 mod ℓ):

```
M=    65 = 5*13       l=13 N=1000 | n*>=1: 2/5.00  n*>=2: 0/0.38 | max n*=1 | survivors=0
M=    91 = 7*13       l=13 N=1000 | n*>=1: 3/7.00  n*>=2: 0/0.53 | max n*=1 | survivors=0
M=   143 = 11*13      l=13 N=1000 | n*>=1: 6/11.00  n*>=2: 2/0.84  n*>=3: 0/0.06 | max n*=2 | survivors=0
M=    85 = 5*17       l=17 N=1000 | n*>=1: 2/5.00  n*>=2: 0/0.29 | max n*=1 | survivors=0
M=   119 = 7*17       l=17 N=1000 | n*>=1: 3/7.00  n*>=2: 0/0.41 | max n*=1 | survivors=0
M=   187 = 11*17      l=17 N=1000 | n*>=1: 8/11.00  n*>=2: 1/0.64  n*>=3: 0/0.03 | max n*=2 | survivors=0
M=    95 = 5*19       l=19 N=1000 | n*>=1: 3/5.00  n*>=2: 0/0.26 | max n*=1 | survivors=0
M=   133 = 7*19       l=19 N=1000 | n*>=1: 3/7.00  n*>=2: 0/0.36 | max n*=1 | survivors=0
M=   209 = 11*19      l=19 N=1000 | n*>=1: 7/11.00  n*>=2: 0/0.57 | max n*=1 | survivors=0
M=   115 = 5*23       l=23 N=1000 | n*>=1: 7/5.00  n*>=2: 1/0.21  n*>=3: 0/<0.01 | max n*=2 | survivors=0
M=   161 = 7*23       l=23 N=1000 | n*>=1: 7/7.00  n*>=2: 0/0.30 | max n*=1 | survivors=0
M=   253 = 11*23      l=23 N=1000 | n*>=1: 12/11.00  n*>=2: 0/0.47 | max n*=1 | survivors=0
```

G1x, the 36 extension moduli (ℓ in {13, 17, 19, 23} with c in {1, 35, 55, 77, 385}; ℓ in {2, 3} with c in {1, 5, 7, 11, 35, 55, 77, 385}): no survivor; N runs from 33 (M = 8855, ℓ = 23) to 1000; the largest first failure is n* = 9 (M = 770, ℓ = 2) and, per ℓ, 9 (ℓ = 2), 6 (3), 4 (13), 3 (17), 3 (19), 3 (23) (computed from the 36 lines of the transcript). Reported, not gated, verbatim:

```
  n < 1700: p(143 n + 94) = 0 (mod 11) for every n: True
  n < 1700: n with p(143 n + 94) = 0 (mod 13): 206 of 1700; the first 12: [0, 1, 18, 23, 34, 50, 52, 56, 67, 78, 88, 101]
  17303 n + 237 = 143 (121 n + 1) + 94: the n = 1 (mod 121) below 1700 are [1, 122, 243, 364, 485, 606, 727, 848, 969, 1090, 1211, 1332, 1453, 1574, 1695]; all of them are zeros mod 13: True
  so p(143 m + 94) = 0 (mod 143) holds at 206 of 1700 values of m, all of m = 1 (mod 121) among them, and not at all m
  30 (M, l) pairs over 15 moduli; survivors in total: 0; largest first failure: 8 at M=38, l=2, N=1000
  moduli scanned: 135, of which squarefree: 48; survivors expected by chance over all of them (sum of M / l^N): about 1 in 117101
  moduli with a full congruence: 2, of which squarefree: 0
  HIT  M = 17303 = 11^3*13  l = 13  N = 17  D in [237, 358, 600, 1931, 2778, 4230, 4351, 4956, 5561, 5924, 6892, 8102, 8223, 8949, 9675, 10280, 11248, 11611, 12095, 12216, 12942, 13426, 13668, 14757, 14999, 15241, 16088, 16330, 16572, 16935]
  HIT  M = 14375 = 5^4*23  l = 23  N = 20  D in [3474, 6349, 9224, 12099]
  recalled p(17303 n + 237) = 0 (mod 13), 17303 = 11^3*13: observed for n < 17
  recalled p(14375 n + 3474) = 0 (mod 23), 14375 = 5^4*23: observed for n < 20
```

Post-hoc follow-up, verbatim from `lifting-followup.txt` (FU1 closest call at M = 143; FU2 the classes at 17303; FU3 the zeros of p(143m + 94) mod 13; FU4 the classes at 14375):

```
  M= 143 l=13 max n*=2 classes=[84, 94] (count 2); D mod l=[3, 6]; 24D=1 mod l for [84]
  expectation: D = 94 among the n* = 2 classes at M = 143: True
  N=17; classes found: 30; with 121 | 24 D - 1: 30 (of the 143 classes mod 17303 with 121 | 24 D - 1)
  q = (24 D - 1) / 121: residues mod 11 [1, 3, 4, 5, 9], mod 13 [2, 5, 6, 7, 8, 11]
  expectation: 121 | 24 D - 1 for every class found: True
  classes among the FU2 classes with D = 94 (mod 143): 5; m0 = [1, 34, 56, 67, 78]
  |Z| = 206; |S| = 71; S contained in Z: True; |Z - S| = 135; expected by independent residues for the 1629 other m: 1629/13 (truncated to two places: 125.30)
  N=20; classes: [3474, 6349, 9224, 12099]; gaps: [2875, 2875, 2875]; 14375 / 5 = 2875
  n = 0 (mod 5): 21 terms with 2875 n + 3474 <= 300000; first n with p(2875 n + 3474) != 0 (mod 23): None
  n = 4 (mod 5): 20 terms with 2875 n + 3474 <= 300000; first n with p(2875 n + 3474) != 0 (mod 23): 4
```

Reading, per criterion. [ran] No class survives at the 48 squarefree moduli of G1 and G1x for n < N, so the scan finds no counterexample to direction (⇒) and reproduces direction (⇐) at M = 35, 55, 77, 385; this is a finite witness, OBSERVED, and not a proof. [ran] The compendium's proof step does not follow: Δ = 94 at M = 143 has p(143m + 94) ≡ 0 (mod 13) at 206 of the m < 1700, five sub-progressions m ≡ 1, 34, 56, 67, 78 (mod 121) account for 71 of them, the first being Atkin's, and the remaining 135 sit 0.90 binomial standard deviations from the 1629/13 expected for independent residues (my arithmetic, z² = 147/181). [ran] The two full congruences found in the 135 boundary scans are at non-squarefree M (17303 = 11³·13 and 14375 = 5⁴·23), none among the 48 squarefree scans. The transcript's "moduli" are (M, ℓ) scans: the six products of two of 13, 17, 19, 23 are scanned once for each prime, so the 48 are 42 distinct M (my enumeration from the definitions; 16 of the 42 also belong to G1 and G1x). [my reading] Squarefree is therefore doing work in the statement. [my reading] The 30 classes at 17303 form the product set of the five nonzero squares mod 11 and the six non-squares mod 13 for q = (24D − 1)/121, since q mod 143 is in bijection with the 143 classes that have 121 | 24D − 1 and 5 × 6 = 30; at N = 17 this is an observation about the classes found, not a theorem. Not observed, because not tested: n ≥ N, primes ℓ > 23, squarefree M with more bad primes than the products scanned, and whether Ahlgren–Boylan or Kiming–Olsson cover differences ℓ·c (node T-AB: their hypotheses were not read).

## Controls replay on the attached reference module and on v3_1

`tools/replay_contract_controls.py` checks the module's sha256, inspects its text statically (imports, and calls to `open`, `eval`, `exec`, `compile`, `__import__`), loads it by path and runs only `Config(...)` and `run_controls(cfg)` of the module, on the Dresden sisters in three configurations. It then probes, outside `run_controls`, what `State.admit` does with a +1 on the adjacent-anchor reading (2,062 authentic states, x = 0, 97, … below 200,000). Static inspection: the attached module imports `math` only and calls none of the five names; v3_1 imports `ast` and `math` and has one `open(__file__, …)` at line 616, outside `run_controls`, which the replay does not call. Neither module is copied into the repository.

Setup (same in all runs, full lines in the transcripts): primary S6 = (2, 3, 5, 7, 11, 13), M = 30030, sheet split 2730 × 11, adjacent anchor 30031. Sisters with d and the lanes they guard: 260 (130; 2, 5, 13), 365 (5; 5), 584 (2; 2), 819 (273; 3, 7, 13), 242 (22; 2, 11), 11960 (130; 2, 5, 13), 36 (6; 2, 3), 530 (10; 2, 5); the union is all of S6, with the hooks at 2 and 11 guarded. Carried 23 and 37 in the first configuration; extension lanes 17 and 19 in the first two; R = 13,051,848,227,748 in the first. Starting offsets: each module's `run_controls` writes its own states (12345 with source tag "ctl", 54321 with tag "foreign", and the loops over range(0, 200000, 97) and range(0, 30000, 7)); the Dresden station rows were not supplied. K reads and transductions that ran: the oracle check inside `run_controls` (transduction to the readable targets and the boundary read at x = 0, 7, … below 30,000), and whatever `admit()` derives for its own gates, in particular the T03f defect with κ_full = (g − r_A) mod M; no other K read or transduction was run.

| Configuration | Attached module: controls with an entry | Attached module: +1 on the adjacent anchor | v3_1: controls with an entry | v3_1: +1 on the adjacent anchor |
|---|---|---|---|---|
| carried 23, 37; extension 17, 19 | 4 of 4 (T03f 2062/2062) | refused 2062 of 2062, gate T03f | 4 of 4 (T03f 2062/2062 REJECTED) | refused 2062 of 2062, gate T09 |
| no carried; extension 17, 19 | 2 of 4 (T05, T08b; O8 and T03f without an entry) | **admitted 2062 of 2062** | 4 of 4 | refused 2062 of 2062, gate T09 |
| no carried; no extension | 2 of 4 (same) | **admitted 2062 of 2062** | 4 of 4 | refused 2062 of 2062, gate T03f |

[ran] The attached module reports no exception and no message when it skips O8 and T03f: they sit under `if cfg.carried:` (module line 178). [work] v3_1 aims O8 at the adjacent anchor and, with no carried register, T03f at the anchor's own reading (v3_1 lines 558 to 583), which is why its report always has four entries. The contract says that a gate which cannot be met stops the run. [my reading] *off by one* for the attached module: the controls for carried registers are correct as written and the case of no carried register lacks the guard that v3_1 has on the adjacent anchor. Nothing here is claimed for the active kernel `cram_contract_v3_2.py`, which was not supplied (node T-CTRL-SKIP, repeated under T-V32). A second, wording-level difference is named once in the review (friction 9): both modules call the per-reading event tag "Lane 1", while the owner's clarification of 22 December 2026 makes Lane 1 the modulus-1 time lane.

## Square-class certificate (node T-CERT), conditional on H1

Local run on 27 December 2026. `tools/check_square_class_certificate.py` (sha256 `e30fa91e…`) fixes its gates in a preregistered text whose sha256 it prints (`1c4e38c5…`) and refuses to run when the scan source or the scan receipt differs from the hashes named in it. It is plain integer arithmetic, not a CRAM run; node T-LIFT-CRAM stays blocked on the active kernel.

The one published theorem it rests on, called H1. Radu, J. reine angew. Math. 672 (2012), Theorem 5.4, as stated in Ahlgren–Beckwith, arXiv:2508.19512v2, Theorem 2.1: if p(mn + β) ≡ 0 (mod ℓ) for all n, then the same congruence holds for every β′ with 24β′ − 1 ≡ a²(24β − 1) (mod m) for some a with gcd(a, 6m) = 1. The primary text of Radu 2012 was not read. The statement is the same in the two preprints that quote it (ABR23 Theorem 3.1 and AB25 Theorem 2.1, both citing it as [Rad12, Theorem 5.4]), and H1 is a hypothesis of every certificate below.

What the certificate says. If every such square-class orbit of residue classes modulo M contains some N ≤ 30,000 with p(N) ≢ 0 (mod ℓ′), then by H1 no β gives p(Mn + β) ≡ 0 (mod ℓ′) for all n, hence none gives p(Mn + β) ≡ 0 (mod M). For squarefree M the orbits are the classes of equal signature, where for a prime r ≥ 5 dividing M the entry s_r(N) is 0 when r | 24N − 1 and the Legendre symbol (24N − 1 | r) otherwise. The primes 2 and 3 impose nothing, since 24N − 1 ≡ −1 modulo 2 and modulo 3. An uncovered orbit is a candidate, not a congruence.

Outcome, verbatim from `lifting-certificate.txt` (exit 0; gates G0 to G4 decide the exit status, G5 is reported):

```
   G1: PASS   (exact table to 30000 equals the coin-change DP for m <= 1000 and the scan's table at every m <= 30000; Ramanujan's three congruences hold at every index)
   (b) orbit of 237 in Z/17303: 30 elements; equals Raum's 30 B: True; equals the scan's survivors: True
   (c) survivors of the scan at 14375: [3474, 6349, 9224, 12099]; orbits [[3474, 12099], [6349, 9224]]: True
   G2: PASS
   G3: PASS
   G4: PASS
   48 of 48 certified; the largest N needed to cover the last class is 5199 (range LE = 30000)
   1816 of 1816 moduli certified; not certified: 0
   largest N needed over this family: 11659
SUMMARY: G0 to G4 PASS; 48 of 48 scan moduli certified for all n (conditional on H1); 1816 of 1816 squarefree M <= 3000 certified, 0 not
```

[my reading] What this adds: direction (⇒) for the 48 scanned moduli, and for every squarefree M ≤ 3000 with a prime factor outside {5, 7, 11}, is certified for all n and not only for n < 1000, on the two inputs H1 and an exact finite table. What it does not add: for 913 of the 1816 (610 at ℓ = 2 and 303 at ℓ = 3 in the printed counts) the smallest certifying prime is 2 or 3, where the published statement that no congruence modulo 2 or 3 exists for any m (the main theorem of Radu 2012, a different statement from H1, as quoted in the preprints below) already gives the conclusion without H1. The other 903 rest on H1 and the table. The seven squarefree M ≤ 3000 with every prime in {5, 7, 11} are excluded by design, since Ramanujan's congruences hold there. Nothing here is a statement about M > 3000, and nothing about non-squarefree M. The by-product that the 30 classes of Atkin's congruence at 17303 form exactly one orbit, and the four classes at 14375 exactly two orbits of two, is an exact computation (G2 b, c); the mutation gate G4 rejects three corrupted orbit definitions.

Literature, read for statements only. Three preprints were downloaded, read, and are not copied into this repository; their sha256 are recorded here.

| Preprint | sha256 |
|---|---|
| arXiv:2006.07645v3, Ahlgren, Beckwith, Raum, "Scarcity of congruences for the partition function" (Amer. J. Math. 145 (2023)) | `3c2afbe4…` |
| arXiv:2508.19512v2, Ahlgren, Beckwith, "Scarcity of partition congruences on semiprime progressions" | `d1117c1c…` |
| arXiv:1911.04925v1, Raum, "Congruences on Square-Classes for the Partition Function" | `577cbbdb…` |

A file saved as the primary text of Radu 2013 (28,552 bytes, sha256 `2184773e…`) held no extractable text and was not used. The primary texts of Kiming–Olsson 1992, Ahlgren–Boylan 2003, Radu 2012 and Radu 2013 were not obtained: the publisher and author pages answered 503, 429 or a reset connection and were not retried or bypassed. What follows is what the three preprints state about them, [my reading] sorted by what it covers for the compendium's direction (⇒):

- Modulus 2 or 3, any m: no congruence p(mn + β) ≡ 0 (mod ℓ) for ℓ = 2, 3 (the main theorem of Radu 2012, "A proof of Subbarao's conjecture", as stated in ABR23 and AB25).
- M = ℓ prime ≥ 13: none (Ahlgren–Boylan 2003, with Kiming–Olsson 1992 giving β ≡ 1/24 (mod ℓ); as stated).
- Any modulus m and prime ℓ ≥ 5: ℓ | m and (1 − 24β | ℓ) ∈ {0, −1} (Radu 2013, Theorem 1.1, as stated).
- ℓ ≥ 13 and Q squarefree with Q | 24β − 1: no congruence p(ℓQn + β) ≡ 0 (mod ℓ) (ABR23, Section 3, which derives it from Ahlgren–Boylan 2003 and H1; as stated).
- M = ℓQ, Q ≠ ℓ prime ≥ 5: no congruence when Q divides 1 − 24β (ABR23 Theorem 1.5(1), as stated in AB25 Theorem 2.3); none apart from Ramanujan's for ℓ < 1,000 and Q < 10^13, and for ℓ < 10,000 and Q < 10^9 (ABR23 Theorem 1.3); the set of such Q has density zero for ℓ ≥ 5, with β ≢ 1/24 (mod ℓ) when ℓ ∈ {5, 7, 11} (AB25 Theorem 1.1). ABR23 remarks that non-existence at modulus ℓQ implies non-existence at ℓQQ′ for many Q′ (by Radu 2013, Theorem 4.3 and Lemma 4.5); the range of Q′ was not worked out here.
- Open: the statement for every squarefree M. ABR23 writes that no example of p(ℓQn + β) ≡ 0 (mod ℓ) or p(ℓQ²n + β) ≡ 0 (mod ℓ) is known outside Ramanujan's, and speculates that none exists.
- Atkin 1968 (as cited in ABR23): 30 values of β with p(13·11³n + β) ≡ 0 (mod 13), which is the 17303 case of G2 (b).

## Scope

- Group A and B check bounded ranges and exact identities. Finite scans are witnesses, not proofs; the theorems the compendium cites (Ahlgren–Boylan, Kiming–Olsson, Atkin, Zwegers, Bruinier–Funke) were checked by venue and title only when this audit was written on 22 December. On 26 and 27 December three preprints that state the partition-congruence theorems were read for their statements (section on T-CERT); the primary texts of Ahlgren–Boylan, Kiming–Olsson, Radu 2012 and Radu 2013 were not read.
- Group A nodes A06, A14, A15\*, A21, A23 and A24 recompute the compendium's own K-read arithmetic on toy or abstract moduli as plain integers and never load S6; their S6 counterparts are group B nodes B02, B05, B06, B09, B11, B12, B13.
- Node A22 is a measured baseline in arbitrary-precision real arithmetic (mpmath, 40 digits; not IEEE-754 and not CRAM) kept in `tools/baseline_hl.py`, labelled as such; nothing else imports it. The ln-growth null of A09f uses the same module. No float appears on a CRAM path (the group A file passes its own A1 self-gate, the group B file passes the kernel's `check_static_compliance`).
- Items that rest on data that was not supplied were **reported, not run**: the 69-station table (148 shift, K_36 isolation of the six 178 stations, F74 counts), the half-LSB pixel statistic 49.47% to 50.06%, `carry_questions_output.txt` counts (20,539 and 9,000 cases), the order-3 ψ clock at ℓ = 5 ("Q:ψ" is not defined in anything supplied), the 65/65 pairs and 14 primes, the atlas of section 6.2 (910 ± 1 per mille, 571 per mille, 12:1, 500:1), the F₂ inversion of the degree-labelled prefix modulo 30,030 and the Franklin cancellation of section 5.3 (repository computations, not repeated here), and the T40 and v9.1 identifiers.
- The lifting scan and its follow-up are finite witnesses: n < N with N between 33 and 1000 for the squarefree moduli, primes ℓ up to 23 and the listed cofactors c. They say nothing for n ≥ N, for ℓ > 23 or for other squarefree M. The Atkin and Weaver-type congruences are observed for n < 17 and n < 20 and were recalled from the literature by name only.
- The controls replay covers two uploaded modules on the Dresden sisters only; the active kernel `cram_contract_v3_2.py` was not supplied, and nothing in this directory is claimed for it.
- Group B ingested its states through the kernel's own `admit()` with fixed seeds; samples in B10 and B12 are strided, as stated in each note.
- A Lean build does not bind a reading to its source, operation, phase or epoch; the O8 control tests the harness's source tag, which is the producer's contract, not a proof.

## Reproduce

```sh
sha256sum -c evidence/current/compendium-audit/SHA256SUMS
python3 -I tools/check_compendium_claims.py --receipt REPLAY_CLAIMS_RECEIPT.json
python3 -I tools/check_compendium_cram_runs.py --kernel PATH_TO_cram_contract_v3_1.py --kernel-sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007 --receipt REPLAY_CRAM_RUNS_RECEIPT.json
python3 -I tools/check_squarefree_lifting_scan.py --receipt REPLAY_LIFTING_SCAN_RECEIPT.json
python3 -I tools/check_squarefree_lifting_followup.py --receipt REPLAY_LIFTING_FOLLOWUP_RECEIPT.json
python3 -I tools/check_square_class_certificate.py --receipt REPLAY_CERTIFICATE_RECEIPT.json
python3 -I tools/replay_contract_controls.py --module PATH_TO_cram_contract.py --sha256 b3c0e664c8fb9e9169fe02722bb9f01b11509f72f02d4cc049cf5ba5b7f63d91
python3 -I tools/replay_contract_controls.py --module PATH_TO_cram_contract_v3_1.py --sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007
```

The group B harness and the controls replay refuse (exit 2) a module whose sha256 differs from the one given; the controls replay also refuses (exit 3) a module whose static inspection finds a refused import or call. The follow-up refuses to run if the scan's source hash differs from `65ca690d…`. `--skip-slow` on the group A command skips node A22 only.
