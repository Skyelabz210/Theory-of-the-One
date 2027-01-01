# CRAM Contract Trial by Fire

**Review date:** 2026-12-28  
**Target:** fixed-primary CRAM instance, Safe Basis S6  
**Repository baseline inspected:** `main` at the current `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/WINDING_ENGINE.md`, and `formal/universal/StarLift.lean`  
**Reference test:** `tools/check_cram_contract_trial_by_fire.py`

## 1. Result classification

This review separates four kinds of evidence:

- **Arithmetic-tested:** exact integer calculations were executed over the stated finite domains.
- **Source-inspected:** the current Python instance contract was read, but its runtime was not imported and executed as a module in this review.
- **Formal-source-backed:** a named Lean theorem or proof guide states the result.
- **Not yet specified:** the rule lacks a complete function, domain, codomain, or admission contract and cannot yet be meaningfully tested.

The reference suite is deliberately independent of the instance implementation. It is not a Lean build, Rust integration test, production runtime test, or proof that every gate is wired.

## 2. Arithmetic results

The reference suite passed:

| Test | Exact result |
|---|---:|
| Distinct S6 addresses | 30,030 |
| Coordinatewise ring-law assertions for +, -, × | 1,131 |
| 2730 × 11 sheet reconstructions | 30,030 |
| Fifth-operator target reads | 140 |
| General star-anchor cases, both signs | 60 |
| Overlapping/coprime sister reads | 130 |
| Active-lift T03f checks | 70 |
| Fixed-base T03f counterexamples | 14 |

### 2.1 Safe Basis and ring structure

For
`S6 = (2,3,5,7,11,13)` and `M = 30030`, every six-lane tuple occurs exactly once per primary period. For each omitted lane `p`, the witness `M/p` agrees with zero on every surviving lane and differs on `p`.

The lane map preserves addition, subtraction, and multiplication coordinatewise. The six-lane product is a product of six fields, hence a commutative ring with zero divisors, not itself a field. The Safe Basis therefore supports exact ring computation while retaining lane-local semantics.

The declared `2730 × 11` foliation also reconstructs all 30,030 primary addresses. For `r0 = X mod 2730` and `s = X mod 11`,
`k = 6(s-r0) mod 11` and `r0 + 2730k mod 30030` recovers the primary address.

### 2.2 Extension-lane correction bounds

For `B8 = S6 ∪ {17,19}`, any two distinct source integers in `[0,30030)` cannot agree on six lanes: the smallest product of any six lane moduli is 30,030, larger than the maximum source difference 30,029. Thus the residue code has minimum Hamming distance at least three and can correct one arbitrary lane error under that source-window contract.

After adding 23, the smallest product of any seven of the nine lanes is 510,510, larger than 65,535. The same argument gives distance at least three over `[0,65536)`.

These are exact divisibility arguments. A production decoder and its fault model still need their own executable tests.

### 2.3 StarLift, overlap, and transduction

The reference tests cover signed sources through magnitude (10^{80}), both signs of `A = cM ± 1`, and overlapping sister moduli. The adjacent and general-anchor formulas agree with the Euclidean quotient class under their stated unit hypotheses.

For a target `b`, a sister at `A=M h_b`, where `h_b=b/gcd(M,b)`, supplies sufficient reduced winding resolution. The fifth-operator projection then equals `X mod b` without using a reconstructed source integer as an input.

## 3. Two contract collisions exposed by counterexample

### 3.1 LCM readability versus one-sister coverage

Take target `b=484`. Then:

- `h_b = 484/gcd(30030,484) = 22`.
- Sister `A1=4` supplies reduced resolution `4/gcd(30030,4)=2`.
- Sister `A2=121` supplies reduced resolution `121/gcd(30030,121)=11`.
- Their joint resolution is `lcm(2,11)=22`.

Therefore the mathematical joint-resolution criterion `h_b | lcm_i(A_i/gcd(M,A_i))` admits the target. Neither sister covers 484 by itself.

This is not merely a theoretical edge case. `docs/WINDING_ENGINE.md` states the LCM recoverability theorem and gives the 484 example. The current `AGENTS.md` `Config.covering()` and `State.transduce()` path instead demand one sister whose own reduced modulus covers `h_b`. `Config.R` is computed, but `covering()` does not use it.

