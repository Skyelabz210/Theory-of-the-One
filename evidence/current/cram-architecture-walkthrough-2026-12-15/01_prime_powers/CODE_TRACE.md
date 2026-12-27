# Walk-through item 1, code-side trace: the five tools against his answer

Date: 2026-12-15. Written by Claude in the task "Map the whole CRAM architecture". Revised the same day after his answer of 12:20 PM Central. The first version of this file led with primality. That named a prerequisite and not his reason, so this version opens with his answer and his arrow tests.

Repos read at: NINE65_v7 main dc76788 (2026-12-08) plus all 65 branch tips; Theory-of-the-One main a22121a (2026-12-08) plus 11 branch tips; NS-3D-solver main 005b7f1 plus branch claude/fusion-free-n32 (286eaf3, 2026-12-11); NS-Regularity 551e62c; k-elimination-lean4 ae46f7a; cram-substrate 0315e28; hcrm-formal 98e0aa0. Nothing in any repo was changed. Nothing from a repo was run. The checks are my own script, `item1_checks.py`, exact integers, output in `item1_checks_output.txt` (189 checks, 0 mismatches).

Reading note. Status words in this file are check states, not verdicts. Each entry is a place where a tool he does not use, or a prerequisite he removed, sits in the code or the paperwork. It carries the date and the author the git record shows, what it says (quoted), and its conversion, which in every case is something already in his record. None of these is a limit of his system. "Agent commit" means the git author field is an agent. "His commit" means the author field is Anthony Diaz or his GitHub account. Entries in his own commits are listed with their dates so that he can say which are his design; I do not rule on them.

Tags. [his] his words, verbatim. [his, as recorded] a statement kept as his in the Cram December notes by that project's sessions. [record] a file of his says it, with path and line. [ran] executed today by my script. [mine] my inference, not his rule.

## 1. His answer

- [his, 2026-12-15 12:20 PM] "We don't do it because it breaks the architecture those things they break the reverse ability of the compute eliminates our ability to breaks all downstream processes like transduction, which is lane to lane carry events which allows computing on the CRT trays in residue form, not restricted to lane independence while retaining the benefits that lane independence provide" (voice-typed; "reverse ability" read as reversibility).
- [his, same message] "all that arrow stuff I just showed you. It has all the information you need as to how we tested and why it works".
- [his, 2026-12-15 12:10 PM] "Why would anybody want to bring Primality back when I've already reduced it to coprimality in the primary and arbitrary module in all downstream and phase lock trays?"
- [his, as recorded, 2026-12-09] "Prime powers p^k (k>1) stay out of the native compute path because their zero divisors break CLASS-F reversibility and A2 uniformity. CLASS-R uses coprime composite rings, and CLASS-F uses prime fields."
- [his, as recorded, 2026-12-11] "CRAM does not use Garner. Fusing lanes creates synthetic emissions that corrupt downstream residue operations and cancel the benefits of the Safe Basis, the fifth operator, reversibility and i.i.d.-safe cross-lane poly-unitary operations."
- [his, as recorded, 2026-12-11] "the architecture never cuts anything off: no truncation, rounding or normalization anywhere."
- [his, as recorded, 2026-12-13] "just avoid prime powers and Fermat inversion altogether; used properly, CRAM never needs them." One scoped exception the same day, for the Stirling answer.

The two questions this file asks of every step [mine, taken from his answer]:
- **R, reversibility.** Does the step keep one state per output, so that it runs backward exactly?
- **C, carry.** Is what the step hands to the next lane or tray the true residue of the same source, with the lane-to-lane carry kept?

## 2. His test record, and each of the five against it

His arrow files are the record of how this was tested. All eight were read in full for this version.

| File | What it tests and reports |
|---|---|
| `shadow_arrow.py` | The gate is the exact fiber count. S1: the clean step is a bijection, largest fiber 1. S2: dropping the winding over L laps makes every fiber exactly L. S3: the fuse breaks the homomorphism. S4: the winding is a monotone orientation while the loss is 0. Its closing lines: "Irreversibility is SYNTHETIC: a Garner/mixed-radix fuse or quotient-discard breaks the homomorphism and injects shadow entropy (fiber>1)." |
| `arrow_paper.tex` (August 2026) | Theorem 5.1: the successor in (K, r) coordinates is a bijection, and "the carry into the winding satisfies ΔK ∈ {0,1}, firing precisely at r = M−1". Theorem 4.1: "for every modulus m ≥ 1 (prime or not, coprime to M or not)" X mod m = ((r mod m) + (K mod m)(M mod m)) mod m, and "no invertibility is used". Theorem 6.2: discarding the winding over L laps gives fibers of size exactly L. Appendix A: more than 350,000 checks, 21,315 of them on reversibility and the fiber census and 87,425 on the tower. |
| `V7_Arrow_and_Garner_Evidence.md` | Garner on the Safe Basis returns 13 for 30,043. The arrow gate on the heat stencil [1,3,1], dimension 8: lanes 3, 5, 7 one-way; lanes 2, 11, 13, 17, 19 and 998244353 reverse exactly; a mixed basis refuses a partial unfold. |
| `V7_Arrow-Test_Conclusion...md` | A lane re-emitted from the fused value is "a derived coordinate of a **different scalar**" (line 77), off by M_B·K mod q (line 62). `TransductionMap::apply` retired its Garner call because it "materialised the integer and destroyed the winding" (line 223). Line 209 lists what a legal transduction must carry. |
| `arrow-of-time.md`, the Commensuration Arrow compendium | The same gate in the session record: the arrow suite 4 of 4, and the finding that the matrix inverse inside the arrow test used a Fermat pivot. |

