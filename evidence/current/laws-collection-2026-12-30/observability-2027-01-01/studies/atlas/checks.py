from compile_atlas import *
from cram import *
from itertools import accumulate,permutations
from random import Random
stats={}
def test_opening():
    ref=[]
    offsets={}
    for l in open('opening_checks.txt'):
        i,j,*obs=l.split()
        n,j=int(i),int(j)-1
        k='A'+i.zfill(2)
        if n==10:
            group=[('a',0,'b',0),('a',1),('b',1),('a',2),('b',2),('a',3,'b',3),('a',4),('b',4)][j]
        elif n==29: group=('a' if j<10 else 'b',j%5)
        else: group=('',j%programs[k]['repeat'])
        for z in range(0,len(group),2):
            key,idx=k+group[z],group[z+1]
            p=programs[key]
            offset=offsets.get((key,idx),0)
            for a in (obs[z:z+2] if n==10 else obs):
                expected=tuple(map(int,a.split('.')))
                d=idx*sum(p['word'])+sum(p['word'][:offset])
                v=dated(p,State.literal(d),State.literal(0))
                ref.append(dict(key=key,source_line=j+1,row=idx+1,position=offset+1,observed=a,predicted='%d.%d'%v,match=v==expected))
                offset+=1
            offsets[key,idx]=offset
    write('opening_comparison.csv',ref)
    stats['opening']={'labels':len(ref),'matches':sum(x['match'] for x in ref),'exceptions':dict(Counter(x['key'] for x in ref if not x['match']))}
    assert all(offsets[k,j]==len(p['word']) for k,p in programs.items() if k.startswith('A0') or k.startswith('A') and k[1].isdigit() for j in range(p['repeat']) if p['word'])
test_opening()
print(stats)
assert stats['opening']==dict(labels=1300,matches=1289,exceptions={'A19':5,'A29a':5,'A35':1})
assert [i for i in range(1,53) if i%20==9 and i%13==0]==[]
assert [i for i in range(260) if i%20==9 and i%13==0]==[169]
for r in rows('opening_comparison.csv'):
    if r['key']=='A29a' and r['position']=='1':
        assert int(r['observed'].split('.')[1])==(int(r['predicted'].split('.')[1])+11)%20+1
assert len({f['supplied_scan_index'] for f in faces})==78
P=lcm(M,13432)
Q=lcm(P,10800)
assert (P,Q)==(201681480,18151333200)
assert not any(all(lcm(P,a)%t==0 for t in (7280,14040,109200)) for a in range(1,10800))
for t,w in W.items():
    assert (sum(w)-1)%t==0
    assert all(x*y%t==0 for x,y in zip(w,(M,13432,10800)))
