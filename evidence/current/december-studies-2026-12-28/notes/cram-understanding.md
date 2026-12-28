---
name: cram-understanding
description: Consolidated reading of CRAM from the cram proofs (NINE65_v7) and Theory of the One; read before explaining or using CRAM
---

> Reading note: status words here are not verdicts. Every result stays active. This is a study note written 2026-12-13 from NINE65_v7 @ `dc76788` (`docs/proofs/cram/ATLAS.md`, `FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md`, `PRIME_FAMILY_RECONCILIATION_2026-11-17.md`, `lean4/CRAMUniversal/docs/cram/CORE_SPEC.md`) and Theory-of-the-One @ `a22121a` (`foundations/theory_of_the_one/theory_of_the_one.md`, `docs/FOUNDATIONS.md`, `docs/EUCLID_TO_CRAM.md`, `docs/ARCHITECTURE.md`, `docs/WINDING_ENGINE.md`). Acid's own corrections from the study are folded in.

# CRAM, as read from the proofs

## 1. Thesis

Compatible residue observations are the primary state of an exact arithmetic machine. The One generates the coherent finite scalar states. Authentic phase information and certified domains supply every further observable on demand. Typed operations preserve meaning across representation changes. (Theory of the One §1.2.)

Euclid Book VII is the base: the unit, number as a multitude of units, measurement by repeated subtraction (Props 1–2), prime and relatively prime. Modern Euclidean division, signed integers and CRT are explicit extensions that each name their premises (`EUCLID_TO_CRAM.md`).

## 2. State: one source, many readings

- The semantic source x is a **ghost variable** in proofs. It is never an independently carried runtime integer (CORE_SPEC §2).
- Runtime state = canonical observations of that one source, frame/view identity, and the source/operation/phase/epoch bindings their producer must supply.
- K, scalar magnitude and a running winding tower are **never stored or serialized**. Query temporaries exist only for their consumer.
- Lanes are not independent variables updated one by one. Every reading is h_j(x) of the same x. An admitted instruction F acts on the source, and the emitted readings are h_j(F(x)). The joint relation Rep(x, b, (s_j)) is preserved by each instruction and the primary B is left unchanged. Independent per-lane updating is explicitly **not** assumed (CORE_SPEC §5, FIXED_PRIMARY).
- Agreement between overlapping views (77 and 143 on 11) is a consequence of authenticity, not a runtime reconciliation step. `phase_lock_iff_shared_map` is the theorem that certifies a proposed lane-level implementation of an operation, not something the machine checks as it runs.

## 3. The fixed primary Safe Basis

- S6 = (2, 3, 5, 7, 11, 13), period 30,030. Every six-tuple occurs once per period. Omitting any lane p makes 0 and 30030/p collide (`omitted_lane_collision`).
- The primary is **immutable**: no operation adds, removes or replaces a primary modulus. Repacks such as (6, 35, 143) are product-ring equivalences, not permission to change the tray. Factorizations used in proofs (30030 = 2730·11) remove no lane.
- Lane roles are part of the architecture: 2 parking/parity, 3 fabric, 5 surface, 7 bridge, 11 shadow/navigation, 13 boundary. Transport Core {3, 7, 11, 13}: 3003 is coprime to SCALE = 10^4. Parking Lanes {2, 5}. All six lanes are present all the time, every one carrying its role. Shadow-11 is reserved for disambiguation and phase duties ("reserved" ≠ blank or zero).

## 4. Sister trays

- Any positive modulus, including composites, overlaps with the primary, and higher powers of a primary prime as **readings**.
- A sister is dependent through an actual source/phase/operation law. It need not be computable from the primary snapshot. Its existence does not produce its reading: a new view comes from a proved readout or an authentic input boundary.
- Depth grows inside the sister system with no fixed global ceiling. The primary never widens.
- Inheritance is a theorem: with encode/decode e, d and T(e(x)) = e(F(x)), an invariant I of F transports to J(s) = I(d(s)). Initialization plus preservation gives it by induction (Prime Family p. 35, made precise).

## 5. Reading the winding

- X = r + MK. Sister s = X mod A, d = gcd(M, A), a = A/d, m = M/d: authenticity s ≡ r (mod d), and K ≡ ((s − r)/d)·m⁻¹ (mod a).
- Star anchors A = cM + ε: the public inverse is −εc, so K ≡ εc(r − s). At M+1 read (r − s), at M−1 read (s − r).
- An exact signed integer K needs a uniqueness window or more evidence. The congruence class itself needs no range.
- p-adic depth: for p ∤ M and compatible readings a_n mod p^n, k_n = (a_n − r)·M⁻¹ mod p^n commute with reduction and define one p-adic winding. The producer must supply each refinement; repeating a low-precision reading adds nothing. (Prime-power moduli here are sister **readings**; prime powers stay out of the native compute path.)
- The same-defect check a − r − Mk ≡ 0 is not evidence of common origin. Source binding is a separate producer obligation (`phase_check_not_source_binding`).

## 6. Fifth operator (transduction)

- For target b, h_b = b/gcd(M, b). Output lane = (r mod b + (M mod b)·q) mod b, exact iff q ≡ K (mod h_b) (`transduction_lane_iff`, `transduction_signature_iff` over ordered lists with repeats).
- With sisters A_i, R = lcm(A_i/gcd(M, A_i)), and b is recoverable for every signed source iff h_b | R. Primary alone: b | M.
- Scalar X and a winding ledger are not arguments of `transduceTray`.

## 7. Arithmetic contracts

- Modular operations are free; exact division is routine. The contracts are distinct: modular inversion (unit), Euclidean quotient/remainder (d > 0 plus enough dividend information), rational division.
- Shared-factor divisors: Theorem 7, q mod m = (t − ρ)/d with t = X mod dm from a sister (`floor_drop_dispatch`). Theorem 8: x mod N determines q mod m iff m | N/gcd(N, d).
- Carry is an exact cocycle (Theorem 5). Order is lexicographic on (K, r) (Theorem 6), using transient lift coordinates.
- CLASS-R: fixed public units inverted on composite rings. CLASS-F: prime fields when every nonzero data value needs an inverse. No Fermat inversion, no prime powers in the native path.
- No IEEE arithmetic, no hidden scalar reconstruction, no Garner/mixed-radix emission inside residue computation. Integer output only at typed boundaries. Nothing is truncated, rounded or normalized.

## 8. Operators and reversibility

- Heterogeneous lane operations have their own declared semantics. A single-integer read must not be imposed on them (Theorem 9).
- Exactness is mandatory. Reversibility is a capability proved by an inverse law or retained witnesses (Theorem 10: (x, y, z) ↦ (x, y, z + f(x, y)) is bijective; x ↦ (q, ρ) is bijective).
- Lane-order confluence is proved from the dependency relation. Logical parallelism is not statistical independence.

## 9. Where the proofs say work remains (their own ledger)

Primary immutability + authentic dependent observations + preserved phase relations + transfer of each named invariant, refined to the live Rust producer (CORE_SPEC §9, PROOF_OBLIGATIONS). The NTT working trays' phase lock to lanes 2 and 11 is not yet shown beyond the shared integer coordinate in the N=32 round-trip test.
