"""First step at which a naive W=N digit ring evolution (independent oracle) has fewer than w correct digits,
measured against a ring 300 digits wider. Compared with the chart's refusal step."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pchart as C, oracle as O, sweep as S
P = C.P
N, w, T = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
for tok in sys.argv[4].split(';'):
    seed = tuple(int(x) for x in tok.split(','))
    ch = S.run_chart(N, w, seed, T)
    lo = O.run(P, seed, N, T)
    hi = O.run(P, seed, N + 300, T)
    tref = None
    n = min(len(lo), len(hi))
    for t in range(n):
        if lo[t] is None or hi[t] is None:
            tref = ('unresolved', t); break
        if O.agree(lo[t][1], hi[t][1], P, N) < w:
            tref = t; break
    print(json.dumps(dict(p=P, seed=seed, N=N, w=w, chart_refusal=ch['refusal'], chart_reason=ch['reason'],
                          naive_ring_refusal=tref, horizon=T, steps_checked=n)), flush=True)
