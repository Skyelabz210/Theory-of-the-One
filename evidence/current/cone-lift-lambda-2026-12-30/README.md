# Einstein's lambda on the cone lift (30 December 2026)

The lambda equation, the pull and the lensing test on the corrected star lift: the shell with both flanks held together. The run on trays 36, 37, 73 is the control (pull request 36, folder `evidence/current/star-torus-lambda-2026-12-30` on branch `claude/star-torus-lambda-2026-12-30`). Start with [REPORT.md](REPORT.md). It builds on `evidence/current/updated-winding-cone-lift-2026-12-29`, sections 23 to 26, 32 and 33, on branch `claude/updated-winding-cone-lift-2026-12-29`.

Claude wrote the code, the predictions and the report. The lambda script runs the instance contract's preflight from `AGENTS.md` first, through `contract_preflight.py`; run it inside a checkout of the repository, or set `CRAM_AGENTS_MD` to that file.

Python 3.11 or newer with numpy (whole-number arrays only) and gcc, from a copy of `scripts/`:

```
gcc -O3 -o lens_step lens_step.c && gcc -O3 -o lens_seat lens_seat.c
python3 star_torus_sizes.py        # the control's field, writes fields.pkl
python3 cone_lambda.py             # new random sources each run; a seed can be given
python3 lens_seated.py
python3 long_field.py && python3 cone_lens.py && python3 cone_followup.py
```

Each script ends in about two and a half minutes or less on four cores.
