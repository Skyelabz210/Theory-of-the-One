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
Status at the hand-off (2026-12-31 about 08:30Z): the whole planned battery has run, 15 test folders, 92 criteria, 808 gates, every registration hashed in `tests/PREREG_LOG.tsv` before its run, every `check_result.py` OK.

| test | what | criteria | gates | registered (UTC) |
|---|---|---|---|---|
| CY0 | replay of the owner's verifier | 10 PASS | 45 | 06:01:11 |
| CY1 | adjacent-anchor winding law for every shell | 7 PASS | 33 | 06:28:52 |
| CY2 | cylinder as sister trays 36, 37, 73, 1332 under the unchanged contract | 5 PASS, 1 FAIL (CY2.2, my vacuity guard) | 65 | 06:32:07 |
| CY2b | follow-up to CY2.2 | 1 PASS | 6 | 06:40:35 |
| CY3 | local star pair (36, 37), controls, P - 1 witness | 9 PASS, 1 FAIL (CY3.7, my gate wording) | 77 | 06:40:35 |
| CY3b | follow-up to CY3.7 | 1 PASS | 10 | 06:52:22 |
| CY4 | sign geometry | 6 PASS | 42 | 06:59:28 |
| CY5 | the six lanes in the 36 / 37 spectrum | 9 PASS | 101 | 07:07:07 |
| CY6 | twin products, 18-phase rule | 7 PASS | 61 | 07:14:55 |
| CY7 | ordinary-prime control, other pair families | 7 PASS | 165 | 07:26:37 |
| CY8 | four-prime square shells and hexagram shells | 7 PASS | 63 | 07:36:22 |
| CY8b | local-structure expectation, 24 reachable hexagram phases, equal-height comparison (blind to n = 5,000,000) | 3 PASS | 32 | 08:11:04 |
| CY9 | cubic closure, Mordell curve | 7 PASS | 40 | 07:46:16 |
| CY10 | depth and precision, the dependent 37-adic tower | 7 PASS | 46 | 07:55:32 |
| CY10b | the tower for every adjacent pair, inverse by inspection | 4 PASS | 22 | 08:02:53 |

Test index after CY8b: 44 tests, criteria PASS 419, FAIL 26, BLOCKED 18, NOT_RUN 2 (`tests/INDEX.md`). The two cylinder FAILs are my own registered expectations; the registered text is never edited, a follow-up adds to it.

## 7. Hand-off (2026-12-31 about 08:30Z, at the owner's message "Wrap it up and hand off")

### 7.1 What was running, what was stopped, how to start each again

- COLLECT (workflow run `wf_4417ccea-a21`, a pool of 5 collectors): stopped on purpose at 08:21Z with no collector writing afterwards (checked: no file under `collect/` changed in the next 30 seconds). Nothing on disk was lost; the collectors are resume-aware per file. At the stop: 47 of 53 shards started, 29 ledger-complete, 18,985 records, 1,514 of 2,545 files ledgered; 24 shards (1,031 files) left. To continue, from a restored scratch root: `python3 -I work/todo_shards.py` prints the ids still to do (largest remaining work first); run the Workflow tool with `scriptPath = <scratch>/work/wf_collect3.js` and `args = {ids: <that list>, pool: 5}`. A snapshot of the args is `workbench/resume_collect_args.json`.
  Shards still to do at the stop: crc-03, crc-10, rcp-03, rcp-02, m-10, rcp-04, crc-05, on-13, remainder-01, on-12, on-10, evmisc-01, lean-adapters-02, on-09, lean-adapters-04, docs-reviews-01, lean-adapters-03, m-09, rmt-01, on-05, tools-01, on-03, rsc-01, rsc-02.
  After they finish: `python3 -I work/progress.py`; `python3 -I work/check_shard.py <shard>` for every shard of `work/shards_all.json` (errors=0); `check_shard.py <shard> --fix-counts` once no collector is writing; `work/consolidate.py` (the consolidated register in `register/` is STALE until then); `work/make_packets.py` (fewer, larger packets: 66 became about 46 in the plan); `work/index_tests.py`.
- Checkpoint loop (a push every 15 minutes): stopped after the final checkpoint of this session so that two writers do not push to one branch. Start it again with `python3 -I work/ckpt.py --loop 900` (in the background) or push once with `python3 -I work/ckpt.py --once --note "..."`. The branch is in `workbench/ckpt_branch.txt`.
- PR #40 activity subscription: released at the hand-off. A session that takes over calls `subscribe_pr_activity` for PR #40 and answers reviewers on their threads.

### 7.2 What is NOT done (a DAG; every node has a test, a gate and a next action)

