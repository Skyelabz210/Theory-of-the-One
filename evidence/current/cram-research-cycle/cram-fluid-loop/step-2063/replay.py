"""Replay exact full-packet sensitivity at the first prime-11 chart refusal."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'prime-observables' / 'bundle'))
from chart import Chart, full, vp

P = 11

def out(x, e, beta, width):
    """Independent modular evaluator of a scaled state (no full fractions)."""
    M = P**width
    d, j = full(x)
    gs = []
    for D, J in zip(d, j):
        rho = 10000*P**e + D
        v = vp(rho, width+e+1000)
        unit = rho//P**v
        if beta >= v:
            numerator = P**(beta-v)*J**2
        else:
            s = P**(v-beta)
            assert J**2 % s == 0
            numerator = J**2//s
        gs.append(numerator*pow(2*unit, -1, M)%M)
    g0,g1,g2 = gs
    B = P**beta
    h, v6 = pow(2,-1,M), pow(6,-1,M)
    d0,d1,d2 = d
    j0,j1,j2 = j
    y = [B*h*(d0+j2-j1)+g1+g2-2*g0,
         B*h*(d1+j0-j2)+g0+g2-2*g1,
         B*(v6*(d2-d1)-h*j0)+g2-g1,
         B*(v6*(d0-d2)-h*j1)+g0-g2]
    return [v%M for v in y], [(gs[i]-gs[2])%M for i in (0,1)]

def replay(cap,target):
    c = Chart(cap,4)
    while c.t < 2062:
        c.advance()
        assert min(c.a,c.contrast_depth) >= target
        if c.t in (2050,2053,2062):
            print(json.dumps(dict(cap=cap, checkpoint=c.t, field=c.a,
                                  contrast=c.contrast_depth, bump=c.last_beta)))
    x,a,e = c.x[:],c.a,c.e
    b = c.basis[:]
    rho,j = full(x)
    r = [vp(10000*P**e+d,cap) for d in rho]
    s = [vp(v,cap) for v in j]
    c.advance()
    Y,G = out(x,e,c.last_beta,target)
    assert (Y,G) == ([z%P**target for z in c.x], [z%P**target for z in c.contrast])
    row = []
    found = False
    for v in b + [[P**4*int(i==j) for i in range(4)] for j in range(4)]:
        z = [xj+P**a*vj for xj,vj in zip(x,v)]
        ds,js = full(z)
        assert [vp(10000*P**e+d,cap) for d in ds] == r
        assert [vp(u,cap) for u in js] == s
        yy,gg = out(z,e,c.last_beta,target)
        diffs = [(v-u)%P**target for v,u in zip(yy+gg,Y+G)]
        assert all(n % P**(target-1) == 0 for n in diffs)
        scaled = [n//P**(target-1) for n in diffs]
        found |= any(scaled)
        row.append([v,scaled])
    assert found and min(c.a,c.contrast_depth)==target-1
    assert (a,e,r,s,c.last_beta) == (target,502,[1,0,0],[0,0,0],1)
    assert b == [[1,1166,9038,8866],[0,1331,2662,2662]]
    assert row[0][1] == [1,5,0,5,5,0]
    assert not any(any(delta) for _,delta in row[1:])
    print(json.dumps(dict(cap=cap,target=target,input_step=2062,
                          input_depth=a,input_scale=e,val_rho=r,val_J=s,
                          output_depth=c.a,contrast_depth=c.contrast_depth,
                          output_bump=c.last_beta,generators_and_digit_deltas=row)))

if __name__ == '__main__':
    replay(252,6)
    replay(390,144)
