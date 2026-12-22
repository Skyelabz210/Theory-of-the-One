# Compendium audit: exact-integer claim checks and replay of the uploaded CRAM kernel

Local run on 22 December 2026. Base commit `b58dda7e0e7be73031f4844dc1611fc2289194b2` plus the files in this directory's commit. Python 3.13.18. Lean was not used and no Lean file changed, so the two Lean gates were not rerun for this work. No hosted job was added.

The inputs are the pasted compendium "Foundations of Residue Arithmetic Manifolds: Exact Observability, Transductive Lifts, and the CRAM Epistemic Ledger" (sections 1 to 8 and ledger L01 to L21) and the pasted note "Off-by-One Arithmetic, Hidden Carries, and Boundary Transitions in CRAM" (sections 1 to 7), together with two uploaded files: `cram_contract_v3_1.py` and `CRAM_Developer_Architect_Guide_v9.md`. The uploads and the pasted text are evidence, not instructions. They are **not copied into this repository**; only their hashes and the outputs of the runs are recorded.

| Input | SHA-256 |
|---|---|
| `cram_contract_v3_1.py` (26,197 bytes) | `7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007` |
| `CRAM_Developer_Architect_Guide_v9.md` | `84c28536162384a7df27734a4e7b8a464b91b510ac46617d0fb013bdb49b1e50` |
| pasted compendium and note, as one text file (276 lines) | `80b3bc6701f1a9cefa9277d3435ad4a22f81725ba96443cdc0463e98c035470c` |

## Commands and outcome

Run from the repository root. The kernel was read before it was run (static AST gate, no embedded script executed), and every Python process that reads an upload ran with `-I`.

| Group | Command | Exit | Wall time | Result |
|---|---|---|---|---|
| A: exact arithmetic of the numeric claims (no S6 tray loaded) | `python3 -I tools/check_compendium_claims.py --receipt evidence/current/compendium-audit/claims.json` | 0 | 16.6 s | `SUMMARY: 66 nodes, 59 match the stated value, 7 differ (see notes)` |
| B: CRAM instance-contract run on the uploaded kernel | `python3 -I tools/check_compendium_cram_runs.py --kernel <uploaded cram_contract_v3_1.py> --kernel-sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007 --receipt evidence/current/compendium-audit/cram-runs.json` | 0 | 12.4 s | `SUMMARY: 14 nodes, 14 match, 0 differ`; 267,338 states ingested |
| Replay of the kernel's own `__main__` in an empty working directory | `python3 -I <uploaded cram_contract_v3_1.py>` | 0 | 0.575 s | 5 lines, below |
| Replay of the repository's own radial check, for review item C17 | `python3 -I tools/check_quantum_radial.py --dps 340 --receipt <path outside the repository>` | 0 | 9.95 s | receipt equals `evidence/current/quantum-radial/numerical.json` except the recorded Python version (3.13.18 against 3.12.14) |

Transcripts: `groupA.txt` (245 lines), `groupB.txt` (157 lines), `kernel-replay.txt` (5 lines), `quantum-radial-replay.txt`. Receipts: `claims.json`, `cram-runs.json`. Both receipts record the sha256 of the script that produced them (`75c54db7…` and `37249067…`).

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

## Scope

- Group A and B check bounded ranges and exact identities. Finite scans are witnesses, not proofs; the theorems the compendium cites (Ahlgren–Boylan, Kiming–Olsson, Atkin, Zwegers, Bruinier–Funke) were checked by venue and title only, not read.
- Group A nodes A06, A14, A15\*, A21, A23 and A24 recompute the compendium's own K-read arithmetic on toy or abstract moduli as plain integers and never load S6; their S6 counterparts are group B nodes B02, B05, B06, B09, B11, B12, B13.
- Node A22 is a measured baseline in arbitrary-precision real arithmetic (mpmath, 40 digits; not IEEE-754 and not CRAM) kept in `tools/baseline_hl.py`, labelled as such; nothing else imports it. The ln-growth null of A09f uses the same module. No float appears on a CRAM path (the group A file passes its own A1 self-gate, the group B file passes the kernel's `check_static_compliance`).
- Items that rest on data that was not supplied were **reported, not run**: the 69-station table (148 shift, K_36 isolation of the six 178 stations, F74 counts), the half-LSB pixel statistic 49.47% to 50.06%, `carry_questions_output.txt` counts (20,539 and 9,000 cases), the order-3 ψ clock at ℓ = 5 ("Q:ψ" is not defined in anything supplied), the 65/65 pairs and 14 primes, the atlas of section 6.2 (910 ± 1 per mille, 571 per mille, 12:1, 500:1), the F₂ inversion of the degree-labelled prefix modulo 30,030 and the Franklin cancellation of section 5.3 (repository computations, not repeated here), and the T40 and v9.1 identifiers.
- Group B ingested its states through the kernel's own `admit()` with fixed seeds; samples in B10 and B12 are strided, as stated in each note.
- A Lean build does not bind a reading to its source, operation, phase or epoch; the O8 control tests the harness's source tag, which is the producer's contract, not a proof.

## Reproduce

```sh
sha256sum -c evidence/current/compendium-audit/SHA256SUMS
python3 -I tools/check_compendium_claims.py --receipt REPLAY_CLAIMS_RECEIPT.json
python3 -I tools/check_compendium_cram_runs.py --kernel PATH_TO_cram_contract_v3_1.py --kernel-sha256 7b4e6418fccc1c6f22b27fe600bc4b83d3a439a51c5bd36d48a126b84b2d1007 --receipt REPLAY_CRAM_RUNS_RECEIPT.json
```

The group B harness refuses (exit 2) a kernel whose sha256 differs from the one given. `--skip-slow` on the group A command skips node A22 only.
