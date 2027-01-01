# The do-not list against the gates as set (30 December 2026)

Where each tool CRAM leaves out (prime powers, Fermat's inverse, Garner, mixed radix, DynCRT) breaks the machine, and which gates composites of the Safe Basis atoms still meet, with the atoms {2, 3, 5, 7, 11, 13} as the control row. Ramanujan's partition statements (1919 and 1920, collected papers P25 and P28) are added as rows.

- REPORT.md: the table, the smallest case of each break, composites, the Ramanujan rows, and the next tests.
- run1/: tools and composites through the contract module (preregistered; 62 of 64 predictions met). run1/contract_AGENTS.md is the AGENTS.md reference module of main at 38252c8, loaded as written.
- run2/: Ramanujan's ladder as primary, sister and flank seat (preregistered; 41 of 42 met).
- first-pass/: the first look and the Ramanujan ladder sweep that these runs start from.

Rerun: `python3 -I run1/run.py` (needs numpy, about 2 minutes on 4 cores) and `python3 -I run2/run.py` (about 6 seconds). Exact integers only.
