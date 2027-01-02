"""Reproduce independent extension and scoped empirical controls. Python 3.10+."""
from pathlib import Path
from math import gcd,lcm,comb
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
import csv, sys
from random import Random
from theory.closure import Closure,winding_classes,winding_on_window
from dccms.venus_mechanics import schedule,verify_schedule,transport
from inputs.latest_contract import Config,State,Reading,ContractViolation,run_controls,M
ROOT=Path(__file__).parent
def read(name): 
    with (ROOT/'inputs'/name).open(newline='') as f: return list(csv.DictReader(f))
def ok(label,condition,detail=''):
    if not condition: raise AssertionError(label)
    print('PASS',label,detail)
def refuses(f):
    try: f()
    except (ValueError,ContractViolation): return True
    return False
# R1 Generalized closure defect, with brute-force closure times and solution classes.
count=0; locked=0; states=0; no_lock=0
for T in range(2,201):
    for P in range(2,701):
        c=Closure(P,T); s,f,h=c.s,c.f,c.h
        assert c.period==P*(P+1)*h
        assert c.seat*c.flank==T*c.period
        assert c.null_count()==next(k for k in range(1,T+1) if k*(P+1)%T==0)
        assert c.flank==s*h*(P+1)
        assert c.locked==(P*(P+1)%T==0)
        count+=1
        if c.locked:
            locked+=1
            # Independent signed witnesses, including period aliases.
            for x in [0,T,-T,c.period-T,c.period,c.period+T]:
                n,j=c.coordinates(x%P,x%(P+1))
                assert (n*c.seat-j*c.flank-x)%c.period==0
                states+=1
        else:
            assert refuses(lambda:c.coordinates(0,0))
            no_lock+=1
ok('general closure defect', count==139101, f'{count} pairs, {locked} locked, {no_lock} refusals, {states} signed witnesses')
# Exact bijections on key shells, including untested 819.
for P in (36,364,584,819):
    c=Closure(P,260)
    if not c.locked:
        print('NO FULL LOCK',P,'h',c.h); continue
    A,B=P//c.s,(P+1)//c.f
    classes=set()
    for x in range(0,c.period,260):
        n,j=c.coordinates(x%P,x%(P+1))
        assert (n*c.seat-j*c.flank-x)%c.period==0
        classes.add((n,j))
    ok(f'coordinate bijection P={P}',len(classes)==A*B,f'A={A} B={B} classes={len(classes)} seat={c.seat} flank={c.flank} rung={c.period}')
