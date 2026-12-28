---
name: prime-family-compendium-verification
description: Exact-integer verification of The Prime Family Compendium (29 Nov 2026 edition)
---

> Reading note: status words in this file ("confirmed", "does not yet match", "open") are not verdicts. Every result stays active and open for Acid's direction.

# Prime Family Compendium: verification pass (2026-12-12)

- Source text: The Prime Family Compendium, 29 November 2026 edition (not copied into this repository)
- Script (integers and `fractions.Fraction` only, no floats): [verify.py](verify.py), run with `python3 -I verify.py` (about 1 s)
- Full exact output: [verify_output.txt](verify_output.txt)
- Repos read (shallow clones): NS-Regularity @ `551e62c`, Theory-of-the-One @ `a22121a`

## 1. Result

**50 of 50 computable claims confirmed. 0 do not yet match.** Last line of the run:

```
TOTAL 50 checks; CONFIRMED 50; DOES-NOT-YET-MATCH 0 []
```

Selected exact output lines (all 50 are in verify_output.txt):

```
[1.3] CONFIRMED | pairwise coprime primary -> bijection Z/30030 onto product | 30030 distinct of 30030
[2.8] CONFIRMED | units ... | {11: (10, 10), 13: (12, 12), 36: (12, 35), 37: (36, 36), 49: (42, 48), 73: (72, 72)}
[3.7] CONFIRMED | dim S_{l-1}(SL2Z) for l=5,7,11,13 = 0,0,0,1 | [0, 0, 0, 1]
[3.8] CONFIRMED | 24r=1 mod 13 -> r=6, p(6)=11 not 0 mod 13 | r=[6], p(6)=11, p(6) mod 13=11
[4.3] CONFIRMED | 6,35,143 ... | gcds (1, 1, 1), product 30030, triples 30030, recovery True
[4.4] CONFIRMED | offsets | {'385': 369, '35': 19, '55': 39, '77': 61}
[4.7] CONFIRMED | 30030 has 5760 units | phi=5760; fraction=192/1001 = 5760/30030; 10^6*fraction floor=191808 (i.e. 19.1808..%)
[5.1] CONFIRMED | sheet formula | 2730%11=2, inv2=6, all30030=True, X=-1: r=2729 s=10 k=10 addr=30029, signed quotient -1
[5.2] CONFIRMED | fiber | raw 11011, compat 1001, per-a {13}, F-failures 0, image of Z/1001 = compat set: True
[5.4] CONFIRMED | K-Elim | r=28 s=26 k=2 (r-s mod 37=2); X2=1432: r=28 s=26 q=39
[5.5] CONFIRMED | 36^-1 mod 37^2 | inv=1331, 1369-38=1331, 36*inv%1369=1, 36*(-1)%1369=1333
[5.6] CONFIRMED | M^2 | M^2=901800900, 30029, 901800899, 30029
[5.7] CONFIRMED | mod-17 sister | 0, 8
[6.6] CONFIRMED | B12 = -691/2730 | -691/2730
[6.7] CONFIRMED | tau(2)=-24, sigma11(2)=2049, diff=2073=3*691; congruence n=1..30: True
[7.1] CONFIRMED | orbit (2, 0)->(2, 4)->(-6, 8) energies 4,20,100; F(-6,8)=(42, 44) E=3700
[7.3] CONFIRMED | 90/1001; 6*10*12=720 (<=90 is False); 2<7 True
[7.4] CONFIRMED | [1, 3, 4, 5, 9], [2, 6, 7, 8, 10], overlap set(), -m^2 slots for m in 0..10: [0, 2, 6, 7, 8, 10]
[8.1] CONFIRMED | 5, 55, 5, 110, gcd(11,121)=11
[8.2] CONFIRMED | {5: 300, 7: 214, 11: 136, 35: 43, 55: 27, 77: 19, 385: 3}, all pass=True, p(1500)=1329461690763193888825263136701886891117
```

Notes on scope: general statements (2.1 nonunit division, 2.2 field iff prime, 2.3, 2.4, 4.1 local linear test) were checked exhaustively over finite ranges stated in the output (e.g. all m ≤ 60, all primes < 300). Those are finite controls; the all-m statements are the classical theorems. Item 4.2 (twin midpoints ≡ 0 mod 6) checked for all 1,223 twin pairs below 10^5. Item 6.7 checked τ(n) ≡ σ₁₁(n) mod 691 for n = 1..30 from the exact q-expansion of Δ = q∏(1−qⁿ)²⁴.

## 2. Source cross-checks (repo text vs. compendium)

