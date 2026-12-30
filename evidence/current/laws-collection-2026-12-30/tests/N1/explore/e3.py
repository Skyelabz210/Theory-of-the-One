import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd
C = cp.load_contract()
M = C.M; S6 = C.S6; CV = C.ContractViolation
cfg = C.Config((260,365,584,819,242,1332,23,37,73), (17,19))

def admit_variant(st, *, bind_source=True, bind_event=True, prim_skip=(), lock_drop=None, lock_on=True,
                  pairwise_on=True, lifted_on=True, defect_on=True):
    tag = (st.source, st.event)
    every = list(st.lanes.values()) + [st.g, st.adj, st.low] + list(st.sis.values()) + list(st.star)
    for r in every:
        if (bind_source and r.source != tag[0]) or (bind_event and r.event != tag[1]):
            raise CV("gate 4 (O8): SameSource / event binding failed")
    for p in S6:
        if p in prim_skip: continue
        if st.g.val % p != st.lanes[p].val:
            raise CV(f"gate 4 (T05): lane {p} disagrees with the shell reading")
    views = list(st.sis.values()) + [st.lanes[p] for p in st.cfg.extension] + [st.low, *st.star[2:]]
    if lock_on:
        ML = M if lock_drop is None else M // lock_drop
        for s in views:
            d = gcd(ML, s.mod)
            if (s.val - st.g.val) % d:
                raise CV(f"gate 4 (T05): sister {s.mod} out of lock mod {d}")
    if pairwise_on:
        for i in range(len(views)):
            for j in range(i + 1, len(views)):
                d = gcd(views[i].mod, views[j].mod)
                if (views[i].val - views[j].val) % d:
                    raise CV(f"gate 4 (T05): sisters {views[i].mod} and {views[j].mod} out of lock mod {d}")
    if lifted_on:
        for r in (st.g, st.adj) if st.star else ():
            if st.star[0].val % r.mod != r.val:
                raise CV(f"gate 4 (T05): lifted shell out of lock mod {r.mod}")
    if defect_on:
        G, A = st.pair()
        kappa = C._signed((G.val - A.val) % G.mod, G.mod)
        for r in views:
            if (r.val - A.val - A.mod * kappa) % r.mod:
                raise CV(f"gate 4 (T03f): defect D_{r.mod} != 0")
    return True

def outcome(fn):
    try:
        fn(); return "ADMITTED"
    except CV as v:
        return str(v)

base = C.State.ingest(cfg, 0, "ctl", 0)
foreign = C.State.ingest(cfg, 30030, "foreign", 0)
print("--- S-B: 30030 into a 0 event, per coprime reading")
for name, mk in [("adj", lambda: base.but(adj=foreign.adj)), ("low", lambda: base.but(low=foreign.low))] + \
        [("sis%d" % c, (lambda c=c: base.but(sis={**base.sis, c: foreign.sis[c]}))) for c in (23,37,73)] + \
        [("ext%d" % p, (lambda p=p: base.but(lanes={**base.lanes, p: foreign.lanes[p]}))) for p in (17,19)]:
    st = mk()
    print(name, "| contract:", outcome(st.admit), "| no-binding:", outcome(lambda: admit_variant(st, bind_source=False, bind_event=False)),
          "| equiv:", outcome(st.admit) == outcome(lambda: admit_variant(st)))
print("--- S-C: primary tray from X+M")
for X in (0, 12345, -777):
    base = C.State.ingest(cfg, X, "ctl", 0); foreign = C.State.ingest(cfg, X + M, "foreign", 0)
    st = base.but(g=foreign.g, lanes={**base.lanes, **{p: foreign.lanes[p] for p in S6}})
    print(X, "values equal:", st.g.val == base.g.val and all(st.lanes[p].val == base.lanes[p].val for p in S6),
          "| contract:", outcome(st.admit), "| no-binding:", outcome(lambda: admit_variant(st, bind_source=False, bind_event=False)))
print("--- S-A: coprime reading, equal value (X' = X + c*k)")
base = C.State.ingest(cfg, 12345, "ctl", 0)
for k in (1, -2, 5):
    for name, c, mk in [("adj", 30031, lambda f: base.but(adj=f.adj)), ("low", 30029, lambda f: base.but(low=f.low)),
                     ("sis37", 37, lambda f: base.but(sis={**base.sis, 37: f.sis[37]})), ("ext17", 17, lambda f: base.but(lanes={**base.lanes, 17: f.lanes[17]}))]:
        f = C.State.ingest(cfg, 12345 + c * k, "foreign", 0)
        st = mk(f)
        print(k, name, "| contract:", outcome(st.admit), "| no-binding:", outcome(lambda: admit_variant(st, bind_source=False, bind_event=False)),
              "| source-only:", outcome(lambda: admit_variant(st, bind_event=False)), "| event-only:", outcome(lambda: admit_variant(st, bind_source=False)))
print("--- S-D: stale event")
for name, c, mk in [("adj", 30031, lambda b, m: m.but(adj=b.adj)), ("sis73", 73, lambda b, m: m.but(sis={**m.sis, 73: b.sis[73]})), ("ext19", 19, lambda b, m: m.but(lanes={**m.lanes, 19: b.lanes[19]}))]:
    moved = base.step_add(c, 1)
    st = mk(base, moved)
    print(name, "value equal:", True, "| contract:", outcome(st.admit), "| no-binding:", outcome(lambda: admit_variant(st, bind_source=False, bind_event=False)),
          "| source-only:", outcome(lambda: admit_variant(st, bind_event=False)), "| event-only:", outcome(lambda: admit_variant(st, bind_source=False)))
