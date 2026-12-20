"""Independent physical-coordinate controls for the shared and split producers."""

from fractions import Fraction

from supplied import fl
from producer import Split, Work, budget, execute, power, quotient, triple, val


def mod_fraction(x, m):
    # Only the independent physical reference uses modular inverses.
    return x.numerator*pow(x.denominator,-1,m) % m


def physical_trace(p, horizon, width, seed=(1,-1)):
    """Direct collide-and-stream with an explicit physical scale and guarded digits."""
    mod = p**width
    d = [seed[0] % mod,seed[1] % mod,(-sum(seed)) % mod]
    j = [0,0,0]
    a, rows = 0, []
    for _ in range(horizon+1):
        rho = [(10_000*p**a+v) % mod for v in d]
        assert 0 not in rho
        r = [val(v,p,width) for v in rho]
        s = [val(v,p,width) for v in j]
        beta = max(0,*(v-2*w for v,w in zip(r,s)))
        gaps = [v-w for v,w in zip(r,s)]
        loss = max(0,*(2*z-beta for z in gaps),*(z-beta for z in gaps))
        width -= loss
        assert width >= 5
        mod = p**width
        g = []
        for ji,ri,si,rr in zip(j,r,s,rho):
            if ji == 0:
                g.append(0)
            else:
                g.append((p**(beta+2*si-ri) * (ji//p**si)**2
                          * pow(2*(rr//p**ri),-1,mod)) % mod)
        rows.append((a,beta,(g[0]-g[2]) % p**5,(g[1]-g[2]) % p**5))
        bump = p**beta
        q = [(bump*(di-3*ji)*pow(6,-1,mod)+gi) % mod for di,ji,gi in zip(d,j,g)]
        plus = [qi+bump*ji for qi,ji in zip(q,j)]
        rest = [bump*di-qi-ui for di,qi,ui in zip(d,q,plus)]
        d = [(plus[i-1]+rest[i]+q[(i+1)%3]) % mod for i in range(3)]
        j = [(plus[i-1]-q[(i+1)%3]) % mod for i in range(3)]
        a += beta
    return rows


def terminal_widths(p, horizon, shared_start, split_start):
    state = Split((1,-1),(0,0),0,1,split_start,split_start)
    spent = 0
    work = Work()
    for _ in range(horizon):
        width = state.densities(p)[0]
        state = state.advance(p,work)
        spent += width-state.nw
    _, _, r = state.densities(p)
    s = [val(x,p,state.nw) for x in triple(state.j,power(p,state.nw))]
    beta = max(0,*(ri-2*si for ri,si in zip(r,s)))
    return {"shared_shifts": spent, "shared_numerator_digits": shared_start-spent,
            "shared_denominator_unit_digits": shared_start-spent-state.a,
            "split_numerator_digits":state.nw, "split_denominator_unit_digits":state.uw,
            "density_orders": r, "momentum_orders_or_lower_bounds":s,
            "required_pressure_unit_digits_by_plane": [max(0,5-beta-2*s[i]+r[i]) if i in (0,2) else 0
                                                       for i in range(3)]}


def source_benchmarks():
    horizons = {11:(18,100,256,512,1000),29:(512,)}
    results = []
    for p, checks in horizons.items():
        ref = physical_trace(p,max(checks),512)
        for T in checks:
            row = {"prime":p,"step":T}
            for kind in ("shared","split"):
                for strict in (True,False):
                    name = kind+("_all" if strict else "_contrast")
                    row[name] = budget(kind,p,T,strict)
                    if not strict:
                        assert row[name]["output"] == ref[T][:3]
                    # The small source is checked against a wider cold start as well.
                    wider = execute(kind,p,T,row[name]["minimum"]+9,strict=strict)
                    assert wider.ok and wider.detail == row[name]["output"]
            row["terminal_widths"] = terminal_widths(p,T,row["shared_contrast"]["minimum"],
                                                     row["split_contrast"]["minimum"])
            results.append(row)
    # Reproduce the two separating reads from the preceding analysis from integer residues.
    bridges = []
    for exponent,T,pair,expected in [(6,17,(0,2),(78316,19752)),(7,20,(1,2),(59354,132559))]:
        recovered = []
        for eps in (Fraction(0),Fraction(11**exponent,1+11**(exponent+2))):
            # This denominator is 1 modulo 11. Read its compatible source digits.
            offset = quotient(eps.numerator,eps.denominator,11,32,Work())
            run = execute("split",11,T,32,seed=(1+offset,-1),pair=pair)
            assert run.ok
            recovered.append(run.detail[2])
        assert tuple(recovered) == expected
        bridges.append({"step":T,"planes":pair,"reference_and_neighbor":recovered})
    return {"budgets":results,"prior_contrast_controls":bridges}


def regular_step(d, j, background, mod, halves, sixths):
    rho = [(background+di) % mod for di in d]
    g = [ji*ji*pow(2*ri,-1,mod) % mod for ji,ri in zip(j,rho)]
    dn = [((d[i]+j[i-1]-j[(i+1)%3])*halves + g[i-1]+g[(i+1)%3]-2*g[i]) % mod
          for i in range(3)]
    jn = [(-j[i]*halves+(d[i-1]-d[(i+1)%3])*sixths+g[i-1]-g[(i+1)%3]) % mod
          for i in range(3)]
    return dn, jn


def regular_seed(p, exponent, start, digits):
    m = p**digits
    fields = fl.states(start)[start]
    return [[mod_fraction(p**exponent*x,m) for x in group] for group in fields]


def staircases():
    cycles = {}
    for p,exponent,start in [(5,4,2),(7,1,2),(13,1,3)]:
        d,j = regular_seed(p,exponent,start,1)
        t, seen = start, {}
        while tuple(d+j) not in seen:
            # Every normalized density is a unit, hence the physical exponent stays exact.
            assert all(di % p for di in d)
            seen[tuple(d+j)] = t
            d,j = regular_step(d,j,10_000*p**exponent,p,pow(2,-1,p),pow(6,-1,p))
            t += 1
        entry = seen[tuple(d+j)]
        cycles[p] = [entry,t-entry]
    assert cycles == {5:[3,4],7:[2,12],13:[3,60]}

    results = []
    # Each date was first found by letting the existing 200,000-step budget run to refusal.
    for p,old,spent,exponent,start,record in [(5,16,4,4,2,257091),(7,10,0,1,2,690836)]:
        low = execute("shared",p,record,old,strict=True)
        high = execute("shared",p,record,old+1,strict=True)
        assert not low.ok and low.step == record and high.ok
        # Independent search in physical coordinates from the exact short prefix.
        threshold = p**(old-spent)
        digits = old-spent+2
        mod = p**digits
        d,j = regular_seed(p,exponent,start,digits)
        halves, sixths = pow(2,-1,mod), pow(6,-1,mod)
        for t in range(start,record+1):
            if any(ji % threshold == 0 for ji in j):
                break
            d,j = regular_step(d,j,10_000*p**exponent,mod,halves,sixths)
        assert t == record and all(dv % p for dv in d)
        pattern = [val(x,p,digits) for x in d+j]+[exponent]
        assert max(pattern) == old-spent and spent+max(pattern)+1 == old+1
        results.append({"p":p,"previous_budget":old,"first_exit":t,"new_budget":old+1,
                        "reason":low.detail,"S":spent,"normalized_orders":pattern})
    return {"regular_cycles_entry_and_period":cycles,"first_exits_beyond_200000":results}


def strict_laws():
    checks = []
    for p in (2,3):
        for t in (1,2,3,4,5,6,99,100,3000):
            if t == 1:
                costs = (6,6) if p == 2 else (4,4)
            elif p == 2:
                costs = (2*t+8,t+9)
            else:
                costs = (t+7,t+5+int(t % 3 == 0))
            for kind,n in zip(("shared","split"),costs):
                good = execute(kind,p,t,n,strict=True)
                short = execute(kind,p,t,n-1,strict=True)
                assert good.ok and not short.ok
            checks.append({"p":p,"T":t,"shared":costs[0],"split":costs[1]})
    return checks
