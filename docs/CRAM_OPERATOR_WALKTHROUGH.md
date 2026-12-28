# CRAM Operator Walkthrough and Use Rules

**Status:** Working operator guide for the current Theory-of-the-One repository  
**Repository:** `Skyelabz210/Theory-of-the-One`  
**Prepared:** 2026-12-28  
**Basis:** Current repository sources, especially `AGENTS.md`, `docs/WINDING_ENGINE.md`, `formal/universal/StarLift.lean`, and `adapters/CRAMMockThetaBridge/README.md`; plus the uploaded `walkthrough-originals.zip` and `CRRAM 2.zip`.

This guide is an operating layer over the mathematics and implementation. It does not replace theorem statements, Lean source, implementation contracts, or verification receipts. When a guide sentence and a current source artifact disagree, inspect the current source and record the discrepancy rather than silently choosing one.

---

## 1. What CRAM is

Configurable Residue Arithmetic Machines (CRAM) is an exact computational architecture whose operative state is a coordinated collection of residue observations, anchors, and their bindings.

The central discipline is:

> Preserve authentic observations. Derive the requested coordinate when a consumer asks for it. Do not turn a derived coordinate into persistent machine state.

For a positive shell modulus (M), adjacent anchor (A=M+1), and one signed source (X), let

[
r=X\bmod M,\qquad s=X\bmod(M+1).
]

The adjacent pair supplies the two quotient orientations:

[
K_+=(r-s)\bmod(M+1)=\lfloor X/M\rfloor\bmod(M+1),
]
[
K_-=(s-r)\bmod(M+1)=-\lfloor X/M\rfloor\bmod(M+1).
]

These are congruence classes of the Euclidean quotient and apply to arbitrary signed sources. An exact integer quotient is selected only when an explicit decoding window is part of the requested operation. Most target reads need only the quotient class at the target's required resolution.

CRAM therefore separates:
- the source value at an I/O boundary;
- the authentic residue observations that constitute machine state;
- a derived winding/quotient class;
- a target residue produced by transduction.

Do not collapse these into one stored scalar.

## 2. Fixed frame and working trays

### 2.1 Safe Basis

The current instance contract in `AGENTS.md` fixes the six-lane Safe Basis:

[
S_6=(2,3,5,7,11,13),\qquad M=2\cdot3\cdot5\cdot7\cdot11\cdot13=30{,}030.
]

The primary is immutable within this instance. The internal split (2{,}730\times11) is the declared 11-sheet foliation. Extension lanes and sister trays are declared on top of the primary; they do not replace or widen it.

The Safe Basis is the fixed phase-locking reference frame. It is not a demand that every downstream working modulus be prime or coprime to every other downstream modulus.

### 2.2 Sister trays

A sister is an independently supplied, authentic observation of the same source at its declared modulus. A sister is not calculated from the primary residue and is not a seventh primary lane.

A downstream sister may use an arbitrary positive modulus. Its relationship to the primary is governed by source authenticity and phase-lock evidence, not a primality classification. For a sister modulus (A), the shared-factor consistency condition is expressed through (d=\gcd(M,A)): its observation must agree with the primary source class modulo (d).

A coprime sister has (d=1), so there is no nontrivial shared-factor comparison to perform. That does not remove the need for source identity, event identity, and the applicable defect checks.

### 2.3 Coverage and readability

The current `AGENTS.md` instance contract declares two configuration-time requirements:

1. **Coverage:** the union of the Safe-Basis prime factors represented by (gcd(M,A_i)) over the declared sisters is exactly (S_6).
2. **Readability:** for a target (b), at least one declared sister must cover the target's required reduced winding modulus by itself.

Define

[
h_b=\frac{b}{\gcd(M,b)},\qquad d_i=\gcd(M,A_i).
]

A sister (A_i) covers (b) when

[
h_b\mid A_i/d_i.
]

Use one covering observation for the target read. Do not combine partial winding classes from several sisters to manufacture coverage.

---

## 3. The CRAM read cycle

Use this sequence for a new computation.

### Step 1 — State the requested observable

Write down the actual output required:
- a residue modulo target (b);
- a quotient/winding class modulo (h_b);
- an exact signed integer at an I/O boundary under a declared decoding interval;
- a finite coefficient packet or finite root evaluation;
- or a proof/check result.

Do not begin by deciding to reconstruct (X). Begin with the observable the consumer needs.

