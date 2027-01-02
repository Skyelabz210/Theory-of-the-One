"""New cross-chart tests. Local predeclared hypotheses in this docstring:
- Source readings (36,584) recover mod72, mod73, and K72 mod73.
- Translations +584,+1460 preserve mod73 and have stated winding carry rules.
- Multiplication by 73 flips only the 37 coordinate in the 36x37 chart, but
  collapses mod73 and hence is not an involution on the joint 72x73 chart.
- Four-year holder 1460 returns 365 and half-turns 584.
Run signed checks over a full common period of (36,37,584).
The source integer is an oracle; the operators use authentic source readings.
"""
from math import gcd,lcm
from collections import Counter
P=lcm(36,37,584)
assert P==194472 and lcm(36,584)==72*73==5256
states=set(); flips=set(); bdist=Counter(); kcarry=Counter(); steps=0
for x in range(-P//2,P//2):
    r=x%36;t=x%584;s=x%37
    assert (t-r)%4==0
    bit=((t-r)//4)%2
    u=r+36*bit
    v=t%73
    k=(u-v)%73
    assert u==x%72 and v==x%73 and k==(x//72)%73
    states.add((r,t));bdist[bit]+=1
    # x -> 73*x as an action on the original 36x37 phase chart.
    xr=(73*x)%1332
    assert xr%36==r and xr%37==(-s)%37
    assert xr//36%37==(2*r-((r-s)%37))%37
    assert (73*73*x-x)%1332==0
    flips.add((73*x)%5256)
    for D,q in [(584,8),(1460,20)]:
        ux=(x+D)%72; vx=(x+D)%73
        kx=(ux-vx)%73
        carry=int(u+q>=72)
        assert ux==(u+q)%72 and vx==v
        assert kx==(k+q+carry)%73
        assert (x+D)//72-x//72==q+carry
        kcarry[(D,carry)]+=1
        assert (x+D)%37==(s-q)%37
        steps+=1
    y=x%1460; phase=x%365;sheet=y//365
    assert sheet in (0,1,2,3)
    assert (phase+sheet)%4==x%260%4==t%4==x%11960%4
    assert (x+1460)%365==phase
    assert (x+1460)%584==(t+292)%584
assert len(states)==5256 and len(flips)==72
assert (73*0)%5256==(73*72)%5256 and 0%73!=72%73
print('common period',P,'states_36_584',len(states),'signed_sources',P,'translation_cases',steps)
print('parity_sheet_counts',dict(bdist))
print('winding_carry_counts',dict(kcarry))
print('73_multiplier_image_size_5256',len(flips),'collision 0 and 72')