**Required decision:** distinguish mathematical joint recoverability from the permitted operational transduction. If pooled evidence is admitted, specify a target-local composition that satisfies A2 and prove it without an unapproved positional reconstruction. If A2 forbids that composition, retain the one-sister admission rule and label it as a deliberately stricter operational subset, not the general LCM theorem.

The existing `tools/check_winding_engine.py` contains `combine_coprime()`, which explicitly recombines component winding residues. It is a reference/control routine, not evidence that pooled composition is implemented as a compliant production operator. Audit it against A2 before reusing it on a CRAM execution path.

### 3.2 Fixed A_ADJ T03f versus active lifted-star T03f

The pasted fixed-base formula uses `A_ADJ=30031` and only `κ mod M`. For sources (X=±10^{12}), exact checks produce nonzero defects for sister moduli 17, 19, 23, 37, 73, 89, and 121. The base quotient class has insufficient resolution to supply `κ mod a` for those external moduli.

The current instance contract uses the active star pair `(P,P+1)` and its corresponding signed `κ`, with the active rung selected for the source. That formulation passed 70 exact reference checks across the tested signed sources and sister moduli.

**Required wording:** T03f must be stated against the active lifted star pair `(P,P+1)`, not permanently against `(M,M+1)`, whenever the requested defect requires more resolution than the base pair supplies. Keep `A_ADJ=30031` as the base anchor and as a named observation; do not confuse it with the active lifted anchor.

## 4. Implementation enforcement findings from AGENTS.md

These are source-inspection findings, not runtime test claims.

### 4.1 A1 exactness is not enforced at every mutation boundary

`State.ingest()` checks that its source is an integer. However, `State.step_add(v,event)` does not validate `v` as an exact integer, and `Reading.__init__()` stores `val % mod` without a type check. Passing a fractional increment can therefore create fractional residue values along the update path.

**Required repair:** validate exact integer types at every public state-construction and mutation boundary. In Python, consider `type(v) is int` rather than `isinstance(v,int)` where booleans must not count as arithmetic inputs. Apply the same policy to readings, moduli, constants, and operator operands.

### 4.2 Fail-closed admission exits on the first violation

`State.admit()` raises immediately on the first failed source binding, lane lock, pairwise lock, or defect check. The pasted rule requires non-masking collection so an extension-lane fault cannot hide a T03f defect.

**Required repair:** implement a full gate collector that evaluates all independent checks and returns a complete violation set. The final admission decision remains fail-closed, but diagnostics must not short-circuit.

### 4.3 T08b is detected through T05, not as its own contract gate

The current `run_controls()` single-tray-step mutant is rejected because it breaks a phase lock and is checked for the T05 label. That demonstrates detection of an invalid state, but it does not demonstrate a dedicated T08b violation or prove that the update API enforces a joint-map contract for every operator.

**Required repair:** give T08b its own named check/receipt and test a family of declared maps, including maps that do and do not descend to the shared quotient.

### 4.4 T03f negative-control assertion is too broad

The current control counts a mutant as caught when the error text contains `gate 4 (T0`. That prefix is not specific to T03f and could count a T05 rejection as a T03f success.

**Required repair:** assert the exact T03f gate identifier for the T03f mutation family. Keep separate counts for T05, O8, T08b, T03f, and T09.

### 4.5 The negative controls are callable, not automatically mandatory

`run_controls(cfg)` exists, but the inspected `Config` constructor and `State.ingest()` do not invoke it or require a signed control receipt before data admission.

**Required repair:** make successful completion of the required control suite an explicit configuration admission prerequisite. Bind the receipt to the configuration/schema version so a changed contract cannot reuse a stale result.

### 4.6 G1 and carried-register coverage are incomplete

`Config.__init__()` checks configured moduli are integers at least two. The inspected code does not enforce that extension lanes are prime and outside S6, and it has no distinct carried-register type or validation path for the stated `gcd(M,c)=1` requirement.

**Required repair:** model extension lanes and carried registers as distinct typed declarations, validate their full admission rules, and include them in the source/event, pairwise, defect, and update checks required by their role.

### 4.7 T09 is not present as a named gate

Extension lanes participate in some current view checks, but the inspected contract does not expose a distinct T09 extension-fault gate or negative control.

**Required repair:** define T09's fault model, detection conditions, output receipt, and interaction with the non-masking collector.

## 5. Rule-by-rule disposition

