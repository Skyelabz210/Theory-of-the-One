import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as P
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    C, cfg = P.preflight("explore", sisters=(260, 365, 584, 819, 242))
M = C.M; A = C.A_ADJ
print("M*A", M*A, "15015*M", 15015*M, "-15014*M", -15014*M)
def show(x):
    try:
        st = C.State.ingest(cfg, x, "e", 0)
        G, Aa = st.pair()
        print(x, "K=x//M", x // M, "inside", C._inside(x // M, M), "star", len(st.star), "pair mods", G.mod, Aa.mod, "boundary_X ok", st.boundary_X() == x)
    except C.ContractViolation as e:
        print(x, "REFUSED", e)
for x in (0, 15015*M - 1, 15015*M, 15015*M + 1, M*A - 1, M*A, M*A + 1, -1, -15014*M, -15014*M - 1, -M*A + 1, -M*A, -M*A - 1, -(M*A+1)):
    show(x)
