import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
L = ["U03-fifth-operator:0082", "U05-fifth2-offbyone:0053", "docs-root-01:0035", "docs-root-01:0342", "docs-root-01:0344"]
W = "configs A, B (and C, D where named) on W0 u W1 u W2 u W3 = 90,125 signed points"
sp = {
 "N5.1a": dict(claim="Every written state is admitted and every sister lock s = x mod gcd(M, a) and pairwise lock holds.", rids=L, window=W, edge={"lanes": ["2", "3", "5", "7", "11", "13"]}),
 "N5.1b": dict(claim="Broken locks fail closed: every wrong sister value is refused by the contract.", rids=L, window="every sister of A and B, every delta in [1, a-1]", edge={"lanes": ["2", "3", "5", "7", "11", "13"]}),
 "N5.1c": dict(claim="Stated T32 / T05 counts 549,120 / 952,380 / 67,995 / 26,461,631 are reproduced.", rids=L, window="tracked repo at HEAD and the upload texts", edge={"family": "T32 / T05 stated counts"}),
 "N5.1d": dict(claim="The lock sees a lane-p fault iff p divides gcd(M, a) (T32 analogue, own definition).", rids=L, window="every address of W0 and every lane fault, configs A and B and negative controls", edge={"lanes": ["2", "3", "5", "7", "11", "13"]}),
 "N5.1e": dict(claim="Inauthentic pairs (r, s) are exactly those with r != s mod gcd(u, v) (analogue of the 67,995).", rids=L, window="Z/77 x Z/143 and the sister pairs of A", edge={"family": "pairwise lock criterion"}),
 "N5.2": dict(claim="Even sisters keep the parity of x (lane 2 parity) on their whole joint period.", rids=["U05-fifth2-offbyone:0057", "U03-fifth-operator:0097"], window=W, edge={"lanes": ["2"]}),
 "N5.3": dict(claim="Lane 11 sheet index k = 6(s - r0) mod 11 equals floor(x/2730) (T04).", rids=["U03-fifth-operator:0021", "U05-fifth2-offbyone:0058", "U05-fifth2-offbyone:0185", "U05-fifth2-offbyone:0027", "U04-prime-family:0036", "U04-prime-family:0035", "U06-briefing-cascade:0061", "docs-root-01:0076"], window="W0 exhaustive and W1 to W3", edge={"lanes": ["11"]}),
 "N5.4": dict(claim="The 22-state 2/11 hook tray (T08c) is a bijection onto x mod 22.", rids=["U05-fifth2-offbyone:0059"], window=W, edge={"lanes": ["2", "11"]}),
 "N5.5a": dict(claim="SD-11 arithmetic: 11^6, 13*17*19, product, coprimality, gcd and lcm with M.", rids=["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"], window="exact arithmetic", edge={"lanes": ["11", "13"]}),
 "N5.5b": dict(claim="The E-X4 wrap-around replay machinery (nnp_arrow_scale.py) runs.", rids=["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"], window="tracked repo and upload texts", edge={"family": "SD-11 E-X4"}),
 "N5.5c": dict(claim="What the four SD-11 readings can and cannot reject (witness test).", rids=["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"], window="seeded integer-LCG points and pairs as registered; config D", edge={"lanes": ["11", "13"]}),
 "N5.6a": dict(claim="D_a = (r_a - s - A kappa) mod a = 0 inside [0, M*A_ADJ) (T03d).", rids=["U03-fifth-operator:0087", "U05-fifth2-offbyone:0062", "U05-fifth2-offbyone:0063", "U05-fifth2-offbyone:0064", "docs-root-01:0066", "docs-root-01:0067", "docs-root-01:0084"], window="all 901,830,930 x of [0, M*A_ADJ)", edge={"family": "defect equation"}),
 "N5.6b": dict(claim="+-1 mutants on coprime views are flagged (T03f).", rids=["U03-fifth-operator:0087", "U05-fifth2-offbyone:0064"], window="config C on 90,125 x", edge={"family": "defect equation"}),
 "N5.6c": dict(claim="The star lift happens before M*A_ADJ, at +15,015*M and -15,014*M - 1.", rids=["docs-root-01:0066", "docs-root-01:0067"], window="bisection through State.ingest; W2", edge={"family": "star lift"}),
 "N5.6d": dict(claim="Stated T03f toy numbers (30, 31) with views 4, 6, 10, 12: 26,040 of 26,040 inauthentic triples flagged.", rids=["U05-fifth2-offbyone:0062", "U05-fifth2-offbyone:0063"], window="toy (30, 31); analogue inside and outside the window", edge={"family": "defect equation"}),
}
dag = [
 {"id": "N5-D1", "claim": "The T32 / T05 counts 549,120 / 952,380 / 67,995 / 26,461,631 come from a definite experiment.", "test": "N5.1c", "inputs": "the experiment's script or definition", "gate": "pass: a located definition reproduces the four counts; fail: a located definition gives other counts", "status": "BLOCKED", "next": "Acid re-attaches the source that defines the T32 / T05 experiment; then run it against the N5.1d own-definition counts"},
 {"id": "N5-D2", "claim": "The E-X4 wrap-around replay (nnp_arrow_scale.py) confirms SD-11 period protection.", "test": "N5.5b", "inputs": "nnp_arrow_scale.py", "gate": "pass: the replay reports no wrap inside the SD-11 period and a wrap at the stated scale", "status": "BLOCKED", "next": "obtain nnp_arrow_scale.py (8 upload lines name it; it is not tracked) and run it read-only"},
]
fr = ["The uploads state the T32 / T05 counts without defining the experiment (549,120 + 952,380 = 1,501,500 matches the stated 1.50M); N5.1d and N5.1e carry own-definition analogues and are not presented as reproductions.",
      "Result assembled after the run from out.txt by a later session (PR 35 stopped after the run); out.txt, prereg.md and run.py are unchanged."]
build("N5", "Phase 5, sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f)", "CRAM run", sp, dag, fr)
