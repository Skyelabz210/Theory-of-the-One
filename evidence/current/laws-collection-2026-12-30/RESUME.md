# RESUME: continue the laws collection after a time-out or interruption

Everything needed to continue is in this folder. `STATE.json` says how far each part got at the last checkpoint. The scripts hard-code a scratch
root; `workbench/restore.py` rewrites it, so any directory works.

## 1. The stages and what each needs (a DAG; a stage can start when its inputs are on disk)

| stage | input | script | output | done when |
|---|---|---|---|---|
| COLLECT | the repo at `4f1ea61...`, the uploads | `workbench/wf_collect3.js` (resume-aware, a pool of 5 collectors at a time, args `{ids, pool}`; `python3 -I work/todo_shards.py` prints the ids still to collect, largest remaining work first; `wf_collect2.js` and `wf_collect.js` are the earlier versions) | `collect/<shard>.records.jsonl`, `.ledger.jsonl`, `.lean_notes.jsonl` | `python3 -I work/check_shard.py <shard>` prints `errors=0` for every shard of `work/shards_all.json` (53 shards after the merge of 2026-12-31: 31 unstarted shards were merged into 19 by `work/merge_shards.py` at the owner's request to use fewer agents; `work/shard_merges.json` maps old to new ids, `work/shards_all.before_merge.json` is the table before) |
| TESTS (independent) | `workbench/briefs/<TID>.md` | `workbench/wf_tests2.js` (args.ids = TIDs without `result.json`) | `tests/<TID>/result.json` | `python3 -I work/check_result.py <TID>` prints `OK` |
| REPLAY | the repo's own checkers | `tests/run_replay.py`, `tests/run_replay2.py`; R27 / L1 / R28 are `tests/R27`, `tests/L1`, `tests/R28` | `tests/replay/*.out`, `results.jsonl`, receipts | all rows recorded |
| CONSOLIDATE | all shards | `workbench/consolidate.py` | `register/records.jsonl`, `name_index.json`, `exact_duplicates.json`, `coverage.json`, `lean_register.jsonl` | runs without error; coverage.json lists every assigned file |
| PACKETS | `register/records.jsonl` | `workbench/make_packets.py`, then `workbench/index_tests.py` | `work/t2/packets.json`, `tests/INDEX.md` | files exist |
| CONNECT + TEST | packets | `workbench/wf_connect.js` (args.ids = packet ids from `work/t2/packets.json`) | `connections/<pid>.jsonl`, new `tests/<pid>/...` | `python3 -I work/check_connections.py <pid>` OK for all packets |
| ADVERSARIAL | register, connections, tests | a workflow of independent re-implementations from the statements only, plus a completeness critic (random file recall, Lean declaration coverage by name) | `tests/ADV*/`, a critic report | every disagreement is listed per criterion |
| ASSEMBLE | everything | `workbench/ckpt.py --with-register` (regenerates `REPORT.md` first) | this folder, a ready pull request | `REPORT.md` present and its section 7 says every stage is finished |

## 2. Restore into a fresh container

1. PR #34 (`claude/quirky-meitner-u0xaus`) and PR #35 (`claude/laws-collection-179865925213286`) were merged into `main` on 2026-12-30 (19:09:22Z and 20:09Z), so those parts of this folder are on `main`. PR #37 (`claude/laws-collection-continue`) is another session's continuation of this work (N5, N7, N8, N9a, N9b, P1 to P8 run and written up); it was open when this was written. Later checkpoints go to the branch named in `workbench/ckpt_branch.txt`, which was started from the head of PR #37 and keeps all of its files (where both sessions changed a file, PR #37's version is at the normal path and mine is next to it under a `drafts_workflow_a30da171` folder; see `workbench/reconcile_pr37.py`). Restore from that branch if it is newer than `main`. Read the repository at `4f1ea6198712233ea602472cf4925887bbb9adc7` (the pinned collection reads only that commit). `main` moved on to `657225f` (PR #32: 86 added files and 2 modified); that post-pin delta is planned as shards `delta-*` (read from a second read-only checkout at `<scratch>/delta_repo`) and is not collected yet.
2. `python3 -I evidence/current/laws-collection-2026-12-30/workbench/restore.py --scratch /some/new/scratch` copies `workbench/` to `<scratch>/work`,
   `collect/`, `tests/`, `connections/` (and `register/` if present), unpacks `workbench/virtual.tar.zst` to `<scratch>/virtual` (extracts of the repo's own
   archives, pdf and docx files), and rewrites the old scratch path (`/tmp/claude-0/s/331309591101/scratchpad`) inside every text file.
   If the repository is checked out somewhere other than `/home/user/Theory-of-the-One`, add `--repo <that path>` and the repository path is rewritten too.
   It stops with exit status 1 and an error message if `zstd` is missing or the archive cannot be unpacked (install `zstd` and run it again).
3. Inputs that are NOT pushed (the repository is public). `restore.py` ends by listing which of them are missing. The owner's original uploads were in
   `/root/.claude/uploads/<session id>/` in the first container; if they are gone, ask the owner to attach them again. Then
   `python3 -I work/restore_inputs.py --uploads <that folder>` rebuilds `<scratch>/uploads_txt/` (`pdftotext -layout`; `pandoc -t plain --wrap=none`; files are matched
   by sha256, so their names do not matter) and `<scratch>/emission_census_zip/`, and compares every file with the recorded sha256 (`workbench/inputs_manifest.tsv`,
   `workbench/inputs_emission_census_MANIFEST.sha256`); it prints OK, MISMATCH or MISSING per file. `python3 -I work/restore_inputs.py --check` repeats the comparison.
   `restore.py` also runs `work/make_refs.py`, which recreates `work/refs/SKILL_*.md` (copies of the two plugin skills the engineers read, not pushed) from the
   plugin directory and compares them with `work/refs/refs_manifest.sha256`.
   Also needed: the Lean 4.27.0-rc1 linux toolchain from the lean4 GitHub release and a Python venv with mpmath 1.3.0, numpy and python-flint 0.8.0 (tests with
   `# venv` on the first line of `run.py`);
   make a scratch clone of the repository at the base commit under `<scratch>/replay/repo` (the replay tests run scripts only there, never in the real repo).
   A test or shard whose input is missing reports BLOCKED(...) or fails its anchor check; it does not guess.
4. The CRAM tests load the repository's `AGENTS.md` unchanged. `tests/cram_preflight.py` takes it from `$CRAM_AGENTS_MD` when that is set (a wrong path stops the run),
   else from `<scratch>/replay/repo/AGENTS.md`, else from `/home/user/Theory-of-the-One/AGENTS.md`, and prints its path and sha256 before the four controls run.
   `tests/run_replay2.py` makes its `replay/contract_module.py` copy from the checkout when the copy is absent.

## 3. Resume commands (from the scratch root)

- Where did it stop?  `python3 -I work/progress.py` (collection counters) and `cut -f2 tests/PREREG_LOG.tsv` (tests registered); `ls tests/*/result.json`.
- A shard that was interrupted keeps its partial records. `python3 -I work/shard_status.py <shard>` shows DONE / PARTIAL / TODO per file;
  `work/add.py <shard> records|ledger|lean_notes` appends validated lines; `work/check_shard.py <shard>` must report `errors=0`.
  It also warns when a ledger line's `records` count differs from the number of records that cite the file; once no collector is writing, run
  `work/check_shard.py <shard> --fix-counts` (rewrites only the `records` field) before consolidating.
- A test that was interrupted keeps its folder. An unregistered `prereg.md` may be rewritten; a registered one never is (make `<TID>b`).
  `tests/prereg.py register <TID>` refuses a changed `prereg.md` under an id that is already registered.
  Rules: `work/TESTSPEC.md`. Briefs: `work/briefs/`. Checker: `python3 -I work/check_result.py <TID>` (it rejects float literals in `run.py` unless the script
  declares itself a baseline with the comment line `# BASELINE ONLY` or those words in its docstring).
- `work/wf_connect.js` (not yet launched) is resume-aware: each engineer first runs `check_connections.py` and keeps accepted lines, and a failed first pass still gets the retry stage.
- The replay runner uses 2 worker processes by default (`tests/run_replay.py --workers N` to change it).
- A usage limit stops every worker at once and loses only what was in flight. Relaunch with the scripts above; finished work is not repeated.
- Checkpoint now: `python3 -I work/ckpt.py --once` (commits and pushes this folder to the branch); `--loop 900` repeats every 15 minutes.
- `REPORT.md` is generated, not typed: `python3 -I work/make_report.py` reads the result files, connection files, collection ledgers and the DAG nodes and rewrites it (the checkpointer calls it before every push; a failure keeps the previous file). Only three files are written by hand, under `work/report_src/`: `findings.md` (verified findings, each citing its test), `frictions_carried.md` and `owner_decisions.md`. Its counts equal `tests/INDEX.md`.

## 4. Owner decisions that are open (nothing was changed without them)

- `AGENTS.md` at the base commit lacks the 28 Dec `mandatory_controls.patch` (first ingest runs the four controls). Test R28 shows the patch applies cleanly to
  the base commit and prints the recorded GREEN result. Applying it to the repository is the owner's decision.
- The uploaded `one_series_log.txt` differs from the repository copy only in its section 8 (a chart-value table that the repository copy holds back). It is
  not copied here.
- Lean files that import Mathlib (the `adapters/` tree and some research-cycle files) cannot be built here: the Mathlib cache host is not reachable.

## 5. Changes made after the automated review of the first checkpoint (PR #34, review of commit 2e49cf8)

Seven review comments were each read against the code, confirmed, fixed, and tested in a scratch copy with a case that must fail:

| file | finding | change | test of the change |
|---|---|---|---|
| `tests/cram_preflight.py` | the contract path was fixed to one absolute path | resolved as in section 2 step 4; prints path and sha256 | wrong `$CRAM_AGENTS_MD` exits; no candidate exits; all four controls pass from the resolved file |
| `workbench/restore.py` | a failed unpack was ignored | exit status 1 and an error message; `--repo` option | corrupt archive exit 1; zstd absent exit 1; no old path left in 253 rewritten files |
| `tests/prereg.py` | a changed preregistration could be re-registered under the same id | refused, with the instruction to use `<TID>b` | second register after an edit exits 1; `run` after an edit exits 1; log keeps one row |
| `workbench/check_result.py` | float literals passed the scan | AST scan of `run.py`; `# BASELINE ONLY` marker needed to allow them | `0.1` and `1e9` rejected; a stray word in a comment does not exempt; marker exempts |
| `tests/run_replay.py` | 3 workers, documented budget is 2 | default 2, `--workers N` | see the deviation below |
| `workbench/check_shard.py` | a stale ledger `records` count passed | warning per mismatch; `--fix-counts` | live `foundations-01`: 28 mismatches reported, e.g. `dependent_sister_probe.py` declares 0, 10 cite it; repair in a copy changed only `records` |
| `tests/run_replay2.py` | needed a `replay/contract_module.py` that restore does not create | copies it from the checkout when absent | file read and compile-checked |

Recorded deviation: the first R01-R26 replay ran with 3 worker processes (documented budget: 2). The longest script was R26 at 118,046 ms against a limit of
1,800,000 ms and nothing timed out, so only the recorded milliseconds could differ, not a pass or fail. The recorded results are unchanged.

Found by the author while testing the restore end to end (the reviewer did not raise it): in a fresh container `check_shard.py` crashed with `FileNotFoundError`
on the seven upload-based shards, because the uploads are not pushed. Now `shardlib.text_views` reports a missing input, `validate_record` returns
`input missing: <path>` (so `add.py` still refuses a record it cannot verify), `check_shard.py` prints one error per missing file that names the remedy, and
`work/restore_inputs.py` rebuilds the inputs. Tests: the output of `check_shard.py` for all 64 shards on a frozen copy is identical before and after the change;
with the inputs absent U03 reports one actionable error and a valid record is rejected by `add.py`, then accepted once the input is back; after
`restore_inputs.py --uploads` all 29 input files (10 upload texts, 19 census files) match their recorded sha256, and the seven upload-based shards report the same
counts as the live copy.

## 5. Where the tests stand (2026-12-31)

Finished with `result.json` and `check_result.py` OK: every test in `tests/` that has a `prereg.md` (see `STATE.json`), including N5, N7, N8, N9a, N9b and P1 to P8 from this continuation.
Next, in order: N7b (the +d mutant of N7.3.3m); N9c (T30 and T30b through the contract, DAG node N9b.D9); the DAG nodes marked PENDING in each result.json (for example P3-D4, P5-D3, P6-D2).
Waiting on the owner: the 11 original uploads and the census archive (anchor checks: N7.3.1, P3.6a, P4.6a, P5.6a, P6.6a, P7.6a, P8.6a), the ledger (T01..T49), the definitions listed as BLOCKED in each result.json
(for example the 'forbidden carry ratio' of P6.5a and the 'clustering' measure of P6.1d), and the multi-agent stages (COLLECT, CONSOLIDATE, CONNECT, ADVERSARIAL), which need the owner's go-ahead.
Note: `work/sync_pkg.py` never copies a `prereg.md`; copy new preregs into the package by hand (byte-identical) before syncing.

## 6. The cylinder frame at the 36 | 37 star (owner's message of 2026-12-31)

What: the StarLift cylinder (shell H = 36, anchor A = 37, X = 36K + r, K = r - s mod 37, joint period 1,332 = 36 x 37 = 11^3 + 1) as a second reference frame next to the Safe Basis (30,030). Sources: the owner's white paper and verifier (shard `U08-starlift-cylinder`, collected: 279 records, `check_shard.py` errors=0).
How: `tests/cy_spec.py` (CY0), `tests/cy_spec2.py` ... hold the one source of each preregistration text, its nodes and its DAG; `tests/cy_gen.py <CY>` writes `<CY>/prereg.md` from them. NEVER rerun `cy_gen.py` for an id that is already in `tests/PREREG_LOG.tsv`
(the text is hashed). Order of work for each test: generate prereg, register with `tests/prereg.py register <CY>` (chain the commands with `&&`), write `<CY>/run.py`, `python3 -I prereg.py run <CY>`, write `<CY>/mk.py`
(run it from the `tests/` directory), `python3 -I work/check_result.py <CY>`. A CRAM run calls `cram_preflight.preflight` first (setup print and the four controls); a local star (36, 37) is never presented as the contract's own star: it is an analogue
made by running the contract's own source text with two constants changed, and it is labelled so.
Status at the last update: CY0 (replay of the owner's verifier, 10 of 10 PASS; the first run's CY0.2 FAIL was my own over-broad static check, recorded in `CY0/result.json`). Planned: CY1 to CY3 (winding law for every shell, sister trays 36/37/73/1332 under the unchanged contract, the local star pair and its P-1 witness), CY4 sign geometry, CY5 prime spectrum extension,
CY6 twin products to 10^8, CY7 ordinary-prime control and the other prime-pair families, CY8 four-prime shells, CY9 cubic closure and Mordell, CY10 37-adic tower. The cylinder instance of each collected law is carried through the CONNECT packets (one field per law).
