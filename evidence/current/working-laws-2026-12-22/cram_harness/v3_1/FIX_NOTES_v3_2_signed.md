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

## What else changed

Nothing. The diff against v3.2 is the header note, the `signed` flag in Config, `_window_rep()`, the signed branch in
`violations()` and `boundary_X()`, and the static gate additions. Check 1 below shows the gates fire identically with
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
```
