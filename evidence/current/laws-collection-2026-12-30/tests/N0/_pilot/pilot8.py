# pilot 8: edge states around the first lift (positive and negative)
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    C, cfg6 = cp.preflight("pilot6", sisters=(260, 365, 584, 819, 242, 1332))
    _, cfg5 = cp.preflight("pilot5", sisters=(260, 365, 584, 819, 242))
M = C.M
pos = 15015 * M; neg = -15014 * M
print("pos edge", pos, "neg edge", neg)
edge = list(range(pos - 10, pos + 10)) + list(range(neg - 10, neg + 10)) + list(range(-pos - 10, -pos + 10))
print("edge states", len(edge), "lifted?", [(x, bool(C.State.ingest(cfg6, x, 's', 0).star)) for x in (pos - 1, pos, neg, neg - 1, -pos, -pos - 1)])
for name, cfg in (("SIX", cfg6), ("FIVE", cfg5)):
    viol = bad = 0; nstep = 0; badstep = 0
    for x in edge:
        try:
            st = C.State.ingest(cfg, x, "src", 0)
        except C.ContractViolation as e:
            viol += 1; print("viol", x, e); continue
        if st.boundary_X() != x: bad += 1
        for v in (1, -1, 30030, -30030):
            nstep += 1
            try:
                mv = st.step_add(v, 1)
            except C.ContractViolation as e:
                badstep += 1; print("stepviol", x, v, e); continue
            if mv.boundary_X() != x + v: badstep += 1
    print(name, "edge ingest viol", viol, "bad", bad, "steps", nstep, "badsteps", badstep)
# which states are lifted over the edge window, and the K_signed sign conventions
for x in (pos - 2, pos - 1, pos, pos + 1, neg - 1, neg, neg + 1):
    st = C.State.ingest(cfg6, x, "s", 0)
    print(x, "lifted" if st.star else "plain", "K_signed", st.K_signed(), "x//M", x // M)
