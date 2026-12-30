import sys, types
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
sys.dont_write_bytecode = True
import cram_preflight as cp
from math import gcd, lcm
from collections import Counter
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    C, cfg6 = cp.preflight("pilot6", sisters=(260, 365, 584, 819, 242, 1332))
M = C.M; S6 = C.S6
SIX = (260, 365, 584, 819, 242, 1332); FIVE = SIX[:5]
print("R SIX", lcm(*[A // gcd(M, A) for A in SIX]), "L", M * lcm(*[A // gcd(M, A) for A in SIX]), "| R FIVE", lcm(*[A // gcd(M, A) for A in FIVE]), "L", M * lcm(*[A // gcd(M, A) for A in FIVE]))
print("lcm all moduli FIVE", lcm(M, *FIVE), "SIX", lcm(M, *SIX))
passes = 0; msgs = Counter()
for mask in range(64):
    sub = tuple(A for i, A in enumerate(SIX) if mask >> i & 1)
    try:
        C.Config(sub); passes += 1; ok = True
    except C.ContractViolation as e:
        ok = False; msgs[str(e)[:30]] += 1
    orc = {p for p in S6 if any(A % p == 0 for A in sub)} == set(S6)
    assert ok == orc, (sub, ok, orc)
print("passes", passes, msgs)
def nxt(A):
    n = A + 1
    while gcd(n, M) != 1: n += 1
    return n
print("least larger coprime:", {A: nxt(A) for A in SIX})
def names(sub):
    try: C.Config(sub); return None
    except C.ContractViolation as e: return str(e)
for nm, sch in (("FIVE-242", tuple(A for A in FIVE if A != 242)), ("FIVE-819", tuple(A for A in FIVE if A != 819)), ("SIX-242", tuple(A for A in SIX if A != 242)), ("SIX-819", tuple(A for A in SIX if A != 819))):
    print(nm, names(sch))
for base, nm in ((FIVE, "FIVE"), (SIX, "SIX")):
    for A in base:
        sw = tuple(nxt(A) if B == A else B for B in base)
        print(nm, "swap", A, "->", nxt(A), names(sw))
# T08b under locks off
SRC = open(cp.AGENTS).read()
for snip in ('if (s.val - self.g.val) % d:', 'if (views[i].val - views[j].val) % d:', 'if self.star[0].val % r.mod != r.val:'):
    assert SRC.count(snip) == 1
    SRC = SRC.replace(snip, "if False:")
m = types.ModuleType("mut"); exec(compile(SRC, "mut", "exec"), m.__dict__)
for cfgs in (SIX, FIVE):
    cfg = m.Config(cfgs); cnt = Counter()
    for x in range(0, M, 97):
        base = m.State.ingest(cfg, x, "ctl", 0); moved = base.step_add(1, 0)
        for A in cfg.sisters:
            st = moved.but(sis={**moved.sis, A: base.sis[A]})
            try: st.admit(); cnt["ADMIT"] += 1
            except m.ContractViolation as e: cnt[str(e)[:14]] += 1
    print("T08b under locks off, schedule of", len(cfgs), dict(cnt))
print("double-lane faults per address", sum((p - 1) * (q - 1) for i, p in enumerate(S6) for q in S6[i + 1:]), "addresses", len(range(0, 30030, 101)))
print("edge", len(range(15015 * M - 10, 15015 * M + 11)))
