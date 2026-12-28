# Reading note: status words here are check states, not verdicts. Every result stays active.
"""T5: where the fluid chart's poles come from at p = 11 and p = 29. Exact integers.
Instruments pchart.Chart (copied unchanged from CRAM-Prime11-Step2050-sweeps) by
re-deriving the per-step density valuations r_i = v_p(BACK*p^e + d_i) before each advance."""
import os, sys, json, importlib
sys.path.insert(0, sys.argv[1])
p = int(sys.argv[2]); seed = tuple(int(x) for x in sys.argv[3].split(',')); T = int(sys.argv[4])
os.environ['CRAM_P'] = str(p)
C = importlib.import_module('pchart')
assert C.P == p
c = C.Chart(252, 4, seed)
poles = []; npole = 0; reason = 'horizon'
for t in range(T):
    if c.a < 6 or c.contrast_depth < 6: reason = 'depth<width'; break
    if t > 0:
        d, j = C.full(c.x); ring = c.mod
        bg = 0 if c.e >= c.cap else C.BACK * p ** c.e
        r = [C.vp((bg + x) % ring, c.cap) for x in d]; s = [C.vp(x % ring, c.cap) for x in j]
        beta = max([0] + [v - 2*u for v, u in zip(r, s)])
        if beta:
            npole += 1
            if len(poles) < 6: poles.append(dict(t=t, density_val=r, momentum_val=s, beta=beta, a=c.a, e=c.e))
    try: c.advance()
    except ArithmeticError as ex: reason = 'raise:' + str(ex); break
print(json.dumps(dict(p=p, seed=seed, BACK=C.BACK, BACK_mod_p=C.BACK % p,
      seed_densities=[C.BACK + x for x in C.full(seed)[0]], stop_step=c.t, reason=reason,
      poles_counted=npole, first_poles=poles)))