stats['ports']=len(W)
stats['widths']=[P,Q]
write('ports.csv',[dict(port=t,r=w[0],s=w[1],b=w[2],missing=t//gcd(P,t)) for t,w in sorted(W.items())])
for t in (702,2340,4680,7280,14040,109200):
    assert len({State.literal(P*k).read(t) for k in range(90)})==t//gcd(P,t)
    try: State.literal(0,False).read(t)
    except ValueError: pass
    else: raise AssertionError('unobservable')
for x in [(1,0),(0,0,30),(0,0,8),(0,0,10800),(30030,0),(-1,1)]:
    try: State(*x)
    except ValueError: pass
    else: raise AssertionError('bad ingestion')
stats.update(positions=len(faces),numeric_faces=sum(bool(f['live']) for f in faces),records=len(programs),runnable=sum(bool(p['word']) for p in programs.values()),status=dict(Counter(p['status'] for p in programs.values())))
trace=[]
for k,p in programs.items():
    if not p['word']: continue
    initial=q=State.literal(seed(p))
    for pc,d in enumerate(words(p)):
        c,s=dated(p,q,initial)
        q=q.add(d)
        x=seed(p)+sum(words(p)[:pc+1])
        assert all(q.read(t)==x%t for t in W)
        trace.append(dict(key=k,step=pc+1,row=pc//len(p['word'])+1,col=pc%len(p['word'])+1,pre_number=c or '',pre_sign=days[s-1] if s else '',delta=d,r=q.r,s=q.s,b=q.b,H=q.read(365),E=q.read(11960),V=q.read(584),mars=q.read(780),address=q.address()))
    assert q==execute(initial,p) and execute(q,p,True)==initial
    for wide in (True,False):
        for x in (-10**70,-1,0,201681479,10**60+81):
            u=State.literal(x,wide)
            assert execute(execute(u,p),p,True)==u
            assert execute(u,p)==State.literal(x+p['span'],wide)
stats['instructions']=len(trace)
write('trace.csv',trace)
rng=Random(71029)
for j in range(10000):
    x,y,z=[rng.randrange(-10**35,10**35) for _ in range(3)]
    u,v,w=map(State.literal,(x,y,z))
    assert w.mac(u,v)==State.literal(z+x*y) and w.mac(u,v).mac(u,v,-1)==w
stats['mac_cases']=10000
# One route run dispatches each record once on a separate context.
seen=set()
dispatch=[]
for f in faces:
    new=[k for k in f['keys'] if k not in seen and programs[k]['word']]
    dispatch.append(dict(slot=f['slot'],id=f['id'],enter=' '.join(new),shared=' '.join(k for k in f['keys'] if k in seen),unresolved=' '.join(k for k in f['keys'] if not programs[k]['word'])))
    seen.update(new)
assert len(seen)==stats['runnable']
write('dispatch.csv',dispatch)
bounds=[(53,6),(54,13),(55,18),(56,22),(57,26),(58,30),(51,36),(52,40),(53,45),(54,50),(55,58),(56,62),(57,67),(58,69)]
for i,(r,d,total) in enumerate(zip(eclipse,E*3,accumulate(E*3)),1):
    assert int(r['index'])==i and int(r['reference'])==total and int(r['interval'])==d
    r['location']=str(next(p for p,stop in bounds if i<=stop))+('a' if i<=30 else 'b')
assert len(eclipse)==69 and total==11958
write('eclipse_checked.csv',eclipse)
stats['lunar']={'entries':69,'last':total,'difference':11960-total,'marked':sum(bool(r['interval_mark'] or r['total_mark']) for r in eclipse)}
def ends(k):return list(accumulate(words(programs[k])))
assert ends('V1')[19::20]==ends('V0')
assert ends('A38')[9::10]==ends('M2')==ends('M1')==ends('M3')[3::4]
assert ends('T54')[-1]==ends('M2')[8]==ends('A38')[89]==702
assert ends('Q91')[-1]==ends('T65')[-1]==ends('FLOOD')[-1]==1820
assert ends('Q4')[-1]==ends('H24')[-2]==7280
assert ends('JOIN')[-1]==ends('H24')[-1]==ends('E0')[-1]==11960
assert ends('AB')[12::13]==ends('BA')[12::13]==[91,182]
stats['equal_relative_offsets_AB_BA']=[i+1 for i,(a,b) in enumerate(zip(ends('AB'),ends('BA'))) if a==b]
assert ends('D30')[-1]*2==4680 and ends('T702')[-1]==3*4680
assert [i for i in range(18980) if i%260==65 and i%365==0]==[4745]
assert [i for i in range(1,4681) if i%780==0 and i%584==8]==[4680]
assert 10*144000+17*7200+13*360+12*20+12==1567332
anchor=State.literal(1567314)
edge=anchor.add(1820)
first=edge.add(1)
assert [a.date() for a in (anchor,edge,first)]==[(4,12),(4,12),(5,13)]
assert [a.read(365) for a in (anchor,edge,first)]==[4,364,0]
assert [n for n in range(52) if first.add(365*n).date()==(10,13)]==[44]
assert [n for n in range(52) if first.add(365*n).date()[1]==13 and first.add(365*n).read(11)==first.read(11)]==[0,44]
assert (first.add(44*365).read(584)-first.read(584))%584==292
assert len({first.add(365*i).date() for i in range(52)})==52
for i in range(52):
    for j in range(52):
        u=first.add(365*i)
        w=u.add(4745*(j%4)+14600*(j%13))
        v=u.add(365*j)
        assert v.read(18980)==w.read(18980)
        assert (w.read(584)-v.read(584))%584 in [0,292]
        assert (w.address()-u.address())%52==j
stats['address_pairs']=2704
controls=[[13,2,11,20,2,6,15,19],[18,7,16,5,7,11,20,4],[3,12,1,10,12,16,5,9],[8,17,6,15,17,1,10,14]]
ref=[(c,s) for ss in controls for c,s in zip([10,6,2,11,13,4,13,4],ss)]
ln=[]
for i,(c,s) in enumerate(ref):
    x,y=[first.add(44*365+sum(words(programs[k])[:i])) for k in ('ROW','LIFT')]
    assert x.date()==y.date()==(c,s)
    assert y==anchor.add(sum(words(programs['LINK'])[:13+i]))
    assert x.read(780)==y.read(780)
    assert y.delta_coords(x)==(i//8,i//8)
    ln.append(dict(row=i//8+1,col=i%8+1,edited=c,raw=11 if i==16 else c,sign=days[s-1],short_H=x.read(365),lift_H=y.read(365),short_E=x.read(11960),lift_E=y.read(11960),short_V=x.read(584),lift_V=y.read(584),common_780=x.read(780)))
write('row_comparison.csv',ln)
stats['four_rows']={'edited':32,'with_11':31,'annual_steps':44,'stride':4745,'preserving_H':[r['lift_H'] for r in ln[::8]],'short_H':[r['short_H'] for r in ln[::8]]}
pairs=set()
for n in range(23*73):
    z=anchor.add(n*4680)
    a,b=z.delta_coords(anchor)
    assert (a,b)==(n%23,n%73)
    assert (438*a+1242*b)%1679==n
    pairs.add((a,b))
assert len(pairs)==1679
assert anchor.add(1679*4680).s==anchor.s and anchor.add(1679*4680)!=anchor
assert len({anchor.add(i*4680).s for i in range(1679)})==1679
for n in [1,8,260,780,520]:
    try: anchor.add(n).delta_coords(anchor)
    except ValueError: pass
    else: raise AssertionError('invalid orbit')
stats['difference_pairs']=len(pairs)
stats['difference_orders']={t:t//gcd(t,4680) for t in [260,780,584,11960,13432,P,Q]}
stats['difference_cycles']=dict(short=260,long=18980)
save('checks.json',stats)
print(json.dumps(stats,indent=2))
alt=[]
for k in ('RAW19','A19','ALT19','SPLIT19'):
    a,b=programs[k]['word']
    for j,obs in enumerate([19,11,3,15,7]):
        c,s=dated(programs[k],State.literal(52*j+a),State.literal(0))
        alt.append(dict(key=k,reset_row=j+1,mid_number=c,mid_sign=s,match_number=c==13,match_sign=s==obs,closes=a+b==52))
write('A19_alternatives.csv',alt)
assert all(r['match_sign']==(r['key'] in ('ALT19','SPLIT19')) and r['match_number']==(r['key'] in ('A19','SPLIT19')) for r in alt)
# A 1,560 offset has the same projected form as some full 4,680 shifts but is outside their extended orbit.
assert gcd(4680,P)==1560 and gcd(4680,Q)==4680
assert anchor.add(1560).delta_coords(anchor)==(8,49)
assert anchor.add(1560).read(4680)!=anchor.read(4680)
assert all(anchor.add(n*4680).read(4680)==anchor.read(4680) for n in range(1679))
# Distinguish the two elapsed paths by either H or the 23/73 pair.
assert [(i*4680)%584 for i in range(4)]==[0,8,16,24]
assert [(i*4680)%11960 for i in range(4)]==[0,4680,9360,2080]
assert [i for i in range(1,37961) if not i%260 and not i%365 and not i%584]==[37960]
# Cross-table equality at arbitrary signed origins, including wide and base-only configurations.
assert 2804100%18980==14040
assert [j for j in range(4) if (2804100-j*4680)%18980==0]==[3]
for w in (False,True):
    for x in range(-300,301):
        start=State.literal(x,w)
        refstate=execute(start,programs['P31'])
        assert execute(start,programs['BUILD31'])==execute(start,programs['ALT31'])==refstate
        z=start
        for _ in range(147): z=execute(z,programs['LIFT'])
        for d in words(programs['LIFT'])[:24]: z=z.add(d)
        for d in reversed(words(programs['ROW'])[:24]): z=z.add(-d)
        assert z==refstate
stats['F31']={'origins':601,'configurations':2,'direct':2804100,'residues':[11310,10244,6900],'possible_residuals':[j*4680 for j in range(4)]}
assert State.literal(2804100)==State(11310,10244,6900)
save('checks.json',stats)
from route import dispatch as bearer,whole,linked
assert all(whole(wide)[1]==stats['instructions'] for wide in [False,True])
arr=[]
for i in range(18980):
    x=State.literal(i)
    f=bearer(x)
    if i%365:assert f is None
    else:
        n,a=x.date()
        assert f=={13:'F25',18:'F26',3:'F27',8:'F28'}[a]
        assert x.add(-1).date()[1]==a-1
        arr.append(dict(address=x.address(),face=f,number=n,outgoing=days[a-2],incoming=days[a-1],rank=x.read(11),V=x.read(584)))
assert Counter(r['face'] for r in arr)==dict.fromkeys(['F25','F26','F27','F28'],13)
write('dispatch52.csv',arr)
assert [f for pc,x,f in linked(anchor) if pc in (13,21,29,37,45)]==['F25','F26','F27','F28','F25']
stats['dispatch']={'tested':18980,'enabled':52,'per_face':13}
save('checks.json',stats)
