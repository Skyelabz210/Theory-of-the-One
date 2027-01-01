# Einstein's lambda under the mock theta function (30 December 2026)

The lambda equation, the pull and the lensing, read in residue space through the element of the Safe Basis ring that carries Ramanujan's third-order f. The run on trays 36, 37, 73 is the control (pull request 36, branch `claude/star-torus-lambda-2026-12-30`), and the corrected-lift run beside this folder, `../cone-lift-lambda-2026-12-30`, is the second reference. Start with [REPORT.md](REPORT.md).

Claude wrote the code, the predictions and the report. The lambda script runs the instance contract's preflight from `AGENTS.md` first, through `contract_preflight.py`; run it inside a checkout of the repository, or set `CRAM_AGENTS_MD` to that file.

Python 3.11 or newer with numpy (whole-number arrays only). The lens part of `mock_lambda.py` reads `wide.pkl`, the long-scale field of one carry, which the corrected-lift folder's scripts write:

```
cd ../cone-lift-lambda-2026-12-30/scripts
python3 star_torus_sizes.py && python3 cone_followup.py   # writes wide.pkl
cp wide.pkl ../../mock-theta-lambda-2026-12-30/scripts/
cd ../../mock-theta-lambda-2026-12-30/scripts
python3 mock_lambda.py                                    # a seed can be given
python3 mock_sizes.py
```
