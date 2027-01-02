"""Source/event-labelled joint root read and single-register vector repair."""
import json,random
from pathlib import Path
from supplied_harness import CyclotomicResidueRing
from cyclotomic import lap
from root_decoder import evaluate,cert
from readouts import Stamp,Receipt
from fault_code import compile_decoder,R,A
ALPHA=lap(37,'f3');BETA=lap(37,'f0')
OBS_A=('mock-lap','third-order-f','unscaled')
OBS_B=('mock-lap','fifth-order-f0','unscaled')
def evaluate_poly(R,coeff,z):
    s=R.zero()
    for c in reversed(coeff):s=R.add(R.mul(s,z),R.const(c))
    return s
def joint_read(a,b):
    if a.stamp!=b.stamp or a.ring!=b.ring:raise ValueError('source/event or ring mismatch')
    if (a.observable,b.observable)!=(OBS_A,OBS_B) or len(a.ring)!=3 or a.ring[:2]!=('cyclotomic',37):
        raise ValueError('observable mismatch')
    m=a.ring[2];r=CyclotomicResidueRing(37,m)
    if any(len(v)!=36 or any(type(x)!=int or not 0<=x<m for x in v) for v in (a.value,b.value)):
        raise ValueError('invalid coefficient vector')
    z=evaluate(cert(),list(a.value),list(b.value),r.one(),r.mul,r.add,r.scale)
    if evaluate_poly(r,r.phi,z)!=r.zero():raise ValueError('not a cyclotomic root')
    if evaluate_poly(r,ALPHA,z)!=list(a.value) or evaluate_poly(r,BETA,z)!=list(b.value):raise ValueError('not a joint observation in the image')
    return Receipt(a.stamp,('recovered-cyclotomic-root',37),a.ring,tuple(z))
def repair_vector(registers):
    # Accept independent coefficient-vector observations of the same object, not two different functions.
    if len({r.stamp for r in registers})!=1 or len({r.observable for r in registers})!=1:raise ValueError('source/event or observable mismatch')
    mods=tuple(r.ring[2] for r in registers)
    if any(r.ring[:2]!=('cyclotomic',37) or len(r.value)!=36 for r in registers):raise ValueError('wrong ring dimension')
    dec=compile_decoder(mods)
    vectors=[[] for _ in registers];bad=set()
    for values in zip(*(r.value for r in registers)):
        row,changed=dec.extract(values)
        bad.update(changed)
        if len(bad)>1:raise ValueError('fault spans multiple registers')
        for out,v in zip(vectors,row):out.append(v)
    return tuple(Receipt(r.stamp,r.observable,r.ring,tuple(v)) for r,v in zip(registers,vectors)),tuple(sorted(bad))
def main():
    stamp=Stamp('test root','event 1');checks=0;refusals=0
    for m in (8,5,13,23,73,37,873080):
        r=CyclotomicResidueRing(37,m);ring=('cyclotomic',37,m)
        for j in range(1,37):
            z=r.x_pow(j);a=Receipt(stamp,OBS_A,ring,tuple(evaluate_poly(r,ALPHA,z)));b=Receipt(stamp,OBS_B,ring,tuple(evaluate_poly(r,BETA,z)))
            assert joint_read(a,b).value==tuple(z);checks+=1
            try:joint_read(a,Receipt(Stamp('test root','event 2'),OBS_B,ring,b.value))
            except ValueError:refusals+=1
            else:raise AssertionError('different event accepted')
    mods=R+(A,299);rng=random.Random(299);n=0
    for j in range(1,37):
        for obs,poly in ((OBS_A,ALPHA),(OBS_B,BETA)):
            correct=[]
            for m in mods:
                r=CyclotomicResidueRing(37,m)
                correct.append(Receipt(stamp,obs,('cyclotomic',37,m),tuple(evaluate_poly(r,poly,r.x_pow(j)))))
            for i,m in enumerate(mods):
                mutated=list(correct);v=list(mutated[i].value)
                for c in range(36):v[c]=(v[c]+rng.randrange(1,m))%m
                mutated[i]=Receipt(stamp,obs,mutated[i].ring,tuple(v))
                repaired,bad=repair_vector(mutated)
                assert repaired==tuple(correct) and bad==(i,)
                n+=1
    result={'typed_joint_root_checks':checks,'event_mismatch_refusals':refusals,'whole_polynomial_single_ring_repairs':n,'scalar_coefficient_repairs':n*36}
    Path('ring_adapter.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
