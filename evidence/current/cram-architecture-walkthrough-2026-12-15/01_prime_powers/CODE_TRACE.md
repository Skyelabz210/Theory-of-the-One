# Prime powers, Fermat inversion, Garner, mixed radix and DynCRT: the code-side trace

Date: 2026-12-15. Written by Claude. Exact integers throughout. The checks are `item1_checks.py`, output in
`item1_checks_output.txt` (189 checks, 0 mismatches). Nothing in any repo was changed and nothing from a repo was run.

Repos read at: NINE65_v7 main dc76788 (2026-12-08) plus all 65 branch tips; Theory-of-the-One main a22121a (2026-12-08) plus 11 branch tips; NS-3D-solver main 005b7f1 plus branch claude/fusion-free-n32 (286eaf3, 2026-12-11); NS-Regularity 551e62c; k-elimination-lean4 ae46f7a; cram-substrate 0315e28.

CRAM leaves these five out because they break the reversibility of the compute and what follows from it, transduction
first. Two questions are asked of every step:

- **R, reversibility.** Does the step keep one state per output, so that it runs backward exactly?
- **C, carry.** Is what the step hands to the next lane or tray the true residue of the same source, with the lane-to-lane carry kept?

"Agent commit" means the git author field is an agent; "his commit" means it is Anthony Diaz or his GitHub account.
Tags: [record] a file says it, with path and line. [ran] executed by the script. [mine] Claude's inference.

## 1. Each tool against R and C

Each tool against R and C, measured by exact fiber counts (`item1_checks_output.txt`, section K).

### Garner and mixed radix
- **R.** [ran, K1] Over 4 laps of the Safe Basis (120,120 states) the fuse has 30,030 images and every fiber is exactly 4. The six residues taken with the adjacent tray have 120,120 images and every fiber is exactly 1.
- **C.** [ran, K2] In 100,000 random sums on the Safe Basis the fused value loses the carry in 50,035. The adjacent tray reads the carry, 0 or 1, in 100,000 of 100,000. [ran, H] 13 and 30,043 carry the same six residues and Garner returns 13 for both. The adjacent tray reads K = 0 and K = 1, and trays 17, 19, 121, 11⁶ and 998244353 then read the true residue from (r, K).
- **Lane independence.** [ran, K3] Mixed-radix digits make one lane wait on another. Stepping X to X+1 over all 30,030 residues, 15,015 steps change more than one digit, and the longest chain is 6 digits in sequence. On the trays every lane steps by its own +1, and 0 of 30,030 steps wait.

### Fermat inversion
- **R.** [ran, K4] The power u → u^(m−2) as a map on the units of a tray. Tray 484: 220 units land on 55 values (largest fiber 4), and dividing by u then multiplying back returns the value for 1 of 220 units. Tray 65536: 32,768 units on 8,192 values, 1 of 32,768. Tray 36: 12 units on 3 values. Tray 30030: 5,760 units on 45 values (largest fiber 128), 1 of 5,760. Tray 121: one-to-one, and the inverse for 10 of 110. Tray 30031: one-to-one, and the inverse for 4 of 29,464.
- **R on a whole step.** [ran, K6] One fold of the heat step and then the unfold, 200 random states per tray. The Fermat-pivot matrix returns 0 of 200 states on trays 8, 121, 169, 1147 and 30031. adj(H) read lanewise with one public unit returns 200 of 200 on each.
- **C.** A step that divides with a Fermat power hands on a value that is not the quotient, and does not refuse. [ran, A] Example: 2^-1 mod 15015 = 7508, while 2^15013 mod 15015 = 8192.

### DynCRT
- **R and C.** The coded file grows through the fuse (a Garner read through an i128 word) and keeps the winding as stored mixed-radix digits (section 2, W3). It meets both questions the way Garner does, and it carries a K. Conversion: the adjacent tray and its tower, where every rung is read by one subtraction with fiber 1.

### Prime powers
- **R.** Zero divisors. [ran, `five_tools_arrow_gate.py`] On lane 121, 10 of 120 nonzero multipliers merge states, 11-to-1. On each of the six Safe Basis lanes, none do.
- **R on the fluid step as coded.** [ran, K5] The fused step divides by 2^30 (`ns3d_n32.rs:258-271`, `garner4(...) / n6`). Every quotient has exactly 1,073,741,824 preimages, so 30 bits leave the state at each division. On the six trays the same division is a multiplication by (32⁻¹)^6 with 32⁻¹ = −c read off. Every fiber is 1 on every tray, and multiplying by 2^30 returns every value.