| node | claim or need | test | gate (pass / fail) | status | next |
|---|---|---|---|---|---|
| H-1 COLLECT | every shard collected | `check_shard.py` per shard | pass: errors=0 for all 53 shards; fail: lists the file | 29 of 53 ledger-complete | relaunch as in 7.1 |
| H-2 CY5c | the post-hoc observation "the primitive roots of 37 among the six lanes are exactly {2, 5, 13}" (CY5-D1, CY5-D2) | replication registered before it is computed: (a) per-anchor table at 59, 509, 30,029, 73, 41, 43, 1,297 with PR(A) predicted first by quadratic reciprocity and the order conditions, recomputed by direct order; (b) composite controls 1,333 = 31 x 43 and 30,031 = 59 x 509 (the unit group is not cyclic, so no primitive root exists; compare the exponent with phi); (c) the tower 37^t: g primitive mod 37 stays primitive mod 37^t iff g^36 is not 1 mod 37^2 (CY10b ladder); (d) window frequency of the pattern {2, 5, 13} over prime anchors 37 < A <= 10^4 against the independence model with an honest band | pass: predicted sets equal computed sets at every anchor, the two controls behave as stated, frequencies inside a registered band; fail: reported per anchor | PENDING (nothing registered) | caveats to write into the prereg: p = 5 and 13 are 1 mod 4 so their primitive-root density has the known Artin correction factor; the quadratic characters of 3, 7, 11 share A mod 4, so the independence model is only a model; the pilot must be formula-only (no scan of the window before registering) |
| H-3 CONNECT with the cylinder instance | each collected law gets a cylinder instance where one exists, with no extra agents | (a) `cyl_footprint.py` (not written): deterministic, for every register record the gcd of each named modulus with 36, 37, 73, 1332 and 30,030 and the lanes it guards; (b) `tests/cyl_harness.py` (not written): `cram_preflight.preflight(sisters=(260, 365, 584, 819, 242, 36, 37, 73, 1332))` (the configuration of CY2) plus helpers for the K read at 36 / 37, K_overlap at the four cylinder sisters, transduction targets, all 1,332 states and the lifts, each with a mutant; (c) an optional `cyl` object in each connection line, `check_connections.py` extended, the CONNECT prompt in `wf_connect.js` extended | pass: `check_connections.py <pid>` OK for every packet and the controls print first; fail: lists the line | PENDING | write (a) and (b) first, then edit `check_connections.py` and `wf_connect.js`; keep concurrency 5 |
| H-4 U08 mapping | each CY connection cites the U08 record of the law it tests | `tests/cy_rids.py` (not written) with `lookup(laws)` over the `name` fields of `collect/U08-starlift-cylinder.records.jsonl`, then `python3 -I mk_cy.py <TID>` per CY test (no test is re-run) | pass: every CY connection resolves to a record id | PENDING | after H-3 (a) |
| H-5 optional | CY7b (the Hardy-Littlewood gap-ratio prediction at 10^8, registered before it is read), CY9-D2 (c to 10^8, about 30 seconds), CY10b-D2 (operation count of the inspection inverse against extended Euclid, no timing), CY8b-D1 (absolute Bateman-Horn normalization needs exact rational log bounds), CY8b-D3 and CY8-D4 (local filters at the Safe Basis star) | as written in each result.json DAG | per node | PENDING | any time; CY8b-D3 and CY8-D4 belong to H-3 |
| H-6 DELTA (task 10) | files merged into `main` after the pin (PR #32: 86 added, 2 modified; PRs #36, #38, #39 are open and not collected) | `delta-NN` shards read from `<scratch>/delta_repo`, `make_delta.py` (not written), replay of runnable check scripts as R29+ | pass: `check_shard.py` errors=0 | PENDING | after H-1 |
| H-7 ADVERSARIAL and ASSEMBLE | independent re-derivation and a completeness critic; derived register files; REPORT section 7 says every stage is finished | `wf_adversarial.js` (not written) plus `check_completeness.py` (not written); `ckpt.py --once --with-register` | pass: every disagreement listed per criterion | PENDING | after H-3 |

### 7.3 Rules a successor must keep (the owner's, from the contract and his messages)

- The Safe Basis S6 = {2, 3, 5, 7, 11, 13}, M = 30,030, is closed (24 Dec, the owner's words): sister trays are made, S6 is not re-opened, questioned or given alternatives, and sister trays are not called other moduli. K is derived at the read, never stored or carried. No floats, no Garner or mixed radix or DynCRT, no Fermat inverses, no epoch or rollover counters, no `X += step`, no lane-wrap carry triggers, no standalone sisters. Any script that loads S6 or sisters is a CRAM run: print the setup and pass T05, T08b, O8, T03f first (`tests/cram_preflight.py`). K-Elimination is already tested: apply it.
- A registered `prereg.md` is never edited and `tests/cy_gen.py` is never rerun for an id already in `tests/PREREG_LOG.tsv`; a wrong expectation stays recorded as FAIL and a follow-up (`<TID>b`) adds to it. A pilot is formula-only and is disclosed in the prereg; no hold-out range is scanned before registration.
- Never strengthen a status; report per criterion (lane, family, window): what holds, what is not observed in the tested range, the next test. Hedges become DAG nodes.
- The repository is public. Not pushed: `uploads_txt/`, the extracted census archive, personal chart values, plugin-skill copies, toolchains, the venv, the replay clone, files over 8 MiB. Upload-derived records quote at most 1,500 characters per statement and are already on the public default branch (PRs #34 and #35); removing them would need a history rewrite, which needs the owner's word.
- Git: never push to PR #37's branch (`claude/laws-collection-continue`, another session's); never force-push; commits carry the two trailer lines in `ckpt.py` (`TRAILER`); the identity is `Claude <noreply@anthropic.com>`; no model identifier in any commit or PR. Pull request text ends with the Claude Code attribution lines.
- The account has a 5-hour usage limit; a window began about 05:27Z on 2026-12-31. A limit stops every worker at once and loses only what was in flight; relaunch with the scripts above.

### 7.4 Owner decisions that are open

See `REPORT.md` section 8 (items 1 to 13): the 28 Dec controls patch, the kernel variant of `UniversalCascade.lean`, the Mathlib cache host, the missing NINE65_v7 sources and ledgers, the individual-specific log section, upload-derived records on the public branch, and the cylinder-frame decisions (a named secondary star at (36, 37), the P - 1 witness wording, prime powers in the tower, the tower and the inverse by inspection in the contract, a certified routine for the Mordell integral points, and whether to launch the remaining agent stages).
