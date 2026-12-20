"""Finite positive-scale certificates for the dyadic and ternary budget laws."""

from supplied import fl


def unit_quotient(n, unit, modulus):
    # Small finite check. Multiplication by a unit permutes the residues.
    solutions = [y for y in range(modulus) if (unit*y-n) % modulus == 0]
    assert len(solutions) == 1
    return solutions[0]


def project(x, modulus):
    return unit_quotient(x.numerator, x.denominator, modulus)


def dyadic(state):
    m = 32
    d, j = state[:3], state[3:]
    assert d[0] % 2 == d[1] % 2 == j[0] % 2 == j[1] % 2 == 1
    assert d[2] % 4 == 2 and j[2] % 4 == 0
    q = []
    for i in range(3):
        if i == 2:
            # B=2**a * 10000 is divisible by 512 for a>=5.
            nonlinear = 8 * unit_quotient((j[i]//4)**2, d[i]//2, 4)
        else:
            nonlinear = unit_quotient(j[i]**2, d[i], m)
        q.append((unit_quotient(d[i]-3*j[i], 3, m) + nonlinear) % m)
    ds = [(2*(d[i]+j[i-1]-j[i])+q[i-1]+q[(i+1)%3]-2*q[i]) % m for i in range(3)]
    js = [(2*j[i-1]+q[i-1]-q[(i+1)%3]) % m for i in range(3)]
    return tuple(ds+js)


def ternary(state):
    m = 27
    h, j = state[:3], state[3:]
    d = [h[i-1]-h[i] for i in range(3)]
    g = [unit_quotient(y*y, 2*(270_000+di), m) for y, di in zip(j, d)]
    hs = [(unit_quotient(h[i]+j[i]+j[(i+1)%3], 2, m)+g[i]-g[(i+1)%3]) % m
          for i in range(3)]
    js = [(unit_quotient(h[(i+1)%3]-j[i], 2, m)+g[i-1]-g[(i+1)%3]) % m
          for i in range(3)]
    return tuple(hs+js)


def verify():
    prefix = fl.states(6)
    results = {}
    for prime, modulus, update in [(2, 32, dyadic), (3, 27, ternary)]:
        def exact_seed(t):
            d, j = prefix[t]
            if prime == 2:
                return tuple(project(2**(t+3)*x, modulus) for x in d+j)
            h0 = (d[1]-d[0])/3
            return tuple(project(27*x, modulus) for x in [h0,h0-d[1],h0+d[0]]+j)

        t, seen, patterns = 2, {}, set()
        state = exact_seed(t)
        while state not in seen:
            seen[state] = t
            if t <= 6:
                assert state == exact_seed(t)
            first = state[:3]
            d = first if prime == 2 else tuple((first[i-1]-first[i]) % modulus for i in range(3))
            vals = tuple(fl.vp(x, prime) for x in d+state[3:])
            assert None not in vals
            if prime == 3:
                assert vals[3:] == ((2,1,1) if t % 3 == 0 else (1,0,0))
            patterns.add(vals)
            state = update(state)
            t += 1
        if prime == 2:
            assert (seen[state], t-seen[state]) == (5, 8)
            assert patterns == {(0,0,1,0,0,4)}
        else:
            assert (seen[state], t-seen[state]) == (3, 27)
            assert patterns == {(0,0,0,1,0,0), (0,0,0,2,1,1)}
        results[prime] = {"modulus": modulus, "cycle_entry": seen[state],
                          "period": t-seen[state], "valuation_patterns": sorted(patterns)}
    return results