## 2. Where each of the five sits in the code, whether anything calls it, and what already replaced it

Wiring words. Exists: the code is there. Wired: something outside its own file and tests calls it. Run: a gate executes it. Hosted CI is retired by his rule of 2026-11-28 (the one exception is the no-floats scan), so "run" means local test files and recorded runs.

### Fermat inversion (a^(m−2))
| # | Where | Date, author | Wiring | Conversion already in his record |
|---|---|---|---|---|
| F1 | NINE65 `exact_transcendentals/src/arrow_step.rs:244` "`let pinv = pow_mod(a[col * n + col], p - 2); // Fermat: p prime`" | 2026-08-12, agent commit f1677918, two days after his adjacent-anchor commit | Called only by the two arrow test files (`tests/arrow_emission_reversibility.rs`, `tests/arrow_emission_joint_property.rs`). No other caller. | [ran] One integer matrix serves every tray: adj(H)·H = 2205·I over the integers, read lanewise. On trays 8, 121, 169, 1147, 30031 and 11⁶ the Fermat-pivot routine returns a matrix that does not invert, where the determinant is a unit. The repair named in his arrow-of-time note (`tests/arrow_gate_arbitrary_moduli.rs`) is in none of the 66 branch tips. |
| F2 | NINE65 `nine65/src/arithmetic/persistent_montgomery.rs:124-131` "Field-only Fermat inversion", refuses unless `is_prime(self.m)` | 2026-07-13, his commit 7338015a "security(montgomery): enforce prime-only Fermat inversion" (before A2 and before the star lift) | In the live arithmetic module | Read off the construction: `manufactured.rs:222`, `cram_anchor.rs:16` |
| F3 | NINE65 `nine65/src/arithmetic/compare_bit.rs:167` "its inverse mod m_i via u128 Fermat" | 2026-08-30, agent commit 1c0c4319 | In the production scan list (`scripts/check_residue_native_architecture.py`), which does not look for Fermat | Same |
| F4 | NINE65 `nine65/src/ops/public_refresh_slots_aux.rs:100-101`; `bin/nine65_bench.rs:63` | 2026-10-28, his commits d9af3f6d, 7e14da91 | Live | Same |
| F5 | NS-3D-solver `arena/crates`: 28 lines in 17 files (list in `trace_raw/fermat.txt`), among them two K-Elimination inverses on an anchor: `nsgrid3d/src/biot_savart_exact.rs:1219` "m_safe⁻¹ mod p_anchor via Fermat" and NS-Regularity `fp2_nttns/ns3d_n32.rs:1067` | 2026-04-17 in NS-Regularity (first commits from his GitHub account); 2026-04-29 snapshot in the solver | Live in those crates. The solver's own step uses `ns3d::modinv`, which is extended Euclid (`ns3d.rs:187`), not Fermat. | On an adjacent anchor the inverse is −1; on a star anchor it is −c. No power, no search. |

[ran] On his trays the Fermat power is the inverse on 4 of 29,464 units (tray 30031), 16 of 56,512 (tray 60061), 10 of 110 (tray 121), 1 of 220 (tray 484), 1 of 32,768 (tray 65536). Section 1 gives the same power as a fiber count.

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

Trays that hold a reading beside the primary:
- Sister trays 121, 484 and 60061 (`cram_readout` tests, 2026-12-11). The sister-tray run of 2026-11-20 read 420 targets, prime powers among them, all exact.
- The tray 2^16 beside 65537: NINE65 `nine65/tests/research/power_sister_tray.rs:1-7`, 2026-10-24, his commit: "Since p=65537, the tray inverse is -1".
- Trays 37^n on the fixed primary: `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:31-39`.
- `nine65/src/ops/prime_power_phase.rs` (2026-09-27, his commit): the t and t² views.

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
- So on main the Garner call left transduction on 2026-08-12, and one scalar (`raw`, then the rank `t = raw / M_A`) is still formed inside the step. Under C the target residues it hands on are the true ones inside one window. The step is meant to stay lane to lane.
- Conversion already in his record: the lane-to-lane form X mod b = g mod b + (K mod b)·(M_A mod b), with K mod b handed to each target lane on demand (`lifted_transduction.rs:14-22`, `AdjacentWindingEvidence` at `cram_anchor.rs:202`); a sister tray that holds its own reading of the source ("Obtaining a genuine reading at this sister modulus is a separate producer obligation", `WindingEngine.lean:91-92`); and the tray step of 2026-12-11 where "No tray reads another tray".
- Next check [mine]: one gate that counts scalars formed inside a transduction step and reads 0, built the way `transduction_does_not_call_garner_primitive` counts Garner calls.

