# PO-FORMAL: pinned sharp tie lemmas

Base d6fd08d38dd7875f965a2290b4725de9ae01723a, formal/universal toolchain Lean 4.27.0-rc1, import Std only. A targeted build of the registered [`PrimeObservableTie.lean`](../../../../../formal/universal/PrimeObservableTie.lean) target passed using the pinned compiler. See `lean-build.txt`. Axioms: dyadic `[propext, Quot.sound]`; odd `[propext, Classical.choice, Quot.sound]`. No sorry, admit, native_decide, or new axiom. Scope is normalized tie, not the full sharp pressure/local valuation theorem.

Classical reading: at p=2, x even supplies the factor; if x odd then a+u*x is even; x=2 gives product congruent to 2 modulo 4. For any odd p>1, if a+u and a−u both vanish modulo p then p divides 2u, impossible for nonzero u mod p since 2 is a unit. Hence increments 1 and −1 suffice (instead of 1 and 2) and carry no extra p-factor. For x=−1 the output just changes sign, preserving non-vanishing.

