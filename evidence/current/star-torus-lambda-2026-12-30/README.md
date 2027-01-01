# Einstein's lambda on the star torus 36 x 37 x 73 (30 December 2026)

> **Control run.** This record uses the earlier star-lift object, the trays 36, 37 and 73 as three directions. The corrected object is the shell with both of its flanks (record of 29 December, sections 23 to 25). These results are kept as the control that the run on the corrected lift, `evidence/current/cone-lift-lambda-2026-12-30` (pull request 39), is compared with.

The equation (L - lambda) phi = delta_0 with lambda = 1/V, solved at all V = 97,236 sites, read through the CRAM trays; the sizes certified in whole numbers; and the lensing test with a gradual shell multiple and with a weight taken from the source's own potential. Start with [REPORT.md](REPORT.md). It continues the record `evidence/current/updated-winding-cone-lift-2026-12-29` (branch `claude/updated-winding-cone-lift-2026-12-29`), sections 26.5, 30.7, 32.5 and 33.

Claude wrote the code, the predictions and the report. The first script, `verify_replacement.py`, came with the pass and is unchanged.

## Run it

Python 3.11 or newer with numpy (whole-number arrays only) and gcc, from a copy of `scripts/`:

```
python3 verify_replacement.py && python3 check_pass_statements.py
python3 star_torus_identities.py                 # new random sources each run
python3 star_torus_sizes.py                      # writes fields.pkl, which the next four read
python3 star_torus_followup.py && python3 star_torus_followup2.py
gcc -O3 -o lens_step lens_step.c
python3 lensing_beam.py && python3 lensing_ratio.py
python3 lensing_torus.py && python3 lensing_followup.py && python3 lensing_grid.py
```

Each script prints its preregistration, the sha256 of it, and the claims that failed as written. The recorded outputs are in `logs/`; a second run from a clean folder gave the same outputs, and the identities also passed at a second seed. Every script ends in about half a minute or less on four cores.
