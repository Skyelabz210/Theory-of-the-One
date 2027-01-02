"""Build the physical router and check the independent example and state laws."""
from math import gcd, lcm
from itertools import combinations,permutations
import csv,json
from pathlib import Path
assert __debug__
root=Path(__file__).resolve().parent
def table(name,headers,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(headers.split())
        w.writerows(rows)
# Published canonical order. Keep unnumbered faces addressable as None.
labels=[*range(1,25),*range(46,61),None,*range(61,75),*range(25,29),None,None,None,*range(29,46)]
scan=[*range(1,29),None,None,None,*range(29,61),None,*range(61,75)]
assert len(labels)==len(scan)==78
def fold(i):return 77-i
def label(i):return 'F'+str(labels[i]) if labels[i] else 'unnumbered'
def scan_no(i):return scan.index(labels[i])+1 if labels[i] else {39:64,58:29,59:30,60:31}[i]
def next_slot(i):return i+1 if i<77 else None
assert sorted(map(scan_no,range(78)))==list(range(1,79))
for i in range(78):
    assert fold(fold(i))==i and fold(i)!=i
    if i<77: assert fold(next_slot(i))==fold(i)-1
assert [(label(i),label(fold(i))) for i in [0,23,24,38]]==[('F1','F45'),('F24','F25'),('F46','F74'),('F60','unnumbered')]
assert [labels[fold(i)] for i in range(39)]==[*range(45,28,-1),None,None,None,28,27,26,25,*range(74,60,-1),None]
table('routes.csv','slot face leaf side partner_slot partner_face next_slot supplied_scan_index',
    ((i,label(i),min(i,fold(i))+1,'front' if i<39 else 'back',fold(i),label(fold(i)),next_slot(i),scan_no(i)) for i in range(78)))
# Independent Long Count test input. 0 corresponds to 4 Ajaw, 8 Kumku.
start=sum(a*b for a,b in zip((10,17,13,12,12),(144000,7200,360,20,1)))
assert start==1567332
def triple(t):return ((t+3)%13+1,(t-1)%20+1,(t+348)%365)
assert triple(start)==(4,12,5)
assert triple(start+1820)==(4,12,0) and triple(start+1821)==(5,13,1)
assert [d for d in range(18980) if triple(start+d)==(5,13,1)]==[1821]
assert [j for j in range(73) if triple(start+260*j+1821)==(5,13,1)]==[0]
assert triple(start+122)[:2]==(9,14)
# Shift the epoch to expose address sensitivity. The annual boundary is a model choice.
offsets=[b for b in range(365) if (start+1820-b)%365==364]
assert offsets==[18]
assert [u for u in range(365) if (u+1820)%365==364]==[4]
with (root/'trace.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==8
for k,(r,d) in enumerate(zip(rows,[0,1820,1821,2186,2551,2916,3281,0])):
    z=start+d-18
    expect=[z%n for n in [30030,13432,365,11960,260,584,780,1820,11]]
    expect.extend([z//365%52,z//365%4,25+(z//365+1)%4,*triple(start+d)])
    assert expect==list(map(int,list(r.values())[1:]))
# All complete sets of two core inputs. Enumerate every address reachable on unit increments.
ports=[260,365,584,11960]
L=lcm(*ports)
pairs=[pair for pair in combinations(ports,2) if lcm(*pair)==L]
assert pairs==[(365,11960),(584,11960)]
assert lcm(L,780,1820)==18334680
steps=[1,365,1460,1820,2920,18980,37960,436540,873080,1679*1820,3358*1820,18334680,201681480]
table('strides.csv','delta h365 e11960 t260 v584 m780 w1820 rank11 core_orbit full_orbit',
  ([d]+[d%n for n in (365,11960,260,584,780,1820,11)]+[n//gcd(n,d) for n in (L,201681480)] for d in steps))
assert [j for j in range(3358) if (1820*j)%L==L//2]==[1679]
# Check maps into the four oriented Gaussian units under multiplication.
units=((1,0),(0,1),(-1,0),(0,-1))
def prod(z,w):return (z[0]*w[0]-z[1]*w[1], z[0]*w[1]+z[1]*w[0])
maps=[p for p in permutations(units) if all(p[(a+b)%4]==prod(p[a],p[b]) for a in range(4) for b in range(4))]
assert len(maps)==2
assert prod(units[1],units[1])!=prod(units[1],units[3])
# Fold symmetry on an OPTIONAL wrapped address space. The physical path itself is open.
assert all(fold((i+1)%78)==(fold(i)-1)%78 for i in range(78))
assert 78%4==2 and lcm(78,52)==156
print(json.dumps(dict(physical_addresses=len(labels),fold_edges=39,reverse_step_checks=77,
    sufficient_input_pairs=pairs,boundary_epoch_residue=offsets,trace_rows_checked=len(rows),
    first_matching_delta=1821,initial_offsets_at_tick=[4],gaussian_unit_isomorphisms=len(maps),
    unique_half_turn_block=1679,block_order=3358,tests='passed'),indent=2))
