# RESUME: continue the laws collection after a time-out or interruption

Everything needed to continue is in this folder. `STATE.json` says how far each part got at the last checkpoint. The scripts hard-code a scratch
root; `workbench/restore.py` rewrites it, so any directory works.

## 1. The stages and what each needs (a DAG; a stage can start when its inputs are on disk)

| stage | input | script | output | done when |
|---|---|---|---|---|
| COLLECT | the repo at `4f1ea61...`, the uploads | `workbench/wf_collect2.js` (resume-aware; `wf_collect.js` is the first-pass version) | `collect/<shard>.records.jsonl`, `.ledger.jsonl`, `.lean_notes.jsonl` | `python3 -I work/check_shard.py <shard>` prints `errors=0` for all 64 shards |
| TESTS (independent) | `workbench/briefs/<TID>.md` | `workbench/wf_tests2.js` (args.ids = TIDs without `result.json`) | `tests/<TID>/result.json` | `python3 -I work/check_result.py <TID>` prints `OK` |
| REPLAY | the repo's own checkers | `tests/run_replay.py`, `tests/run_replay2.py`; R27 / L1 / R28 are `tests/R27`, `tests/L1`, `tests/R28` | `tests/replay/*.out`, `results.jsonl`, receipts | all rows recorded |
| CONSOLIDATE | all shards | `workbench/consolidate.py` | `register/records.jsonl`, `name_index.json`, `exact_duplicates.json`, `coverage.json`, `lean_register.jsonl` | runs without error; coverage.json lists every assigned file |
| PACKETS | `register/records.jsonl` | `workbench/make_packets.py`, then `workbench/index_tests.py` | `work/t2/packets.json`, `tests/INDEX.md` | files exist |
| CONNECT + TEST | packets | `workbench/wf_connect.js` (args.ids = packet ids from `work/t2/packets.json`) | `connections/<pid>.jsonl`, new `tests/<pid>/...` | `python3 -I work/check_connections.py <pid>` OK for all packets |
| ADVERSARIAL | register, connections, tests | a workflow of independent re-implementations from the statements only, plus a completeness critic (random file recall, Lean declaration coverage by name) | `tests/ADV*/`, a critic report | every disagreement is listed per criterion |
| ASSEMBLE | everything | `workbench/ckpt.py --with-register`, then write `REPORT.md` | this folder, a ready pull request | `REPORT.md` present |

## 2. Restore into a fresh container

1. Check out branch `claude/quirky-meitner-u0xaus` and the repository at `4f1ea6198712233ea602472cf4925887bbb9adc7` for reading (the collection reads only that commit).
2. `python3 -I evidence/current/laws-collection-2026-12-30/workbench/restore.py --scratch /some/new/scratch` copies `workbench/` to `<scratch>/work`,
   `collect/`, `tests/`, `connections/` (and `register/` if present), unpacks `workbench/virtual.tar.zst` to `<scratch>/virtual` (extracts of the repo's own
   archives, pdf and docx files), and rewrites the old scratch path (`/tmp/claude-0/s/331309591101/scratchpad`) inside every text file.
3. Inputs that are NOT pushed (the repository is public): put the owner's uploaded documents back as extracted text in `<scratch>/uploads_txt/` under the
   names and with the sha256 listed in `workbench/inputs_manifest.tsv` (the shard files `U01` to `U06` point at them); extract the census archive to
   `<scratch>/emission_census_zip/` (its file hashes are in `workbench/inputs_emission_census_MANIFEST.sha256`; shard `U07`); install the Lean 4.27.0-rc1 linux
   toolchain from the lean4 GitHub release and a Python venv with mpmath 1.3.0, numpy and python-flint 0.8.0 (tests with `# venv` on the first line of `run.py`);
   make a scratch clone of the repository at the base commit under `<scratch>/replay/repo` (the replay tests run scripts only there, never in the real repo).
   A test or shard whose input is missing reports BLOCKED(...) or fails its anchor check; it does not guess.

## 3. Resume commands (from the scratch root)

- Where did it stop?  `python3 -I work/progress.py` (collection counters) and `cut -f2 tests/PREREG_LOG.tsv` (tests registered); `ls tests/*/result.json`.
- A shard that was interrupted keeps its partial records. `python3 -I work/shard_status.py <shard>` shows DONE / PARTIAL / TODO per file;
  `work/add.py <shard> records|ledger|lean_notes` appends validated lines; `work/check_shard.py <shard>` must report `errors=0`.
- A test that was interrupted keeps its folder. An unregistered `prereg.md` may be rewritten; a registered one never is (make `<TID>b`).
  Rules: `work/TESTSPEC.md`. Briefs: `work/briefs/`. Checker: `python3 -I work/check_result.py <TID>`.
- A usage limit stops every worker at once and loses only what was in flight. Relaunch with the scripts above; finished work is not repeated.
- Checkpoint now: `python3 -I work/ckpt.py --once` (commits and pushes this folder to the branch); `--loop 900` repeats every 15 minutes.

## 4. Owner decisions that are open (nothing was changed without them)

- `AGENTS.md` at the base commit lacks the 28 Dec `mandatory_controls.patch` (first ingest runs the four controls). Test R28 shows the patch applies cleanly to
  the base commit and prints the recorded GREEN result. Applying it to the repository is the owner's decision.
- The uploaded `one_series_log.txt` differs from the repository copy only in its section 8 (a chart-value table that the repository copy holds back). It is
  not copied here.
- Lean files that import Mathlib (the `adapters/` tree and some research-cycle files) cannot be built here: the Mathlib cache host is not reachable.
