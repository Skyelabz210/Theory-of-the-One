# Extended sweeps on the Step-2050 bundle

All integer or exact-rational arithmetic. No floats. `exact.py` and `fit.py` use Fraction division, which is exact.

Run from this folder, with the bundle's `results/` hashes already checked. Set the prime with `CRAM_P`.

| File | What it does |
|---|---|
| `mkpchart.py` | Builds `pchart.py` from the delivered `chart.py` by 7 asserted text edits (prime, base, seed, and the t=0 shortcut applies only when momentum is zero). Fails an assertion if any edit does not match exactly once. |
| `pchart.py` | The parametrized producer. At p=11 with seed (1,-1,0,0) it reproduces both delivered traces line for line (`CRAM_BUNDLE=<unzipped bundle folder> CRAM_P=11 python3 -I sweep.py gate`). |
| `oracle.py` | Independent p-adic recurrence from the map definition. Big ring, no certificate bookkeeping. Known digits are measured by comparing two ring widths. |
| `exact.py` | Exact rational forward map, no truncation. Used for the first 8 steps. |
| `sweep.py` | `gate` compares the two original traces. `pulses` and `seeds` check chart fields and scale against the exact prefix and two finite rings. `pairs` and `nsweep` record chart stops. |
| `trueref.py` | First step where a plain N-digit ring evolution has fewer than w correct digits, next to the chart refusal step. |
| `mech.py` | Splits poles into uniform (all active planes share one valuation) and mixed, and compares charged loss with measured loss. |
| `scan.py`, `fit.py`, `nsumm.py`, `summ.py` | Pulse scan at other primes, exact least-squares fits, and table printers. |

Example: `CRAM_P=29 python3 -I sweep.py nsweep 6 252 300 4 20000 1,-1,0,0`

Seeds are (d0, d1, j0, j1) integers. The third density and momentum are minus the sum of the first two.

Initial total densities must be nonzero. The first-step zero-pressure shortcut uses the supplied integer momenta. A nonzero momentum divisible by the ring modulus still goes through the ordinary valuation checks.

`results/` holds the raw JSON lines behind every number in the write-up.

To regenerate the saved files, run `python3 -B ../replay_sweeps.py --jobs 4`. A smaller invocation such as `python3 -B ../replay_sweeps.py pairs_p11_orig.jsonl` runs one experiment. The complete run compares every JSON field in nineteen JSONL files and four scan summaries. The four scans each evaluate 441 seeds using the chart alone. [Replay inputs](../replay_sweeps.py)

The corpus uses background 10,000. When experimenting with another `CRAM_BASE`, the working scripts pass that same background to the chart, exact-rational map and both reference rings. The original scripts and results are preserved in the supplied ZIP. A row with reason `horizon` completed its requested duration. A row with `depth<width` stopped before emitting the indicated output. An arithmetic refusal is tagged at the input where advance failed. The raw field names `oracle_min_known_digits` and `true_consumption_final` summarize observed agreement between the two finite rings.
