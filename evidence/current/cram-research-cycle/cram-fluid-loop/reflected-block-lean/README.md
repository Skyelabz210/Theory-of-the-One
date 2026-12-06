# FL-THETA-REFLECTED-BLOCK-LEAN: square-zero finite prefix products

Scope: abstract algebra only. This proves the nilpotent prefix identity used inside the reflected block proof, not its source-specific return-map lemma, denominators, or factor progression. The implementation uses plain Std and the repository's Lean.Grind commutative-ring hierarchy. Recursive indexed prefixes are used in place of Finset to avoid adding Mathlib to formal/universal. The closed theorem computes the triangular coefficient in Nat, with no ring division by two.

Classical proof: multiply the length-n normalized formula (1+S_n q) by (1+f(n)q). The term (S_n f(n)q^2) vanishes, leaving (1+(S_n+f(n))q). Pulling one constant factor out of each term gives the scaled identity. With a supplied inverse b satisfying (ab=1), set (q=bδ); commutativity makes (q^2=0) when (δ^2=0). The triangular recurrence adds n at the successor; doubling the successor formula proves (2T(n+1)=n(n+1)) by induction without division, and integer arithmetic then yields (T(n)=n(n-1)/2).

Verification: The draft's `formal/universal/lean-toolchain` at bbb8a4c181499f18431af61fd82b6dc81fff9267 says `leanprover/lean4:v4.27.0-rc1`. The pinned toolchain reports Lean 4.27.0-rc1, x86_64-unknown-linux-gnu, commit 2fcce7258eeb6e324366bc25f9058293b04b7547, Release. Run `lean --stdin < ReflectedBlockSquareZero.lean` on this source. Exit status 0, no diagnostics except the four axiom reports; each reports exactly `[propext, Classical.choice, Quot.sound]`. This was a standalone module check, not an aggregate build. No source-repo writes performed.


See [standalone build output](verification.log) and [Lean source](ReflectedBlockSquareZero.lean).