| Rule family | Trial-by-fire disposition |
|---|---|
| A1 exact integer arithmetic | Arithmetic formulas pass; mutation boundary has a fractional-step gap. |
| A2 no synthetic emission | Boundary separation is documented; pooled CRT helper needs explicit test-only status or redesign. |
| H_shadow = 0 | Not testable until the shadow map, domain, codomain, and zero criterion are formally defined. |
| INV-1 / INV-2 | Coordinatewise +, -, × laws pass; reversibility is a separate property. |
| Primary immutability | The specific `step_add` updates all trays together; general operator enforcement remains unproved. |
| Fixed S6 and 2730 × 11 | Passed exact address and foliation checks. |
| B5 / DKAM degree-2 admission | Not validated in the inspected instance contract; needs the schema definition and domain tests. |
| Extension lanes B8 and +23 | Distance bounds pass by exact divisibility. |
| Arbitrary sisters and carried registers | Arbitrary sister arithmetic is supported; carried-register typing/admission is incomplete. |
| Address layer / field layer | Unit inversion and nonunit distinction are mathematically sound; each operator still needs its own domain contract. |
| Prime powers | Reduced depth formula passes; nonunit multiplication can collapse states, while addition and unit multiplication remain reversible. The prohibition must target the intended compute schemas, not claim every prime-power operation is nonreversible. |
| Coverage | The six-prime union is implemented for sisters. |
| Readability | LCM theorem and one-sister implementation currently disagree. |
| O8 / T05 | Named checks and controls exist in source; not executed here as a runtime suite. |
| T03f | Active-lift formulation is supported; fixed-base formulation fails outside its resolution window. |
| Non-masking collection | Fails source inspection: current admission short-circuits. |
| T08 / T08b | Shared increment is implemented; generic shared-quotient map contract and dedicated T08b receipt are missing. |
| Lazy K / StarLift | Formula and on-demand derivation pass exact reference tests; current state stores observations, not K. |
| Operator alphabet | Names alone are insufficient to test. Each letter needs a typed signature, domain, codomain, and failure behavior. |
| Undefined passthrough / EmissionLedger | Not present in the inspected instance contract; implementation and receipts remain unverified. |
| Lane-11 square observables | Distinct definitions confirmed by counterexample at r=4. |
| Mandatory controls | A callable control suite exists; automatic pre-run enforcement and T09 coverage are missing. |

## 6. Bijection, ring arithmetic, and prime powers

A ring operation and a reversible state transition are not synonymous.

In `Z/6Z`, multiplication by 2 has an image of size 3, multiplication by 3 has an image of size 2, and multiplication by 4 has an image of size 3. Multiplication by units 1 and 5 is bijective. Addition or subtraction by a fixed constant is bijective.

Consequently, if `H_shadow=0` means that every operation is injective/bijective, the rule rejects ordinary multiplication by nonunits even though that multiplication is valid ring arithmetic. The contract should state whether the bijection gate applies to:
1. all arithmetic operators;
2. only state-transition operators advertised as reversible; or
3. emitted state maps, with an explicit loss receipt for permitted noninjective operations.

Prime-power rings have zero divisors, but this does not make every operation on them irreversible. In `Z/4Z`, multiplication by 2 merges 0 and 2, while addition by a fixed constant remains a permutation. Keep the architectural prohibition on prime-power primary compute lanes separate from the mathematical claim about which individual maps are reversible. Prime-power sister observations remain a distinct case.

A square-root operator over a field is also partial: it must test quadratic-residue membership (or return the typed undefined result). Primality of the modulus alone does not make every input a square.

## 7. What remains before this contract is fully executable

1. Resolve LCM joint readability versus one-sister operational admission.
2. State T03f using the active lifted star pair and prove the exact defect identity at each rung.
3. Add exact-integer validation to every public constructor and update method.
4. Implement non-masking gate collection, with distinct T05, T08b, O8, T03f, and T09 results.
5. Require a configuration-bound negative-control receipt before data admission.
6. Define `H_shadow` and its scope relative to ring operations.
7. Specify the 12 operator signatures and typed undefined/emission behavior.
8. Add B5/DKAM tests and carried-register admission.
9. Audit every CRT-like helper against A2 and identify which are external test oracles versus permitted target-local operators.

**Bottom line:** the Safe Basis, ring homomorphism laws, sheet split, star formulas, and target transduction have strong exact arithmetic support. The contract is not yet uniformly enforced by the inspected instance code. The main engineering work is to make the admission and emission rules executable without contradicting the coupled-anchor mathematics.
