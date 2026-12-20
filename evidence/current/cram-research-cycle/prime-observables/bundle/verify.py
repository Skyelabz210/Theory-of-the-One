"""Isolated fixed-cap producers, then checks against independent forward modular sources."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import chart
from controls import prior_chart as old
from controls import prior_modular as law

ROOT=Path(__file__).resolve().parent
RESULTS=ROOT/'results'
P=11
WIDTHS=((252,6),(390,144))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pole_witness(previous, candidate, reference, w):
    """Perturb the actual source in the old admissible coset, preserving all w-digit fields."""
    place=P**w
    assert previous.a==w and candidate.a>=w+1
    assert candidate.t==reference.t==2049
    assert reference.width>w+1
    modulus=place*P
    original=law.reduce_state(reference.state,w+1)
    e=reference.exponent
    assert candidate.e==e==500
    cvec=candidate.fields(w+1)
    assert list(sum((list(s) for s in original),[]))==cvec
    digit=lambda x:(x%modulus)//place
    bg=0 if e>=w+1 else 10000*P**e
    rho=(original[2][0]+bg)%modulus
    assert rho%121==66
    ju=original[2][1]
    slope=(ju*ju*pow(2*(rho//11)**2,-1,11))%11
    actual=digit(rho)
    base,beta,loss=law.pressure(original,e,w+1,w)
    assert (beta,loss)==(1,1)
    # Find an actual previous basis column changing the selected density digit.
    gen=next(g for g in previous.basis if (g[0]+g[1])%11)
    ds,js=chart.full(gen)
    options={}
    for t in range(11):
        x=tuple(((d+t*place*dd)%modulus,(j+t*place*dj)%modulus)
                for (d,j),dd,dj in zip(original,ds,js))
        assert law.reduce_state(x,w)==law.reduce_state(original,w)
        h=digit(x[2][0]+bg)
        g,b,l=law.pressure(x,e,w+1,w)
        assert (b,l)==(beta,loss)
        shift=slope*(h-actual)%11
        assert all((v-y)%place==shift*(place//11) for v,y in zip(g,base))
        options[h]=[v//(place//11) for v in g]
    assert len(set(map(tuple,options.values())))==len(options)==11
    return dict(width=w,input_step=2049,output_step=2050,plane=2,scale=e,
                density_valuation=1,unit_mod_11=(rho//11)%11,momentum_mod_11=ju%11,
                density_digit_exponent=w,actual_density_digit=actual,contrast_slope=slope,
                authentic_contrast_top_digits=options[actual],
                contrasts_mod_11_6=[v%11**6 for v in base],old_coset_contrast_top_digits=options)


def main():
    RESULTS.mkdir(exist_ok=True)
    # Each subprocess only receives its fixed configuration, horizon and write-only output path.
    outputs={}
    for N,w in WIDTHS:
        path=RESULTS/f'trace-{w}.jsonl'
        call=subprocess.run([sys.executable,str(ROOT/'chart.py'),str(N),str(w),
                             '--shape','4','--steps','2200','--trace',str(path)],
                            check=True,capture_output=True,text=True)
        outputs[w]=json.loads(call.stdout)
        assert outputs[w]['step']==2063
    assert digest(ROOT/'controls/prior_chart.py')=='f92fac4ac4444980538753e701945d7eea122350191a27ac36a61b1174372a11'
    assert digest(ROOT/'controls/prior_modular.py')=='9a430c5f30c66a41c4f213b7d29b85252aaa56a8d5fc83a951c4cd704dd44239'
    # This auditor starts with the same fixed 910-digit budget as the preceding chart audit.
    # advance() spends precision and never calls ensure() or refill().
    reference=law.ModularSource(910)
    prior={w:old.Chart(N,4) for N,w in WIDTHS}
    follow={w:chart.Chart(N,4) for N,w in WIDTHS}
    rows={w:list(map(json.loads,(RESULTS/f'trace-{w}.jsonl').read_text().splitlines())) for _,w in WIDTHS}
    assert all(len(value)==2063 for value in rows.values())
    checks=dict(field_coordinates=0,pole_contrast_values=0,coset_memberships=0,all_contrasts=0)
    pole_log=[]; witnesses={};first_precision_gain={};prior_refusal={}
    for t in range(2064):
        for _,w in WIDTHS:
            c,p=follow[w],prior[w]
            assert c.e==reference.exponent and reference.width>=c.a+c.k
            actual=[reference.state[0][0],reference.state[1][0],reference.state[0][1],reference.state[1][1]]
            base=P**c.a
            assert all((v-z)%base==0 for v,z in zip(actual,c.x))
            ring=P**c.k
            extra=[(v-z)//base%ring for v,z in zip(actual,c.x)]
            def size_log(basis):
                return sum(c.k-min(chart.vp(y,c.k) for y in g) for g in basis)
            assert size_log(chart.columns([*c.basis,extra],ring,c.k))==size_log(c.basis)
            checks['coset_memberships']+=1
            if t<2063:
                step,e,fields,beta,contr,a=rows[w][t]
                assert (step,e,a,beta)==(t,c.e,c.a,c.last_beta)
                assert list(map(int,fields))==[v%P**w for pair in reference.state for v in pair]
                assert c.fields(w)==list(map(int,fields))
                checks['field_coordinates']+=6
            if c.a>p.a:first_precision_gain.setdefault(w,t)
            if min(p.a,p.contrast_depth)<w:prior_refusal.setdefault(w,t)
            if t==2049:witnesses[w]=pole_witness(p,c,reference,w)
        if t==2063:break
        _,beta,loss=reference.probe()
        for N,w in WIDTHS:
            g,b,l=law.pressure(reference.state,reference.exponent,reference.width,w,t==0)
            assert (b,l)==(beta,loss)
            c=follow[w];c.advance(); prior[w].advance()
            if t+1<=2062:
                assert rows[w][t+1][3]==b
                assert list(map(int,rows[w][t+1][4]))==list(g)
                checks['all_contrasts']+=2
                if b:checks['pole_contrast_values']+=2
            if w==6 and b:
                pole_log.append([t,t+1,b,loss,c.a,int(t+1<=2062)])
        reference.advance(beta,loss)
    assert prior_refusal=={6:2050,144:2050} and first_precision_gain=={6:8,144:8}
    assert all(min(c.contrast_depth,c.a)==w-1 for w,c in follow.items())
    assert witnesses[6]['actual_density_digit']==0 and witnesses[144]['actual_density_digit']==8
    with (RESULTS/'poles.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['input','output','scale_increment','local_loss','six_digit_chart_depth','output_certified'])
        writer.writerows(pole_log)
    result=dict(runs=outputs,prior_refusal=prior_refusal,first_precision_gain=first_precision_gain,
                passed_poles=sum(r[-1] for r in pole_log),new_poles=[r for r in pole_log if r[0]>=2048],
                witnesses=witnesses,checks=checks,reference_initial_width=910,
                reference_final_width=reference.width,reference_replayed_steps=reference.replayed)
    (RESULTS/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['prior_refusal','first_precision_gain','passed_poles','new_poles','checks','reference_final_width']}))

if __name__=='__main__':
    main()
