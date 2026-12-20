# Independent replay of the CRAM fluid bundle

Replayed 14 December 2026. The Lean proof replay was added on 17 December 2026.

This records an independent re-execution of [`CRAM-Fluid-Complete.zip`](CRAM-Fluid-Complete.zip) from this directory, on a separate machine. The archive's SHA-256 is `fe1d4a28fb4f5ce200a2f4f3f925e263edb7df512760362b797123a2c83ad97f`. It matches [`SHA256SUMS`](SHA256SUMS) on `main`.

Every receipt the bundle publishes was regenerated and compared with the archive. All of them are identical, byte for byte. This record does not widen the bundle's own scope, which is stated in its README: one explicit initial datum, and general three-dimensional regularity remains open.

## What the bundle claims

- **32³ production readout.** The primary 30,030 is combined with squared sisters 9, 25, 49 and 121 and the stars 30,031 and 60,061. The period is 62,560,421,947,173,150, which is 30,030 · 1,155 · 30,031 · 60,061. Across 25 steps of the pinned N32 solver, all 2,457,600 vorticity readings match. Of these, 530,944 lie outside the earlier window of 2²⁴, first at Taylor–Green amplitude 1000, step 8.
- **128³ recovery.** All 6,291,456 velocity components and 6,291,456 centered-curl components are recovered exactly, for 16³ through 128³ at amplitude 1/33 and for 128³ at amplitude 1/4.
- **Two continuum chains at amplitude 1/4, viscosity one, on 128³.** With first grid step 1/512 there are ten accepted intervals through 7/512, then an inconclusive interval. With first grid step 1/65,536 there are 36 accepted intervals through 4,097/65,536, and the terminal small-data test passes.

## Provenance checked before running

| Check | Result |
|---|---|
| Archive hash against `SHA256SUMS` | matches |
| Inner manifest, 221 entries | all OK |
| Six `source/n32` files against NS-3D-solver `005b7f13254b07f7e1fb931dd3e75857b4bb4ac9` | every blob id found in that tree |
| Twelve `source/ns/scripts` files against NS-Regularity `5662881315eb72adc4595ae34015a14acac94181` | byte-identical |
| `source/theory` against Theory of the One `188aeb79622fe67f977327293eb6d133df54e72c` | byte-identical |
| New bundle code: `scale/n32.rs`, `scale/replay.py`, `omega/replay.py`, `omega/*.lean` | read in full before running |

The verifiers use exact rational arithmetic only, with 2π enclosed by Machin's identity.

## Environment

Linux 6.18, 4 threads. Rust 1.89.0, Python 3.11.18, NumPy 2.3.5. Lean 4.27.0-rc1, commit `2fcce7258eeb6e324366bc25f9058293b04b7547`, from the official release archive with SHA-256 `0de337b3420f5bc5260bbf396beb8431fe18cb447534b1831966550b253a8832`.

## Results

| Step | Time | Outcome |
|---|---|---|
| 32³ production, 25 steps | 48 s | `production.csv` identical, `faf23454…` |
| Star-omission and splice controls | 0.1 s | `controls.json` identical, `2470cc9c…` |
| Refinement, 16³ to 128³ | 4.3 s | `refinement.jsonl` identical, `05882d1c…` |
| 128³, first step 1/512 | 49 s | `strong-512.json` `41848952…` and `certificate-512.json` `3157ec0a…` identical |
| 128³, first step 1/65,536 | 4 min 10 s | `strong-65536.json` `ae8bd285…` and `certificate-65536.json` `6c4c909b…` identical |
| Pinned verifier on `certificate-512.json` | 16 s | `global=False`, elapsed 7/512 |
| Pinned verifier on `certificate-65536.json` | 89 s | `global=True`, elapsed 4,097/65,536 |
| Lean proof, `omega/run.sh` | 27 s | `result.json` `4d1f94ab…` and `proof.log` `7c4b2b6d…` identical |

The Lean replay checks two theorems, `FluidReadout.residue_correct` and `FluidReadout.signed_correct`. Both depend only on `propext`, `Classical.choice` and `Quot.sound`.

Terminal inequality, recomputed separately from the verifier. For the 1/65,536 chain the final radius is about 0.0745874, the allowed gradient bound is about 0.163641, and the squared bound 0.0265778 is below 0.0267785, so it passes. The squared margin is under one percent. For the 1/512 chain the allowed bound is negative, so it fails.

## What this does not cover

- The production solver reconstructs inside its spectral step. The 32³ comparison tests finite-grid integer semantics, as the bundle says.
- The 128³ predictor is implemented in `scale/replay.py`, so those results are a second run of the same code, not a second implementation.
- The N32 branch `claude/fusion-free-n32`, which removes that reconstruction, is not covered.

## Reproduce

```sh
sha256sum CRAM-Fluid-Complete.zip && unzip -q CRAM-Fluid-Complete.zip && cd CRAM-Fluid && sha256sum -c SHA256SUMS
bash scale/run_n32.sh /tmp/n32-build > /tmp/production.csv && cmp /tmp/production.csv scale/results/production.csv
python3 -B scale/replay.py controls /tmp/out && python3 -B scale/replay.py refinement /tmp/out
python3 -B scale/replay.py strong /tmp/out --clock 512 && python3 -B scale/replay.py strong /tmp/out --clock 65536
for f in scale/results/*; do cmp "$f" "/tmp/out/${f##*/}"; done
python3 -B source/ns/scripts/certify_fourier_flow.py --amplitude 1/4 --verify scale/results/certificate-512.json
python3 -B source/ns/scripts/certify_fourier_flow.py --amplitude 1/4 --verify scale/results/certificate-65536.json
bash omega/run.sh /tmp/omega-build
cmp omega/result.json /tmp/omega-build/result.json && cmp omega/proof.log /tmp/omega-build/proof.log
```

`scale/replay.py` needs NumPy. `omega/run.sh` needs Lean 4.27.0-rc1 on the path.
