# T2SPEC: connect every collected item to the Safe Basis and the prime family, and test what can be tested

Binding together with S/work/TESTSPEC.md (read it first; its rules 1 to 7 apply unchanged: exact integers, contract preflight for any CRAM run,
preregistration before running, per-criterion reporting, no dismissal, no strengthening of any status, exact output kept).
S = /tmp/claude-0/s/331309591101/scratchpad. Your packet: S/work/t2/<pid>.records.jsonl (canonical records, each with source, statement,
status fields, mechanical `mentions` and the list `dups` of exact duplicates that you do not need to handle separately).
Existing results you may cite (read them first): S/tests/INDEX.md and S/tests/INDEX.json (criteria N*, P*, R*, L1, with exact outcomes);
S/tests/<TID>/result.json for details; the register S/register/records.jsonl for context; Lean register S/register/lean_register.jsonl.

## 1. What you produce
(a) S/connections/<pid>.jsonl: EXACTLY ONE line per record of your packet (same rid), schema in section 2. No record is skipped.
(b) Where a record's claim can be checked exactly and quickly (a finite identity, a numeric claim, a congruence, a count, a residue table, a
    property of a modulus, a gate of the contract module), a test in S/tests/C-<pid>/ (one directory per packet, several criteria
    C-<pid>.1, .2, ...; prereg.md first, registered with S/tests/prereg.py, then run.py, run through prereg.py, then result.json written
    per TESTSPEC section 2). A test must be able to fail (include a mutant or control). Max 25 minutes of run time in total, 2 processes.
(c) python3 -I S/work/check_connections.py <pid> prints OK, and python3 -I S/work/check_result.py C-<pid> prints OK (if you made a test).

## 2. The connection line (JSON, one per record)
{"rid": "<shard>:<nnnn>",
 "lanes": [{"lane": "2"|"3"|"5"|"7"|"11"|"13"|"1", "basis": "STATED|COMPUTED|MENTIONED|HYPOTHESIS", "role": "<what this lane does for this item, in your words>", "how": "<for STATED a verbatim quote from the record/source; for COMPUTED the criterion id that computed it (e.g. P2.2 or C-<pid>.3) ; for MENTIONED the number as it appears; for HYPOTHESIS the test that would decide it>"}],
 "family": [{"family": "twin|cousin|sexy|SG|safe|Ramanujan|dark|bright|tier:fabric|tier:measurement|tier:boundary|transport|parking|residue:<modulus>|character:<symbol>|none", "basis": "...", "role": "...", "how": "..."}],
 "moduli": [{"modulus": <integer as written in the item>, "gcd_with_M": <int>, "lanes_guarded": [<primes of S6 dividing it>], "outside_S6": [<other prime factors>]}],
 "lane1_time": null or {"bound": true|false, "basis": "...", "how": "..."},   // only if the item itself concerns events, epochs, sources or time ordering
 "test": {"class": "REPLAYED|LEAN_CHECKED|NEW_TEST|CROSS_REF|STATED_ONLY|NOT_TESTABLE_HERE|BLOCKED",
          "ids": ["R03", "L1", "P2.2", "C-<pid>.4", ...],     // criterion or replay ids that bear on THIS record; required for the first four classes
          "status": "PASS|FAIL|BLOCKED(<reason>)|NOT_RUN(<reason>)|NONE",
          "window": "<what the test covers, exact>", "observed": "<the exact numbers, copied from the test output>"},
 "dag": null or {"id": "<pid>.dN", "claim": "...", "test": "...", "inputs": "...", "gate": "pass: ...; fail: ...", "status": "PENDING|BLOCKED", "next": "..."},
 "friction": null or "<exact friction you noticed: an inconsistent count, a stale number, two names for one thing, a vocabulary clash; with the correction>",
 "note": null or "<anything the reader needs>"}