### Step 2 — Declare the source and event

Every observation must identify the same source and the same event/epoch tag. The source and event binding is part of the data contract, not descriptive metadata.

Independent rows are ingested as independently written source states. Sequential updates must use the declared common update map across all trays so that shared phase relations remain valid.

### Step 3 — Declare the configuration

Record:
- the immutable Safe Basis and (M=30{,}030);
- every sister and extension modulus;
- the intended target moduli;
- which sister covers each target;
- the public inverse or adjacent-anchor orientation required by the selected read;
- the source/event binding mechanism;
- the declared operation schemas and their admission conditions.

Run configuration-time coverage and readability checks before processing data.

### Step 4 — Ingest authentic observations

Ingest the primary residues and each sister's own observation of the same source. Do not synthesize a sister value from a primary residue or from a previously decoded integer.

Keep the observation identity, modulus, value, source binding, and event binding together.

### Step 5 — Admit the state, fail closed

The current instance contract names these negative controls for every configuration: **T05, T08b, O8, and T03f**.

The admission path also checks the declared phase-lock relations, same-source/event binding, and the star-pair defect condition. A failed gate is a contract violation. Do not continue with a partially admitted state or silently repair the input.

Use the error's gate identifier to locate the violated invariant. Correct the source observation or configuration, then rerun the complete admission suite.

### Step 6 — Derive winding only when requested

Use the star pair and the declared orientation. For the adjacent pair ((P,P+1)), the two subtraction orientations expose the positive and negative quotient classes.

For a general unit anchor, use its public inverse certificate. For a nonunit anchor, use the corresponding defect-division and reduced-inverse theorem; do not apply a unit formula outside its hypotheses.

The star lift is a readout construction. It does not create a persistent (K), epoch counter, rollover counter, or lane-wrap ledger.

### Step 7 — Transduce into the target

For target lane (b), let (t_b=r\bmod b), (m_b=M\bmod b), and let (q_b) be the derived winding class at the required resolution. The target projection is

[
\operatorname{project}(t_b,q_b,m_b,b)
=(t_b+m_b(q_b\bmod b))\bmod b.
]

The required information is (q_b\equiv K\pmod{h_b}). The Lean transduction theorem connects that condition to the authentic target residue (X\bmod b).

The target read is local to its own evidence. Neither a reconstructed scalar (X) nor a stored winding ledger is an argument to the abstract transduction contract.

### Step 8 — Preserve the receipt

Record the configuration, source/event identifiers, observations or their secure references, selected sister, target modulus, orientation, gate outcomes, operation/schema versions, theorem or implementation path, and test receipt.

A result without its provenance is not a reproducible CRAM result.

---

## 4. StarLift and depth

StarLift is the mechanism that makes winding observable at additional depth while leaving the primary Safe Basis fixed.

The Lean source `formal/universal/StarLift.lean` explicitly defines both adjacent orientations and proves that they return the positive and negative quotient classes modulo (M+1) for arbitrary signed sources. The proof does not require a magnitude bound for the congruence-class result.

The current instance contract describes the star pair and lifted anchors as observations of the same source. The star anchor is refined through the declared tower:

[
P_0=M,\qquad A_t=P_t+1,\qquad P_{t+1}=P_tA_t.
]

The opposite orientation (P-1) is retained as a witness in the defect check. Do not omit the negative orientation from an explanation of the architecture.

Important distinctions:

- **Target-class read:** asks only for (K\bmod h_b); no integer magnitude reconstruction is required.
- **Exact integer decode:** requires an explicitly declared interval/window for choosing one integer representative from a congruence class.
- **Depth:** comes from additional authentic sister/star observations and the star-lift readout, not from widening the primary.
- **State:** stores observations and bindings; winding is derived when requested.

Do not describe one rung's representative range as a global limit on what a target-class query can read. Do not say that a target must wait for a lane wrap or that the machine advances a carry counter.

---

## 5. Operations and heterogeneous computation

CRAM operations are defined by declared schemas over residue lanes. A heterogeneous operation may use different lane-level operators while preserving a common semantic result under its stated admission conditions.

For every operation, document:
1. input register types and lane order;
2. per-lane operator schema;
3. constants and their lane representations;
4. admissibility conditions, including any required inverses or divisions;
5. output interpretation;
6. phase/source/event preservation;
7. exact semantic oracle and lane-consistency tests.

Never infer that a schema is valid merely because one example returns the expected residue. Test its full declared domain or state the exact tested domain.

