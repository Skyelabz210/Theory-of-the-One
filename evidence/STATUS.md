# Order-34 integrated checkpoint

**8 December 2026.** The degree-145 replay uses 146 authentic readings and reaches radius 0.981000000006. At degree 1,617 Lean proves the signed native truncation bound and the executable preserves the earlier radius of 0.800000000006. Each has a signed Rust producer receipt, a separate Arb check and measured execution costs. [Reduced-prefix handoff](../docs/reviews/order34-reduced-prefix.md)

The [order-34 execution record](../docs/reviews/order34-execution.md) supersedes the local-only status for these specific proof and evaluation modules. The companion NINE65 producer is [PR #210](https://github.com/Skyelabz210/NINE65_v7/pull/210). The producer-to-consumer checkpoint is trusted local plaintext; wire and encrypted provenance remain separate. The exact native fixture [receipt](current/order34/producer-to-consumer.json) records the three reconstructed centers.

# Evidence status — research draft

## 29 December 2026 — the updated winding: both neighbours of the shell, the carry as source, the arrow's cost

One record folder is added under `evidence/current/`: [the updated winding](current/updated-winding-cone-lift-2026-12-29/README.md), with its [report](current/updated-winding-cone-lift-2026-12-29/REPORT.md) (sections 0 to 32) and [white paper](current/updated-winding-cone-lift-2026-12-29/WHITE_PAPER.md). It is the record of the session of 27 to 29 December that searched for where gravity lives in the machine.

**Executed:** 58 cells of exact integer and rational arithmetic in a cloud workspace on 28 and 29 December: 41 compute cells and 17 that assemble the report; one cancelled and one failed, both kept. The runs of 27 December on the author's machine are in the report by their exact output. Every log opens with its preregistration and hash. A spot check reran four of the committed cell files in an empty directory and reproduced their logs, timings and the printed seed set aside.

- **The read on both sides.** \(K\equiv c(s_{\rm lo}-g)\pmod{cM-1}\) and \(K\equiv c(g-s_{\rm up})\pmod{cM+1}\), the two orientations of `positive_adjacent_congruence` and `negative_adjacent_congruence` in `StarLift.lean`, applied: 1,600,000 of 1,600,000 reads under the instance contract; every source of every window at shells 2 to 120. The two reads check each other exactly when \(M(cM-1)\le\operatorname{lcm}(cM-1,cM+1)\); the check fails only at \(c=1\) with \(M\) odd, on \((M-1)^2\) pairs (proof in the report; 6,417,320 cases; 840,000 of 840,000 single-lane faults on the Safe Basis located and corrected).
- **The cone.** With \(u=g+K\), \(v=g-K\): every field \(F[u]+H[v]\) satisfies \(\varphi(X+1)+\varphi(X-1)=\varphi(X+M)+\varphi(X-M)\), the identity \(U+U^{-1}-U^{M}-U^{-M}=-U^{-M}(U^{M-1}-1)(U^{M+1}-1)\); one phase step per winding at most; a conserved whole-number energy; \(g^2-K^2\) multiplicative; \(K/g\) composing by \((x+y)/(1+xy)\).
- **The carry as source.** \(WK=[g=M-1]-[g=0]\) on 204,000 of 204,000 sources. On a closed ring the background \(1/V\) is forced and the carry's potential is \(t(M-t)/(2M)\). The flux law is exact; the mean pull is inverse square in three open directions. On the \(36\times37\times73\) torus, two-sided bounds from whole-number enclosures put \(4\pi(r+\tfrac12)^2\) times the pull between 0.947 and 1.071 for \(r=4..8\) on all three axes.
- **The arrow.** The carry chain's count matrix is the identity modulo \(M-1\) and \((-1)^n\) times the reversal modulo \(M+1\) when \(n!\) is prime to that neighbour. The current is zero for 2 and 3 summands and \((M^2-1)/(144M^3)\) on one cycle for 4, at every base (each count is one polynomial in \(M\); 12,383 entries of the closed form checked). Entropy production \(\frac{M^2-1}{36M^3}\operatorname{artanh}\frac{4M}{11M^2-36}\), leading term \(1/(99M^2)\). A step that cannot be undone exists exactly when \(n\ge M+2\) (shells 2 to 13, \(n\le16\)).
- **Ramanujan.** For odd \(h\): \((4/3)W_h(z)=2\sum_{m=1}^{6h}\chi(m)(\tfrac12-\tfrac{m}{6h})z^{-(m^2-1)/24}\), derived from the lost-notebook identity and checked from the definition on 153 odd orders; 593,818 coefficients at all 428 primes below 3000. Table VI of paper 18 as coefficient steps: lines 18 to 64 squares at 192 later addresses, 0 mismatches; the printed 22-squares line carries \(2^{13}\) for \(2^{11}\).
- **Amplitudes.** \((H/J)^k[x,y]=\sum_w(-1)^{d+wN}\binom{2k}{k+d+wN}\): 420,420 comparisons on the Safe Basis ring, 0 mismatches.
- **A hypothesis test.** With the coin of the two-flank walk following the carry's potential, a packet at rest falls toward the carry at \(s'/s\): mirror exact, control exactly zero, total probability exactly 1, within 5.2 per cent of \(\tfrac12(s'/s)K^2\) at every recorded winding.

- **Lean (added the evening of 29 December).** A patch to `formal/universal` changes four existing files (`README.md`, `UniversalKElimination.lean`, `check_proofs.py`, `lakefile.toml`) and adds `FlankSpacetime.lean`, received from another session with its check scripts and ledger ([package and rerun](current/updated-winding-cone-lift-2026-12-29/flank-operator-laws/README.md)). On this branch `python3 check_proofs.py --lean lean` exits 0 in 64 s: PASS, 619 theorem declarations over 43 modules on Lean 4.27.0-rc1 (581 over 42 before), using only `propext`, `Classical.choice` and `Quot.sound`; `lake build` completes (46 jobs). The 38 new theorems prove the two flank reads for every integer \(c\) and \(M\), the readings \(g+K\) and \(g-K\) inside the window, the wave law on flank fields, the carry as the source for every positive shell and every signed source, the ring potential and its mean, the exact inverse of the coin walk scaled by 5, and that three summands admit no complement-invariant current while four admit exactly one cycle. The package's own scripts (34 preregistered claims) reproduce line for line at its seeds and end with KILL 0 at two new seeds. `tools/verify_winding_engine.sh`, which also builds the Mathlib target, was not run for this patch.
- **The Safe Basis torus (same evening).** With one direction per lane and the 30,030 residue tuples as sites, the potential of a unit source is exact: \(LG=\delta_0-1/V\) on 30,030 of 30,030 sites, and the flux through 27 boxes read from \(G\). Proved and checked: summed over the other five lanes \(G\) is each lane's ring potential \(t(p-t)/(2p)-(p^2-1)/(12p)\) (41 of 41 lane positions), so a wall carries \((p-2r-1)/(2p)\); summed over any set of lanes it is the potential of the remaining lanes' torus (1001 of 1001 and 143 of 143 sites), so at radius 2 the box problem is the three-direction problem on \(7\times11\times13\). Measured: the field takes 32 to 288 values on one lane's faces, greatest at the face centre; with lanes 17 and 19 on top the open-lane count holds at 10 of 10 radii and three lanes are open at radius 5.

**Not covered:** Lean covers the 38 theorems of `FlankSpacetime.lean` and no other statement of this record. The map from the carry's potential to the coin was set by hand; the rule that would set it from inside the machine is open, as is a wave law for light whose cone tilts. Point values were bounded on one torus only. The 27 December code and logs are on the author's machine and are not in the folder. Six predictions or hypotheses failed and are reported as they fell; the folder's README lists them.

## 29 December 2026 — exact factor norms for the order-34 radial rate (node F5b-1) and a probe of the mean-value route (node F5b-2)

**Lean, order 34:** `watsonPhi_radial_rate_exact` gives \(|\Phi(t\zeta)-\Phi(\zeta)|\le K^{B}_\zeta(1-t)\) for \(0<t\le1\) at every primitive 34th root \(\zeta\), and `radialF_add_radialB_rate_order34_exact` gives \(|f(t\zeta)+b(t\zeta)-B_{17}(\zeta)|\le2K^{B}_\zeta(1-t)\) for \(0<t<1\) (`FORPhiRateExact.lean`). Here \(K^{B}_\zeta=8\sum_{r<17}|T_r(\zeta)|(W_r+17S_r+17S_{17}+W_{17})\) with \(S_n=\sum_{s<n}1/|1+\zeta^{2s+2}|\) and \(W_n=\sum_{s<n}(s+1)/|1+\zeta^{2s+2}|\) (`phiRateConstantExact`, `gapS`, `gapW`), and `phiRateConstantExact_le` gives \(K^{B}_\zeta\le K_\zeta\). The proof reruns the induction of 28 December with the norm of each endpoint factor kept (`watsonRatio_radial_step`, `norm_sub_le_of_ratio_var`), which gives \(|T_n(t\zeta)-T_n(\zeta)|\le4(1-t)W_n|T_n(\zeta)|\) (`norm_watsonTerm_radial_rate_exact`), and sums it by the closed form \(\sum_nW_n|T_n(\zeta)|=2\sum_{r<k}|T_r(\zeta)|(W_r+kS_r+kS_k+W_k)\), which follows from the period \(k\) of the factors and \(T_{n+k}(\zeta)=T_n(\zeta)/2\) (`tsum_gapW_mul_norm_watsonTerm`). The series step is general in the order (`norm_watsonTerm_tsum_radial_rate_exact`). The 29 new declarations (one in `FORPhiRate`, 28 in `FORPhiRateExact`) use only `propext`, `Classical.choice` and `Quot.sound`. **Executed:** `tools/check_phi_radial_rate.py` now has gates G0 to G9 and twenty wrong-formula controls, each refuted; it replays with 2,048-bit python-flint balls in 44.2 s (exit 0) and the receipt reproduces byte for byte. G8: the closed form of \(\sum_nW_n|T_n(\zeta)|\) against its summed partial sum and proved tail, 24,160 term pairs at the 16 roots and 73,950 over all 243 primitive roots of orders 2 to 48 for the exact term inequality, and the series inequality, with 0 violations; \(K^{B}_\zeta\le K_\zeta\) and \(K^{B}_\zeta\ge|\Phi'(\zeta)|\) at every root; at the four radii printed by the independent [34th-root receipt](current/quantum-radial/watson34.json) the compensated distance (2.502, 0.7546, 0.2137 and 0.04448) is within \(2K^{B}_\zeta(1-t)\) (891.28, 178.26, 44.564 and 8.9128), and \(4\sum_{r<17}T_r(\zeta)\) equals that receipt's boundary value to \(1.4\times10^{-85}\). **Measured, not proved:** \(K^{B}_\zeta\) is 445,639.08 at \(e^{2\pi i/34}\) and 134,176 to 177,865 at the other classes, which is 3.53 to 3.84 times smaller than \(K_\zeta\) and still 59.7 to 198.3 times \(|\Phi'(\zeta)|\). The first table of 28 December gave this constant as 445,639.3, the partial sum plus its proved tail; the closed form is 445,639.08 and no ratio changes. **Probe (G9, sampled, not a certificate):** a mean-value proof would need \(C(t)=\sum_na_n\sup_{t\le s\le1}|D_n(s)|/s\), not the single constant \(C=\sum_na_n|D_n(1)|=70{,}726.8\) of the 28 December table, which is only its limit. Sampled over a grid, \(C(t)/C\) at the principal root is 4.02, 2.53, 2.13, 1.69, 1.10 and 1.001 at \(t=0.5\), 0.8, 0.981, 0.999, 0.9999 and \(1-10^{-6}\), and \(C(t)/K^{B}_\zeta\) is 0.64 down to 0.16. This corrects the first form of node F5b-2, which promised the constant \(C\) for every \(t\). **Gates, 29 December 2026:** on this tree `python3 verify_analytic.py` (clean rebuild of 3,230 jobs, then the audit with warnings as errors) exits 0 in 1,076.345 s with `PASS analytic audit: 2402 declarations in 77 modules` (2,373 before, plus 29), and `sh tools/verify_winding_engine.sh` exits 0 in 137.576 s with 581 theorem declarations, `Build completed successfully (1821 jobs)`, the ten module audits and `PASS sister-schedule controls` (`formal/universal` is unchanged). `adapters/MockThetaAnalytic/verification.json` is refreshed to this tree: one source is added (`FORPhiRateExact.lean`), `AnalyticAudit.lean`, `FORPhiRate.lean` and `lakefile.toml` are changed, and the core hashes and locked revisions are identical. **Tension, stated once:** the exact constant is 3.5 to 3.8 times better and the bounds are still vacuous at the radii of the existing order-34 receipts (0.8 and 0.981): \(2K^{B}_\zeta(1-t)\) is 178,256 and 16,934 there. At 0.981 the measured compensated distance is about 9.8, and even the exact slope \(2|\Phi'(\zeta)|(1-t)=85\) overshoots it, so a first-order bound needs receipts nearer the boundary or a second-order term (node F5c). The truncation part of a receipt's error is not covered. Nodes F5b-2 (a proved bound of the supremum, target 0.16 to 0.64 of \(K^{B}_\zeta\)) and F5c are open. [Note and test graph](../docs/reviews/2026-12-28-radial-rate-order34.md) · [Receipt](current/quantum-radial/phi-radial-rate-order34.json) · [Replay program](../tools/check_phi_radial_rate.py) · [Exact-norm proof](../adapters/MockThetaAnalytic/FORPhiRateExact.lean)

## 28 December 2026 — an explicit rate for the order-34 radial limit (nodes F5 and D6)

**Lean, order 34:** `watsonPhi_radial_rate` gives \(|\Phi(t\zeta)-\Phi(\zeta)|\le K_\zeta(1-t)\) for \(0<t\le1\) at every primitive 34th root \(\zeta\), and `radialF_add_radialB_rate_order34` gives \(|f(t\zeta)+b(t\zeta)-B_{17}(\zeta)|\le2K_\zeta(1-t)\) for \(0<t<1\) (`FORPhiRate.lean`, `FOROrder34Rate.lean`). Here \(K_\zeta=\frac{2}{m_\zeta}\sum_{r<17}|T_r(\zeta)|(2r^2+70r+1768)\) and \(m_\zeta=2\sin(\pi/34)\) (`endpointGap34`, `phiRateConstant`). The series step is general in the order: for a primitive root of order \(2k\) and \(c\in\{1,2\}\) with \(k+c\) odd the weights are \(2r^2+2(2k+1)r+2k(3k+1)\) (`norm_watsonTerm_tsum_radial_rate`). The proof is a term inequality \(|T_n(t\zeta)-T_n(\zeta)|\le\frac{2(1-t)}{m}n(n+1)|T_n(\zeta)|\) by induction on the Watson factors, plus the closed form of \(\sum n(n+1)|T_n(\zeta)|\) from \(T_{n+k}(\zeta)=T_n(\zeta)/2\). All 34 new declarations use only `propext`, `Classical.choice` and `Quot.sound`. **Executed:** `tools/check_phi_radial_rate.py` replays the bound with 2,048-bit python-flint balls in 35 s (exit 0): 24,160 term pairs and 160 series pairs at the 16 roots, then 73,950 term pairs and 1,215 series pairs at all 243 primitive roots of orders 2 to 48, with 0 violations. Ten wrong-formula controls are each refuted. At the four radii printed by the independent [34th-root receipt](current/quantum-radial/watson34.json) the compensated distance is within the bound (measured 2.502, 0.7546, 0.2137 and 0.04448 against 3,144.6, 628.9, 157.2 and 31.45), and \(4\sum_{r<17}T_r(\zeta)\) equals that receipt's boundary value to \(1.4\times10^{-85}\). At \(t=1-10^{-6}\) the measured error divided by \(1-t\) is within 1% of \(|\Phi'(\zeta)|\) at every root, so the exponent 1 is attained. The receipt reproduces byte for byte. **Measured, not proved:** \(K_\zeta\) is 1,572,318.7 at \(e^{2\pi i/34}\) and 514,095 to 670,777 at the other classes, which is 229 to 700 times \(|\Phi'(\zeta)|\) (2,247 to 2,282). Of the 700 at the principal root, 3.5 comes from using the least endpoint factor instead of each factor, 6.3 from the per-factor estimates of the induction instead of each term's exact radial derivative, and 31.5 from cancellation over \(n\). No constant independent of the order exists: the largest slope grows from 2.0 at order 2 to 4,862.8 at order 46. **Gates, 28 December 2026:** on this tree `python3 verify_analytic.py` (clean rebuild of 3,229 jobs, then the audit with warnings as errors) exits 0 in 1,180.013 s with `PASS analytic audit: 2373 declarations in 76 modules` (2,339 before, plus the 34 in `FORPhiRate` and `FOROrder34Rate`), and `sh tools/verify_winding_engine.sh` exits 0 in 150.804 s with 581 theorem declarations, `Build completed successfully (1821 jobs)`, the ten module audits and `PASS sister-schedule controls`. `adapters/MockThetaAnalytic/verification.json` is refreshed to this tree: two sources are added, `AnalyticAudit.lean` and `lakefile.toml` are changed, and the core hashes and locked revisions are identical. Before this change, on the merged `main`, the same two gates exited 0 in 381.401 s (winding: 581 theorem declarations, `Build completed successfully (1821 jobs)`) and 1,129.615 s (analytic: 2339 declarations in 74 modules, receipt identical to the committed one). **Tension, stated once:** the bound is valid and explicit but vacuous at the radii of the existing order-34 receipts (0.8 and 0.981); for the compensated error to be certified below 1 at the principal root it needs \(1-t<3.2\times10^{-7}\), while the measured distance is already below 1 at \(1-t\approx2.2\times10^{-4}\). The truncation part of a receipt's error is not covered. Nodes F5b (a sharper constant) and F5c (adding the truncation part) are open. [Note and test graph](../docs/reviews/2026-12-28-radial-rate-order34.md) · [Receipt](current/quantum-radial/phi-radial-rate-order34.json) · [Replay program](../tools/check_phi_radial_rate.py)

## 27 December 2026 — the open nodes, one series for the seventeen, Ramanujan's solo equations and a first pass on the Dresden Codex

Four record folders are added under `evidence/current/`: [the open nodes](current/open-nodes-2026-12-26/README.md) (fifteen agents' records, one folder each, and a folder of results that Claude recomputed independently; [report](current/open-nodes-2026-12-26/REPORT.md) and [ledger of the edits made when the folders were put together](current/open-nodes-2026-12-26/edits_at_assembly/LEDGER.md)), [one series for the seventeen](current/one-series-for-the-seventeen-2026-12-26/README.md), [Ramanujan's solo equations on the trays](current/ramanujan-solo-checkoff-2026-12-26/README.md) and [the Dresden Codex, first pass](current/dresden-first-pass-2026-12-26/README.md). One two-variable series gives all seventeen mock theta functions of orders 3, 5 and 7. Of 2,895 equations from the 30 papers Ramanujan published alone, 37 were already in the system as the same statement and all 37 hold on the trays; 341 more ran through 581 tests, 565 of them hold, and on every test that holds the trays and the judge agree at every address. A patch to `formal/universal` changes four existing files (`README.md`, `UniversalKElimination.lean`, `check_proofs.py`, `lakefile.toml`) and adds `SquaresStep.lean`, `ShellExhaustion.lean` and `LaneLock.lean`: `check_proofs.py` now passes 581 theorem declarations over 42 modules on Lean 4.27.0-rc1, using only `propext`, `Classical.choice` and `Quot.sound`, where the 25 December entry counts 498 in 39 files. Files that carry the researcher's own chart values are held back and are not in the repository. `evidence/PUBLICATION_SHA256SUMS.txt` is not refreshed: the same nine of its 86 entries fail on `main` and on this branch.

## 27 December 2026 — Watson root at −1 in characteristic 2, every k

**Lean, every positive k in characteristic 2:** `watson_rootMultiplicity_char_two` gives the multiplicity \(2^{v_2(k)+1}\) of the root \(-1\) of \(\Delta_k\) over \(\mathbb F_2\) (`FORWatsonCharTwoExact.lean`). It rests on \((X^k+1)^2\mid\Delta_k\) for every \(k\) and the lower bound \(2^{e+1}\) at \(k=h2^e\) (`FORWatsonCharTwoEven.lean`). Those come from the ring-generic cyclic identity \(\sum_{m<k}P_m=(P_k-1)\sum_{n<k}x^{n+1}\prod_{l\le n}(x^{2l}-1)\) for \(x^{2k}=1\) and the symmetry lemma at even \(k\). Exactness comes from the cofactor \(C=\Delta_k/(X^{2k}+1)\) with \(C(1)=1\). Its part \(A\) has \(A(1)=1\) from the quotients of the symmetry defect, and its part \(B\) has \(B(1)=0\) from an integer lift with \(B_{\mathbb Z}(1)=-2^k\) for \(k\ge2\). All new declarations use only `propext`, `Classical.choice` and `Quot.sound`. **Executed:** `tools/check_watson_char_two_5b_identity.py` replays each step for \(k\le200\), computes the multiplicity from the definition for every \(k\le200\), and checks the exact quotients for even \(k\le80\) and the integer lift for \(2\le k\le30\); six wrong-formula controls are rejected. **Gates, 27 December 2026:** `python3 verify_analytic.py` (clean rebuild, then the audit with warnings as errors) exits 0 in 938.9 s with `PASS analytic audit: 2339 declarations in 74 modules`; `sh tools/verify_winding_engine.sh` exits 0 in 129.5 s with `Build completed successfully (1821 jobs)` and every PASS line; `adapters/MockThetaAnalytic/verification.json` is refreshed to this tree. **Tension, stated once:** the integer lift needs \(k\ge2\) (the value at \(k=1\) is \(-1\)), the exactness module is specific to \(\mathbb F_2[X]\), and none of this is a statement about the continuum. [Proof and dependency graph](../docs/reviews/2026-12-05-watson-exceptional-characteristics.md) · [Receipt](current/quantum-radial/watson-char-two-5b-identity.json)

## 27 December 2026 — squarefree lifting statement certified for all n at 48 and 1,816 moduli, conditional on one published theorem

**Executed:** `tools/check_square_class_certificate.py` (plain integer arithmetic, not a CRAM run; exit 0, 1.6 s) tests direction (⇒) of section 4.3 of the pasted compendium, that a congruence \(p(Mn+\Delta)\equiv 0 \pmod M\) with squarefree \(M\) forces every prime factor of \(M\) into \(\{5,7,11\}\), by a different argument from the compendium's step, which stays wrong as written. It assumes one published theorem, H1 (Radu 2012, Theorem 5.4, as quoted in two preprints; the primary text was not read): a congruence at one class propagates to every class in its square-class orbit. Then a modulus is certified when every orbit contains an index \(N\le 30{,}000\) with \(p(N)\not\equiv 0\) modulo a prime \(\ell\mid M\). Gates G0 to G4 pass (the table equals the coin-change DP, controls at 15 moduli, at 17303 and at 14375, three mutants rejected). **48 of 48** moduli of the earlier scan are certified for all \(n\) (largest \(N\) 5,199) and **1,816 of 1,816** squarefree \(M\le 3000\) with a prime factor outside \(\{5,7,11\}\) (largest \(N\) 11,659); 913 of them certify at \(\ell=2\) or \(3\), where the main theorem of Radu 2012 needs no H1. The 30 classes of Atkin's congruence at 17303 form exactly one orbit, and the four classes at 14375 exactly two orbits of two. [Review, C3 and nodes T-AB, T-CERT](../docs/reviews/2026-12-22-compendium-audit.md) · [transcript and receipt](current/compendium-audit/lifting-certificate.txt)

**Not covered:** \(M>3000\), non-squarefree \(M\), the primary texts of Radu 2012 and 2013, Kiming–Olsson 1992 and Ahlgren–Boylan 2003 (not read; the publisher pages answered 503, 429 or a reset connection and were not retried), and any claim about the active kernel `cram_contract_v3_2.py`, which was not supplied.

## 22 December 2026 — audit of the pasted compendium and replay of the uploaded CRAM kernel

**Executed:** the exact-integer harness `tools/check_compendium_claims.py` recomputes the numbers and identities of the compendium "Foundations of Residue Arithmetic Manifolds" and the off-by-one note: 66 nodes, 59 reproduce the stated value and 7 differ. Each of the seven is a correction of scope, label or wording (a Δ column that mixes two conventions, a sector label, a three-cycle written as a chain, a Hardy–Littlewood ratio quoted against the crude form, a carry bit that is a polynomial of degree p − 1, a twin-pair uniqueness, the composites on the rails). `tools/check_compendium_cram_runs.py` replays the uploaded `cram_contract_v3_1.py` (sha256 `7b4e6418…`) under the corrected instance contract: 14 nodes match, 267,338 states ingested, and the four mandatory controls each refuse their mutants. T08b fires through the T05 sister lock, as the owner intends; the active kernel `cram_contract_v3_2.py` was not supplied, so nothing is claimed for it. **Not run:** items that rest on data that was not supplied (the 69-station Dresden table, the section 6.2 atlas, the half-LSB pixel statistic, `carry_questions_output.txt`). **Later the same day:** the preregistered scan `tools/check_squarefree_lifting_scan.py` (plain integer arithmetic, not a CRAM run; script committed before the run) finds, at 48 squarefree moduli M (N from 33 to 1,000), no class D with p(Mn + D) ≡ 0 (mod ℓ) for every n < N, for a prime ℓ that divides M and lies outside {5, 7, 11} (ℓ = 13, 17, 19, 23, 2 or 3), so direction (⇒) of the lifting statement is OBSERVED as a finite witness; the two full congruences it finds in its 135 boundary scans, 17303 = 11³·13 and 14375 = 5⁴·23, are at non-squarefree M. The compendium's proof step still does not give the claim: the class 94 of M = 143 has mod-13 congruences on five sub-progressions (follow-up `tools/check_squarefree_lifting_followup.py`). `tools/replay_contract_controls.py` replays the controls of the attached reference module `cram_contract.py` (sha256 `b3c0e664…`) and of v3_1: with no carried register the attached module reports 2 of 4 mandatory controls and admits a +1 adjacent-anchor reading on 2,062 of 2,062 states, v3_1 reports 4 of 4 and refuses all 2,062 in three configurations (off by one in the attached module; nothing is claimed for v3_2). **Open:** a proof of direction (⇒) (the Ahlgren–Boylan and Kiming–Olsson hypotheses were not read, node T-AB), the producer binding of readings (guide item O8), and the tower path of the kernel, which rebuilds the value by an ascending chain. Python 3.13.18; no Lean file changed and no hosted job was added. [Review](../docs/reviews/2026-12-22-compendium-audit.md) · [Evidence and hashes](current/compendium-audit/README.md)

## 17 December 2026 — directed sister schedules from the Safe Basis to the continuum and back

**Lean, `PrimaryResidueTower` target:** a directed schedule of sister readings over the unchanged primary 30,030 reads exactly the moduli that divide one of its joint periods (`SisterSchedule.stage_reads_iff`). The criteria use gcd and lcm only: every positive modulus splits by gcd-stripping into a part dividing a power of the primary and a part coprime to it (`shared_split`, `cofinal_iff_split`). Refined stars read every positive modulus, and 34 is read at stage 2 through 60,061 (`refinedStar_cofinal`). Stars at one precision read $b$ exactly when $\gcd(b/\gcd(30030,b),30030)=1$ (`fixedStar_covers_iff`). Composite lock sisters $22^{i+1}$ beside the stars read 4, 242, 484 and 34 and miss 9, 25, 49 and 169; a lock containing the primary reads everything (`lockedStar_cofinal`, `lockedStar_misses`). Over a cofinal schedule the compatible readings are homeomorphic to the readings at all positive moduli (`ScheduleTower.fullEquiv`), and every circle point of finite order is a character (`ScheduleCharacters.cofinal_iff_torsion`). The six lane phases with weights (1, 2, 1, 6, 6, 3) give the address phase, and a reading within 1/60,060 returns the address; the margin is sharp (`SafeBasisPhase`). **Lean, analytic library:** every even order is reached, so the $f$ packets converge radially to the boundary value at each primitive even root and to the FKTY value at every rational cusp with even denominator. The limit is an integer polynomial at a power of the stage root, and each coefficient has a Safe Basis address (`ScheduleRadial`). **Executed:** the exact-integer harness `tools/check_sister_schedule.py` replays these statements on bounded ranges, without factorization, Fermat inverses or floating point. **Open:** producer binding of star and lock readings, the owner's choice of lock moduli, the rate of the radial limits and the infinite transform. [Review and dependency graph](../docs/reviews/2026-12-17-safe-basis-to-continuum.md) · [Receipt](current/sister-schedule/README.md)

Local runs on 17 December 2026: `sh tools/verify_winding_engine.sh` exited 0 (457 core theorem declarations; ten module audits, including SisterSchedule 86 / 111, ScheduleTower 24 / 32, ScheduleCharacters 64 / 81 and SafeBasisPhase 34 / 35 theorems / kernel declarations). `python3 verify_analytic.py` exited 0: `PASS analytic audit: 2251 declarations in 72 modules`, with ScheduleRadial 31 / 33, ShadowDirichlet 31 / 35 and ShadowMellin 39 / 44 (the last two were absent from the audit list on main and are added). [Analytic receipt](../adapters/MockThetaAnalytic/verification.json)

## 6 December 2026 — fixed-capacity prime-11 checkpoint

[Prime observables](current/cram-research-cycle/prime-observables/README.md): imported fixed-capacity profiles crossed 431 poles, passed through output 2062, and first refused 2063. Two later configurations move the first refusal to [2076](current/cram-research-cycle/cram-fluid-loop/step-2063-source-digit-trade/README.md) and then [2109](current/cram-research-cycle/cram-fluid-loop/step-2076-compact-shape/README.md), after 440 poles. Supplied hashes and reference replays were checked. General local precision proofs are classical with exact replay; six normalization, invisibility and alias lemmas passed a targeted pinned Lean build. The full local precision formalization and wider-machine transfer remain open.

## 5 December 2026 — Watson root at −1 in characteristics 2 and 3

**Lean, every positive k in characteristic 3:** `watson_rootMultiplicity_char_three` gives the multiplicity \(3^{v_3(k)}\), except for odd \(k\equiv2\pmod3\). There it is 4 when \(k\equiv17\pmod{18}\) and 3 otherwise (`FORWatsonCharThree.lean`). The exceptional class rests on two new theorems, which hold over any commutative ring for odd \(k\): \(\Delta_k'''(-1)=2k(k^5+3k^4+6k^3+16k^2+41k+83)\) for \(k\ge3\), and \(\Delta_k''''(-1)=-2k(k^7+4k^6+10k^5+34k^4+127k^3+430k^2+1236k+2718)\) for \(k\ge5\). **Lean, every odd k in characteristic 2:** \((X^k+1)^2\mid\Delta_k\) over \(\mathbb F_2\), and the multiplicity is exactly 2 (`FORWatsonCharTwo.lean`). All new declarations use only `propext`, `Classical.choice` and `Quot.sound`. **Executed at that date, proved on 27 December 2026 (entry above):** characteristic 2 with even \(k\) gives \(2^{v_2(k)+1}\). Full-degree division over \(\mathbb F_2\) shows \((X^k+1)^2\mid\Delta_k\) with a unit cofactor for every \(k\le256\). Truncated Taylor arithmetic agrees through \(k=600\). [Review and dependency graph](../docs/reviews/2026-12-05-watson-exceptional-characteristics.md) · [Receipt](current/quantum-radial/watson-exceptional-characteristics.json)

## 17 December 2026 — independent replay of the CRAM fluid bundle

The fluid replay bundle on `main` was regenerated on a separate machine, and every receipt matched the archive byte for byte. That covers the 25-step N32 production readout, the 16³ to 128³ recovery, both amplitude-1/4 continuum chains and the Lean proof. The certified statement is unchanged: one explicit initial datum, with general three-dimensional regularity open. [Replay record](current/cram-research-cycle/cram-fluid-loop/session-bundle/INDEPENDENT_REPLAY_2026-12-14.md)

## 25 December 2026 — every core proof file under the check

`check_proofs.py` passes 498 theorems in 39 files on Lean 4.27.0-rc1, using only `propext`, `Classical.choice` and `Quot.sound`. Four files that had been left off its list are now on it, and the all-degree crank-to-shadow proof is part of the packages. [Count for each file](../formal/universal/README.md) · [All-degree theorem](../adapters/MockThetaAnalytic/CrankComposeFinal.lean)

## 30 November 2026 — current CRAM evidence reconciliation

[Theory of the One PR #1](https://github.com/Skyelabz210/Theory-of-the-One/pull/1) merged the six-lane CRT equivalence, composite and overlapping sister-tray resolution and the fifth-operator proofs at `e8cddbf9cf3c85867794f32e17ee538eb6921be2`. The fixed primary is `{2,3,5,7,11,13}` with product 30,030. Winding is derived on demand under the observations' same-source premise. This does not prove that an operational producer binds an observation to its source or epoch. The same merge includes the selected primary-power tower, finite continuous readouts and finite-stage character parameterization. It does not make that tower cofinal for arbitrary moduli. [Proof guide](../docs/WINDING_ENGINE.md) · [375 core theorem declarations and 44,196 regression assertions](current/winding-engine/README.md).

| Result | Evidence and boundary |
|---|---|
| Order-34 finite integral and tolerance-1 checkpoint | **On `main` since 30 November 2026** ([PR #3](https://github.com/Skyelabz210/Theory-of-the-One/pull/3)). Seven archived increments replayed together on `e8cddbf`. Lean's `MockThetaAnalytic.translated_tail_4267` bounds the exact translated truncation error by strictly less than 4/5 at degree 4,267 (4,268 readings and the stated stabilized cutoffs). A separate 107-mode Arb enclosure certifies finite evaluation error below 10⁻¹⁴. The combined executable certificate reproduced radius 0.800000000006 for sources −1, 0 and 30,030; the omitted-mod-17 control distinguishes phase ambiguity. It used the parity/mod-17 endpoint oracle, not the native producer. |
| Watson multiplicity over powers of 11 | **Verified local; not merged.** `WatsonDepth` is not in this repository; its archive is still to be recovered. The archived `WatsonDepth.classification` handles every positive power and positive half-order, not just the three original cases. Replay bundle SHA-256: `fd4d75aff4ef3d8838e56ea6b7503c551f01f17e9c11f14fdc96be9f4ab8779f`. The published characteristic-`p > 3` statement remains a separate theorem. |
| Seventh-order observation-side defect | **Verified local; not merged.** `SeventhDefect` is not in this repository; its archive is still to be recovered. `SeventhDefect.upper` and `SeventhDefect.observed` establish the literal first holomorphic defect and its transported mod-11 observation, not a full completed vector or global quantum cocycle. Replay bundle SHA-256: `0ba21458b3b50ce195f3d787e6abd948ce5a86694299e898eaab03e4bf4705b2`. |
| Native order-34 phase and endpoint | **On `main` since 30 November 2026** ([PR #3](https://github.com/Skyelabz210/Theory-of-the-One/pull/3)). The authentic 60,061 sister supplies winding mod 17 on demand; fifth-operator phase mod 34 feeds the endpoint before normalization. Nine named Lean results and the three original interval centers replayed. Reference ingress rejects missing or misbound evidence; the mixed composite tray control passed. This was single-process reference ingress, not a live NINE65 producer. |
| Live source binding and wider topology | **Open separately.** A production NINE65 producer binding the signed 60,061 reading to source and epoch, directed cofinality for explicitly supplied sisters, and the old snapshot's exact proof parity are separate obligations. |

The 30 November order-34 local replay bundle SHA-256 is `f75660fecac8a42bb100875f94b0c71ee9842eae780566c806ac68a47f9b8b1d`. The applied patch SHA-256 is `9050ab871363a4be9b9e41222fe5f0c6e66299e5f2cfba71f728678df19c2a57`. These identify local replay artifacts, not files published in this branch. The exact tail proof and the executable interval calculations have different verification scopes. [Research handoff and remaining work](../docs/reviews/2026-11-24-cram-research-handoff.md).

### How to promote local proof work

The proof queue's verification runs intentionally created patches and receipts without remote writes. A passing archive is therefore not evidence of a branch or merge, and this documentation change does not publish its proof code.

| Local artifact | Destination and next gate |
|---|---|
| Order-34 enclosure, then native endpoint | **Done: merged in [PR #3](https://github.com/Skyelabz210/Theory-of-the-One/pull/3).** For the record, the chain was: apply the 7-file enclosure patch at `e8cddbf`, yielding `c359d1641ebd56056cd0a0d25c3404dfefc28f78`. Then apply the native delta (SHA-256 `53a18ed52676ef830c3c8121a97ab41e566198a9deb0c06b044aab4ec38db605`) to reach `a0f172e1b870b83056184b4b7a6daa4553f2c65f`. The combined bundle SHA-256 is `20b767668be8f29de0f9dc1f72f700669e0ae61069437614b5f900026f77427c`. Rebase only if needed, recheck staged-tree identity and replay `tools/verify_order34_native.sh` before proof review. Live NINE65 integration is not a prerequisite for merging a clearly scoped reference theorem. |
| Joint fifth/sixth/seventh analytic integration | **Theory of the One; rebase and compare statement coverage.** The 176-file integration patch (SHA-256 `b82f5ad08ace9dff77bb8ef7b53626c79582c8761d14c7985b1bfee7c812aa30`) replayed at the earlier base `adb86816365ddecfdde9393bceaa4e654fb3f9a1`. Recover the archive, compare overlaps with current main and the order-34 patch series, and replay the combined dependency closure. Do not count the overlapping standalone seventh-order defect patch twice. |
| Watson 11-power classification | **Theory of the One; separate replayable proof chain.** Recover its archived four-patch dependency stack and check applicability and module/audit registration on the proposed target. It need not wait for a live NINE65 producer. |
| Exact historical snapshot parity | **Artifact needed.** The original `c565be881abe9734967695569299c98424f7e093` snapshot plus `RESTORE.md` / 14-file overlay were not located. A partial joint patch does not establish exact historical parity. Track that recovery separately rather than blocking the verified proof branches. |

For NINE65's separate finite geometry and trusted-key scalar refresh, see [PR #208](https://github.com/Skyelabz210/NINE65_v7/pull/208) and [PR #207](https://github.com/Skyelabz210/NINE65_v7/pull/207), both merged. Neither merge completes the legacy public-transition [issue #95](https://github.com/Skyelabz210/NINE65_v7/issues/95); [issue #117](https://github.com/Skyelabz210/NINE65_v7/issues/117) is already closed. Keep production-security admission distinct from formal arithmetic and trusted-key execution.

## 20 November 2026 — radial cancellation at every primitive 34th root

Lean proves that $f(t\zeta)+b(t\zeta)$ tends to the terminating value $B_{17}(\zeta)$ as $t\uparrow1$ at every primitive 34th root $\zeta$. The proof establishes Watson’s identity for the two mock theta series on the open disk and justifies passage to the boundary by geometric domination. At $e^{2\pi i/34}$ the compensated CRAM Taylor packets therefore converge to the solved expression in the order-10 endpoint and shadow period. [Disk identity, radial limit and packet theorem](../adapters/MockThetaAnalytic/FOROrder34.lean) · [Complete derivation](../docs/reviews/2026-11-20-order-34-to-10.md) · [Independent numerical check](current/quantum-radial/watson34.json)

The analytic package contains 47 modules and 427 authored theorems. Lean checked 1,051 kernel declarations, including 906 theorem entries with generated helpers. The standard-library regression reproduced 44,196 exact mock theta and crank assertions. [Analytic verification](../adapters/MockThetaAnalytic/verification.json) · [Reproduction](../adapters/MockThetaAnalytic/README.md#reproduction)

## 20 November 2026 — unconditional order-34 to order-10 quantum period

Lean proves the normalized weight-$1/2$ defect at $-1/34$ equals the Eichler period from $-1/24$ to $i\infty$, with multiplier $\sqrt{17/5}$ on the order-10 value. The proof derives the theta transformation on the upper half-plane and proves the two cusp limits from periodic first moments. Every signed source with its primary and same-source mod-17 readings gives the same period after phase normalization of the complete packets. The radial packet convergence theorem uses FOR’s compensated limit for $f+b$ at the positive-angle order-34 root. [Scalar identity](../adapters/MockThetaAnalytic/EichlerBridge.lean) · [Packet identities and radial transfer](../adapters/MockThetaAnalytic/Order34QuantumPackets.lean) · [37-module kernel audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/6b7e4c47f678f5167fe7b27aed4b36b4f5904609/adapters/MockThetaAnalytic/verification.json)

The 37-module analytic audit checked 343 authored theorems and 828 kernel declarations. Rebuilding the local analytic and imported core modules in a separate checkout produced a byte-identical audit receipt. The standard-library verification also reproduced 44,196 exact mock theta and crank assertions. [37-module receipt](https://github.com/Skyelabz210/Theory-of-the-One/blob/6b7e4c47f678f5167fe7b27aed4b36b4f5904609/adapters/MockThetaAnalytic/verification.json) · [Reproduction commands](../adapters/MockThetaAnalytic/README.md#reproduction)

## 20 November 2026 — source-bound phases, convergence of the period, and mock theta Taylor expansions

Lean proves absolute integrability of the order-34 FKTY period and real analyticity away from $-1/24$. The primary and a same-source mod-17 reading recover both endpoint phases for any signed source. Sources $0$ and $30030$ give equal primary readings and different order-34 phases. For these complete packet arrays, agreement with the integral is equivalent to the single FKTY equation at $-1/34$. [Period](../adapters/MockThetaAnalytic/FKTYPeriodRegularity.lean) · [Signed-source packet theorem](../adapters/MockThetaAnalytic/Order34Source.lean) · [Exact cusp moments](../adapters/MockThetaAnalytic/FKTYCuspMoments.lean)

The integer coefficients of third-order $f$, fifth-order $\chi_0$, and seventh-order $\mathcal F_0$ sum to their defining series on $|q|<1$. FOR’s radial law now suffices for the $f$ packet limit at every primitive even root. [Signed Taylor and radial transfer](../adapters/MockThetaAnalytic/ThirdOrderTaylor.lean) · [Fifth- and seventh-order series](../adapters/MockThetaAnalytic/FifthSeventhHolomorphic.lean)

The 25-module audit covers 243 authored theorems, 150 public and 93 private. Lean checked 589 kernel declarations, including 487 theorem entries with generated helpers. The separate standard-library regression run passed 44,196 exact assertions. [25-module verification](https://github.com/Skyelabz210/Theory-of-the-One/blob/73a0930f49f1ab5ed5278789c824b7143dd9bf8a/adapters/MockThetaAnalytic/verification.json) · [Reproduction commands](../adapters/MockThetaAnalytic/README.md#reproduction)

## 20 November 2026 — the order-34 to order-10 quantum transformation

At $x=-1/34$, the weight-$1/2$ defect for the matrix $\left(\begin{smallmatrix}1&0\\24&1\end{smallmatrix}\right)$ is about $-2.51133957-2.93870810i$. The order-34 endpoint requires quotient resolution divisible by 17. The order-10 endpoint uses the primary alone. Independent finite sums and numerical quadrature of the FKTY theta period agree within $1.07\times10^{-46}$.
Lean proves the finite endpoint formulas and identifies the period integrand with half the differential shadow. The transport theorem takes FKTY’s analytic law as a hypothesis. The 16-module audit covers 149 authored theorems, including 66 in the four new modules, and 360 kernel declarations.
[Specialization and observation formulas](../docs/reviews/2026-11-20-order-34-to-10.md)
· [Checkpoint kernel audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/1915b7908bbc737c76d6435668319cbc30134d65/adapters/MockThetaAnalytic/verification.json)
· [Numerical receipt](current/quantum-radial/transport34.json)

## 20 November 2026 — infinite differentiation of the third-order completion

Lean proves $\xi_{1/2}M_f=4\Theta$ on the upper half-plane directly from the
named hypergeometric $f$ and its infinite Fourier correction. It proves the
termwise real derivative and classifies the five identically vanishing
projected shadows modulo 11. The expanded analytic package contains 83
explicitly declared theorems across 12 modules, 58 public and 25 private.
The kernel audited 195 constants, including 164 theorem entries when generated
helpers are counted.
[Infinite completion and source map](https://github.com/Skyelabz210/Theory-of-the-One/blob/39d990a079c80407b377a574c78b96f72c842408/docs/reviews/2026-11-20-third-order-analytic-shadow.md#differentiating-the-completed-function)
· [Analytic kernel audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/39d990a079c80407b377a574c78b96f72c842408/adapters/MockThetaAnalytic/verification.json)

## 20 November 2026 — complex-analytic shadow and radial operators in Lean

The separate Mathlib adapter compiled 45 explicitly declared theorems across
six modules, 36 public and nine private. The kernel audit covered 124 constants,
including 103 theorem entries when compiler-generated helpers are counted.
An independent checkout rebuilt the core and all six analytic modules and
produced a byte-identical receipt. The proofs establish absolute convergence of the signed unary series, its degree
projections, and sign reversal under the conjugate differential operator.
For every finite completion the derivative gives the corresponding unary
sum. These derivatives converge to the analytic shadow for every point in
the upper half-plane. The radial transfer theorem takes the interior Taylor
identity and FOR limit as hypotheses and gives cutoffs for finite packet
evaluations. For the BOPR specialization at $w=1$, the adapter proves the
terminating cusp values, normalized translation law, and exact prime-11
polynomial. BOPR supplies the inversion law, independently tested against
the eta period at three cusps.
[Result and exact hypotheses](https://github.com/Skyelabz210/Theory-of-the-One/blob/4b90453cb7fe510f9afb790a2d57ca2b8b52e6e2/docs/reviews/2026-11-20-third-order-analytic-shadow.md#complex-analysis-in-lean)
· [Analytic kernel audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/4b90453cb7fe510f9afb790a2d57ca2b8b52e6e2/adapters/MockThetaAnalytic/verification.json)

## 20 November 2026 — rank/crank quantum radial values

FOR's radial theorem identifies the compensated limit of the third-order
$f$ at primitive even roots and, in a separate specialization, the rank/crank
limit at the eleventh root. The Lean package proves termination and packet
evaluation of the finite boundary polynomial and the diagonal rank/crank
formula. The audit compiled 367 declarations, including 20 in `QuantumRadial`.
The combined exact suites passed 44,196 assertions, including 1,579 for the
radial formulas. The numerical study compares four radial approaches with
the source predictions.
[Proof, literature, and domain map](https://github.com/Skyelabz210/Theory-of-the-One/blob/6e6666c3a56247c2907c714b78b0aac11f59220a/docs/reviews/2026-11-20-quantum-radial.md)
· [Exact execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/6e6666c3a56247c2907c714b78b0aac11f59220a/evidence/current/profinite-mock-theta/quantum-radial-smoke.log)
· [Numerical evidence](https://github.com/Skyelabz210/Theory-of-the-One/blob/6e6666c3a56247c2907c714b78b0aac11f59220a/evidence/current/quantum-radial/README.md)

## 20 November 2026 — analytic shadow of the third-order f

For the normalized completion with holomorphic part $q^{-1}f(q^{24})$, the
review derives the weight-$3/2$ unary shadow and its eleven Fourier-degree
projections from Zwegers' real-analytic modular form. The standard-library
audit compiled 347 declarations, including 18 for the signed square coefficients and Laurent normalization. The new executable
suite passed 9,504 exact checks, bringing the combined mock theta and crank
total to 42,617. Numerical differentiation tests
the completed function at three points and every projection at one point.
[Normalization, derivation, and proof map](https://github.com/Skyelabz210/Theory-of-the-One/blob/8ffbe91a022dd5fba68977d3a788e8f7c3c2f09e/docs/reviews/2026-11-20-third-order-analytic-shadow.md)
· [Proof audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/8ffbe91a022dd5fba68977d3a788e8f7c3c2f09e/evidence/current/profinite-mock-theta/verification.json)
· [Exact execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/8ffbe91a022dd5fba68977d3a788e8f7c3c2f09e/evidence/current/profinite-mock-theta/third-order-shadow-smoke.log)
· [Numerical execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/8ffbe91a022dd5fba68977d3a788e8f7c3c2f09e/evidence/current/analytic-shadow/numerical.json)

## 20 November 2026 — partition crank and shadow prime 11

Lean proves the size-six rank and crank histograms, an integer criterion for
uniformity modulo 11, and evaluation of all three finite seventh-order
weighted crank sums from authentic per-partition S8 transitions. The independent
crank check counts each residue class at sizes 6, 17, 28, and 39.
[Definitions, proofs, and finite examples](https://github.com/Skyelabz210/Theory-of-the-One/blob/d8d55d9aed97ff5c1919d6d5cf3e0f11bc1cac39/docs/reviews/2026-11-20-crank-shadow-eleven.md)

The audit compiled 329 declarations, including 169 in the profinite and mock
theta modules and 30 in the crank and shadow modules. All eight commands
passed. The four mock theta suites passed 32,866 assertions and the crank suite
passed 247, for 33,113 combined. The closure smoke separately passed 1,809
comparison/divmod/GCD pairs and four controls.
[Execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/d8d55d9aed97ff5c1919d6d5cf3e0f11bc1cac39/evidence/current/profinite-mock-theta/execution.json) · [Proof audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/d8d55d9aed97ff5c1919d6d5cf3e0f11bc1cac39/evidence/current/profinite-mock-theta/verification.json)
· [Crank checks](https://github.com/Skyelabz210/Theory-of-the-One/blob/d8d55d9aed97ff5c1919d6d5cf3e0f11bc1cac39/evidence/current/profinite-mock-theta/crank-shadow-smoke.log)

## 20 November 2026 — the three seventh-order functions

The three seventh-order coefficient families complete the 17 original functions.
Their formal definitions prove the denominator reciprocal and the exact
leading coefficient of each summand. Each family specializes the packet,
cylinder, and coupled-anchor evaluation theorems.
[Proof and source map](https://github.com/Skyelabz210/Theory-of-the-One/blob/df9dce4a039ec9d386f72f46925243816025435d/docs/reviews/2026-11-20-seventh-order-mock-theta.md)

The audit passed 299 theorem declarations (169 in the profinite and mock
theta modules). The four mock theta suites passed 32,866 exact assertions,
including 1,819 in the seventh-order suite. The separate closure smoke passed
1,809 comparison/divmod/GCD pairs and four controls.
[Execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/df9dce4a039ec9d386f72f46925243816025435d/evidence/current/profinite-mock-theta/execution.json) · [Proof audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/df9dce4a039ec9d386f72f46925243816025435d/evidence/current/profinite-mock-theta/verification.json)
· [Seventh-order checks](https://github.com/Skyelabz210/Theory-of-the-One/blob/df9dce4a039ec9d386f72f46925243816025435d/evidence/current/profinite-mock-theta/seventh-smoke.log)

## 20 November 2026 — both original fifth-order groups

All ten fifth-order functions have formal coefficients, residue packets,
cylinders, and a finite evaluation theorem at the coupled-anchor period.
With the original four third-order functions, coverage is 14 of 17.
[Fifth-order proof and source map](https://github.com/Skyelabz210/Theory-of-the-One/blob/63cd3a7723ed4a986322b6ad0f83c668dbc4c05b/docs/reviews/2026-11-20-fifth-order-mock-theta.md)

The fresh Lean build and audit passed 282 theorem declarations, 152 in the
profinite and mock theta modules. The three mock theta suites passed 31,047
exact assertions (26,779 third-order, 2,133 fifth-order zero, 2,135
fifth-order one). The separate closure smoke passed 1,809 comparison/divmod/GCD
pairs and four controls.
[Proof audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/63cd3a7723ed4a986322b6ad0f83c668dbc4c05b/evidence/current/profinite-mock-theta/verification.json) · [Execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/63cd3a7723ed4a986322b6ad0f83c668dbc4c05b/evidence/current/profinite-mock-theta/execution.json)
· [One-subscript smoke](https://github.com/Skyelabz210/Theory-of-the-One/blob/63cd3a7723ed4a986322b6ad0f83c668dbc4c05b/evidence/current/profinite-mock-theta/fifth-one-smoke.log)

## 20 November 2026 — fifth-order series, subscript zero

The five named series $f_0,\phi_0,\psi_0,\chi_0,F_0$ join the four original
third-order functions. Each has a coefficient formula, support bound, packet
and cylinder construction, and finite root evaluation under the coupled-anchor
period contract. [Fifth-order formalization](https://github.com/Skyelabz210/Theory-of-the-One/blob/a028a794b0eccdac35281b09dae825455d0ea73e/docs/reviews/2026-11-20-fifth-order-mock-theta.md)

The fresh audit passed 267 theorem declarations. The fifth-order zero-subscript
suite passed 2,133 exact assertions and the third-order suite passed 26,779,
for 28,912 mock theta assertions in total. The existing closure smoke passed
1,809 comparison/divmod/GCD pairs and four controls.
[Audit](https://github.com/Skyelabz210/Theory-of-the-One/blob/a028a794b0eccdac35281b09dae825455d0ea73e/evidence/current/profinite-mock-theta/verification.json) · [Execution](https://github.com/Skyelabz210/Theory-of-the-One/blob/a028a794b0eccdac35281b09dae825455d0ea73e/evidence/current/profinite-mock-theta/execution.json)
· [Zero-subscript smoke](https://github.com/Skyelabz210/Theory-of-the-One/blob/a028a794b0eccdac35281b09dae825455d0ea73e/evidence/current/profinite-mock-theta/fifth-zero-smoke.log)

## 20 November 2026 — original third-order group

All four named coefficient constructions reach the finite transform through the same
coupled-anchor criterion. The implementation, mathematical sources, and bounds
of each proof are recorded in the [formalization review](../docs/reviews/2026-11-20-profinite-mock-theta-formalization.md).

| Executed check | Result | Receipt |
|---|---|---|
| Fresh temporary proof build and transitive axiom audit | 247 declarations passed, including 14 each in `MockThetaPsi` and `MockThetaChi` | [Proof receipt](https://github.com/Skyelabz210/Theory-of-the-One/blob/c59b9850f20b9071b7c2ba28b2013cbe55d4d6a4/evidence/current/profinite-mock-theta/verification.json) |
| Pinned Lake package build | Passed | [Build log](https://github.com/Skyelabz210/Theory-of-the-One/blob/c59b9850f20b9071b7c2ba28b2013cbe55d4d6a4/evidence/current/profinite-mock-theta/lake-build.log) |
| Concrete comparison/divmod/GCD execution | 1,809 pairs and four controls | [Closure smoke](https://github.com/Skyelabz210/Theory-of-the-One/blob/c59b9850f20b9071b7c2ba28b2013cbe55d4d6a4/evidence/current/profinite-mock-theta/closure-smoke.log) |
| Mock theta execution | 26,779 exact assertions passed, including 41 independent coefficients per series and 123 comparisons with Watson's relations | [Smoke log](https://github.com/Skyelabz210/Theory-of-the-One/blob/c59b9850f20b9071b7c2ba28b2013cbe55d4d6a4/evidence/current/profinite-mock-theta/mock-theta-smoke.log) |

The earlier $f$ implementation at `853ed93` passed 202 theorem declarations and
6,251 mock theta assertions. The $f$, $\phi$ implementation at `769b724` passed 217
declarations and 12,803 assertions. Each revision records its source hashes
and logs. [$f$ receipts](https://github.com/Skyelabz210/Theory-of-the-One/tree/853ed937d0fa3545683d668e72f6439b599529b5/evidence/current/profinite-mock-theta) · [$f$, $\phi$ receipts](https://github.com/Skyelabz210/Theory-of-the-One/tree/769b724802ba1fd2e042718ac2dbc95b79d6fed1/evidence/current/profinite-mock-theta)

## 20 November 2026 — research archive

The [arbitrary-moduli and profinite-bridge package](../foundations/profinite_bridge/2026-11-20/README.md) preserves both completed papers, their editable sources, reproducible checks, and source-pinned receipts. Its manifest and evidence READMEs distinguish fresh finite execution from historical Lean receipts and from the analytic research program. This archive commit adds no new Lean declarations. The subsequent formalization must carry its own compiler and axiom-audit receipt.

The repository is currently public. The visibility description in the following historical review records the state observed on its date.

## 16 November 2026 — foundation review

Reviewed on 16 November 2026 for the then-private repository `Skyelabz210/Theory-of-the-One`. Reviewed source: `f66b9a74eecf76ce5b4ecc978879b60d17f71df7`, all 61 tracked files. Draft marker: `ceb9e0a93a67894d737148cecc04fcc382bfc8df`. The delivered edits and evidence follow that source review.

| Executed check | Result | Receipt |
|---|---|---|
| Official pinned Lean archive digest | Matched published SHA256 | [Compiler and execution](current/lean/execution.json) |
| Fresh temporary proof build and transitive axiom audit | 130 declarations passed; no compiler warnings; no reused project oleans | [Verification](current/lean/verification.json), [log](current/lean/verification.log) |
| Standard Lake package build | Passed, 13 jobs | [Build log](current/lean/lake-build.log) |
| Concrete Lean comparison/divmod/GCD execution | 1,809 pairs plus four boundary/refusal controls passed | [Smoke log](current/lean/closure-smoke.log) |
| Supplied Python mathematical checker | 821,881 assertions passed, zero failures | [Result](current/residue_core_verification.json), [execution](current/execution.json) |
| Independent finite observation-partition checks | 341,562 checks passed | [Result](current/audit/independent_partition_checks.json) |
| Reference-runner failure control after repair | Nonzero exit recorded; old PASS report absent | [Failure control](current/reference-failure-control.json) |
| Proof-runner failure control after repair | Compilation failure; old PASS receipt absent | [Both reproducible failure controls](current/audit/failure_controls.json) |

Lean pin: `leanprover/lean4:v4.27.0-rc1`, bundled standard library, no Mathlib dependency. Thirty declarations have no axiom dependencies. The remaining declarations use only `propext`, `Classical.choice` and `Quot.sound`; the package is not wholly axiom-free. The current Lean source hashes match the supplied historical receipt. No Lean theorem was weakened or changed during this review.

The reference checker's syntax audit found zero floating-point literals and zero true-division AST nodes. These syntax counts supplement inspection; they are not a whole-runtime dataflow proof. All eight supplied PNG figures regenerated byte-identically in the audit environment. SVG metadata is not byte-stable. Manual visual-review metadata belongs to the reviewed images and must be renewed after changing figures.

The [deep analysis](../docs/reviews/2026-11-16-deep-analysis.md) and [formal coverage map](../docs/reviews/2026-11-16-formal-coverage.md) separate written theorem sections, compiled declarations, concrete executable semantics, and machine integration obligations. The tests do not extend bounded natural-number divmod to signed or unbounded inputs. The architecture's source/frame/epoch admission must still be enforced by an integration layer.

Historical source inspections of other repositories remain dated evidence. This review did not execute NINE65 or certify production integration, performance, cryptographic security, physical models or continuum claims. Original archives and private Drive links remain excluded.

Historical formal receipts are unchanged in `historical/formal/`. Original packet hashes, the earlier publication manifest and editorial record remain historical artifacts. Current packet and repository manifests describe this delivered tree; see [audit changes](current/audit_changes.json).
