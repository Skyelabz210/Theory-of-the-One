import sys, types, itertools
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
SRC = open(cp.AGENTS).read()
snips = {
 "binding":  'if any((r.source, r.event) != tag for r in every):',
 "lane_vs_shell": 'if self.g.val % p != self.lanes[p].val:',
 "primary_lock": 'if (s.val - self.g.val) % d:',
 "pairwise_lock": 'if (views[i].val - views[j].val) % d:',
 "lifted_lock": 'if self.star[0].val % r.mod != r.val:',
 "defect": 'if (r.val - A.val - A.mod * kappa) % r.mod:',
}
def mutant(off):
    src = SRC
    for k in off:
        src = src.replace(snips[k], "if False:")
    m = types.ModuleType("mut")
    exec(compile(src, "mutant", "exec"), m.__dict__)
    return m
names = list(snips)
for r in (1, 2):
    for off in itertools.combinations(names, r):
        m = mutant(off)
        for sis in ((260, 365, 584, 819, 242, 1332), (260, 365, 584, 819, 242)):
            cfg = m.Config(sis)
            try:
                m.run_controls(cfg); res = "controls all PASS"
            except Exception as e:
                res = "%s" % e
            print(len(sis), off, "->", res[:90])
