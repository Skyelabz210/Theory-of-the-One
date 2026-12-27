"""ramB node D8: the integers past the first lift, admitted at the next lifts as the contract does at the first.

Exec()ed into the harness namespace after cram_ramanujan.py ... d1_squares_transduce.py and ramB_bigtray.py.

Which lifts: the star of the contract is P_0 = 30,030 and P_t = P_(t-1) (P_(t-1) + 1); the lift t has the trays (P_t, P_t + 1, P_t - 1).
The first lift (t = 1) is in the harness; here t = 2, 3, 4, ... .
The admission test, exactly: for the reading of one tray series at one address, State(cfg, lanes, g, sis, adj, low, source, event, star).admit() of the
repository's AGENTS.md, which refuses at O8 (same source and event), T05 (lanes against shell, sisters in lock, lifted shell locked to (M, M + 1)) and
T03f (defect check D_a = 0 on the witness, the sisters, the extension lanes and the low orientation, for the kappa of the star pair); a T03f refusal sends
the reading to the next lift, any other refusal is raised; when it admits, the integer is State.boundary_X() = P_t-reading + P_t * K (K derived at that read).
The judge (the exact integers of the same test by packed big-integer multiplication, outside the tray path) is used only for the comparison afterwards
and to know how far the ladder has to go for a test (the ladder itself goes up one lift at a time while any reading is refused)."""
import time, json, collections


def read_at(B, t, tb, rg, n, src):
    """admission of the reading at address n on the star of lift rg; the lanes, shell, sisters and star pair come from the small trays t"""
    ct = B.ct
    R = ct.Reading
    ev = n
    lanes = {p: R(p, int(t.c[p][n]), src, ev) for p in S6 + EXT}
    g = R(M, int(t.c[M][n]), src, ev)
    sis = {a: R(a, int(t.c[a][n]), src, ev) for a in SIS}
    adj = R(ADJ, int(t.c[ADJ][n]), src, ev)
    low = R(LOW, int(t.c[LOW][n]), src, ev)
    star = tuple(R(mm, int(tb.c[mm][n]), src, ev) for mm in star_moduli(rg))
    st = ct.State(B.cfg, lanes, g, sis, adj, low, src, ev, star)
    try:
        st.admit()
        return st.boundary_X()
    except ct.ContractViolation as v:
        if '(T03f)' not in str(v):
            raise
    return None


def need_rung(B, x, cache={}):
    if not cache:
        P = M
        cache[0] = [P]
        for _ in range(14):
            P = P * (P + 1)
            cache[0].append(P)
    Pt = cache[0]
    t = 0
    while not B.ct._inside(x // Pt[t], Pt[t]):
        t += 1
    return t


def run_test_ladder(B, SIGT, c, pk, bns_cache, maxrung=8):
    """c: a captured test (ids, text, fn, ...); pk: {address: judge integer} of the integers the earlier run could not read at the first lift.
    The test's two sides are run on the small trays and, one lift at a time, on the trays of lift 2, 3, ... (each tray on its own modulus);
    every address is read by the contract; returns the reads and the timings."""
    t0 = time.time()
    tL, tR = c['fn'](B.tns)
    t_small = time.time() - t0
    pending = sorted(pk)
    got = {}
    secs = {}
    refused = collections.Counter()
    bigs = []
    t = 2
    err = None
    while pending and t <= maxrung:
        t1 = time.time()
        mods = star_moduli(t)
        try:
            with with_trays(mods):
                if t not in bns_cache:
                    bns_cache[t] = make_ns(T, SIGT)
                bL, bR = c['fn'](bns_cache[t])
        except Exception as e:           # a helper of the test that assumes int64 trays: named, not hidden
            err = f'lift {t}: {type(e).__name__}: {str(e)[:160]}'
            break
        bigs.append((t, bL))
        secs[t] = round(time.time() - t1, 2)
        for n in list(pending):
            if t == 2:
                rung, X = ladder_read(B, tL, [(2, bL)], n, c['ids'])
            else:
                X = read_at(B, tL, bL, t, n, c['ids'])
                rung = t if X is not None else None
            if rung is None:
                refused[t] += 1
            else:
                got[n] = (rung, X)
                pending.remove(n)
        t += 1
    return dict(got=got, pending=pending, secs=secs, t_small=round(t_small, 2), refused=dict(refused), err=err)