c=Closure(584,260)
ok('off-lock coordinate mutant',refuses(lambda:c.coordinates(1,0)) and refuses(lambda:c.coordinates(0,1)))
# Carry and witness: no stored winding; quotient used only as offline oracle.
q=0; rng=Random(20261231)
for P in (36,116,364,584,819,2392,30030):
    for x in [*range(-2*P,2*P,max(1,P//17)),*(rng.randrange(-10**15,10**15) for _ in range(1000))]:
        for d in (-5,-1,1,4,13):
            y=x-d*(P+1); g=x%P
            assert y//P-x//P==-d+(g-d)//P
            kl,ku=winding_classes(P,y%(P-1),y%P,y%(P+1))
            assert (kl,ku)==(y//P%(P-1),y//P%(P+1))
            lo=y//P-(P//2)
            assert winding_on_window(P,y%(P-1),y%P,y%(P+1),lo,lo+P+1)==y//P
            q+=1
ok('signed carry wrap and window read',q>35000,f'{q} signed step checks')
ok('lower flank mutant and oversized window refuse', refuses(lambda:winding_on_window(584,1,0,0,0,585)) and refuses(lambda:winding_on_window(584,0,0,0,0,586)))
print('shadow collision P=584: X=0 vs X=341640 -> same 584/585; lower=',341640%583)
assert 341640%583==2
# Grid transposition and third shell closure: derived from integer layout, not glyph intent.
grid_count=0
for stations in range(1,131):
    H=4*stations
    for row in range(5):
        seats={13*(i+stations*(row+5*col))%H for i in range(stations) for col in range(4)}
        assert (len(seats)==H)==(gcd(stations,13)==1)
        grid_count+=1
ok('grid row bijection iff station count coprime to 13',grid_count==650)
assert 7*13*4==364 and 9*13*5==585
assert lcm(7*13,9*13)==819 and lcm(1820,2340)==20*819==16380
ok('transposed 7/9 grids and 819 bridge',True,'1820=7*260, 2340=9*260, 16380=63*260')
# General carry seam witness: 584/585 pair period aliases unless 583 is present.
for P in (36,364,584,819,30030):
    R=P*(P+1)
    assert R%(P-1)==2%(P-1) and R%P==R%(P+1)==0
ok('flank shadow distinguishes one full rung alias',True)
# F7/partial lock (the least multiple is exploratory, not evidence of documented use).
for p in (116,117,148,177,178,364,378,399,584,780,819,2392,6585,11960):
    c=Closure(p,260)
    k=next(k for k in range(1,261) if Closure(p*k,260).locked)
    print('period',p,'split',c.s,c.f,'missing',c.h,'null steps',c.null_count(),'closure',c.flank,'least multiple shell',k*p,'multiplier',k)
# F3: mechanical alternative-list sensitivity, published Van Stone day amounts, no years or lunations.
L={116,117,236,250,260,360,364,365,378,399,400,520,584,585,780,819,900,1800,1820,2340,2392,2920,3276,3600,4400,4680,7200,8660,9100,11960,16380,18720,18980,25980,33280,37960,144000,275210,550420,1110840,1359540,1366560,1518400,1872000,2880000,4752000,9360000,9504000}
hits=[p for p in range(100,1001) if Closure(p,260).seat in L and Closure(p,260).flank in L]
print('F3 alternative Van Stone list, both closures:',hits)
# F2: only explicit interval subset; not a complete distance-number corpus.
c=Closure(584,260)
periods=read('integers_and_periods.csv')
print('F2 interval ledger records',len(periods)); seen=set()
for r in periods:
    x=int(r['integer'])
    if x>0 and x%260==0 and x not in seen:
        seen.add(x)
        n,j=c.coordinates(x%584,x%585)
        print('F2',r['id_or_label'],x,'364 multiple',x%364==0,'j signed',j if j<=73 else j-146)
# F8 exploratory 819 offsets from dated record, not authenticated station-marker catalog.
for file in ('codex_values.csv','monument_values.csv'):
    data=read(file)
    groups={}
    for r in data:
        if r['lanes_agree(coef,sign,haab)']=='1,1,1':
            groups.setdefault(r['site'],set()).add(int(r['n_days_from_creation']))
    diffs=[abs(a-b) for g in groups.values() for a,b in combinations(sorted(g),2)]
    print('F8',file,'same-site dedup date pairs',len(diffs),'multiple 10660',sum(d%10660==0 for d in diffs),'multiple 16380',sum(d%16380==0 for d in diffs),'multiple 819',sum(d%819==0 for d in diffs),'multiple 820',sum(d%820==0 for d in diffs))
    print('F8 exact 10660',sum(d==10660 for d in diffs))
# Lunar held-out registered station.
rows=read('eclipse_stations.csv')
st=[r for r in rows if r['corrected_upper']=='9360']
ok('9360 eclipse station in preexisting transcription',len(st)==1 and st[0]['transcribed_upper']=='9360',str(st))
print('eclipse final corrected_upper',rows[-1]['corrected_upper'], 'transcribed_upper',rows[-1]['transcribed_upper'], 'date-corrected closure in reading README separately 11959; nominal 11960')
# Red increments vs black totals, F46–50 expected grid; F50 independently visible.
steps=[236,90,250,8]
totals=[]
for n in range(5):
    vals=[n*584+sum(steps[:i]) for i in range(1,5)]
    totals.extend(vals)
    print('Venus F'+str(46+n),vals,'seat', [v%584 for v in vals],'upper',[v%585 for v in vals],'lower',[v%583 for v in vals])
ok('F50 black numeral row',(totals[-4:]==[2572,2662,2912,2920]))
ok('red black recurrences',all(b-a==steps[i%4] for i,(a,b) in enumerate(zip([0]+totals[:-1],totals))))
ok('schedule repair closes all intervals',verify_schedule(schedule())==(35620,)*4+(33280,))
old=((61,-4),(122,-4),(183,-4),(305,-8))
ok('old Rust schedule is not 4:1',verify_schedule(old)==(35620,35620,35620,71240) and sum(verify_schedule(old))==5*35620)
print('old 122-round final span',122*584-8,'mod260',(122*584-8)%260, 'equivalent to two long blocks, not a short block; total 305 rounds minus 20 mod260',(305*584-20)%260)
# F4 conjunction surrogate; compare all 301-cycle starts and fixed 4:1 schedules.
times=[F(r['de441_jd_tt']) for r in read('venus_t1_conjunctions_two_ephemerides.csv') if r['kind']=='inf']
def dec(x):
    x=F(x); v=(abs(x.numerator)*2000+x.denominator)//(2*x.denominator)
    return ('-' if x<0 else '+')+str(v//1000)+'.'+str(v%1000).zfill(3)
def stats(vals): return f'n={len(vals)} min={dec(min(vals))} max={dec(max(vals))} mean={dec(sum(vals)/len(vals))} within1={sum(abs(v)<1 for v in vals)}'
print('F4 conjunction 301-window',stats([b-a-175760 for a,b in zip(times,times[301:])]))
for pos in range(5):
    rr=[61]*5;rr[pos]=57
    errs=[]
    for i in range(len(times)-301):
        n=0;d=0;worst=F(0)
        for r in rr:
            n+=r;d+=35620 if r==61 else 33280
            worst=max(worst,abs(times[i+n]-times[i]-d))
        errs.append(worst)
    print('F4 short position',pos+1,'max intermediate absolute drift',stats(errs))
# Main branch no-carried contract, gates before dataset; distinct from supplied v3.4.
cfg=Config(sisters=(260,365,584,583,585,364,363,36,35,37,819,820,818,2340,11960,117,2392,7,11,5*(M-1),13*(M+1)))
print('main contract controls',run_controls(cfg))
n=0
for P in (364,584,819):
    c=Closure(P,260)
    for x in (0,9100,9360,33280,68900,185120,1366560,-1366560):
        st=State.ingest(cfg,x,'source-'+str(x),0)
        for i,d in enumerate((c.flank,-c.flank)):
            st=st.step_add(d,i+1)
            seat,flank=st.sis[P].val,st.sis[P+1].val
            assert st.transduce(P)==seat and st.transduce(P+1)==flank
            assert c.coordinates(seat,flank)==c.coordinates((x+(c.flank if i==0 else 0))%P,(x+(c.flank if i==0 else 0))%(P+1))
            n+=1
        assert st.boundary_X()==x
ok('no-carried live signed reversal',n==48,str(n))
print('ALL NEW MATHEMATICAL AND RUNTIME CHECKS PASS. Empirical tests scoped as printed.')