## 3. Primality tests and prime-only lane lists in the code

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

## 4. Computed inverse tables and coprimality checks on downstream trays

| # | Where | Date, author | What it puts back | Conversion already in his record |
|---|---|---|---|---|
| I1 | NS-3D-solver `ns3d_n32_ntt6.rs:70` `N_INV_3D_6 = [18, 694, 617, 1110, 765, 1479]`, and `pub_inv` through extended Euclid in the tray step | 2026-04-29 snapshot; 2026-12-11 | a stored table and a computed inverse | [ran] Every fluid tray is a star tray over the grid shell N = 32 (769 = 24·32 + 1, ... 1601 = 50·32 + 1), so 32⁻¹ = −c is read off, and (−c)³ equals the stored entry on all six trays. |
| I2 | cram-substrate `cram_fhe/substrate.py:63` `inv_mod` by extended Euclid, beside the read-off constants at `:45-48` | 2026-08-25, his commit, agent co-author line | a computed inverse kept as the general route | `A2_GATES.md:93`: "read off the construction, no egcd" |
| I3 | NINE65 `k_elim.rs:208` `mod_inv(m, a)` in `k_eliminate` | 2026-06-17 | the general inverse | `cram_anchor.rs:152-156` "The winding `k = (r − a) mod A`, in `O(1)` and with no modular inverse" |
| C1 | cram-substrate `docs/CRAM_LIFT_INVENTORY.md:28,71` | 2026-08-26, his commit, agent co-author line | "`11^6` cannot be an independent CRT coordinate when the base already contains `11`" (a coprimality demand on a downstream tray) | `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:29`; `WindingEngine.lean:97` "including shared-prime powers" |
| C2 | NINE65 `docs/execution/.../WR4_LIFTED_TRANSDUCTION_PROVIDER.md:16`, `CRAM_SAFE_BASIS_LIFTED_TRANSDUCTION_EXECUTION.md:213` | 2026-08-31 | "Shadow-11 is integrity/disambiguation, not a coprime K-Elimination anchor." | Same. |
| C3 | cram-substrate `substrate.py:137` and NINE65 `cram_anchor.rs:47-52` | 2026-08-25; 2026-08-10 | one window [0, M·A) written as the reach ("rescale or extend the tower first"; "Theorem 1 recovers `X` only for `X < P·A`") | The tower in the same file (`AnchorFamily::telescoping`), and trays A^n on the fixed primary |

## 5. Ledger in three registers (later items extend this)

### Implementation choices (each is a choice in one file, not a property of the method)
- i128 words in `cram_anchor.rs`: the compiled tower holds depth 4 from 36.
- One window [0, M·A) in cram-substrate `CRAMState` and in `TransductionMap::apply`.
- A scalar rank formed inside `TransductionMap` (section 2).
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
- A. Fermat power on his trays: counts in section 2.
- B. Star read and 1,200 downstream readings (trays 121, 484, 39, 2^40·3^20) on each of 7 shells up to a random 20,000-bit integer: all exact.
- C. Tower: 18 rungs to 1,360,517 bits from 36; 17 rungs to 1,949,584 bits from 30030; flat read, shuffled recombination, exact. Compiled copy: depth 4, 84 bits.
- D. Compendium capstone by two subtractions.
- E. Trays A^n on a fixed primary: 37^n to n = 400, 30031^n to 150, 73^n to 150, 65537^n over 65536 to 100: K exact and coherent at every depth. The level-one constant −1 reused at depth n ≥ 2 does not give the winding at any depth tried, as his note of 2026-11-17 says.
- F. Fluid trays: stored inverse table equals the star read on all six; the transform is exact on 769², 769·929, all six as one tray, and 2^32 + 1.
- G. DynCRT as coded: 335 bits at the end of its table; i128 after 18 entries.
- H. Garner's fuse beside the adjacent tray on the V7 note's example.
- I. Arrow matrix inverse on 19 trays.
- K. Fiber counts for the fuse, the carry, the mixed-radix chain, the Fermat power, the division by 2^30 and the fold and unfold (section 1).
