# Theory of the One · F05 single-primary-lane fault detection

Pinned proof base **188aeb79622fe67f977327293eb6d133df54e72c**, Lean **4.27.0-rc1**, compiler commit **2fcce7258eeb6e324366bc25f9058293b04b7547**. Std only. Draft head **60e16be95b2b81d998f10bedbc6cd5de58343113** was checked through a read-only GitHub comparison. It was seven commits ahead of the proof base. All 127 reported paths were evidence paths and none matched F05 or checker work. The pinned core supplies CoupledAnchors.source_readings_iff. Its frame and winding primitives establish related arithmetic capacity and source-bound readouts; the fault predicate here is new. [Read-only comparison](https://github.com/Skyelabz210/Theory-of-the-One/compare/188aeb79622fe67f977327293eb6d133df54e72c...60e16be95b2b81d998f10bedbc6cd5de58343113)

For the unchanged six-lane primary, a clean checker A, and a known signed contiguous source window of width W≤30,030, every nontrivial replacement at lane i is detected if and only if W≤lcm(30,030/m_i,A). The theorem includes exact width equality and the first failure at width one larger when that width is within scope. It tests membership in the code of authentic window readings. It requires the checker and all other primary residues to stay authentic.

The standalone exact replay tests all 4,204,200 primary replacements for A in {4,17,121,484}, exhaustively checks their two-lane projection collisions, and demonstrates the limits of correction with a clean checker. The acceptance and detection theorem and the numerical correction witnesses are Lean-checked. The general two-lane correction threshold and smallest-modulus corollaries have a separate classical proof and exact controls.

## Replay

With a local checkout containing the pinned Theory revision and the pinned Lean binaries, run from the extracted packet

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The replay creates a disposable checkout, builds CoupledAnchors, checks the new Lean theorem with warnings as errors, records named transitive axioms and regenerates the fixture JSON. All Python calculations are integers and tuple membership. The checker uses no Garner, scalar reconstruction, or carried winding. PROOF.md gives the precise assumptions, mathematical proof, and controls. This checkpoint leaves N02 queued and makes no repository or task edits.
