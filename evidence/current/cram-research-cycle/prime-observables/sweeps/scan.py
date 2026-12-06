"""For one prime: scan small integer pulses for recurrent scale growth within a short horizon (chart only)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pchart as C
import sweep as S
P = C.P
hits = []
for d0 in range(-3, 4):
    for d1 in range(-3, 4):
        for j0 in (-1, 0, 1):
            for j1 in (-1, 0, 1):
                seed = (d0, d1, j0, j1)
                try:
                    r = S.run_chart(252, 6, seed, 1000)
                except Exception as ex:      # constructor / unresolved at start
                    continue
                hits.append((r['e'], r['refusal'], seed, r['reason']))
hits.sort(reverse=True)
print(json.dumps(dict(p=P, n=len(hits), top=hits[:6], nonzero=sum(1 for h in hits if h[0] > 0),
                      ge50=sum(1 for h in hits if h[0] >= 50))))
