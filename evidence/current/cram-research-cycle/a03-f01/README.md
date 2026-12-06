# Theory of the One — A03 and F01

The two audit files are standalone additions outside a detached, clean checkout of Skyelabz210/Theory-of-the-One at 188aeb79622fe67f977327293eb6d133df54e72c. Lean is 4.27.0-rc1 (2fcce7258eeb6e324366bc25f9058293b04b7547). Mathlib is locked at 3bdc7047b97538f795b725dc0713c28c0f53ed10. The local replays read the already built cache from A01/A02. That earlier official verifier has since finished. Its fresh counts and per-theorem axiom sets match the historical receipt, as recorded separately in a01-a02-cache-audit.txt.

- PROOF.md gives the source-normalized classical proof, a rigorous raw-divergence contrast for both rays, and the exact-observation construction assumptions.
- CuspAudit.lean and CuspAudit.log contain the specialized compensated limits and the direct-at-root totalization controls, with named axiom reports.
- FiberAudit.lean and FiberAudit.log audit the general fiber criterion and check both obstruction and recovery for a signed residue fixture. The concrete decoder uses Euclidean division and no choice axiom.
- exact_controls.py and exact-controls.log give independent finite rational or integer controls. The analytic limits follow from the convergence theorems named in the proof.
- source-sha256.txt pins the source files for the audited results.

## Replay

Check out the pinned Theory revision in a clean directory with the pinned Lean and Lake on PATH. Build the adapter target containing FOREvenRoot first, using the unmodified manifest:

    cd THEORY_CHECKOUT/adapters/MockThetaAnalytic
    lake --rehash --wfail build +FOREvenRoot

From the extracted packet, using Python 3:

    sha256sum -c SHA256SUMS
    ./replay.sh /absolute/path/to/THEORY_CHECKOUT

With LEAN_PATH supplied, replay invokes the pinned Lean against those built import paths; use a cache from the identical Theory revision and Mathlib lock. With LEAN_PATH unset, the packet uses the checkout's Lake environment. The replay checks the clean tracked tree, checks the source hashes, and compares the named reports and exact controls.

## Next ready item

A04 — order-34↔10 period and tail audit. The C05 all-degree quintuple-product Lean proof remains queued. These fixtures do not add a seventh-order boundary claim or live source validation.