Rules for the fields.
- A lane edge with basis STATED needs a verbatim quote (it is checked: it must occur in the record statement, anchor, lane_quote or note). A COMPUTED edge needs a criterion id that exists. MENTIONED edges come from numbers in the text: keep them only if the number really is a lane or modulus in context (11 can be a page, a count, a theorem number); drop false mentions and say so in note.
- 'moduli': list every modulus, conductor, character level, prime, anchor or sister the item names; compute gcd with M = 30,030 exactly; this is the lane footprint. If the item names none, use [].
- 'family': the prime-family attributes the item involves (twin/cousin/sexy/SG relations, Ramanujan set {5,7,11}, dark {2,3,5,7} / bright {11,13}, tiers fabric {2,3} / measurement {5,7,11} / boundary {13}, parking {2,5} / transport {3,7,11,13}, residue classes, characters/Kronecker symbols). Use basis COMPUTED only when a test of yours or an existing criterion computed the attribute.
- test.class meanings: REPLAYED = a repo checker script replayed in this work (R01..R27) checks this very claim (cite the id; verify by reading the script's output); LEAN_CHECKED = a Lean declaration compiled in the fresh build L1 (formal/universal, 581 audited theorems, axioms only propext/Classical.choice/Quot.sound) states this claim (cite 'L1' and the declaration name in note); NEW_TEST = tested in your C-<pid> test; CROSS_REF = an existing test N*/P* covers it (cite the criterion id and say exactly how it covers it); STATED_ONLY = the item is a statement/definition/decision/result record whose content the source itself already evidences and nothing more is run (give the source's evidence in note; allowed only for kinds definition, decision, correction, open_question, retraction, observation, test_node, result); NOT_TESTABLE_HERE = no exact test is possible in this environment (give the reason: needs a proprietary dataset, an image, a model, Mathlib, a missing source, a physical claim) and a dag node; BLOCKED = a test was attempted or designed and could not run (dependency missing, definition missing): reason + dag node.
- Items of kind law, theorem, rule, identity, invariant, gate, axiom, proposition, lemma, corollary, control, prediction, conjecture MUST get one of REPLAYED, LEAN_CHECKED, NEW_TEST, CROSS_REF, NOT_TESTABLE_HERE or BLOCKED: never STATED_ONLY. For a retraction or correction record, connect what it retracts/corrects and keep both (never overwrite).
- Never strengthen a status: if the source says FITTED or PREFIX or OPEN, your connection does not say PROVED. A test that passes on a window says 'holds in window W' and nothing wider. A test that does not pass says what holds, what is not observed in the window, and the next test; it never says refuted.
- Hedges become DAG nodes (the 'dag' field): id, claim, test, inputs, gate (pass and fail stated), status, next. No bare hedge in a note.
- FRICTION: wherever you notice that two records disagree (a count, a name, a status), that a number in the record is stale, or that the record uses a word in the contract's forbidden sense ('carried', 'stored' for K; 'other moduli' for sister trays), write it in 'friction' with the correction and continue. The Safe Basis is closed: you never propose alternatives to S6.

## 3. How to work
1. Read TESTSPEC, T2SPEC, S/tests/INDEX.md, the contract reference (S/work/refs/AGENTS_contract_module_reference.md), then your whole packet (all records) before deciding anything.
2. Decide per record, in this order of preference: an existing criterion that already bears on it (REPLAYED / LEAN_CHECKED / CROSS_REF), a new exact test (NEW_TEST), else the honest class with its DAG node. Group related records into one criterion when one computation settles several (list all the rids in the criterion's rids field).
3. Read the cited source region of a record when its statement alone is ambiguous: record.source.file and line (files are under /home/user/Theory-of-the-One; virtual archive members under S/virtual/; uploads under S/uploads_txt/). Read-only.
4. Write the prereg for your test BEFORE running anything. If you have no test, skip (b).
5. Write the JSONL last; run the checkers; fix; repeat until both print OK.
6. Final message = the SUMMARY object (counts by test.class and status, frictions, problems).

## 4. Lean file edges (test L2 only)
Lean declarations have no record ids in the register, so the Lean sweep (test L2) writes file-level edges to S/connections/L2.jsonl instead of a packet:
{"rid": "lean:<repo path of the file>", "edge": {"lanes": [<lanes among "1","2","3","5","7","11","13">]}, "basis": "MENTIONED|COMPUTED", "test": "<criterion id>",
 "result": "untested|holds|not_observed|blocked", "window": "<what was covered>", "note": "<anything the reader needs>"}.
A MENTIONED edge (a numeral or modulus in a signature) is always "untested": its role as a lane is not computed. A COMPUTED edge cites the criterion that computed
it (here the compile result, L2.2) and is never "untested". `python3 -I work/check_connections.py L2` validates this shape (the file exists in the checkout,
lanes within S6 plus lane 1, a known criterion id, a window); it was tested with seven mutants that must be rejected.
