# Review of the Stirling submission (2026-12-13)

> Reading note: status words here are not verdicts. Every result stays active.

Every computable claim was checked with exact integers ([verify_manuscript_output.txt](verify_manuscript_output.txt)), and the corrected LaTeX compiles cleanly with pdflatex (8 pages, 0 warnings).

The main results all check out: Theorem 1, both lemmas, the recurrence, the generating function, the finite-difference formula, the Legendre theorem, the S(20,7) example, and the adjacent and factorial-anchor identities. The changes below tighten the wording and fill small gaps.

1. `&lt; &gt; &amp; &#39;` were HTML escapes and would not compile; they are now `< > & '`.
2. **Abstract.** The partition-to-sequence map is many-to-one. It is now described as leader sets ↔ weakly increasing sequences, with fibres of size ∏ i_j.
3. **Bijective proof.** Added the k = 0 case. Lemma 1 now says that distinct assignments give distinct partitions because blocks are identified by their leaders. Lemma 2 is rewritten with the L/N word, and the count C(n−1,k−1) is noted. Added a worked table for n = 4, k = 2.
4. **Finite-difference theorem.** The convention 0⁰ = 1 is needed whenever n = 0 (every k), not only when n = k = 0, since D(0,k) = (1−1)^k. The proof also notes the case k > n.
5. **Corollary (minimal depth).** "No reading modulo p^v can recover S mod p in general" now has an explicit witness: n = k−1 and n = k both read 0 but have S ≡ 0 and S ≡ 1. A new remark gives the exact characterization on n ≥ k: S(n,k) mod p is constant only for k = 1 and for (k,p) = (2,2), proved via F_p[x]. Checked for p ≤ 23, k < 40, n ≤ 600. Short ranges can look constant, because the first variation can come as late as n−k = 22.
6. **Notation.** The generic integer in the adjacent-modulus theorem is renamed X, since S already means the Stirling number. B = k! is now written as k!, since 𝓑 already names the basis.
7. **Factorial anchors.** These now require c ≥ 1 and A ≥ 2; c = 1, ε = −1, k ≤ 1 gives A = 0. Added the explicit Stirling corollary S(n,k) ≡ −εc·D(n,k) (mod A), exact when S < A (1,035/1,035 window cases).
8. **Formal-status paragraph.** This now matches the Lean code exactly. S is defined by the recurrence. k!S = D is proved by Pascal and absorption, not by inclusion–exclusion. The StarLift result is at M+1. The Legendre extraction is formalized in StirlingPrimePower.lean for any k! = d·u. Legendre's formula itself, the leader bijection and the partition count are not formalized; the last two were checked exhaustively for n ≤ 10.
9. Typesetting: theorem styles for definitions and remarks, microtype, booktabs, labels.
