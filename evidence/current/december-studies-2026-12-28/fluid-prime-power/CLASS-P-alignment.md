---
name: fluid-class-p-alignment
description: Exact check of the step-2063 fluid paper's Theorem 9.1 and how a CLASS-P layer lines up with the current CRAM contract
---

> Reading note: status words here are not verdicts. Every result stays active and open for Acid's direction.

# Fluid paper (cram-fluid-prime-power, step 2063) and the proposed CLASS-P layer

> **Acid's decision (2026-12-12):** no CLASS-P. Avoid prime powers and Fermat inversion entirely; used properly, CRAM does not run into this. The placement options and test DAG below are kept only as a record.

Source: uploaded `cram-fluid-prime-power` skill, `references/white-paper.tex`. Script: [verify_fluid_t91.py](verify_fluid_t91.py), output [verify_fluid_t91_output.txt](verify_fluid_t91_output.txt).

## Exact checks (independent implementation of eqs. (q) and (stream), Fractions only)

```
x: R=bD+n=[100000, 100000, 10000] product=100000000000000 gcd(7-tuple)=1 sum d=0 sum J=0 rho>0=True
   d'=['-22500/7', '-22500/7', '45000/7']  J'=['-2500/7', '2500/7', '0']
y: R=bD+n=[25000, 25000, 160000] product=100000000000000 gcd(7-tuple)=1 sum d=0 sum J=0 rho>0=True
   d'=['-22500/7', '-22500/7', '45000/7']  J'=['-2500/7', '2500/7', '0']
inputs distinct: True | outputs identical: True
q=2: A=50000/7, r+=Aq=100000/7, r-=A/q=25000/7; witness bit sign(r-A): x +, y -
affine wall: second difference mod 7^5 = 4802, 2*7^4 = 4802
```

- Theorem 9.1 confirmed: the two primitive inputs (D = 7) give identical outputs. At the paper's denominator 4.2×10^15 the deviation numerators are 10^17(−135, −135, 270) and momentum 10^17(−15, 15, 0), as stated. (The paper calls these "density numerators"; they are the deviations d′, not b + d′.)
- Proposition (affine wall at 7^5): 14820 − 2·13497 + 169 ≡ 4802 = 2·7^4 (mod 7^5). Confirmed.
- Not rechecked here: Theorem 11.1 (w+1 certified digits at output 2,063) and the long p = 5, 7, 11 runs.

## Alignment with what the CRAM contract already says

1. **Reversibility.** `Theory-of-the-One/docs/ARCHITECTURE.md` already reads: "Prove reversibility for the actual operator and admitted state space, including retained remainder or inverse witnesses when required," and "Logical invertibility, probabilistic detailed balance, lane-order confluence and physical energy expenditure are separate properties." Theorem 9.1 is a property of the D1Q3 operator, and the contract's witness clause covers it: one retained bit, sign(r − A), separates x (+) from y (−). The extended step (state, witness) is injective on this pair. This matches the paste's P5 split between substrate and model.
2. **Prime powers.** Acid's axiom keeps p^k (k>1) out of the native compute path. `docs/WINDING_ENGINE.md` admits a sister tray of any positive modulus, including a higher power of a primary lane. The paper's mod-p^w charts are observation and certificate lanes with valuation tracking and refusal, not native compute lanes. So CLASS-P fits as a named contract for that sister/observation role, with the native-path axiom unchanged.
3. **A2.** Acid's A2 is i.i.d. preservation in the hot path with no synthetic emissions. Valuation dives and pole growth in a physical trajectory are measured signal, not synthetic emissions. Scoping P4 to the observation layer keeps A2 intact on native lanes.

## Test DAG toward a settled CLASS-P contract

1. Fiber size: for the family (r, r, 3b−2r), (A−r, r−A, 0), enumerate rational q on a grid and check whether every output fiber has exactly 2 balanced positive-density preimages. Pass gives "1 witness bit suffices on this family".
2. General fiber: random balanced positive-density inputs, solve for all preimages of each output exactly (resultant in r), record the maximum fiber size → number of witness bits needed.
3. Extended step: implement (state, witness) → (state′, witness′) and its inverse with Fractions; replay 10^4 random states, 0 mismatches.
4. CLASS-P invariants P1–P3: replay the paper's step-2063 refusal and the w+1-digit Theorem 11.1 readout with an independent valuation-tracked lane.
5. Write the CLASS-P contract text into the architecture notes once Acid picks the placement.