The uploaded three-variable 3-SAT study is a useful worked example of heterogeneous Boolean gates and residue-space existential folding. Its report explicitly labels the result a source-semantics replay rather than a fresh compiled Rust integration run. Preserve that provenance when using the example.

---

## 6. Mock-theta and q-series walkthrough

The current repository includes formal coefficient constructions and finite residue-packet evaluation for Ramanujan's original third-order functions (f,\phi,\psi,\chi), as well as formalized fifth- and seventh-order groups.

The operating path is:

1. identify the exact q-series and its coefficient convention;
2. generate or import the finite coefficient sequence under the named formal construction;
3. declare the period (L) and root condition (z^L=1);
4. distribute coefficient contributions into residue packets by exponent class modulo (L);
5. obtain the required target/root observation through the CRAM anchor bridge;
6. evaluate the finite character sum;
7. retain the coefficient source, period, root premise, truncation index, theorem name, and verification receipt.

For a finite truncation,

[
C_{N,L,i}(t)=\sum_{d<N,\ d\equiv i\pmod L}a_dt^d,
\qquad
\sum_{i<L}C_{N,L,i}(t)z^i
=\sum_{d<N}a_d(tz)^d
]

when (z^L=1). The finite packet identity is not by itself an infinite-series boundary theorem. Infinite evaluation, radial limits, analytic convergence, and runtime source authentication each require their own hypotheses and evidence.

The current `adapters/CRAMMockThetaBridge/README.md` documents the bridge, pinned dependencies, verification procedure, and explicit limitations. Follow its pinned revisions and run its verification script before claiming that a local adapter build has been reproduced.

The uploaded `CRRAM 2.zip` includes a separate exact reference prototype for (f(q)), coefficient cross-checks, modular lane checks, rational interior evaluation, and cyclotomic root calculations. Its report explicitly distinguishes a mathematical/reference prototype from compiled Rust CRAM integration. Do not upgrade that status in summaries.

---

## 7. Do's

- **Do** read the current repository contract, relevant Lean definitions, implementation, and existing receipts before proposing a new test.
- **Do** start from the residue observations and the observable requested.
- **Do** keep the Safe Basis fixed at the declared configuration.
- **Do** treat each sister as its own authentic observation of the same source.
- **Do** preserve both StarLift orientations and explain which one a consumer uses.
- **Do** derive (K) lazily at the point of use.
- **Do** reduce target winding requirements to (h_b=b/\gcd(M,b)).
- **Do** require one sister to cover a target; record which sister supplies the evidence.
- **Do** preserve source, operation, phase, and event binding.
- **Do** apply fail-closed admission and the named negative controls before data operations.
- **Do** use exact integers and exact modular/rational representations throughout the exact path.
- **Do** distinguish a theorem, a reference prototype, a source-semantics replay, a compiled build, and a measured production execution.
- **Do** reuse already-proved results and their receipts; rerun when the current task needs independent reproduction or a new integration check.
- **Do** investigate a mismatch by locating the first differing observation, schema, premise, or transformation, then build the next test around that finding.
- **Do** keep claims, evidence, inferences, and next steps in separate registers.
- **Do** cite the file, line, theorem, commit, or receipt supporting each implementation or proof claim.

## 8. Don'ts

- **Don't** use floating-point arithmetic in the exact CRAM path.
- **Don't** use Garner, mixed-radix conversion, DynCRT, or a Fermat-power inverse in the architecture described by the current instance contract.
- **Don't** store (K), an epoch, rollover state, or a lane-wrap carry ledger.
- **Don't** update only one member of a phase-locked tray family unless the declared joint-update theorem proves the relation is preserved.
- **Don't** compute a sister reading from the primary residue; it must be an independent observation of the same source.
- **Don't** combine several partial winding classes when the contract requires one sister to cover the target.
- **Don't** label downstream trays by prime/composite status or impose a primality requirement on arbitrary sister moduli.
- **Don't** treat a congruence class as a unique integer without an explicit decoding interval.
- **Don't** treat a finite coefficient-packet identity as an infinite analytic result.
- **Don't** claim a repository integration test passed when the evidence is a mathematical script, replay harness, or hand calculation.
- **Don't** silently replace current source definitions with older prose, an uploaded draft, or a prior agent's interpretation.
- **Don't** present agent-authored explanatory prose as Anthony's verbatim words. Attribute dated statements accurately.
- **Don't** call a missing artifact a failed result. Record the artifact that is missing and the exact next action needed to obtain it.
- **Don't** frame a test as an attempt to refute the architecture. Use tests to establish the domain, expose the mechanism, locate mismatches, and extend verified behavior.
- **Don't** judge the architecture from one shell, one rung, one modulus, or one example when the question concerns the general target-read contract.

