# Theory of the One A04 — order-34 ↔ order-10 audit

- Published proof inputs are pinned to Skyelabz210/Theory-of-the-One commit 188aeb79622fe67f977327293eb6d133df54e72c. Lean 4.27.0-rc1 (2fcce7258eeb6e324366bc25f9058293b04b7547) and Mathlib 3bdc7047b97538f795b725dc0713c28c0f53ed10.
- Historical degree-1617 Arb inputs come from the unmodified saved ZIP and its stated Theory commit 0e31e6e9a0acaeff006f8d625533dc5931967dbc. Python uses python-flint 0.8.0 and mpmath 1.3.0. The replay reproduced the archived JSON byte for byte.
- The four published tail modules rebuilt in an isolated directory against the checked base cache. NamedAudit.log prints the actual endpoint, inter-order, packet-limit, and truncation statements and their named axioms. The historical and fresh official A01/A02 receipts agree on all 67 audited modules, theorem entries, and transitive axiom sets, as recorded in a01-a02-prerequisite.txt.
- PROOF.md gives the matching classical derivations, separates the measurement budgets, and records the C05 seam. CrankDerivative.lean verifies the bilateral derivative step under its stated majorant and local product identity hypotheses. It does not replace those hypotheses with numerical checks.
- No repository files were changed.

## Replay

With both pinned source checkouts available locally, the pinned Lean and Lake on PATH, and a Python environment with the versions above, run from the extracted archive:

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/current/theory /path/to/historical/theory

Set PYTHON to the interpreter in your Python environment if necessary. The script checks both source pins and hashes, replays the historical original archive and current certificates, then compares the reports. ORDER34_BASE_LEAN_PATH may supply a checked Lean dependency cache built against the pinned current revision. ORDER34_TAIL_LEAN_PATH may supply the four already rebuilt checks. Leave the latter unset to rebuild all four modules. The original smaller-prefix archive is included unchanged as provenance.

## Next ready marker

Rotate to C01 — replay the size-six crank bijection modulo eleven. C05 still needs the formal local bilateral quintuple identity and the ordinary-crank all-degree identification for the specified generating convention.
