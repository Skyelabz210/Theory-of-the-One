"""Per-pole classification: chart's charged loss vs measured true consumption increment."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pchart as C, oracle as O
P = C.P
seed = tuple(int(x) for x in sys.argv[1].split(',')); cap = 252; T = int(sys.argv[2])
lo = O.run(P, seed, 320, T, C.BACK); hi = O.run(P, seed, 1200, T, C.BACK)
cons = [320 - O.agree(a[1], b[1], P, 320) for a, b in zip(lo, hi)]
c = C.Chart(cap, 4, seed)
stats = {}
for t in range(T):
    if t > 0:
        d, j = C.full(c.x); ring = c.mod
        bg = 0 if c.e >= cap else C.BACK * P ** c.e
        r = [C.vp((bg + x) % ring, cap) for x in d]; s = [C.vp(x % ring, cap) for x in j]
        beta = max([0] + [v - 2 * u for v, u in zip(r, s)])
        loss = max([0] + [2 * (v - u) - beta for v, u in zip(r, s)])
        act = [i for i in range(3) if s[i] < cap]                 # planes whose momentum is not zero
        vv = tuple(sorted(set(r[i] for i in act)))
        kind = ('uniform' if len(vv) == 1 and vv[0] > 0 else 'none' if max(r[i] for i in act) == 0 else 'mixed') if act else 'static'
        if beta or loss:
            k = stats.setdefault(kind, [0, 0, 0])
            k[0] += 1; k[1] += loss; k[2] += cons[t + 1] - cons[t]
    c.advance()
print(json.dumps(dict(p=P, seed=seed, steps=T, by_kind={k: dict(poles=v[0], chart_loss=v[1], true_consumption=v[2]) for k, v in stats.items()},
                      chart_total_loss=cap - c.a, true_total=cons[T])))
