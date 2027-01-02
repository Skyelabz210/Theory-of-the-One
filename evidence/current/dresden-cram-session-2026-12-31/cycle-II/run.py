from pathlib import Path
from math import gcd,lcm,isqrt
import csv,json,random
from collections import Counter
from statistics import median_low
from inputs.latest_contract import M,S6,Config,State,Reading,ContractViolation,sister_for,run_controls
from cram_phase import *
ROOT=Path(__file__).resolve().parent
def require(c,msg):
    if not c: raise AssertionError(msg)
def fail(f):
    try: f()
    except ContractViolation as e: return str(e)
    raise AssertionError("expected refusal")
def say(label, value): print(label, value,flush=True)
def reference():
    # Problem inputs from observed closure intervals only. No long-number seed.
    a,b=1820//T,2340//T
    c=(a+b)//2
    p=c*(c+1)
    half=p//2
    large=T*p*(p+1)
    joint=lcm(T*a,large)
    require((a,b,c,p,half,half*(half+1)-1)==(7,9,8,72,36,1331),"chain")
    require((large,joint)==(1366560,9565920),"closure candidates")
    with (ROOT/'inputs/codex_values.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    hits=[r for r in rows if r['id']=='DRS_VEN_dn' and int(r['n_days_from_creation'])==large]
    require(len(hits)==1,"source record not matched")
    say("derived chain",(a,c,b,p,p+1,half,half+1,half*(half+1)-1,large,joint))
    say("held-out cross-reference (known to research, not blind)",hits[0]['carved_digits'])
    require(tuple(joint%q for q in S6)==(0,0,0,0,1,0),"joint moves only lane11")
    return joint
def test_readability():
    # Basis coverage from domain sisters; no extra primary lanes.
    sparse=Config((1820,2080,2340,11))
    say("sparse controls",run_controls(sparse))
    st=State.ingest(sparse,24579013,"sparse",0)
    require(st.cfg.readable(1820) and st.cfg.readable(2080) and st.cfg.readable(2340),"initial reads")
    say("sparse joint refusal",fail(lambda:st.transduce(T*7*8*9)))
    say("sparse rung refusal",fail(lambda:st.transduce(T*72)))
    # A single explicit reduced capacity 48 covers both requested targets.
    small=sister_for(T*72)
    require(small==288,"single sister")
    mid=Config((1820,2080,2340,11,small))
    say("mid controls",run_controls(mid))
    st=State.ingest(mid,24579013,"mid",0)
    require(st.transduce(T*7*8*9)==24579013%(T*7*8*9),"mid joint")
    require(st.transduce(T*72)==24579013%(T*72),"mid ladder")
    say("mid deeper refusal",fail(lambda:st.transduce(LARGE)))
    say("one domain rail for 72-73 and 7-axis joint",sister_for(LARGE))
def test_live_orbit(cfg):
    # The oracle holds an index externally; the live state is updated by step_add only.
    # Start on an off-zero T coset: 119 days, not a conveniently aligned origin.
    seed=119
    st=State.ingest(cfg,seed,"orbit",0)
    seen=set()
    for i in range(36792):
        sig=normalized_signature(st)
        require(sig==tuple(i%m for m in SHELLS),"live orbit phase")
        q=st.transduce(JOINT)
        require(q==seed+T*i,"live joint read")
        require(sig not in seen,"orbit alias")
        seen.add(sig)
        l,u=quotient_pair(st,T,8)
        require((l,u)==((i//8)%7,(i//8)%9),"normalized K read")
        # direct adjacent on 72/73; additional lower 71 normalized target was not declared
        if cfg.readable(T*71):
            l,u=quotient_pair(st,T,72)
            require((l,u)==((i//72)%71,(i//72)%73),"second normalized K")
        else:
            g=quotient_observation(st,T,72); v=quotient_observation(st,T,73)
            require((g-v)%73==(i//72)%73,"second upper K")
        st=st.step_add(T,i+1)
    require(normalized_signature(st)==(0,0,0,0,0),"orbit did not close")
    require(st.transduce(T)==seed,"offset lost")
    require(st.boundary_X()==seed+JOINT,"boundary orbit")
    st=st.step_add(-JOINT,36793)
    require(st.boundary_X()==seed,"reverse failed")
    say("normalized live orbit unique tuples",len(seen))
    say("orbit first full close",JOINT)
def test_signed(cfg):
    rng=random.Random(20261231)
    count=0
    for x in [0,1,-1,259,260,-260,1366560,-1366560,10**24,-10**24]+[rng.randrange(-10**40,10**40) for _ in range(400)]:
        st=State.ingest(cfg,x,"signed",0)
        for p in SHELLS:
            require(quotient_observation(st,T,p)==(x//T)%p,"signed normalization")
            count+=1
        for p in (8,72):
            if cfg.readable(T*(p-1)):
                require(quotient_pair(st,T,p)==((x//(T*p))%(p-1),(x//(T*p))%(p+1)),"signed K")
            else:
                require((quotient_observation(st,T,p)-quotient_observation(st,T,p+1))%(p+1)==(x//(T*p))%(p+1),"signed upper K")
        for j,d in enumerate((2340,-1820,-2340,1820)):
            st=st.step_add(d,j+1)
        require(st.boundary_X()==x,"signed loop did not reverse")
    say("signed normalized quotient reads",count)
    say("signed commuting closed loops",410)
def test_large_transport(cfg):
    # One long number moves the 7-cycle backwards and leaves 8,9,72,73 fixed.
    base=State.ingest(cfg,119,"long",0)
    state=base
    for i in range(1,8):
        state=state.step_add(LARGE,i)
        expect=((-i)%7,0,0,0,0)
        require(normalized_signature(state)==expect,"long step phase")
        require(tuple(state.lanes[p].val for p in S6)==tuple((119+i*LARGE)%p for p in S6),"safe basis phase")
    require(state.boundary_X()==119+JOINT,"transport joint")
    require(tuple((state.lanes[p].val-base.lanes[p].val)%p for p in S6)==(0,0,0,0,1,0),"isolated lane")
    say("one large interval phase change",(-1,0,0,0,0))
    say("seven large intervals primary lane change",(0,0,0,0,1,0))
    say("seven large intervals sheet delta",(state.sheet11()-base.sheet11())%11)
def test_refinement(cfg,step,tag,expected_shadow,expect_domain_fixed,expect_small_fixed):
    base=State.ingest(cfg,-119,tag,0)
    g0=base.g.val%2730
    lane0=base.lanes[11].val
    sheet0=base.sheet11()
    shadow0=base.transduce(1331)
    sig0=normalized_signature(base)
    fixed=tuple(base.transduce(a) for a in (36,37,1332))
    shadow_steps=set()
    base_tuples=set()
    state=base
    lifts=Counter()
    checkpoints={}
    for i in range(1,1332):
        state=state.step_add(step,i)
        require(state.g.val%2730==g0,"five-lane sheet base shifted")
        require(state.lanes[11].val==(lane0+i*(step%11))%11,"11 lane")
        require(state.sheet11()==(sheet0+i*(step//2730))%11,"sheet")
        shadow=state.transduce(1331)
        require(shadow==(shadow0+i*expected_shadow)%1331,"cubic shadow")
        require(state.transduce(121)==shadow%121,"121 refinement")
        for m in (11,121,1331):
            require(relative_cycle(state,m,step,-119)==i%m,"stateless cycle-index read")
        if expect_domain_fixed: require(normalized_signature(state)==sig0,"domain phase shifted")
        if expect_small_fixed: require(tuple(state.transduce(a) for a in (36,37,1332))==fixed,"36/37/rung moved")
        # Set tracks observation uniqueness only; no decoded magnitude in live operation.
        shadow_steps.add(shadow)
        base_tuples.add(tuple(state.lanes[p].val for p in S6))
        lifts[str(state.pair()[0].mod)]+=1
        if i in (1,11,121,1331):
            checkpoints[i]=dict(lane11_delta=(state.lanes[11].val-lane0)%11,
            sheet_delta=(state.sheet11()-sheet0)%11,shadow_delta=(shadow-shadow0)%1331,
            primary_equal=state.g.val==base.g.val,domain_equal=normalized_signature(state)==sig0,
            lower36_equal=tuple(state.transduce(a) for a in (36,37,1332))==fixed,
            active_star=state.pair()[0].mod)
    require(len(shadow_steps)==1331 and len(base_tuples)==11,"shadow/primary orbit")
    require(state.boundary_X()==-119+step*1331,"end boundary")
    # Replay inverse increments rather than reset or ingest.
    for i in range(1,1332): state=state.step_add(-step,1331+i)
    require(state.boundary_X()==-119 and phase_signature(state)==phase_signature(base),"reversal")
    say(tag+" unique primary / cubic-shadow",(len(base_tuples),len(shadow_steps)))
    say(tag+" checkpoints",json.dumps(checkpoints,sort_keys=True))
    say(tag+" active stars",dict(lifts))
    say(tag+" inverse steps",1331)
def test_equal_base_distinct_action(cfg):
    # Short 819-derived operator versus 7 repetitions of the F24 long number.
    short=819*20
    long=JOINT
    require(long==short*584,"cross-table factor")
    base=State.ingest(cfg,119,"cross-table",0)
    a=base
    for i in range(1,21): a=a.step_add(819,i)
    b=base
    for i in range(1,8): b=b.step_add(LARGE,i)
    require(a.g.val==b.g.val and a.sheet11()==b.sheet11(),"same projected action")
    require(a.transduce(1331)!=b.transduce(1331),"shadow failed to separate")
    say("short/long projected equality",dict(short=short,long=long,ratio=long//short,
        base_delta=(a.g.val-base.g.val)%M,
        lane_delta=tuple((a.lanes[p].val-base.lanes[p].val)%p for p in S6),
        short_shadow_delta=(a.transduce(1331)-base.transduce(1331))%1331,
        long_shadow_delta=(b.transduce(1331)-base.transduce(1331))%1331))
    # Apply long followed by inverse short, repeatedly. No new ingest and no stored X.
    st=base; seen=set(); sub=set(); checkpoints={}
    for i in range(1,122):
        st=st.step_add(long,2*i-1).step_add(-short,2*i)
        require(st.g.val==base.g.val,"primary must stand still")
        require(st.sheet11()==base.sheet11(),"11 foliation must stand still")
        delta=(st.transduce(1331)-base.transduce(1331))%1331
        require(delta==(i*(long-short))%1331 and delta%11==0,"deep relative phase")
        # Derive the hidden relative phase n mod121 without keeping n.
        relative=((delta//11)*pow((long-short)//11,-1,121))%121
        require(relative==i%121,"direct relative resolution")
        seen.add(delta)
        sub.add((st.transduce(121)-base.transduce(121))%121)
        if i in (1,11,121):
            checkpoints[i]=(delta,(st.transduce(121)-base.transduce(121))%121,st.pair()[0].mod)
    require(len(seen)==121 and len(sub)==11,"hidden orbit cardinality")
    require(st.boundary_X()==119+121*(long-short),"oracle")
    for i in range(1,122): st=st.step_add(short,242+2*i-1).step_add(-long,242+2*i)
    require(st.boundary_X()==119 and phase_signature(st)==phase_signature(base),"relative inverse")
    say("hidden relative orbit primary/121/1331",(1,len(sub),len(seen)))
    say("hidden orbit checkpoints (delta1331,delta121,active rung)",checkpoints)
    # The 121-power view admits its own exact phase but cannot claim cubic resolution.
    shallow=Config((1820,2080,2340,11,121))
    say("shallow refinement controls",run_controls(shallow))
    s=State.ingest(shallow,119,"shallow",0).step_add((long-short)*11,1)
    require(s.transduce(121)==119%121 and s.g.val==119%M,"121 alias")
    say("shallow hidden alias refuses cubic read",fail(lambda:s.transduce(1331)))

def test_refusal(cfg):
    # Sparse base resolves 11 but not 11^3.
    sparse=Config((1820,2080,2340,11))
    base=State.ingest(sparse,0,"lack",0)
    say("undeclared cubic shadow refusal",fail(lambda:base.transduce(1331)))
    shadow_rail=cfg.covering(1331)
    st=State.ingest(cfg,0,"fault",0).step_add(JOINT*121,1)
    r=st.sis[shadow_rail]
    # Error hidden from the projected 11 and 121 readings; same source event by design.
    bad=st.but(sis={**st.sis,shadow_rail:Reading(r.mod,r.val+121,r.source,r.event)})
    say("121-sized same-source shadow defect",fail(bad.admit))
    say("shadow single-sister rail",shadow_rail)
def exploratory_controls():
    # Use known arithmetic, not manuscript statistics. Bounded exact cube search
    # for other centers that could produce the same kind of seam.
    def icbrt(n):
        lo,hi=0,1
        while hi**3<=n: hi*=2
        while hi-lo>1:
            k=(lo+hi)//2
            if k**3<=n: lo=k
            else: hi=k
        return lo
    hits=[]; lane_hits=[]
    for c in range(2,10001):
        half=c*(c+1)//2
        n=half*(half+1)-1
        root=icbrt(n)
        if root**3==n: hits.append((c,half,root))
        # Joint closure of c-1 and c(c+1)(c(c+1)+1), scaled by 260.
        j=T*lcm(c-1,c*(c+1)*(c*(c+1)+1))
        if tuple(j%p for p in S6)==(0,0,0,0,1,0): lane_hits.append(c)
    say("bounded exact cube hits c=2..10000",hits)
    say("other centers yielding same primary +/- signature count",len(lane_hits))
    say("first 20 centers with signature",lane_hits[:20])

def test_deeper_refinement():
    # Engineering extrapolation; 11^4/11^5 are declared domain sisters, not primary lanes.
    low=11**5
    cfg=Config((1820,2080,2340,11,21024,low))
    say("deep single-sister controls",run_controls(cfg))
    require(cfg.covering(11**3)==low and cfg.covering(11**4)==low,"single deep covering")
    step=JOINT-20*819
    require(step%11==0 and step%121!=0,"valuation")
    base=State.ingest(cfg,119,"deep",0)
    st=base
    widths=[11**k for k in range(1,6)]
    refs={m:base.transduce(m) for m in widths}
    phases={m:set() for m in widths}
    for i in range(1,11**4+1):
        st=st.step_add(step,i)
        require(st.g.val==base.g.val,"primary changed on deep orbit")
        for m in widths:
            d=(st.transduce(m)-refs[m])%m
            require(d%11==0,"deep relative phase")
            q=m//11
            count=(d//11*pow(step//11,-1,q))%q if q>1 else 0
            require(count==i%q,"deep stateless read")
            phases[m].add(d)
    require([len(phases[m]) for m in widths]==[1,11,121,1331,14641],"deep cardinalities")
    require(st.boundary_X()==119+11**4*step,"deep I/O oracle")
    for i in range(1,11**4+1): st=st.step_add(-step,11**4+i)
    require(st.boundary_X()==119 and st.g.val==base.g.val and all(st.transduce(m)==refs[m] for m in widths),"deep inverse")
    say("one 11^5 sister phase counts",{m:len(phases[m]) for m in widths})
    say("deep inverse steps",11**4)
    say("uncovered 11^6 refusal",fail(lambda:st.transduce(11**6)))

def physical_test():
    # These are ephemeris-model conjunctions, not visibility or direct observation.
    # Pre-fixed phase candidates. Chronological train/validation/test, no future data in predictor.
    mods=(5,7,8,9,11,13,36,37,72,73)
    # Domain rails for phase data; this uses observation of conjunction ordinal, not day-count normalization.
    cfg=Config((2,3,5,7,11,13,8,9,36,37,72,73))
    say("ephemeris phase config controls",run_controls(cfg))
    def micros(s):
        # Exact decimal parsing to millionths of a day.
        a,_,b=s.partition(".")
        require(len(b)<=6,"unexpected precision")
        return int(a)*10**6+int(b.ljust(6,"0") or "0")
    with (ROOT/'inputs/venus_t1_conjunctions_two_ephemerides.csv').open(newline="") as f:
        t=[micros(r['de441_jd_tt']) for r in csv.DictReader(f) if r['kind']=="inf"]
    dur=[b-a for a,b in zip(t,t[1:])]
    n=len(dur); a=3*n//5;b=4*n//5
    phases={m:[] for m in mods}
    st=State.ingest(cfg,0,"inferior-conjunction-ordinal",0)
    for i in range(n):
        for m in mods: phases[m].append(st.transduce(m))
        st=st.step_add(1,i+1)
    def fit(end,m):
        baseline=median_low(dur[:end])
        if m==0: return [baseline]*n
        samples={k:[] for k in range(m)}
        for i in range(end): samples[phases[m][i]].append(dur[i])
        med={k:median_low(v) if v else baseline for k,v in samples.items()}
        return [med[k] for k in phases[m]]
    def loss(p,lo,hi): return sum(abs(p[i]-dur[i]) for i in range(lo,hi))
    models=(0,)+mods
    valid={m:loss(fit(a,m),a,b) for m in models}
    choice=min(models,key=lambda m:(valid[m],m))
    # Only chosen candidate is selected by validation; other held-out scores exploratory.
    measured={m:loss(fit(b,m),b,n) for m in models}
    say("ephemeris chronological interval split",(a,b-a,n-b))
    say("phase validation L1 total microdays",valid)
    say("selected phase modulus (0=median baseline)",choice)
    say("holdout L1 total microdays",measured)
    say("heldout n",n-b)
    say("holdout chosen minus baseline microdays",measured[choice]-measured[0])
    # Transfer the validation-selected model family without reselection to the
    # alternate timing definition and second ephemeris. These are correlated
    # model products, not independent physical observations.
    with (ROOT/'inputs/venus_t1_conjunctions_two_ephemerides.csv').open(newline="") as f:
        rows=[r for r in csv.DictReader(f) if r['kind']=="inf"]
    for column in ("de441_equal_lon_jd_tt","py_jd_ut","py_equal_lon_jd_tt"):
        tt=[micros(r[column]) for r in rows]
        dur=[v-u for u,v in zip(tt,tt[1:])]
        baseline=loss(fit(b,0),b,n); selected=loss(fit(b,choice),b,n)
        say("cross-definition holdout "+column,dict(baseline=baseline,selected=selected,delta=selected-baseline))
def main():
    j=reference(); require(j==JOINT,"constant")
    test_readability()
    cfg=plan()
    say("full config",cfg.sisters)
    say("full controls",run_controls(cfg))
    say("full joint reduced capacity",JOINT//gcd(JOINT,M))
    test_live_orbit(cfg)
    test_signed(cfg)
    test_large_transport(cfg)
    test_refinement(cfg,JOINT,"Codex joint closure",JOINT%1331,True,False)
    seam=lcm(JOINT,1332)
    require(seam==JOINT*37,"37 seam")
    test_refinement(cfg,seam,"joint closure plus 36/37 seam",seam%1331,True,True)
    test_refinement(cfg,lcm(1332,2730),"isolated 36/37 seam",455,False,True)
    test_equal_base_distinct_action(cfg)
    test_refusal(cfg)
    exploratory_controls()
    test_deeper_refinement()
    physical_test()
    say("RESULT","PASS (mathematical and runtime assertions); physical test scored, not asserted")
if __name__=="__main__": main()
