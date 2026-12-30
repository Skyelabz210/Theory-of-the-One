# PREREG LEAN-0 (written before the build is run)

Date (UTC): 2026-12-30. Scope: formal/universal at commit 4f1ea6198712233ea602472cf4925887bbb9adc7, copied unchanged
into a scratch directory; toolchain leanprover/lean4:v4.27.0-rc1 as pinned by formal/universal/lean-toolchain,
obtained as the official GitHub release archive (release.lean-lang.org is not reachable from this session).
The lake manifest lists no packages, so the build needs Lean core only.

Predictions (each is a pass/fail node, none is a claim of truth):
- LEAN-0.1  `lake build` in the copy exits 0.
- LEAN-0.2  The build log contains no line matching `error:`.
- LEAN-0.3  `grep -rn "sorry"` over the .lean files of the copy finds no tactic or term `sorry` outside comments.
- LEAN-0.4  Number of `theorem`/`lemma` declarations found by a mechanical scan is recorded, not predicted.
- LEAN-0.5  If any module fails, the failing module names are reported verbatim and the result is FAIL for that module only;
            other modules keep their own result.
Statuses allowed: PASS, FAIL, BLOCKED(reason), NOT_RUN.
