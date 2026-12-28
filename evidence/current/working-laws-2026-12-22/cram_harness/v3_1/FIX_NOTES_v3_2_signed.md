# Fix notes: cram_contract_v3_2_signed.py (2026-12-25)

A copy of `cram_contract_v3_2.py` with two fixes, both off by one. `cram_contract_v3_2.py` itself is unchanged.
Found while running Ramanujan's mock theta functions through CRAM Operating Skill v2.

## 1. Signed and large sources

Before: `admit()` refuses an honest source X = -1 ("gate 4 (T09): extension lane 17 fault detected ... also fired: T03f"),
and refuses every X past M x A_ADJ when no tower is set. T09 and T03f compare the extension lanes, sisters and carried rails
with the window representative in [0, W), which is not X mod p when X is signed. Ramanujan's coefficients are signed, so they
can't be loaded.

After: `Config(signed=True)` reads every source through the centered representative in [-W/2, W/2), W = M x A_ADJ or the top
tower rung; `boundary_X()` returns that representative. Pick tower_rungs from |X| so that 2|X| < W. With the default
`signed=False` every gate runs as v3.2.

## 2. Static gate

Before: it admits `1/2`, `def garner()`, `lib.garner()`, `X += step` and `self.K = 0`.
After: true division is rejected (A1); the banned names are caught as def, class, attribute and import names; `X += step`
and stored K, epoch, rollover or winding attributes are rejected. Floor division `//` stays admitted. `pow(a, 9, 11)` is still
admitted: a literal exponent can't be told from an ordinary power without knowing the modulus.

## 3. Review fixes (pull request 20, Codex review of 9a0500a)

- Aliased imports: `from helper import garner as g` was admitted, because only the alias was checked. Now both the imported
  name and its alias are checked.
- Tower rungs: `Config.R` counts every tower rung, so `readable(a_t)` was true, but `transduce` never used the tower
  readings and refused that same target. This is in v3.2 as well. Now `K_overlap` and `transduce` read the tower rungs
  like any coprime rail.
- Signed `boundary_X()` now runs `admit()` first, so a state changed after ingest is refused instead of materialized.

## 4. Step lift and generators (2026-12-28)

Both were off by one: a piece missing inside a correct kernel. v3.2 and v3.3 have the same two gaps.

- Steps past the top rung: `step_add` kept the rungs it was given, so a step from the top of a rung was refused
  ("gate 4 (T09)"). AGENTS.md says the star pair lifts itself before X can pass it. Now `step_add` lifts to the next rung
  (P, P + 1) first, as many times as the step needs, and then moves every tray by the same map.
- Generators: Config read its moduli once to check them and again to store them, so sisters, carried rails and lanes given
  as generators were dropped. Now they are stored first and then checked.

`cram_contract_v3_3.py` is unchanged, because `preflight.py` and `d8_run/d8_conformant.py` pin its hash. The same two fixes
on v3.3 are in `cram_contract_v3_4.py`, built from it by `make_v3_4.py`. In v3.3 the step was refused in both modes, signed
and unsigned: at W, and signed also below -W. The recorded order 5 and 7 run keeps its own kernel copy, unchanged.

When no sister can tell the sign on the rung reached, `transduce` stays exact and v3.4's `boundary_X` refuses and asks for a
sister, as v3.3's does.

## What else changed

Nothing. The diff against v3.2 is the header note, the `signed` flag and the stored moduli in Config, `_window_rep()`,
`_lifted()` and the lift in `step_add`, the signed branch in
`violations()` and `boundary_X()`, the static gate additions, and the tower rungs in `K_overlap` and `transduce`. Check 1 below shows the gates fire identically with
`signed=False`. The kernel's own self-test passes unchanged (2,062/2,062 T03f, 345/345 healer).

## Checks (`python3 check_v3_2_signed.py`)

```
1. signed=False fires the same gates as v3.2: 2016/2016
2a. v3.2 ingest of X = -1: refused: gate 4 (T09): extension lane 17 fault detected (expected 3, got 16) [also fired: T03f]
2b. signed=True admits and reads exactly (boundary_X, mod 2, 4, 17, 34, 68, 60061): 3337/3337
2c. signed=True still refuses a mutated carried rail: ['T03f']
3. 'x = 1.5'                        v3.2 rejected  patched rejected
3. 'y = pow(a, p - 2, p)'           v3.2 rejected  patched rejected
3. 'x = 1 / 2'                      v3.2 admitted  patched rejected
3. 'def garner(r):\n    return r'   v3.2 admitted  patched rejected
3. 'y = lib.garner(r)'              v3.2 admitted  patched rejected
3. 'X += step'                      v3.2 admitted  patched rejected
3. 'self.K = 0'                     v3.2 admitted  patched rejected
3. 'x = 7 // 2'                     v3.2 admitted  patched admitted
3. patched gate passes v3.2, the patched kernel and this check file
4a. 'from helper import garner as g'   patched rejected
4a. 'import mixed_radix as mr'         patched rejected
4b. tower rung 901830931 is readable in Config.R; v3.2 refuses it; patched transduce == X mod a2: 1145/1145
4c. signed boundary_X on a state changed after ingest: refused (gate 4 (T09))
```

## Checks (`python3 -B check_step_lift.py`)

```
cram_contract_v3_2_signed.py
  1. steps past the top rung, both ends, near and far, exact on every tray: 32/32
  2. 400 steps forward and back, exact after each: 400/400; back at the start: True; rungs held: 3
  3. steps that stay on the rung equal cram_contract_v3_2, ledger included: 1008/1008
  4a. a changed carried rail at the top rung: refused (gate 4 (T03f))
  4b. unsigned source stepped below 0: refused (gate 4 (T09))
  5. generator moduli kept: True
  6. transduce(901830931) == X mod 901830931: 1145/1145
  7. static gate passes on the kernel, this file and make_v3_4.py
cram_contract_v3_4.py
  1. steps past the top rung, both ends, near and far, exact on every tray: 32/32
  2. 400 steps forward and back, exact after each: 400/400; back at the start: True; rungs held: 3
  3. steps that stay on the rung equal cram_contract_v3_3, ledger included: 3024/3024
  4a. a changed carried rail at the top rung: refused (gate 4 (T03f))
  4b. unsigned source stepped below 0: refused (gate 4 (T09))
  5. generator moduli kept: True
  6. transduce(901830931) == X mod 901830931: 1145/1145
  7. static gate passes on the kernel, this file and make_v3_4.py
cram_contract_v3_3, the same step from the top of rung 0, signed: refused (gate 4 (T09))
v3_4 where no sister tells the sign on the rung reached (p = 901830931)
  none tells it on rung 0: transduction exact: True; boundary_X refused (gate 5: sign not resolvable, ev)
  only 901830931 tells it, and it stops telling after the lift: transduction exact: True; boundary_X refused (gate 5: sign not resolvable, ev)
```