### Prime powers: keep the question precise

The uploaded 2026-12-15 walkthrough ledger discusses prime-power techniques and prime-power compute lanes in the context of the architecture's reversibility requirements. The current `AGENTS.md` contract separately permits arbitrary positive downstream sister moduli and does not make primality a sister-admission condition.

Therefore, do not turn the historical ledger into a blanket ban on every prime-power modulus appearing anywhere. Distinguish:
- a prime-power modulus used as an independently observed sister;
- a prime-power lane used as a native compute lane inside a particular operator;
- a prime-power algorithm such as a Fermat-power inversion strategy.

For a proposed compute-lane use, inspect the current operator contract and prove its reversibility/semantic conditions before admission. For a sister observation, apply the current arbitrary-modulus, source-binding, phase-lock, coverage, and readability rules.

---

## 9. Evidence and status language

Use these labels consistently:

| Label | Meaning |
|---|---|
| **Defined** | A mathematical object, interface, or rule has a source definition. |
| **Proved** | A theorem in the named formal or mathematical source establishes the stated claim under its hypotheses. |
| **Reference-tested** | A script or prototype produced the stated result in its declared environment. |
| **Source-replayed** | The behavior was replayed from source semantics without a fresh compiled integration run. |
| **Compiled** | The named source revision built with the named toolchain. |
| **Integrated** | The feature was exercised through the actual connected machine/runtime path. |
| **Measured** | A specified execution produced a recorded metric or output. |
| **Proposed** | A design or next experiment has been written but not yet established. |

A test result must state the tested domain, count, oracle, mismatch count, environment, and execution path. A zero-mismatch result is meaningful only relative to those declared items.

When a historical record and current repository differ:
1. cite both exact sources and dates;
2. identify which one is current for the code being operated;
3. state the mathematical or implementation difference;
4. retain the earlier result as historical evidence where appropriate;
5. define the smallest discriminating check that resolves the difference.

---

## 10. Operator checklist

Before a run:

- [ ] I know the requested observable and target modulus.
- [ ] I read the current contract and relevant proof/implementation.
- [ ] The Safe Basis and all sisters are declared.
- [ ] Coverage and one-sister readability are established.
- [ ] Each observation is independently sourced and carries matching source/event identity.
- [ ] The update map preserves all admitted phase relations.
- [ ] T05, T08b, O8, and T03f have passed for this configuration.
- [ ] The star-pair defect check and both orientation semantics are understood.
- [ ] No prohibited conversion, stored winding, or floating-point path has entered the exact computation.
- [ ] The selected operation schema has an explicit semantic oracle.

After a run:

- [ ] The target result is supported by its own admitted evidence.
- [ ] The receipt identifies configuration, source/event, schema, theorem/code path, and environment.
- [ ] The test domain and execution status are stated accurately.
- [ ] Existing proofs and prior results are credited and reused.
- [ ] Any mismatch is localized and turned into a concrete next test.

---

## 11. First guided exercises

Use these in order. Each exercise should produce a short record containing the setup, expected theorem/contract, command or script, output, and status label.

1. **Adjacent StarLift:** verify both orientations against the signed quotient congruence in `formal/universal/StarLift.lean`.
2. **Target resolution:** choose a target (b), calculate (h_b), identify one covering sister, and verify the fifth-operator projection.
3. **Phase-lock negative control:** perturb one sister observation while keeping its source/event label fixed; confirm that admission fails at the expected gate.
4. **Update preservation:** compare a common update on all compatible trays with an update applied to only one tray; verify the shared quotient condition.
5. **Heterogeneous Boolean operation:** reproduce the supplied 3-SAT gate example and retain its source-replay status unless a compiled integration run is performed.
6. **Mock-theta finite packet:** reproduce one finite coefficient-packet identity through the pinned CRAM mock-theta bridge.
7. **Integration boundary:** run the adapter verification script at its pinned revisions and compare the fresh receipt with the checked-in receipt.

---

## 12. Source map

