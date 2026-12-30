# pilot 7: N0.6(c) O8 splices, forged tags, stale event; N0.6(d) +-1 classes; independent defect function
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd, lcm
from collections import Counter
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    C, cfg6 = cp.preflight("pilot6", sisters=(260, 365, 584, 819, 242, 1332))
    _, cfg5 = cp.preflight("pilot5", sisters=(260, 365, 584, 819, 242))
M = C.M
def gate_of(st):
    try:
        st.admit(); return "ADMIT"
    except C.ContractViolation as e:
        s = str(e)
        for g in ("(O8)", "(T05)", "(T03f)"):
            if g in s: return g
        return "other:" + s[:40]
def rd(r, d): return C.Reading(r.mod, r.val + d, r.source, r.event)
def defect_alone(st):
    """independent evaluation of D_r on the active pair (g, adj) for the non-lifted state: True iff any view has D != 0"""
    G, A = st.g, st.adj
    k = (G.val - A.val) % M
    k = k if 2 * k < M else k - M
    views = list(st.sis.values()) + [st.low]
    return any((r.val - A.val - A.mod * k) % r.mod for r in views)
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    cnt = Counter(); forged = Counter(); stale = Counter(); lit = []
    for x in range(0, M, 97):
        base = C.State.ingest(cfg, x, "src", 0)
        for off in (M, M + 1, M - 1, 1):
            fo = C.State.ingest(cfg, x + off, "foreign", 0)
            for tgt in ("adj", "low"):
                st = base.but(**{tgt: getattr(fo, tgt)})
                cnt[gate_of(st)] += 1
                # forged binding: relabel with base tag
                fr = getattr(fo, tgt)
                rl = C.Reading(fr.mod, fr.val, "src", 0)
                same = (rl.val == getattr(base, tgt).val)
                forged[(same, gate_of(base.but(**{tgt: rl})))] += 1
        # stale event: same source, event 1 on a reading
        st1 = C.State.ingest(cfg, x, "src", 1)
        for tgt in ("adj", "low"):
            stale[gate_of(base.but(**{tgt: getattr(st1, tgt)}))] += 1
    print(name, "O8 splices", dict(cnt), "forged", dict(forged), "stale", dict(stale))
    b0 = C.State.ingest(cfg, 0, "src", 0); f = C.State.ingest(cfg, 30030, "foreign", 0)
    print("   literal: foreign 30030 into event 0 on adj", gate_of(b0.but(adj=f.adj)), "low", gate_of(b0.but(low=f.low)), "both", gate_of(b0.but(adj=f.adj, low=f.low)),
          "| relabelled adj", gate_of(b0.but(adj=C.Reading(f.adj.mod, f.adj.val, "src", 0))), "relabelled low", gate_of(b0.but(low=C.Reading(f.low.mod, f.low.val, "src", 0))))
    # (d) +-1 classes
    cnt = Counter(); dfires = Counter(); validate = Counter()
    for x in range(-100000, 100000, 97):
        base = C.State.ingest(cfg, x, "src", 0)
        validate[("clean", defect_alone(base))] += 1
        validate[("adj+1", defect_alone(base.but(adj=rd(base.adj, 1))), gate_of(base.but(adj=rd(base.adj, 1))))] += 1
        validate[("low+1", defect_alone(base.but(low=rd(base.low, 1))), gate_of(base.but(low=rd(base.low, 1))))] += 1
        for d in (1, -1):
            for A in cfg.sisters:
                st = base.but(sis={**base.sis, A: rd(base.sis[A], d)}); cnt[("sister", gate_of(st))] += 1; dfires[("sister", defect_alone(st))] += 1
            st = base.but(adj=rd(base.adj, d)); cnt[("adj", gate_of(st))] += 1; dfires[("adj", defect_alone(st))] += 1
            st = base.but(low=rd(base.low, d)); cnt[("low", gate_of(st))] += 1; dfires[("low", defect_alone(st))] += 1
            for p in C.S6:
                st = base.but(lanes={**base.lanes, p: rd(base.lanes[p], d)}); cnt[("lane", gate_of(st))] += 1; dfires[("lane", defect_alone(st))] += 1
            st = base.but(g=rd(base.g, d)); cnt[("shell", gate_of(st))] += 1; dfires[("shell", defect_alone(st))] += 1
    print("   (d)", dict(cnt)); print("   defect alone fires", dict(dfires)); print("   validate", dict(validate))
