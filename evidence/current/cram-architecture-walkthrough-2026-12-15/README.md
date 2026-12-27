# CRAM architecture walk-through, 15 December 2026

The working files behind the CRAM architecture map: Anthony's directions quoted with their dates, the code traces, and the
exact checks with their outputs.

| Folder | What it holds | Start with |
| --- | --- | --- |
| 00_guard/ | the list of mistakes agents repeat on this work, the check for each, and a script that runs the word checks on a draft | GUARD.md |
| 01_prime_powers/ | why CRAM leaves out prime-power lanes, Fermat inversion, Garner, mixed radix and DynCRT, traced into the code; `trace_raw/` holds the search output | CODE_TRACE.md |
| 02_winding_star_lift/ | the winding read through the star lift, and the record it rests on | RECORD_CHECK.md |
| 03_cultivation_of_life/ | the reading of the paper On the Cultivation of Life, held as framing, with its exact checks | READ_AND_CHECK.md |

Tags in the files: [his] is Anthony's own words with the date; [mine] and [reading] are Claude's.

Run each script from its own folder with python3 (standard library only). `01_prime_powers/run_output.txt` is the output of
`prime_power_walk.py` followed by `threads.py`. `SHA256SUMS` lists every file.