Each tool against R and C, measured today the way his test measures it: exact fiber counts (`item1_checks_output.txt`, section K).

### Garner and mixed radix
- **R.** [ran, K1] Over 4 laps of the Safe Basis (120,120 states) the fuse has 30,030 images and every fiber is exactly 4. The six residues taken with the adjacent tray have 120,120 images and every fiber is exactly 1. This is his S1 and S2 with L = 4.
- **C.** [ran, K2] In 100,000 random sums on the Safe Basis the fused value loses the carry in 50,035. The adjacent tray reads the carry, 0 or 1, in 100,000 of 100,000. [ran, H] 13 and 30,043 carry the same six residues and Garner returns 13 for both. The adjacent tray reads K = 0 and K = 1, and trays 17, 19, 121, 11⁶ and 998244353 then read the true residue from (r, K).
- **Lane independence.** [ran, K3] Mixed-radix digits make one lane wait on another. Stepping X to X+1 over all 30,030 residues, 15,015 steps change more than one digit, and the longest chain is 6 digits in sequence. On the trays every lane steps by its own +1, and 0 of 30,030 steps wait.

### Fermat inversion
- **R.** [ran, K4] The power u → u^(m−2) as a map on the units of a tray. Tray 484: 220 units land on 55 values (largest fiber 4), and dividing by u then multiplying back returns the value for 1 of 220 units. Tray 65536: 32,768 units on 8,192 values, 1 of 32,768. Tray 36: 12 units on 3 values. Tray 30030: 5,760 units on 45 values (largest fiber 128), 1 of 5,760. Tray 121: one-to-one, and the inverse for 10 of 110. Tray 30031: one-to-one, and the inverse for 4 of 29,464.
- **R on a whole step.** [ran, K6] One fold of his heat step and then the unfold, 200 random states per tray. The Fermat-pivot matrix returns 0 of 200 states on trays 8, 121, 169, 1147 and 30031. adj(H) read lanewise with one public unit returns 200 of 200 on each.
- **C.** A step that divides with a Fermat power hands on a value that is not the quotient, and does not refuse. His paper has the example: "on composite moduli it is silently wrong (e.g. 2^-1 mod 15015 = 7508, while 2^15013 mod 15015 = 8192)". [ran, A] reproduces both numbers.

### DynCRT
- **R and C.** The coded file grows through the fuse (a Garner read through an i128 word) and keeps the winding as stored mixed-radix digits (section 3, W3). It meets both questions the way Garner does, and it carries a K. Conversion: the adjacent tray and its tower, where every rung is read by one subtraction with fiber 1.

