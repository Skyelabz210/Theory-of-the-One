# leanProofs: Lean proofs for report 6.1, 6.2 and 6.13 (nodes D5, D12, D16)

Sub-agent `leanProofs`, 26 December 2026. Toolchain `leanprover/lean4:v4.27.0-rc1`, core only (no Mathlib, no network used).
All Lean ran in cells (`subprocess`, `nice -n 10`, one process) in a copy of `formal/universal` at `agents/leanProofs/universal_copy/`. The repo was not modified (its `lakefile.toml` still has the modification time 2026-12-25 18:23:44).
Source statements: `ramanujan_solo_on_cram_report.md`, sections 6.1, 6.2, 6.13 and the friction table of section 7.

## 0. Names used here, in plain words

- **D5**: the Lean statement and proof of the lock (report 6.1) and of the split 24 = (24 - l) + l (report 6.2), over the integers.
- **D12**: the check that `SquaresStep.lean` (the squares-table step, report 6.12) builds and passes, unchanged.
- **D16**: the Lean proof, by exhaustion over the 37 residues, that d^(r+36) = d^r on lane 37 (report 6.13).
- **lane l**: reading whole numbers by their remainder modulo l. "Reads 0 on lane l" means l divides the number.
- **address**: the exponent d of x^d. The coefficient at that address is what is read.
- **key**: an affine map n -> alpha*n + beta on addresses. phi uses n, psi uses 8n + 1, f uses 24n + 1.
- **non-residue of l**: a number k such that no square a*a has the same remainder as k modulo l.
- **power map of lane l**: (sum of eps*x^e)^l and (sum of eps^l * x^(l*e)) read alike on lane l, coefficient by coefficient (his R30-0032 and R25-0018).
- **test node**: claim, test, pass, fail, status, written before the run.

## 1. Results