| Compendium claim | Source location | What the source literally says | Alignment |
|---|---|---|---|
| [J] DKAM: prime list {7,11,13}, degree 2, 2<7 | NS-Regularity `lean/NSRegularity/DKAM/Stretching.lean` | `discPrimes := [7, 11, 13]`, `stretchingDegree := 2`, `resonanceOrder := discPrimes.foldl min 13` (=7), `dkam_subcritical` by `decide` | Confirmed |
| [J] flagged admitted 6·10·12≤90; correct 90/1001 | same file, `contraction_bound` (`sorry`, flagged in its own docstring) and `contraction_bound_intended` (`norm_num`) | The file itself flags `720 ≤ 90` and states `(3/7)(5/11)(6/13) = 90/1001` | Confirmed (compendium matches the file's own flag) |
| [H] Champion S6 gain 1.05× | `NS_REGULARITY_COMPLETE (1)/NS_REGULARITY_COMPLETE_PACKET.md:48613`, also `fall_of_regularity/MMBF_v2.md:92` | "Champion S6 gain at d=2: 1.05×" | Confirmed |
| [B,N] 16% hit rates for pairs containing 13 | PACKET.md:48434–48436 | 65, 91, 143 each listed "16% success" | Confirmed |
| [P] 28% rails, PLMG trajectory bound | `recumbant_crt/hackfate_neural_topology.py:22,36`; `crates/ns_v5/qmnf_crtbigint/src/lib.rs:11` | `RAIL_RATIO = 0.28`; "PLMG trajectory bound creates 28% rails"; "28% valid / 72% free error detection" | Confirmed as the source of the figure. Its denominator is a configured constant, not a derived count, which matches the compendium's request for a denominator and admissibility predicate |
| [H,I] Sub+Id, 7∤d, gain 7/2 | see §3 below | Two code paths compute Γ for Sub+Id differently | DISCREPANCY record (no winner picked) |

## 2b. Theory of the One cross-checks (repo @ `a22121a`, plus Acid's 2026-12-12 uploads)

Supplemental script: [verify_sources.py](verify_sources.py), output [sources_out.txt](sources_out.txt). Repo's own checker `tools/check_winding_engine.py` was also run unmodified from the clone; every line passed (output below).

| Ref | Source file | What it literally says | Compendium sentence | Alignment |
|---|---|---|---|---|
| [E] | `docs/EUCLID_TO_CRAM.md` | ρ_B(n) = n·e_B, signed extension by additive inverses, period exactly lcm(m_i); Book VII Defs 1–2 and Props 1–2 | §1 coordinated observation, return time lcm(B), negative sources | Confirmed |
| [F] | `formal/universal/StarLift.lean` | `positive_adjacent_congruence`: (main−source) mod (M+1) = (X/M) mod (M+1) for signed X; `negative_adjacent_congruence`; `decodeNegative` window; `negative_nonunit_chart_query` at resolution A/d | §5 K-Elimination "k ≡ r−s mod A in the positive orientation"; §2 nonunit "determines k only modulo m/gcd" | Confirmed; exact replay 0 mismatches |
| [G] | `docs/reviews/2026-11-20-third-order-analytic-shadow.md` | Θ(z)=Σ_{m≡1(6)} m q^{m²}; projected completions with r = 1,3,4,5,9 have zero shadow; table r→m→4m | §7 "correction vanishes in the five nonzero square slots… slot 0 can receive multiples of 11" | Confirmed; every table row recomputed |
| [Q] | `docs/ARCHITECTURE.md` (title "Current machine contract") | "Logical lane roles survive composite packing"; "No Garner/mixed-radix synthetic emission belongs in the residue compute path" | §4 packing into 6, 35, 143 | Confirmed |
| [R] | `docs/WINDING_ENGINE.md` §6 | Tower M^n "misses 17 at every stage"; 0 and 30030 agree mod M, differ mod M² = 901800900 | §5 "When does an extra reading buy precision?"; §6 17-sister | Confirmed |
| [C/Q] | `docs/WINDING_ENGINE.md` §5 | One-lane increment of 77 takes (0,0) to (1,0) | §5 "+1 on the second sends (0,0) to (0,1)" | Confirmed (mirror image of the same example; both pairs fail the mod-11 match) |
| [N]/11 | exact crank enumeration (also in uploaded Fluid Census receipts [20]) | — | §3 "relationship to the crank" for p(11n+6) | Confirmed: crank classes mod 11 flat at N = 6, 17, 28, 39 with sizes 1, 27, 338, 2835 |
| [O] | uploaded Theory of the One white paper, §4 | B₁₂ = −691/2,730; 2,730 = 30,030/11; τ(n) ≡ σ₁₁(n) mod 691 | §4 "2,730 … base sheet … denominator of B₁₂"; §6 691 | Confirmed |

Exact output, `verify_sources.py`:

```
[G/crank] N=6 p(N)=11 crank classes mod 11=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] flat=True
[G/crank] N=17 p(N)=297 crank classes mod 11=[27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27] flat=True
[G/crank] N=28 p(N)=3718 crank classes mod 11=[338, 338, 338, 338, 338, 338, 338, 338, 338, 338, 338] flat=True
[G/crank] N=39 p(N)=31185 crank classes mod 11=[2835, 2835, 2835, 2835, 2835, 2835, 2835, 2835, 2835, 2835, 2835] flat=True
[G] table rows satisfy m=1 mod 6, m^2=-r mod 11, coef 4m: True; zero-shadow classes r: [1, 3, 4, 5, 9]
[F] StarLift both orientations, signed X in [-5000,5000] step 7, M in 36,2730,30030: mismatches 0
[R] 0,M mod M: 0,0; mod M^2: 0,30030; any n<=6 with 17 | M^n: False
[Q] (1,0) compatible: False; (0,1) compatible: False
[WP] 30030/11 = 2730 rem 0
```

Exact output, repo checker `tools/check_winding_engine.py`:

```
30030 distinct primary tuples; all 6 single-lane omissions have a collision.
140 signed source/target cases, with equivalent and perturbed lift evidence.
60 signed star cases across both orientations and three public multipliers.
Repeated 11, genuine 121, omitted 17 and both missing-anchor controls passed.
256 six-lane updates; 512 on-demand target readings agree with a separate integer oracle.
A coprime sister for the wrong source can survive the gcd check and change the output.
77/143 pullback: 1001 compatible pairs; shared increment preserves every pair.
One-lane increment and incompatible 6/10 assignments rejected.
1080 signed star-frame queries: local and pooled admit (++-); primary also admits (+++).
18 N=32 pointwise transitions: ABC 4->5 and 8->9 match roots 12 and 131 mod 143.
```

## 3. DISCREPANCY record: Sub+Id pullback gain Γ at p=7, d=2

Two readings exist in NS-Regularity:

1. `crates/prime_hunt/src/hydra.rs` `pullback_forbidden_size` uses the unary `apply_root(Sub, r, d_r) = r − d_r`, a bijection on ℤ/p. Γ = 2/2 = 1 on every lane.
2. `CRAMOp::apply(a, b)` (PACKET.md ~13652) is binary. With (a, b) = (r, r+d), Sub gives the constant −d, so the forbidden output is hit by all p residues: Γ = p/2, which is **7/2 at p = 7**. This matches the packet's own note "Sub+Id is sieve-degenerate despite maximum Γ (constant output)" (PACKET.md:48611) and the compendium's 7/2.

Exact output of the side computation:

```
3 unary Sub+Id (2, 2) binary Sub+Id (r, r+d) (3, 2)
5 unary Sub+Id (2, 2) binary Sub+Id (r, r+d) (5, 2)
7 unary Sub+Id (2, 2) binary Sub+Id (r, r+d) (7, 2)
11 unary Sub+Id (2, 2) binary Sub+Id (r, r+d) (11, 2)
13 unary Sub+Id (2, 2) binary Sub+Id (r, r+d) (13, 2)
```

The compendium's 7/2 aligns with reading 2.

**Acid's decision (2026-12-12): reading 1 is the standard.** The T7 pullback gain uses the unary `apply_root(Sub, r, d_r) = r - d_r` of `prime_hunt/src/hydra.rs`. Under that standard Sub+Id has Γ = 1 on every lane (the two forbidden residues pull back to two). Correction for the Compendium's §3 "7 — Bridge" sentence: with 7∤d the two-element forbidden set pulls back to two residues, gain 1 (the value 7/2 belongs to the binary (r, r+d) reading).

## 4. Open items and a test DAG for each

Items the pass could not reach from here, each with the test that would settle alignment:

- **[C], [D] NINE65.** Acid (2026-12-12): NINE65 is stale. No constraints from it are applied and it is not used as a check source.
- **[E], [F], [G], [Q], [R]:** matched and confirmed in §2b. Next step if wanted: `lake build` of `formal/universal` (Lean workaround in the safe-basis-study memory notes).
- **[M] Dresden page ranges.** Venus table pp. 24, 46–50 and eclipse table pp. 51–58 match the standard literature. Decision: the 13c–23 Moon Goddess range stays as cited from [M]. It is a catalogue citation that no computation in the Compendium depends on, so it carries no verification weight here.
  DAG: fetch the SLUB curator's guide → quote the page-range sentence → align it with the compendium line.
- **"28 sources" bibliography.** The compendium itself records this as unavailable for audit. No action until the list is supplied.

## 5. Small notes (no correction needed)

- The 28% figure in `hackfate_neural_topology.py` is a float constant (`0.28`). Under axiom A1 (exact integers only), an exact form would be the ratio 7/25 once its denominator and predicate are fixed. This is a note for the code, not for the compendium.
- In 4.7, 5,760/30,030 reduces to 192/1001 exactly; the compendium's "about 19.18%" matches 19.1808…%.