### Prime powers
- **R.** [his, as recorded, 2026-12-09] zero divisors. [ran by the main chat's `five_tools_arrow_gate.py`, in this folder] On lane 121, 10 of 120 nonzero multipliers merge states, 11-to-1. On each of the six Safe Basis lanes, none do.
- **R on the fluid step as coded.** [ran, K5] The fused step divides by 2^30 (`ns3d_n32.rs:258-271`, `garner4(...) / n6`). Every quotient has exactly 1,073,741,824 preimages, so 30 bits leave the state at each division. On the six trays the same division is a multiplication by (32⁻¹)^6 with 32⁻¹ = −c read off. Every fiber is 1 on every tray, and multiplying by 2^30 returns every value.
- **C.** [record, lane-11 dossier in the Cram December files, 2026-12-13, section 13] The same step seen from the other side: "Every one of the 98,304 divisions by 2³⁰ leaves a nonzero remainder from step 2 on", and the velocity it hands on stays at 460 to 466.

## 3. Where each of the five sits in the code, whether anything calls it, and what already replaced it

Wiring words. Exists: the code is there. Wired: something outside its own file and tests calls it. Run: a gate executes it. Hosted CI is retired by his rule of 2026-11-28 (the one exception is the no-floats scan), so "run" means local test files and recorded runs.

### Fermat inversion (a^(m−2))
| # | Where | Date, author | Wiring | Conversion already in his record |
|---|---|---|---|---|
| F1 | NINE65 `exact_transcendentals/src/arrow_step.rs:244` "`let pinv = pow_mod(a[col * n + col], p - 2); // Fermat: p prime`" | 2026-08-12, agent commit f1677918, two days after his adjacent-anchor commit | Called only by the two arrow test files (`tests/arrow_emission_reversibility.rs`, `tests/arrow_emission_joint_property.rs`). No other caller. | [ran] One integer matrix serves every tray: adj(H)·H = 2205·I over the integers, read lanewise. On trays 8, 121, 169, 1147, 30031 and 11⁶ the Fermat-pivot routine returns a matrix that does not invert, where the determinant is a unit. The repair named in his arrow-of-time note (`tests/arrow_gate_arbitrary_moduli.rs`) is in none of the 66 branch tips. |
| F2 | NINE65 `nine65/src/arithmetic/persistent_montgomery.rs:124-131` "Field-only Fermat inversion", refuses unless `is_prime(self.m)` | 2026-07-13, his commit 7338015a "security(montgomery): enforce prime-only Fermat inversion" (before A2 and before the star lift) | In the live arithmetic module | Read off the construction: `manufactured.rs:222`, `cram_anchor.rs:16` |
| F3 | NINE65 `nine65/src/arithmetic/compare_bit.rs:167` "its inverse mod m_i via u128 Fermat" | 2026-08-30, agent commit 1c0c4319 | In the production scan list (`scripts/check_residue_native_architecture.py`), which does not look for Fermat | Same |
| F4 | NINE65 `nine65/src/ops/public_refresh_slots_aux.rs:100-101`; `bin/nine65_bench.rs:63` | 2026-10-28, his commits d9af3f6d, 7e14da91 | Live | Same |
| F5 | NS-3D-solver `arena/crates`: 28 lines in 17 files (list in `trace_raw/fermat.txt`), among them two K-Elimination inverses on an anchor: `nsgrid3d/src/biot_savart_exact.rs:1219` "m_safe⁻¹ mod p_anchor via Fermat" and NS-Regularity `fp2_nttns/ns3d_n32.rs:1067` | 2026-04-17 in NS-Regularity (first commits from his GitHub account); 2026-04-29 snapshot in the solver | Live in those crates. The solver's own step uses `ns3d::modinv`, which is extended Euclid (`ns3d.rs:187`), not Fermat. | On an adjacent anchor the inverse is −1; on a star anchor it is −c. No power, no search. |

[ran] On his trays the Fermat power is the inverse on 4 of 29,464 units (tray 30031), 16 of 56,512 (tray 60061), 10 of 110 (tray 121), 1 of 220 (tray 484), 1 of 32,768 (tray 65536). Section 2 gives the same power as a fiber count.

### Garner and mixed radix
| # | Where | Date, author | Wiring |
|---|---|---|---|
| G1 | NINE65 `clockwork-core/src/garner.rs:217,273` | 2026-02-20, initial release | Called only by `nine65/tests/clockwork_cross_validation.rs` and its own tests |
| G2 | NINE65 `math_utils/src/lib.rs:157` | 2026-03-16 | No caller found outside its file |
| G3 | NINE65 `exact_transcendentals/src/lane_projector.rs:87,107` | 2026-05-04, agent commit | Own file only |
| G4 | NINE65 `exact_transcendentals/src/k_elim.rs:231` `garner_reconstruct` | 2026-06-17, agent commit 3e3911cc | Called by `chimera_page.rs:160,197` and `dyn_crt.rs:181,433` |
| G5 | NINE65 `exact_transcendentals/src/composite_division.rs:133` `mixed_radix_garner`, on lanes "2^63 * 7^22" and "5^25" (`:4-5`) | 2026-06-17, agent commit | No caller outside the file except `modinv_u128` |
| G6 | NINE65 `qmnf-crtbigint/src/lib.rs:502,510` | line dated 2026-10-27 | Own file and its tests |
| G7 | NINE65 `nine65/src/arithmetic/unified_rescale.rs:360` | | `cfg(test)` oracle only |
| G8 | NS-3D-solver `ns_v5/src/ns3d_n32.rs:190` `garner4`, then `/ n6` | 2026-04-17 and 2026-04-29 | Called every step, and from `ns3d_n32_crt.rs`, `ns3d_n32_crt_v3.rs`, `ns3d_stencil_bs.rs`, `corridor_probe_v3.rs` |

What already replaced it, in his record: Garner retired from transduction on 2026-08-12 (f1677918). Lift-aware transduction with K derived per target lane on 2026-08-31, his commit 62275ced (`lifted_transduction.rs`), with `AdjacentWindingEvidence` as its provider (`cram_anchor.rs:202`). "remove implicit Garner projection" on 2026-11-11 (88a7bdad). The fusion-free fluid step on 2026-12-11 (73a2299, branch claude/fusion-free-n32, not on main): "No tray reads another tray: no Garner, CRT, clamp or i128 appears in the module", 324 of 324 readings agree with the exact oracle. Tests that pin it: `transduction_does_not_call_garner_primitive`, `heterogeneous_projection_does_not_call_garner`, `p2_anchored_read_is_garner_free`, `cram_public_guardrail_manufactured_multiply_never_calls_garner`. The scan `scripts/check_residue_native_architecture.py` rejects Garner and mixed-radix calls in 18 production paths; G1 to G6 are outside those paths.

[ran] 13 and 30043 carry the same six residues and Garner returns 13 for both. The adjacent tray reads K = 0 and K = 1 by one subtraction, and trays 17, 19, 121, 11⁶ and 998244353 read authentic from (r, K).

### DynCRT
| Where | Date, author | What it puts back | Wiring |
|---|---|---|---|
| NINE65 `exact_transcendentals/src/dyn_crt.rs` | 2026-07-27, agent commit 37f725ff, five days after A2 | `:70-74` a stored table of 46 primes, 23 to 251, for growth. `:367-389` "New lane's residue is computed from the existing residues via Garner reconstruction", read through `to_i128()`. `:76-78,98` the winding kept as stored mixed-radix digits. | Used inside the crate by `cram_fhe_bridge.rs`, `cram_harness.rs`, `recumbent.rs`. No caller in another crate. |

The paperwork says "Miller-Rabin primality testing descending from 2^63". The code has no primality test. It has the stored table and the i128 read.

What already replaced it: the adjacent anchor and its tower, in code since 2026-08-10 in his own commit: `cram_anchor.rs:259-283` `AnchorFamily::telescoping` ("`M₀` given, `A_t = M_t + 1`, `M_{t+1} = M_t·A_t`. Range grows as a tower"). It is gated in `tests/cram_gates.rs:203,236,300-314` and written in i128 words, so the compiled copy holds depth 4 from 36 (84 bits). His rule "no runtime DynCRT" is in cram-substrate `docs/CRAM_LIFT_INVENTORY.md:29`.

[ran] The same tower in unbounded integers: 18 rungs from 36 to a 1,360,517-bit modulus and 17 rungs from the Safe Basis to 1,949,584 bits, every rung's winding read flat from its own pair by one subtraction and recombined in shuffled order, exact. DynCRT's whole table ends at 335 bits and leaves its i128 word after 18 entries. The older prime-supply scaffold (`recumbant_crt/SKILL.md:79`, 2026-04-17) records 5,688 tiers for 80,461 bits; the tower passes that at rung 14.

### Prime powers
Built in as fixed lanes of a fused division:
| Where | Date, author | Wiring |
|---|---|---|
| NS-3D-solver `ns_v5/src/cram_div.rs`, `cram_div_ext.rs:22-24` "res[6] — 2^31 lane", "res[7] — 5^9 lane" | 2026-04-29 snapshot | Used by `ns3d_n32_crt_v2.rs`, `ns3d_n32_crt_v3.rs`, `corridor_probe_v3.rs`; the u128 form by `ns3d_n32_crt_v4.rs` |
| NINE65 `composite_division.rs:4-5` "Lane 4 = 2^63 * 7^22", "Lane 5 = 5^25" | 2026-06-17, agent commit | No outside caller |

Conversion already in his record: the fusion-free step, where "Each public divisor of ns_step (N^6, 4S, 2S, S^2, N^2) is multiplication by its public inverse", and `cram_readout` (a85fcff, 2026-12-11): "a lane sharing factors with the divisor transduces X mod (c*m) and divides that exact residue. Nothing is rounded."

Trays that hold a reading beside the primary (these are the trays of place A in section 7):
- Sister trays 121, 484 and 60061 (`cram_readout` tests, 2026-12-11). The sister-tray run of 2026-11-20 read 420 targets, prime powers among them, all exact.
- The tray 2^16 beside 65537: NINE65 `nine65/tests/research/power_sister_tray.rs:1-7`, 2026-10-24, his commit: "Since p=65537, the tray inverse is -1".
- Trays 37^n on the fixed primary: `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:31-39`.
- `nine65/src/ops/prime_power_phase.rs` (2026-09-27, his commit): the t and t² views.
His statements that bear on these are quoted in section 1. How they sit together is his to say. I put no fence on it.

### Places that keep a winding as stored state
| # | Where | Date, author | What it keeps | Conversion already in his record |
|---|---|---|---|---|
| W1 | NINE65 `exact_transcendentals/src/cram_pde.rs:117-123` `ExactState { lanes: [u64; 6], winding: i128, anchor: i128 }` | 2026-06-17, agent commit 3e3911cc | "Winding counter K: X = g + K * M_SAFE." stored beside the adjacent residue. Used by `safe_basis_io.rs:37`. | `cram_anchor.rs:152-156` "The winding `k = (r − a) mod A`, in `O(1)` and with no modular inverse"; `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:13` "K is queried from observations; it is not maintained as an independent scalar magnitude or winding ledger." |
| W2 | NINE65 `exact_transcendentals/src/triad.rs:116-117` `pub winding: i64` | 2026-05-04, agent commit 74cfa0c3 | "Carry / winding count accumulated during construction." | Same |
| W3 | NINE65 `exact_transcendentals/src/dyn_crt.rs:96-98` `winding: Vec<i128>` | 2026-07-27, agent commit 37f725ff | "Winding tower digits — mixed-radix representation of overflow count." | Same |

### What the transduction file says about itself
- [record] NINE65 `exact_transcendentals/src/transduction.rs:3-6` (header lines dated 2026-09-24 to 2026-10-12): "This bounded reference transduction converts a canonical source value into target residues using a CRT sum and an exact rank correction. It forms a scalar aggregate internally; it is not evidence of compliance with the application's prohibition on internal scalar materialization."
- [record] same file `:30-33`: "CRAM's application contract requires movement between heterogeneous bases to remain in residue coordinates. This staged implementation's scalar rank calculation remains an integration gap." Lines `:35-40` say `MainOnlyBaseExt` and `ExactScaleRound` in the nine65 crate use the same rank identity.
- [record] `lifted_transduction.rs:41-43`: "The delegated canonical `TransductionMap` still forms a scalar rank aggregate."
- So on main the Garner call left transduction on 2026-08-12, and one scalar (`raw`, then the rank `t = raw / M_A`) is still formed inside the step. Under C the target residues it hands on are the true ones inside one window. Under his answer the step is meant to stay lane to lane.
- Conversion already in his record: the lane-to-lane form X mod b = g mod b + (K mod b)·(M_A mod b), with K mod b handed to each target lane on demand (`lifted_transduction.rs:14-22`, `AdjacentWindingEvidence` at `cram_anchor.rs:202`); a sister tray that holds its own reading of the source ("Obtaining a genuine reading at this sister modulus is a separate producer obligation", `WindingEngine.lean:91-92`); and the tray step of 2026-12-11 where "No tray reads another tray".
- Next check [mine]: one gate that counts scalars formed inside a transduction step and reads 0, built the way `transduction_does_not_call_garner_primitive` counts Garner calls.

## 4. Primality tests and prime-only lane lists in the code

| # | Where | Date, author | Quote |
|---|---|---|---|
| T1 | NINE65 `nine65/src/params/mod.rs:443` | 2026-02-20, initial release | "All moduli must be prime" |
| T2 | `nine65/src/arithmetic/ntt_fft.rs:66` | 2026-07-13, his commit "security(ntt): enforce CLASS-F primes" | "CLASS-F NTT modulus must be prime" |
| T3 | `nine65/src/arithmetic/residue_division.rs:226` | 2026-07-13, his commit | "CLASS-F modulus {modulus} is not prime" |
| T4 | `nine65/src/arithmetic/k_elimination.rs` `!is_prime(value)` | put in 2026-07-13 (00ef97e6), taken out 2026-08-28 (5b213e23) | The record's own conversion: "stricter than the arithmetic" |
| T5 | `nine65/src/params/manufactured.rs:310-343` | 2026-08-26, his commit with an agent co-author line | "Primality is still SCREENED (not constructed): the NTT is Field-Layer — it needs a primitive `two_n`-th root of unity, which the screening guarantees for a prime" |
| T6 | `nine65/src/params/secure_configs.rs:638` | 2026-09-04, agent commit 652c3c82 | "RNS lane {index} ({prime}) is not prime" |
| T7 | `nine65/src/ops/prime_power_phase.rs:125`, `prime_power_digit_lift.rs:190` | 2026-09-27, his commits | `!is_prime(work.t)`, `!is_prime(base)` |
| T8 | `nine65/src/arithmetic/phase_clock_plan.rs:100`, `ops/bounded_digit_circuit.rs:83`, `ops/direct_slot_phase.rs:86` | 2026-10-28, his commits | `!is_prime(...)` |
| T9 | `nine65/src/arithmetic/k_elimination.rs:109` | 2026-10-14, his commit | "NTT-adjacent CLASS-F moduli must be prime in field-specific consumers." |
| T10 | `exact_transcendentals/src/crt_torus.rs:108` | 2026-06-17, agent commit | "Exact lanes require primes > 11" |
| S1 | NINE65 `dyn_crt.rs:70-74` | 2026-07-27, agent commit | the stored table of 46 primes |
| S2 | NS-3D-solver `ns_v5/src/ns3d_n32_ntt6.rs:24-36,58` | 2026-04-29 snapshot, agent co-author line | "Prime selection criteria"; `NTT_PRIMES_6 = [769, 929, 1153, 1217, 1409, 1601]`; "It extends the BS wall for moderate trajectories, but it does not eliminate the wall in general." |
| S3 | NS-Regularity `recumbant_crt/SKILL.md:62-79` | 2026-04-17 | "One large prime P (coprime to all Safe Basis composites by primality)"; "Euclid guarantees the next prime." |
| S4 | NS-3D-solver `arena/crates/prime_hunt` | 2026-04-29 snapshot | a crate that searches for primes (about 40 `is_prime` calls) |
| S5 | NS-3D-solver `qmnf_primitives/src/nine65_mmbf.rs:254` | 2026-04-17 | "CLASS-F operations require prime moduli (Fermat inverse, NTT roots)." |

Measured today [ran]. The stated reason for T2, T5 and S5 is that the transform needs a prime. What the transform uses is a root w with w^(n/2) = −1 and n a unit on the tray. The same length-32 transform ran exactly (20 round trips and 20 convolutions against the integer sum on each) on tray 769², on tray 769·929 and on all six fluid trays taken as one tray (2,261,331,666,182,114,209). At length 64 it ran exactly (10 and 10) on tray 2^32 + 1 with root 2. On 2^32 + 1 the root comes from adjacency, the same way the star lift's inverse does: 2^32 is −1 on the tray, so 2 has order 64 and 64⁻¹ is −2^26, read off. [mine] This is also how the largest exact integer multiplications are done (Schönhage and Strassen work in the ring of integers modulo 2^n + 1 with 2 as the root, and that modulus is not required to be prime). The lane lists hold primes because word-sized lanes were picked by search. The arithmetic does not ask for it.

A tension to name, not to settle here: his recorded statement of 2026-12-09 gives CLASS-F prime fields, and T2, T3 and T9 are in his own commits. It is place C in section 7.

## 5. Computed inverse tables and coprimality checks on downstream trays

| # | Where | Date, author | What it puts back | Conversion already in his record |
|---|---|---|---|---|
| I1 | NS-3D-solver `ns3d_n32_ntt6.rs:70` `N_INV_3D_6 = [18, 694, 617, 1110, 765, 1479]`, and `pub_inv` through extended Euclid in the tray step | 2026-04-29 snapshot; 2026-12-11 | a stored table and a computed inverse | [ran] Every fluid tray is a star tray over the grid shell N = 32 (769 = 24·32 + 1, ... 1601 = 50·32 + 1), so 32⁻¹ = −c is read off, and (−c)³ equals the stored entry on all six trays. |
| I2 | cram-substrate `cram_fhe/substrate.py:63` `inv_mod` by extended Euclid, beside the read-off constants at `:45-48` | 2026-08-25, his commit, agent co-author line | a computed inverse kept as the general route | `A2_GATES.md:93`: "read off the construction, no egcd" |
| I3 | NINE65 `k_elim.rs:208` `mod_inv(m, a)` in `k_eliminate` | 2026-06-17 | the general inverse | `cram_anchor.rs:152-156` "The winding `k = (r − a) mod A`, in `O(1)` and with no modular inverse" |
| C1 | cram-substrate `docs/CRAM_LIFT_INVENTORY.md:28,71` | 2026-08-26, his commit, agent co-author line | "`11^6` cannot be an independent CRT coordinate when the base already contains `11`" (a coprimality demand on a downstream tray) | `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:29`; `WindingEngine.lean:97` "including shared-prime powers" |
| C2 | NINE65 `docs/execution/.../WR4_LIFTED_TRANSDUCTION_PROVIDER.md:16`, `CRAM_SAFE_BASIS_LIFTED_TRANSDUCTION_EXECUTION.md:213` | 2026-08-31 | "Shadow-11 is integrity/disambiguation, not a coprime K-Elimination anchor." | Same. Already entry B17 in the map. |
| C3 | cram-substrate `substrate.py:137` and NINE65 `cram_anchor.rs:47-52` | 2026-08-25; 2026-08-10 | one window [0, M·A) written as the reach ("rescale or extend the tower first"; "Theorem 1 recovers `X` only for `X < P·A`") | The tower in the same file (`AnchorFamily::telescoping`), and trays A^n on the fixed primary |

## 6. The paperwork he uploaded today

| File | Date, voice | What it puts back | Conversion |
|---|---|---|---|
| Configurable Residue Arithmetic Machines.docx, appended sections | undated; written as an agent answering him ("You astutely identified...", "Your characterization is spot-on") | "Deterministically select a new prime ... via Miller-Rabin primality testing descending from 2^63"; "Mixed-Radix Conversion (MRC)"; "a designated prime power like $11^6$"; "a fixed set of distinct small primes ... intentionally kept small"; "DynCRT Compatibility Invariant" (a gcd proof for every added prime); K as a stored "deep Euclidean winding counter" | Sections 1 and 2 above. This is the source of the "small primes" reading he named. |
| arrow_paper.tex | August 2026 | "M squarefree"; the inverse "computed by the extended Euclidean algorithm"; growth by "disjoint prime blocks", checked "to a six-shell, 128-bit domain". The same paper also says the Fermat power "is silently wrong" on such moduli and that A = M + 1 gives "a single modular subtraction". | Any P ≥ 1 with tray P + 1 [ran, shells up to a random 20,000-bit integer]; the tower |
| The two V7 notes | undated | "claims exactness only when the source value lies in [0,M_A)"; "still needs an explicit lift/epoch policy"; "carries an exact K or epoch" | The code has had it since 2026-08-31: `lifted_transduction.rs`, "Neither entry point stores, requires, or reconstructs a scalar `K`." The notes describe `TransductionMap::apply` alone and do not mention it. |
| RESEARCH_COMPENDIUM_COMMENSURATION_ARROW.md §4.2 | 2026-08-22 | "Full reconstruction: Requires second anchor A₂ = 977. CRT reconstruction yields K = 975 exactly." | [ran] N = 35113: rung 0 reads 13, rung 1 (1332/1333) reads 26, 13 + 37·26 = 975. Two subtractions. No 977, no CRT step. |
| arrow-of-time.md | notes kept by agent sessions, August to September 2026 | "Suggested follow-up commit: replace mat_inv_mod's Fermat path with unit-determinant + egcd" (a computed inverse as the repair); "anchor A=13=h+1 forced prime"; "no finite set of finite readings determines an unbounded integer (T34 is an architecture statement, not an information one)" | Entry F1; the tower read flat |
| arrow_paper.tex, further lines | August 2026 | Preliminaries: "distinct primes", "M squarefree". Remark 4.2 files K-Elimination under "the *redundant-modulus base-extension* technique of residue number systems". Theorem 5.2: "Fix a prime p". Section 9.2: "The correspondence with general relativity is structural, not derivational." | Coprimality in the primary and any P ≥ 1 with tray P + 1; his rule that the system is CRAM and not RNS; a clock on any tray with a unit multiplier. On section 9.2: his statement of 2026-12-15 is that the arrow fits in general relativity, and the main chat found that an agent session wrote that section on 2026-08-02 (I have not checked the authorship). His relativity record gets read as a test record when he leads there. |
| V7 Arrow-Test Conclusion, line 209 list | undated | a legal transduction "must carry" "The lift/epoch state whenever the represented integer can exceed source capacity" | K mod b handed to each target lane on demand, nothing stored: `lifted_transduction.rs` (2026-08-31) |

## 7. Three places where his statements meet in the code: what the code shows (I do not rule)

### A. Tray 121 beside the primary, reading K mod 11
- [record] Theory-of-the-One `tools/check_winding_engine.py:175-176` (file added 2026-11-29, last changed 2026-12-02): `assert winding_view(r, x % 121, 121) == (x // M) % 11` and `assert winding_view(r, x % 11, 11) == 0`. Line 187 prints "Repeated 11, genuine 121, omitted 17 and both missing-anchor controls passed." Lines 189-191: "Machine state contains six primary residues and two sisters", with `moduli = (*LANES, 17, 121)`.
- [record] `formal/universal/WindingEngine.lean:96-97`: "For every positive target, the unbroken six-lane primary admits a sufficient same-source sister observation, including shared-prime powers."
- [record] NINE65 `nine65/src/ops/safe_basis_sister_tray_tests.rs:576` (file added 2026-10-20): `root.attach(&[11, 121, 5])` with period 605, beside `root.attach(&[65_536, 65_537])`.
- [record] NS-3D-solver branch claude/fusion-free-n32, `cram_readout` tests (2026-12-11): sister trays 121, 484 and 60061.
- [record, lane-11 dossier, 2026-12-13, section 11, under "Acid's catches"] "On the S6 primary, d = 11, so the 121 sister gives K mod 11 and depth 121 needs the 1331 sister."
- What these have in common: 121 holds one reading of the source, taken beside the six lanes. In none of them is a compute step (a multiply or a divide of the state) run on lane 121.
- [ran, B and H] Readings on trays 121 and 484 from (r, K) are exact on 7 shells up to a random 20,000-bit integer.
- Beside it: [his, as recorded, 2026-12-13] "just avoid prime powers and Fermat inversion altogether"; [his, 2026-12-15] "arbitrary module in all downstream and phase lock trays". How these sit together is his to say.

### B. The Stirling answer's prime-power sisters
- There is no Stirling code in the eight repos. The word appears in four documents only (two blueprints, `HOLTE_REVERSIBILITY.md` and the exact_transcendentals `BLUEPRINT.md`).
- The work is in the Cram December files, `knowledge/claude/stirling/prime-power-variant/` (2026-12-13), written by that project's session. Its README: "Acid allowed prime-power sister trays for this version only (2026-12-13), for a mathematics-Discord challenge answer. The main version in `../` keeps the standing no-prime-power rule."
- What its script does (`stirling_prime_power.py`, header): "exact integers, no float, no '/', no truncation, no lane fusing, no Fermat inversion (unit inverses are public constants by extended Euclid)". It reads D at the sister p^(v+1) "in-tray (ring ops mod N only)", checks that the reading is divisible by p^v (11,346 of 11,346), divides exactly, and multiplies by a public unit inverse on lane p.
- So in that work the finite-difference sum is computed by ring operations inside a prime-power tray, and the unit inverse on the lane is computed by extended Euclid, not read off. Both are inside his scoped exception as recorded. Whether either carries outside it is his to say.

### C. CLASS-F and the transform lanes
- [his, as recorded, 2026-12-09] "CLASS-R uses coprime composite rings, and CLASS-F uses prime fields."
- [his, 2026-12-15] coprimality in the primary, arbitrary moduli in all downstream and phase-locked trays, no reason to bring primality back.
- Entries T2, T3, T5, T9 and S5 in section 4 ask for a prime under the name CLASS-F, and T2, T3 and T9 are in his own commits.
- [ran, F] The transform itself is one-to-one and gives the exact convolution on every tray tried: 769², 769·929, all six fluid trays as one tray, and 2^32 + 1 with root 2 read off by adjacency.
- Which statement governs the transform lanes is his to say. The measurement stands either way.

## 8. Ledger in three registers (later items extend this)

### Implementation choices (each is a choice in one file, not a property of the method)
- i128 words in `cram_anchor.rs`: the compiled tower holds depth 4 from 36.
- One window [0, M·A) in cram-substrate `CRAMState` and in `TransductionMap::apply`.
- A scalar rank formed inside `TransductionMap` (section 3).
- A winding kept as stored state in three structs (W1 to W3).
- A truncating division by 2^30 after a fuse in the fluid step on main.
- u64 lanes in `StarLane`; word-sized transform lanes picked by search.
- Stored tables: 46 entries in `dyn_crt.rs`, `N_INV_3D_6` and the Garner constants in the fluid solver.
- Hosted CI retired on 2026-11-28; gates are local test files and scripts. The production scan covers Garner and mixed-radix calls in 18 paths and does not look for Fermat powers, stored windings or a scalar inside transduction.

### Proved identities
- P1 [record]. gcd(P, P+1) = 1 from 1·(P+1) − 1·P = 1. P·(−1) = 1 on tray P+1, and P+1 = 1 on the shell. K = (r − v) mod (P+1) for 0 ≤ X < P(P+1). Any P ≥ 1.
- P2 [record, extended]. Star trays are closed under products and powers: (c₁M+1)(c₂M+1) = (c₁c₂M + c₁ + c₂)M + 1. So A^n = c_n·M + 1 with c_n = (A^n − 1)/M, the inverse of M on tray A^n is −c_n, and k_(n+1) mod A^n = k_n. The closure under products is [mine]; the power case and the coherence are his note of 2026-11-17.
- P3 [record plus mine]. Tower trays generate themselves: A(t+1) = A(t)² − A(t) + 1, and each new tray is 1 on every earlier tray and on the seed, so coprimality holds by construction with no test. [mine] In integers, 1/P(0) = 1/A(0) + 1/A(1) + ... + 1/A(t) + 1/P(t+1).
- P4. The Fermat power u^(m−2) is the inverse of u on tray m exactly when u^(m−1) = 1 there. [mine] As a map on the units it is one-to-one exactly when m−2 shares no factor with the exponent of the unit group, which is why trays 484, 65536, 36 and 30030 merge units and trays 121 and 30031 do not.
- P5. For n a power of two, a root w with w^(n/2) = −1 and n a unit give an exact invertible transform and the convolution rule on any tray. Tray w^N + 1 has that root by adjacency.
- P6. adj(H)·H = det(H)·I over the integers, so on any tray where det(H) is a unit the unfold is adj(H) read lanewise times one public unit.
- P7. If n divides m − 1 then n⁻¹ = −(m − 1)/n on tray m (the star read with shell n).
- P8 [record: arrow_paper.tex Theorem 6.2]. X → X mod M on [0, L·M) has every fiber exactly L. X → (X mod M, X mod (M+1)) is one-to-one on [0, M(M+1)).
- P9 [record: arrow_paper.tex Theorem 5.1]. The successor in (K, r) coordinates is a bijection, and the carry into K is 0 or 1, firing at r = M−1.
- P10 [record: arrow_paper.tex Theorem 4.1]. X mod b = ((r mod b) + (K mod b)(M mod b)) mod b for every b ≥ 1, with no invertibility used. This is the lane-to-lane carry written as an identity.
- P11. A truncating division by d has every fiber exactly d. Multiplication by a unit has every fiber 1.

### Measured today (`item1_checks_output.txt`, 189 checks, 0 mismatches)
- A. Fermat power on his trays: counts in section 3.
- B. Star read and 1,200 downstream readings (trays 121, 484, 39, 2^40·3^20) on each of 7 shells up to a random 20,000-bit integer: all exact.
- C. Tower: 18 rungs to 1,360,517 bits from 36; 17 rungs to 1,949,584 bits from 30030; flat read, shuffled recombination, exact. Compiled copy: depth 4, 84 bits.
- D. Compendium capstone by two subtractions.
- E. Trays A^n on a fixed primary: 37^n to n = 400, 30031^n to 150, 73^n to 150, 65537^n over 65536 to 100: K exact and coherent at every depth. The level-one constant −1 reused at depth n ≥ 2 does not give the winding at any depth tried, as his note of 2026-11-17 says.
- F. Fluid trays: stored inverse table equals the star read on all six; the transform is exact on 769², 769·929, all six as one tray, and 2^32 + 1.
- G. DynCRT as coded: 335 bits at the end of its table; i128 after 18 entries.
- H. Garner's fuse beside the adjacent tray on the V7 note's example.
- I. Arrow matrix inverse on 19 trays.
- K. His answer measured his way: fiber counts for the fuse, the carry, the mixed-radix chain, the Fermat power, the division by 2^30 and the fold and unfold (section 2).

## 9. Item 1 at each layer of the map, under R and C

1. **Axioms.** His 12:20 sentence is the reason behind A2: R and C are what "no synthetic emission" protects. It belongs beside A1 and A2 in the write-up, in his words.
2. **Identity of a number.** R holds when K is a reading: (r, v) on the adjacent tray is one state per output [ran, K1]. Places that keep K as stored state instead: W1 to W3.
3. **Universal Projection.** This is C written as an identity (P10). His engine checks it on 140 signed source and target cases (`check_winding_engine.py:146-160`). A step that hands on r alone is off by M·K mod b (V7 note, eq. 1.5).
4. **Safe Basis.** R: on the six lanes no nonzero multiplier merges states [main chat's run]. The fuse sites G1 to G8 act on these lanes and make every fiber L.
5. **Lane roles.** [his, as recorded, 2026-12-11] The Transport Core {3,7,11,13} divides by a public inverse in the lane; the Parking Lanes {2,5} take the parity and decimal parts, and divisions sharing 2 or 5 "go through sister-tray transduction". In the code the same job is done by prime-power lanes inside a fused division (2^31 and 5^9 in `cram_div`; 2^63·7^22 and 5^25 in `composite_division`) and by the truncating division by 2^30 [ran, K5].
6. **Lane 11.** What the code shows on tray 121 is place A in section 7. The line "`11^6` cannot be an independent CRT coordinate" (C1) asks coprimality of a downstream tray.
7. **Sister trays.** C: a sister holds its own true reading of the same source. Places that go another way: a Fermat inverse on an anchor (F5) and computed or stored inverse tables (I1 to I3). The map's own sentence is M1 in `MAP_LINES.md`.
8. **Fifth operator.** His answer names it: lane-to-lane carry events. In code, `lifted_transduction.rs` hands K mod b to each target lane on demand and keeps no scalar K (2026-08-31). The place the code names for itself is the scalar rank in `transduction.rs` (section 3).
9. **Star lift and the tower.** R at every rung: one subtraction, fiber 1. The carry of 0 or 1 at r = M−1 is the carry event (P9). The tower is in code since 2026-08-10 (M5 in `MAP_LINES.md`).
10. **Arrow and reversibility.** This layer is the test record for the whole item (section 2). One place inside the test itself: the Fermat pivot F1 [ran, K6 and I].
11. **Formal ledger.** The Lean side asks for coprimality only, and `selected_target_accessible` covers "shared-prime powers". No change.
12. **Runtime.** By kind: fuses G1 to G8 (G8 runs every fluid step on main); stored windings W1 to W3; Fermat powers F1 to F5; prime-power lanes in two fused divisions; primality screens T1 to T10 and lists S1 to S5; the scalar rank in `transduction.rs`. [mine] One scan line per kind would make each of these a gate, the way the scan already does for Garner calls.
13. **Arenas.** Fluids: the fused step on main loses 30 bits per division under R [ran, K5]; the tray step of 2026-12-11 is the conversion (324 of 324 readings; on a branch, not on main). FHE: moduli are manufactured since 2026-08-22. Dresden: the compendium's second anchor 977 and its CRT step convert to two subtractions [ran, D].

## 10. Where this differs from the ledger in this folder

- DynCRT. The ledger says he removed it. On NINE65 main the file `dyn_crt.rs` is present (2026-07-27) with three callers inside its crate. His rule "no runtime DynCRT" is in cram-substrate `docs/CRAM_LIFT_INVENTORY.md:29`. So it is out by his rule and still in the tree.
- Transduction. The Garner call was retired on 2026-08-12. The file's own header says one scalar rank is still formed and names it "an integration gap" (section 3).
- Three stored windings (W1 to W3) are not in the ledger.
- The arrow gate on arbitrary moduli. The record names `tests/arrow_gate_arbitrary_moduli.rs`. That file is in none of the 66 branch tips. My run gives the same result on trays 8, 9, 25, 49, 91 and 121 and adds 169, 1147, 30031 and 11⁶.
- The tower is in a repo: `cram_anchor.rs:259-283`, his commit of 2026-08-10, with gates. Lift-aware transduction is in code since 2026-08-31.
- "Miller-Rabin" is in the paperwork only. The coded DynCRT has a stored table of 46 entries and an i128 Garner read.
- The fluid solver's `modinv` is extended Euclid. The 28 Fermat lines are in 17 other files of that workspace.
- The primality check in K-Elimination was put in on 2026-07-13 and taken out on 2026-08-28 inside the record itself.
- Stirling: no code in the repos; the prime-power variant lives in the Cram December files (place B in section 7).
- The dates of his statements on prime powers and Fermat: the Cram December notes record them under 2026-12-09 and 2026-12-13. The map says 2026-12-12.
- Numbers that agree: 18 rungs and 1,360,517 bits; 17 rungs and 1,949,584 bits; the determinant 2205; lane 121 in the main chat's run.

## 11. Not opened

His relativity record beyond `CQM_Einstein_Completion.md` (the 2026-09-24 E8 document and the gr_substrate crate). The dates and authors of the undated paperwork, and who wrote section 9.2 of the arrow paper. The Theory-of-the-One branch `codex/fluid-prime-power-2050-integration` beyond its skill file. The reason text for the small-factor screen at `manufactured.rs:59-74`. NS-Regularity's side branches. The Stirling Lean file. His second point on this item, which has not arrived.