| node | statement | status | evidence |
|---|---|---|---|
| D12 | `SquaresStep.lean` (sha256 `4449037301f503415d04a46f0a619009c904f754ae1df47eae6a668a76447fde`) builds unchanged from a clean `.lake` | PASS | section 3 |
| D16 | for every natural or integer d and every r >= 1, d^(r+36) = d^r on lane 37, by `decide` over 37 residues; fails at r = 0, d = 0 | PASS | section 4 |
| D5 lock | a sum of signed monomials on squares for key alpha*e + beta: its (l+1)-th power reads 0 on lane l at every address whose key is a non-residue of l; instances phi, psi, pentagonal series, every truncation N | PASS | section 5 |
| D5 split | for a prime l <= k: P^k and P^(k-l) * P(x^l) read alike on lane l, P = prod (1 - x^n), every precision N, every address; tau case k = 24, odd primes l <= 24 | PASS | section 5 |
| D5 product-form f-lock | the lock for the Euler product itself | NOT PROVEN here (needs Euler's pentagonal number theorem, section 7) | section 7 |
| package audit | `check_proofs.py --lean lean` over 42 files | PASS, 581 theorem declarations | section 6 |
| patch | `add_to_repo.patch` applies to a fresh copy of the repo tree and `lake build` passes (45 jobs) | PASS | section 6 |

## 2. Setup and inputs

- Copy: `cp -r formal/universal agents/leanProofs/universal_copy`, then `.lake` removed and rebuilt from scratch.
- Input `SquaresStep.lean`: `results/SquaresStep.lean`, sha256 `4449037301f503415d04a46f0a619009c904f754ae1df47eae6a668a76447fde` (identical to `ram/lean_universal/SquaresStep.lean`). The deliverable `formal_universal/SquaresStep.lean` has the same sha256: unchanged.
- No sorry, no custom axiom, no `native_decide` in `ShellExhaustion.lean` or `LaneLock.lean`. Allowed axioms are those the package already uses: `propext`, `Classical.choice`, `Quot.sound`.
- No floating point anywhere; wall times are integer seconds from `time.monotonic_ns()`.

## 3. D12: SquaresStep builds and passes

Command (log `logs/D12_build_SquaresStep_fresh.log`): `rm -rf .lake; nice -n 10 lake build SquaresStep`. Exact output, verbatim:

```
$ rm -rf .lake; nice -n 10 lake build SquaresStep   (cwd = copy of formal/universal; toolchain leanprover/lean4:v4.27.0-rc1)
returncode: 0
[... lines 3-92 of logs/D12_build_SquaresStep_fresh.log: the six dependency modules, unchanged ...]
ℹ [7/7] Built SquaresStep (790ms)
info: SquaresStep.lean:117:0: 'KElimination.SquaresStep.coefficient_step_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:118:0: 'KElimination.SquaresStep.derived_coefficient_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:119:0: 'KElimination.SquaresStep.squares22_step' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:120:0: 'KElimination.SquaresStep.squares22_printed_second_right_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:121:0: 'KElimination.SquaresStep.squares22_printed_second_on_safe_basis' does not depend on any axioms
info: SquaresStep.lean:122:0: 'KElimination.SquaresStep.squares22_printed_first_on_safe_basis' does not depend on any axioms
info: SquaresStep.lean:123:0: 'KElimination.SquaresStep.star_read_of_step' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:124:0: 'KElimination.SquaresStep.squares30_star_read_36_37' depends on axioms: [propext, Classical.choice, Quot.sound]
Build completed successfully (7 jobs).
sorry/error/warning lines: 0
```

All 8 theorems of the queries print axioms within the allowed set:
- axioms `propext, Classical.choice, Quot.sound`: 6 theorems
- axioms `none`: 2 theorems

**Finding on the unchanged file.** `SquaresStep.lean` declares 12 theorems and queries 8. The repo's own audit (`check_proofs.py`) requires one `#print axioms` per theorem, so the unchanged file builds but fails the audit policy. First audit attempt, verbatim (`logs/D5_D12_D16_full_package_audit.log`; the 38 modules before it compiled):

```
$ nice -n 10 python3 check_proofs.py --lean lean   (cwd = leanProofs/universal_copy, modules: 42)
returncode 1  wall_seconds 278
--- stdout+stderr ---
Traceback (most recent call last):
  File "/home/claude/agents/leanProofs/universal_copy/check_proofs.py", line 139, in <module>
    main()
    ~~~~^^
  File "/home/claude/agents/leanProofs/universal_copy/check_proofs.py", line 90, in main
    raise RuntimeError("Every theorem needs one axiom query in " + source.name)
RuntimeError: Every theorem needs one axiom query in SquaresStep.lean

```

The four theorems without a query are `squares22_reading`, `squares22_printed_step`, `squares22_printed_first`, `squares30_reading` (each proved by `decide`). Fix, in my copy and inside `add_to_repo.patch` only (see `SquaresStep_axiom_queries.diff`): four added `#print axioms` lines. The deliverable `formal_universal/SquaresStep.lean` stays unchanged.

## 4. D16: the shell of 36 on lane 37, by exhaustion

File `formal_universal/ShellExhaustion.lean` (namespace `KElimination.ShellExhaustion`, no imports). Plain words: going up by 36 in the exponent changes no reading on lane 37. Header of the file, "What the proof uses", verbatim:

```
## What the proof uses

* `decide` over the residues of the lane: the full table of 37 residues × 36 exponents
  (1332 cells) for lane 37, and the same finite check for the other lanes named;
* one induction on `r ≥ 1`, whose step multiplies both sides by `d` (reduction modulo `l`
  respects products, `Nat.mul_mod`);
* nothing else. No Fermat's little theorem (no order of a unit group, no `d^(p-1) = 1`, no
  `pow_mod_prime`), no prime-ness of 37 as a hypothesis, no Garner, no mixed radix, no
  `native_decide`, no floating point. The base case `d^37 = d` on lane 37 is checked residue by
  residue, not derived from a theorem about primes.

Every value is an exact natural number or integer; the only reduction is `% 37`.
```

Main statements, verbatim from the file:

```lean
theorem lane37_shell (d r : Nat) (hr : 1 ≤ r) : d ^ (r + 36) % 37 = d ^ r % 37

theorem lane37_shell_int (d : Int) (r : Nat) (hr : 1 ≤ r) : d ^ (r + 36) % 37 = d ^ r % 37

theorem lane37_shell_fails_at_zero : ¬ ((0 : Nat) ^ (0 + 36) % 37 = (0 : Nat) ^ 0 % 37)

theorem lane37_zero_exponent_iff :
    ∀ d : Fin 37, d.val ^ (0 + 36) % 37 = d.val ^ 0 % 37 ↔ d.val ≠ 0

theorem lane37_no_shorter_shell :
    ∀ m : Fin 36, 0 < m.val → 2 ^ (1 + m.val) % 37 ≠ 2 ^ 1 % 37
```

The file also proves, as extras (Claude's choice, see section 8): `sigma_shell_lane37` (`sigma (r+36) n` and `sigma r n` read alike on lane 37, where `sigma r n` is the sum of d^r over the divisors d of n, Phi(0, r)(n) of report 6.13), `shell36_lane_iff` (for the primes 2 to 37 the row-1 check holds exactly when (l - 1) divides 36), `shell36_complete_lanes` (lanes 2, 3, 5, 7, 13, 19, 37: all residues, all 36 exponents) and `shell36_incomplete_lanes` (lanes 11, 17, 23, 29, 31: residue 2 is a witness for each of the 36 exponents).

Command: `nice -n 10 lake build ShellExhaustion LaneLock` (both new modules in one call; the log is split per module). Exact output for `ShellExhaustion`, verbatim (`logs/D16_build_ShellExhaustion.log`):

```
$ nice -n 10 lake build ShellExhaustion LaneLock   (cwd = copy of formal/universal; toolchain leanprover/lean4:v4.27.0-rc1)
returncode: 0
wall_seconds: 19
ℹ [12/13] Built ShellExhaustion (13s)
info: ShellExhaustion.lean:162:0: 'KElimination.ShellExhaustion.shell_succ_of_base' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:163:0: 'KElimination.ShellExhaustion.shell_of_base' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:164:0: 'KElimination.ShellExhaustion.lane37_table' does not depend on any axioms
info: ShellExhaustion.lean:165:0: 'KElimination.ShellExhaustion.lane37_base' does not depend on any axioms
info: ShellExhaustion.lean:166:0: 'KElimination.ShellExhaustion.lane37_shell' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:167:0: 'KElimination.ShellExhaustion.int_pow_emod_37' depends on axioms: [propext]
info: ShellExhaustion.lean:168:0: 'KElimination.ShellExhaustion.int_pow_read_37' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:169:0: 'KElimination.ShellExhaustion.lane37_shell_int' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:170:0: 'KElimination.ShellExhaustion.lane37_shell_fails_at_zero' does not depend on any axioms
info: ShellExhaustion.lean:171:0: 'KElimination.ShellExhaustion.lane37_zero_exponent_iff' does not depend on any axioms
info: ShellExhaustion.lean:172:0: 'KElimination.ShellExhaustion.lane37_no_shorter_shell' does not depend on any axioms
info: ShellExhaustion.lean:173:0: 'KElimination.ShellExhaustion.sum_read_congr' depends on axioms: [propext]
info: ShellExhaustion.lean:174:0: 'KElimination.ShellExhaustion.sigma_shell_lane37' depends on axioms: [propext, Quot.sound]
info: ShellExhaustion.lean:175:0: 'KElimination.ShellExhaustion.shell36_lane_iff' depends on axioms: [propext]
info: ShellExhaustion.lean:176:0: 'KElimination.ShellExhaustion.shell36_incomplete_lanes' does not depend on any axioms
info: ShellExhaustion.lean:177:0: 'KElimination.ShellExhaustion.shell36_complete_lanes' does not depend on any axioms
```

Axioms of the 16 declarations:
- axioms `none`: 7 theorems
- axioms `propext, Quot.sound`: 6 theorems
- axioms `propext`: 3 theorems

`sorry`: 0 mentions in the full output (`logs/D16_D5_lake_build_full_output.log`). `error`/`warning`: 0.

## 5. D5: the lock and the split

File `formal_universal/LaneLock.lean` (namespace `KElimination.LaneLock`; imports `FifthOrderSeries` and `Stirling`). It uses the repo's own operators: `MockTheta.shift` and `MockTheta.mulBinomial` over `Series Int`, `FifthOrderSeries.mulProduct`, and `Stirling.C` with `Stirling.C_absorb`.

**The lock (6.1), in plain words.** Let s be a sum of signed monomials eps*x^e that lives on squares for a key alpha*e + beta (every monomial with eps != 0 has alpha*e + beta a perfect square). Let l be a prime and d an address whose key alpha*d + beta is a non-residue of l. Then the coefficient of x^d in s^(l+1) is a multiple of l. The route of the proof: s^(l+1) = s * s^l, and on lane l the power s^l is the sum of eps^l * x^(l*e) (the power map); a monomial of s times a monomial of that dilation lands only on addresses e + l*k, whose key (alpha*e + beta) + l*(alpha*k) is a square on lane l; at a non-residue address nothing lands.

**The split (6.2), in plain words.** For a prime l and k >= l, the coefficient at any address of P^k and of P^(k-l) * P_l read alike on lane l, where P is the Euler product of N factors (1 - x^n) and P_l is the same product with each x^n replaced by x^(l*n), i.e. f(x^l). For tau: k = 24, every odd prime l <= 24, every N, every address. (tau(n) is the coefficient of x^n in x*f^24, address n - 1 of f^24; the factor x moves every address by one.)

Main statements, verbatim from the file:

```lean
theorem power_map (l : Nat) (hl : IsPrime l) : ∀ (T : List (Int × Nat)) (g : Seq) (d : Nat),
    (l : Int) ∣ iter (Op T) l g d - Op (dil l T) g d

theorem lock_of_terms (l : Nat) (hl : IsPrime l) (α β : Nat) (T : List (Int × Nat))
    (hsq : ∀ t ∈ T, t.1 ≠ 0 → ∃ a, α * t.2 + β = a * a) (d : Nat)
    (hnr : NonResidue l (α * d + β)) :
    (l : Int) ∣ iter (Op T) (l + 1) one d

theorem lock_phi (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l d) :
    (l : Int) ∣ iter (Op (phiTerms N)) (l + 1) one d

theorem lock_psi (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l (8 * d + 1)) :
    (l : Int) ∣ iter (Op (psiTerms N)) (l + 1) one d

theorem lock_pent (l : Nat) (hl : IsPrime l) (N d : Nat) (hnr : NonResidue l (24 * d + 1)) :
    (l : Int) ∣ iter (Op (pentTerms N)) (l + 1) one d

theorem euler_split (l : Nat) (hl : IsPrime l) (c N k : Nat) (hk : l ≤ k) (g : Seq) (d : Nat) :
    (l : Int) ∣ iter (mulProduct c c N (-1)) k g d -
      iter (mulProduct c c N (-1)) (k - l) (mulProduct (l * c) (l * c) N ((-1) ^ l) g) d

theorem tau_split (l : Nat) (hl : IsPrime l) (hodd : l % 2 = 1) (hle : l ≤ 24) (N d : Nat) :
    (l : Int) ∣ iter (mulProduct 1 1 N (-1)) 24 one d -
      iter (mulProduct 1 1 N (-1)) (24 - l) (mulProduct l l N (-1) one) d
```

What the proofs use: the binomial expansion of (A + B)^n for two commuting additive operators (`binomial_iter`), `l` divides `C(l,k)` for 0 < k < l from `Stirling.C_absorb` and Euclid's lemma for the prime l (`choose_prime_dvd`), the monomial calculus `mono_mono`, and induction. Not used: Fermat's little theorem (the coefficient eps^l is kept as eps^l; nothing reduces it to eps), any sign condition on eps, Garner, mixed radix, floating point, `native_decide`. The oddness of l is needed only to write (-1)^l as -1 in `euler_split_odd`; `euler_split` holds for every prime l with sign (-1)^l.

**Truncation.** Every statement holds for every truncation N of the series, and the N = d truncation already contains every monomial that can reach address d (an exponent of phi, psi or the pentagonal series is at least its index). That the coefficient of the infinite series equals the coefficient of the N = d truncation is the definition of a formal power series; it is not a separate Lean theorem here.

**Smoke theorems** (`smoke_phi4_at_1` to `_4`): `decide` gives the coefficients 8, 24, 32, 24 of phi^4 at addresses 1 to 4 (Jacobi's r_4), a check that the operator model is the series.

Command: same `lake build` call as section 4. Exact output for `LaneLock`, verbatim (`logs/D5_build_LaneLock.log`):

```
$ nice -n 10 lake build ShellExhaustion LaneLock   (cwd = copy of formal/universal; toolchain leanprover/lean4:v4.27.0-rc1)
returncode: 0
wall_seconds: 19
ℹ [13/13] Built LaneLock (19s)
info: LaneLock.lean:820:0: 'KElimination.LaneLock.isum_congr' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:821:0: 'KElimination.LaneLock.isum_add' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:822:0: 'KElimination.LaneLock.isum_shift' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:823:0: 'KElimination.LaneLock.isum_dvd' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:824:0: 'KElimination.LaneLock.choose_self' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:825:0: 'KElimination.LaneLock.choose_prime_dvd' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:826:0: 'KElimination.LaneLock.iter_add' does not depend on any axioms
info: LaneLock.lean:827:0: 'KElimination.LaneLock.IsLin.sum' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:828:0: 'KElimination.LaneLock.comm_iter' depends on axioms: [Quot.sound]
info: LaneLock.lean:829:0: 'KElimination.LaneLock.binomial_iter' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:830:0: 'KElimination.LaneLock.frobenius_pair' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:831:0: 'KElimination.LaneLock.shift_int' depends on axioms: [propext]
info: LaneLock.lean:832:0: 'KElimination.LaneLock.mulBinomial_int' depends on axioms: [propext]
info: LaneLock.lean:833:0: 'KElimination.LaneLock.Op_cons' depends on axioms: [propext]
info: LaneLock.lean:834:0: 'KElimination.LaneLock.Op_nil' depends on axioms: [propext]
info: LaneLock.lean:835:0: 'KElimination.LaneLock.one_eq_oneSeries' depends on axioms: [propext]
info: LaneLock.lean:836:0: 'KElimination.LaneLock.mono_mono' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:837:0: 'KElimination.LaneLock.mono_isLin' depends on axioms: [propext]
info: LaneLock.lean:838:0: 'KElimination.LaneLock.IsLin.add_op' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:839:0: 'KElimination.LaneLock.Op_isLin' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:840:0: 'KElimination.LaneLock.Op_zero' depends on axioms: [propext]
info: LaneLock.lean:841:0: 'KElimination.LaneLock.mono_comm_Op' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:842:0: 'KElimination.LaneLock.Op_comm' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:843:0: 'KElimination.LaneLock.iter_mono' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:844:0: 'KElimination.LaneLock.Cong_mono' depends on axioms: [propext]
info: LaneLock.lean:845:0: 'KElimination.LaneLock.Cong_Op' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:846:0: 'KElimination.LaneLock.Cong_iter' does not depend on any axioms
info: LaneLock.lean:847:0: 'KElimination.LaneLock.power_map' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:848:0: 'KElimination.LaneLock.mono_mono_one_zero' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:849:0: 'KElimination.LaneLock.mono_Op_one_zero' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:850:0: 'KElimination.LaneLock.Op_Op_one_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:851:0: 'KElimination.LaneLock.lock_of_terms' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:852:0: 'KElimination.LaneLock.tri_key' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:853:0: 'KElimination.LaneLock.penA_key' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:854:0: 'KElimination.LaneLock.penB_key' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:855:0: 'KElimination.LaneLock.lock_phi' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:856:0: 'KElimination.LaneLock.lock_psi' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:857:0: 'KElimination.LaneLock.lock_pent' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:858:0: 'KElimination.LaneLock.smoke_phi4_at_1' depends on axioms: [propext]
info: LaneLock.lean:859:0: 'KElimination.LaneLock.smoke_phi4_at_2' depends on axioms: [propext]
info: LaneLock.lean:860:0: 'KElimination.LaneLock.smoke_phi4_at_3' depends on axioms: [propext]
info: LaneLock.lean:861:0: 'KElimination.LaneLock.smoke_phi4_at_4' depends on axioms: [propext]
info: LaneLock.lean:862:0: 'KElimination.LaneLock.mulBinomial_eq_Op' depends on axioms: [propext]
info: LaneLock.lean:863:0: 'KElimination.LaneLock.mulBinomial_comm' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:864:0: 'KElimination.LaneLock.mulBinomial_mulProduct_comm' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:865:0: 'KElimination.LaneLock.Cong_mulBinomial' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:866:0: 'KElimination.LaneLock.Cong_mulProduct' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:867:0: 'KElimination.LaneLock.iter_comp' depends on axioms: [Quot.sound]
info: LaneLock.lean:868:0: 'KElimination.LaneLock.mulBinomial_power' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:869:0: 'KElimination.LaneLock.iter_id_prod' depends on axioms: [propext]
info: LaneLock.lean:870:0: 'KElimination.LaneLock.mulProduct_power' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:871:0: 'KElimination.LaneLock.euler_split' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:872:0: 'KElimination.LaneLock.neg_one_pow_odd' depends on axioms: [propext, Quot.sound]
info: LaneLock.lean:873:0: 'KElimination.LaneLock.euler_split_odd' depends on axioms: [propext, Classical.choice, Quot.sound]
info: LaneLock.lean:874:0: 'KElimination.LaneLock.tau_split' depends on axioms: [propext, Classical.choice, Quot.sound]
Build completed successfully (13 jobs).
```

Axioms of the 55 declarations:
- axioms `propext, Quot.sound`: 20 theorems
- axioms `propext, Classical.choice, Quot.sound`: 17 theorems
- axioms `propext`: 14 theorems
- axioms `none`: 2 theorems
- axioms `Quot.sound`: 2 theorems

`sorry`: 0 mentions. `error`/`warning`: 0. Policy check of the repo's script on the three new files (theorems, axiom queries, unique queries): SquaresStep 12/12/12, ShellExhaustion 16/16/16, LaneLock 55/55/55.

## 6. Package audit and patch

`python3 check_proofs.py --lean lean` over all 42 files, fresh temporary build, in the patched copy (`logs/package_audit_check_proofs.log`, receipt `logs/package_audit_verification.json`). Excerpt, verbatim:

```
returncode 0  wall_seconds 238
--- stdout+stderr ---
{
  "status": "PASS",
  "toolchain": "leanprover/lean4:v4.27.0-rc1",
  "lean_version": "Lean (version 4.27.0-rc1, x86_64-unknown-linux-gnu, commit 2fcce7258eeb6e324366bc25f9058293b04b7547, Release)",
  "fresh_temporary_build": true,
  "project_olean_reused": false,
  "imports": "Pinned Lean bundled Std; no Mathlib dependency",
  "theorem_declarations": 581,
    [... 37 module counts, ExactObservation ... PrimeObservableInvisibility, see logs/package_audit_check_proofs.log ...]
    "PrimeObservableTie": 2,
    "SquaresStep": 12,
    "ShellExhaustion": 16,
    "LaneLock": 55,
    "UniversalKElimination": 0
  },
  "axiom_free_declarations": 64,
  "allowed_foundational_axioms": [
    "Classical.choice",
    "Quot.sound",
    "propext"
  ]
}
```

581 = 498 (the README total before) + 12 + 16 + 55.

`add_to_repo.patch` (made with `diff -u` against the repo files; the repo is untouched) changes `lakefile.toml` (roots), `UniversalKElimination.lean` (three imports), `check_proofs.py` (MODULES) and `README.md` (three rows, total 581, the date line), and adds `SquaresStep.lean` (with the four added queries), `ShellExhaustion.lean`, `LaneLock.lean`. Apply from the repo root: `patch -p1 < add_to_repo.patch`. Test, verbatim (`logs/patch_apply_and_full_lake_build.log`), on a fresh copy of the repo tree:

```
$ patch -p1 --dry-run -i add_to_repo.patch   (cwd = fresh copy of the repo tree, .lake not copied)
returncode 0
checking file formal/universal/lakefile.toml
checking file formal/universal/UniversalKElimination.lean
checking file formal/universal/check_proofs.py
checking file formal/universal/README.md
checking file formal/universal/SquaresStep.lean
checking file formal/universal/ShellExhaustion.lean
checking file formal/universal/LaneLock.lean

$ patch -p1 -i add_to_repo.patch
returncode 0
patching file formal/universal/lakefile.toml
patching file formal/universal/UniversalKElimination.lean
patching file formal/universal/check_proofs.py
patching file formal/universal/README.md
patching file formal/universal/SquaresStep.lean
patching file formal/universal/ShellExhaustion.lean
patching file formal/universal/LaneLock.lean

patched tree == audited copy, per file (sha256): {'lakefile.toml': True, 'UniversalKElimination.lean': True, 'check_proofs.py': True, 'README.md': True, 'SquaresStep.lean': True, 'ShellExhaustion.lean': True, 'LaneLock.lean': True}
$ nice -n 10 lake build   (cwd = patched fresh copy, no prior .lake)
returncode 0
wall_seconds 186

[... lake build output, 45 jobs; first and last lines ...]
Build completed successfully (45 jobs).
```

## 7. Friction-table scan, test nodes, what is not proved

Scan of the friction table of section 7 of the report: the rows that are Lean statements are D5, D12 and D16. The other rows (D1 to D4, D6 to D11, D13 to D15) are computations, extractions, print checks or patches, so no further Lean statement was left unwritten. Sections 6.4 and 6.5 are computations and were not attempted.

| node | claim | test | pass | fail | status |
|---|---|---|---|---|---|
| D12 | `SquaresStep.lean` builds unchanged; queries within the allowed axioms | `rm -rf .lake; lake build SquaresStep` | returncode 0, no error/warning/sorry, 8 query lines within `propext`, `Classical.choice`, `Quot.sound` | any error, warning, `sorryAx` or other axiom | PASS |
| D12b | the unchanged file satisfies the repo's audit policy (one query per theorem) | policy lines of `check_proofs.py` | 12 theorems = 12 queries | counts differ | FAIL as shipped (12 vs 8); PASS with the 4 added lines |
| D16 | d^(r+36) = d^r on lane 37 for every d and r >= 1, by `decide` | `lake build ShellExhaustion` | returncode 0, no sorry, axioms within the allowed set | error, sorry | PASS |
| D16b | the statement needs r >= 1 | `lane37_shell_fails_at_zero`, `lane37_zero_exponent_iff` | holds for the 36 nonzero residues, fails at d = 0 | holds at d = 0 | PASS |
| D5a | lock for sums of signed monomials, instances phi, psi, pentagonal series | `lake build LaneLock` | returncode 0, no sorry | error, sorry | PASS |
| D5b | split of the Euler product at every N, tau k = 24 | `lake build LaneLock` | same | same | PASS |
| D5c | the encoding `pentTerms N` is the pentagonal series (signs, exponents) | evaluation of `Op (pentTerms N) one d` against `mulProduct 1 1 N (-1) one d`, N = 16, d = 0 to 16 (`checks/PentEncodingCheck.lean`) | all 17 coefficients equal | any differs | PASS by evaluation (Lean interpreter), not a proof |
| D5d | the Euler product equals the pentagonal series at every N and d <= N, so `lock_pent` gives the lock for f itself | a proof in this package | a theorem | none | NOT PROVEN here: BLOCKED |
| audit | whole package audit | `check_proofs.py --lean lean` | status PASS, axioms within the allowed set | any failure | PASS |
| patch | patch applies and builds | `patch -p1`, `lake build` | return codes 0, 45 jobs | failure | PASS |

Output of D5c, verbatim (`logs/pent_encoding_eval_check.log`):

```
$ nice -n 10 lake env lean PentEncodingCheck.lean   (cwd = copy of formal/universal; imports the built LaneLock)
returncode: 0
wall_seconds: 2
[(1, 1),
 (-1, -1),
 (-1, -1),
 (0, 0),
 (0, 0),
 (1, 1),
 (0, 0),
 (1, 1),
 (0, 0),
 (0, 0),
 (0, 0),
 (0, 0),
 (-1, -1),
 (0, 0),
 (0, 0),
 (-1, -1),
 (0, 0)]
true
true
```

**BLOCKED: the product-form lock for f.** Report 6.1 states the lock for tau on lane 23 through f = prod (1 - x^n). Here the lock is proved for the pentagonal series (`lock_pent`), the sum side of Euler's pentagonal number theorem, and the split is proved for the product. The identification of the product with the series is Euler's theorem; it is not in `formal/universal`. The repo's Mathlib adapter `adapters/MockThetaAnalytic/ShadowPentagonal.lean` proves the support modulo two (`euler_pentagonal_mod_two`), which does not give the integer support the lock needs, and `evidence/current/cram-research-cycle/c01-c02-p01/PentagonalBridge.lean` sits on the same adapter; I did not check whether either closes the signed integer theorem. What unblocks: a core-Lean proof of `mulProduct 1 1 N (-1) one d = Op (pentTerms N) one d` for d <= N (the signed Franklin involution), or an explicit decision to import the Mathlib adapter; then `lock_pent` and a short congruence step give the lock for f.

Also not written: the lock for an arbitrary infinite series given by its coefficient function (the statement here is for sums of monomials at every N); and the l*l power map f^25 = f(x^25) on lane 5 as a corollary (apply `mulProduct_power` twice).

## 8. Claude's choices, each with its undo

1. Series as finite sums of signed monomials (term lists, parameter N). Undo: ask for the convolution form for an arbitrary series; it needs a locality lemma and a bridge to `Op`.
2. `IsPrime` is defined again inside `LaneLock.lean`, with the same divisor definition as `HM02Coefficients.IsPrime`, to avoid that file's import chain. Undo: import it.
3. The statements use the repo's `shift`, `mulBinomial`, `mulProduct` over `Series Int`. Undo: none needed; it is the repo style.
4. D16 uses `Fin 37` and bounded natural quantifiers; `ZMod 37` is not in core. Undo: not possible without Mathlib.
5. Extras in `ShellExhaustion.lean`: `sigma_shell_lane37`, `shell36_*` (they are the last theorems of the file). Undo: delete them and their `#print axioms` lines.
6. Four `#print axioms` lines added to `SquaresStep.lean` inside `add_to_repo.patch` only. Undo: drop the SquaresStep part of the patch and the name `SquaresStep` from MODULES.
7. README rows, total and date line changed in the patch. Undo: drop the README hunk.
8. Smoke theorems `smoke_phi4_at_*` in `LaneLock.lean`. Undo: delete them and their queries.
9. The series 1 is named `one` (`one_eq_oneSeries : one = oneSeries`).

## 9. Rule points noticed

- The brief says SquaresStep stays unchanged; the repo's audit needs one query per theorem. Resolved as in section 3; the deliverable is unchanged and the four lines live in the patch.
- The brief says "ZMod 37 or Fin 37"; only `Fin 37` exists in core.
- The lock's proof uses `l` divides `C(l,k)`, the binomial route of his power map, not Fermat's little theorem. If he counts that step as inside the Fermat circle, the lock needs another route.