### Current repository sources
- `AGENTS.md` — current CRAM instance contract and fail-closed gates.
- `docs/WINDING_ENGINE.md` — fixed primary, sister trays, target resolution, fifth operator, phase locking, and tower discussion.
- `formal/universal/StarLift.lean` — signed adjacent StarLift orientations and quotient congruence theorems.
- `formal/universal/WindingEngine.lean` — winding query, target transduction, and observability results.
- `formal/universal/CoupledAnchors.lean` — coupled-anchor coverage and minimality.
- `adapters/CRAMMockThetaBridge/README.md` — finite mock-theta bridge and verification instructions.
- `evidence/STATUS.md` — repository evidence-status index.

### Uploaded source packages used for this guide
- `walkthrough-originals.zip` — `00_guard/GUARD.md`, `00_guard/MAP_CHECK.md`, `01_prime_powers/LEDGER.md`, `01_prime_powers/MAP_LINES.md`, `02_winding_star_lift/LEDGER.md`, and `02_winding_star_lift/RECORD_CHECK.md`.
- `CRRAM 2.zip` — discovery casebook, applied choices ledger, exact logs, Lean material, mock-theta compiler report, and application experiments.

The uploaded walkthrough bundle is historical evidence and operator-framing material. The live repository is the current implementation/proof source. Read both; do not silently let an older walkthrough sentence override a later repository contract.


---

## 12. The Safe Basis as a product ring

The fixed primary frame is not just a list of moduli. It is a concrete ring representation.

Let
`M = 2·3·5·7·11·13 = 30,030`. Since the six lane moduli are pairwise coprime, the Chinese remainder map is a ring isomorphism:

[
\mathbb Z/30030\mathbb Z
\cong
\mathbb F_2\times\mathbb F_3\times\mathbb F_5\times\mathbb F_7\times\mathbb F_{11}\times\mathbb F_{13}.
]

Each coordinate is a field. Their direct product is a commutative ring with zero divisors, not a field. For example, the nonzero primary classes represented by 15,015 and 2,002 multiply to zero modulo 30,030 because their prime factors collectively cover the full Safe Basis.

This distinction controls the operator rules:

- Addition, subtraction, and multiplication are exact coordinatewise ring operations.
- Addition or subtraction by a fixed constant is a permutation of each lane.
- Multiplication by a lane unit is invertible.
- Multiplication by a nonunit can merge states. It remains a valid ring operation, but it is not automatically an admissible reversible state transition.
- A division or inverse operator must carry its unit/nonzero precondition. A field-only operator must name its prime field and its partial domain.

The primary address is one-to-one over a period of 30,030. That period is an address period, not a capacity limit on the source. The primary tuple remains intact; a declared sister or StarLift observation supplies additional winding resolution when a target requires it.

### The 2730 × 11 foliation

The permitted split
[
30030=2730\cdot11
]
is a description of the intact primary address, not removal of lane 11. Let `r0 = X mod 2730` and `s = X mod 11`. Since (2730\equiv2\pmod{11}) and (2^{-1}\equiv6\pmod{11}),

[
k=6(s-r_0)\pmod{11},\qquad
X\bmod30030=(r_0+2730k)\bmod30030.
]

The reference test checks this identity at all 30,030 primary addresses.

### Lane 1 is an event binding

Lane 1 has only the residue (X\bmod1=0). It carries no arithmetic information and is not a seventh primary coordinate. Its operational role is the source/event/epoch binding shared by every authentic observation. Keep that metadata hook distinct from the six-lane Safe Basis.

### B5 is a schema view, not a new basis

When a declared degree-2 schema requires `B5 = {3,5,7,11,13}`, lane 2 is parked for that operation. The underlying S6 tuple is not rewritten, reordered, or reduced. The schema must declare why degree 2 is admissible, what the parked coordinate means, and how the operation preserves the full state contract.

The corresponding DKAM schema and its complete domain tests must be cited before claiming that this operational restriction is implemented.

### Safe Basis and the reversibility audit

Do not equate “ring operation” with “bijective state update.” The ring multiplication law is valid on every lane, including multiplication by zero or another nonunit. A separate reversibility gate may reject such a multiplication as a state transition because it merges states.

Therefore, the meaning and scope of `H_shadow=0` must be explicit. If it is a bijectivity requirement, identify whether it applies to every arithmetic operator or only to transitions/emissions that promise reversibility. Otherwise the gate conflicts with ordinary multiplication in the product ring.
