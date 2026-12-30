# pilot: do the guard snippets occur exactly once in AGENTS.md? do the mutated copies behave as predicted?
import sys, types, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
SRC = open(cp.AGENTS).read()
snips = {
 "binding":  'if any((r.source, r.event) != tag for r in every):',
 "primary_lock": 'if (s.val - self.g.val) % d:',
 "pairwise_lock": 'if (views[i].val - views[j].val) % d:',
 "lifted_lock": 'if self.star[0].val % r.mod != r.val:',
 "defect": 'if (r.val - A.val - A.mod * kappa) % r.mod:',
 "lane_vs_shell": 'if self.g.val % p != self.lanes[p].val:',
}
for k, s in snips.items():
    print(k, SRC.count(s))
def mutant(off):
    src = SRC
    for k in off:
        assert src.count(snips[k]) == 1
        src = src.replace(snips[k], "if False:")
    m = types.ModuleType("mut_" + "_".join(off))
    exec(compile(src, "mutant", "exec"), m.__dict__)
    return m
for off in (["binding"], ["primary_lock", "pairwise_lock", "lifted_lock"], ["defect"], ["lane_vs_shell"]):
    m = mutant(off)
    cfg = m.Config((260, 365, 584, 819, 242, 1332))
    try:
        rep = m.run_controls(cfg)
        print(off, "run_controls returned", rep)
    except Exception as e:
        print(off, "->", type(e).__name__, e)
