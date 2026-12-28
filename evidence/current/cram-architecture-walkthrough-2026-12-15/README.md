# CRAM architecture walk-through, 15 December 2026

The code traces behind the CRAM architecture map, and the exact checks with their outputs.

| Folder | What it holds | Start with |
| --- | --- | --- |
| 01_prime_powers/ | why CRAM leaves out prime-power lanes, Fermat inversion, Garner, mixed radix and DynCRT, traced into the code; `trace_raw/` holds the search output | CODE_TRACE.md |
| 02_winding_star_lift/ | the winding read through the star lift, and the record it rests on | RECORD_CHECK.md |

Run each script from its own folder with python3 (standard library only). `01_prime_powers/run_output.txt` is the output of
`prime_power_walk.py` followed by `threads.py`. `SHA256SUMS` lists every file.
