# Theory of the One · C01, C02 and P01

Base revision **188aeb79622fe67f977327293eb6d133df54e72c** of Skyelabz210/Theory-of-the-One. Lean **4.27.0-rc1**, compiler commit **2fcce7258eeb6e324366bc25f9058293b04b7547**. P01 uses the existing MockThetaAnalytic adapter and its Mathlib pin **3bdc7047b97538f795b725dc0713c28c0f53ed10**. C01 and C02 use the Std-only core.

C01 and C02 are fully verified finite statements. P01 adds a signed Franklin move, signed pentagonal index arithmetic, finite cutoff, and a conditional all-degree recurrence with uniqueness. The literal signed Euler coefficient and the count-to-reciprocal identification remain the two source links for the unconditional Lean recurrence.

## Replay

Use a clean checkout at the base revision with the pinned adapter dependencies already prepared (the adapter's Lake build of ShadowPentagonal supplies its transitive cache). From an extracted copy of this packet run

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/prepared/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The script clones the pinned source into a disposable directory, builds the Std-only QuantumRadial dependency closure there, and compiles CrankRankAudit with warnings as errors. It rebuilds FranklinRows and ShadowPentagonal from the tracked adapter sources into temporary outputs using the prepared transitive cache. It then checks PentagonalBridge with warnings as errors and runs the independent Python integer controls. It checks both git pins and the compiler commit. The final archive includes the captured output. An empty analytic-dependencies log is expected because those two modules emit no output on success. The scoped receipt establishes these modules and their named transitive axiom audits. It does not represent a fresh build of the full analytic adapter.

The check creates no changes in the source checkout. The proof files are standalone additive review modules. The matched mathematical proof and remaining statements are in PROOF.md.

Earlier C05 work remains a separate prerequisite. The preserved A04 packet's CrankDerivative.lean has SHA-256 8c7b88b219d4df791804cc788fd704ed73193cbce80ae4ca0c2e80eff7ba6de4. C05 still needs the formal quintuple-product derivative and its identification with the actual crank generating series. The next independent checkpoint is P02, verifying lane-wise partition coefficients against the exact counting function, while P01's signed identity proof remains open.
