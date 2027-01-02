# Laws collection of 2026-12-30 (work in progress: checkpointed)

This folder is the work product of one run whose task was: collect every law in the repository (and in the documents the owner attached),
connect each one to the Safe Basis S6 = {2,3,5,7,11,13} (M = 30,030) and to the prime family, and test the items.
The repository itself (read only for the run) is at commit `4f1ea6198712233ea602472cf4925887bbb9adc7`; nothing outside this folder was changed.

**Status: in progress.** `STATE.json` (rewritten at every checkpoint) says how far each part got. When the run completes this file is replaced by the
final `REPORT.md` (results first, per-lane and per-family connection maps, per-criterion test results, frictions, testing DAGs, reproduction commands).
If the run was interrupted, `RESUME.md` says how to continue it exactly.

| folder | what it holds |
|---|---|
| `collect/` | the raw collection: one `<shard>.records.jsonl` (one verbatim-anchored record per law, theorem, rule, gate, control, result, decision, retraction ...), one `<shard>.ledger.jsonl` (one line per assigned file: how it was covered), and `<shard>.lean_notes.jsonl` per shard of 64 |
| `tests/` | one folder per test: `prereg.md` (written and hashed before the run), `run.py`, `out.txt` (exact output), `run_meta.json`, `result.json` (per-criterion PASS / FAIL / BLOCKED / NOT_RUN with the exact numbers); `tests/replay/` holds the replay of the repository's own checkers (R01 to R26) with their receipts; `tests/PREREG_LOG.tsv` lists every preregistration hash |
| `connections/` | typed edges from register items to lanes and to prime-family attributes, each with its basis (STATED, COMPUTED, MENTIONED, HYPOTHESIS) |
| `workbench/` | the tooling and the binding specs (`SPEC.md`, `TESTSPEC.md`, `T2SPEC.md`), the briefs, the shard lists, the workflow scripts, and `restore.py` |
| `STATE.json`, `SKIPPED_FILES.tsv` | progress counters at the last checkpoint; files that were not copied (binary or very large) |

Conventions the run followed (the owner's): exact integers only (no floats, no Garner / mixed radix, no Fermat inverses); the Safe Basis is closed and
is never reopened; K is derived, never carried; a result that fails at one lane, prime, family or window is reported for that criterion and is never read
as a refutation of the law or the program; every hedge becomes a testing DAG node; statuses are copied from the source and never strengthened.

Not copied here (the repository is public): the full text of the owner's uploaded documents, and personal values of any individual. Records quote
law statements (at most 1,500 characters each) from those documents with their location.

## Parallel readings preserved on 2027-01-01

[PR 42 and its independent registration log](parallel-runs/pr-42/README.md) include the N5b reconstruction and alternative N5, N7, N8, N9a, N9b, P1 and P2 measurements. Keep the run name with each criterion ID. The original checkpoint indices describe their own run only.

## Observables and research continuity, 1 January 2027

The [current register](observability-2027-01-01/REGISTER.md) collects the original criteria, parallel versions, branch findings, exact models and open questions. [Reproduction and scope](observability-2027-01-01/README.md) link all session studies and recorded tests.

## Dresden–CRAM three-cycle session (2026-12-31)

[Independent session law and observation register](parallel-runs/dresden-cram-session-2026-12-31/README.md) adds the complete three-cycle evidence, with 46 scoped entries, controls, overlaps with the branch-continuity register, and open tests. No checkpoint index or prior record is overwritten.
