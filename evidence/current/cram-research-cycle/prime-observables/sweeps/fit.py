import json
from fractions import Fraction as F
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"

def load(fs):
    out=[]
    for f in fs:
        out.extend(json.loads(line) for line in (RESULTS / f).read_text().splitlines())
    return sorted(out,key=lambda r:r['cap'])
def fit(rows,label):
    xs=[F(r['cap']-r['w']) for r in rows]; ys=[F(r['refusal']) for r in rows]
    n=len(xs); sx=sum(xs); sy=sum(ys); sxx=sum(x*x for x in xs); sxy=sum(x*y for x,y in zip(xs,ys))
    m=(n*sxy-sx*sy)/(n*sxx-sx*sx); b=(sy-m*sx)/n
    res=[y-(m*x+b) for x,y in zip(xs,ys)]
    # staircase checks
    mono=all(rows[i]['refusal']<=rows[i+1]['refusal'] for i in range(n-1))
    print(f"{label}: n={n} N in [{rows[0]['cap']},{rows[-1]['cap']}] slope={m} (~{m.numerator*1000//m.denominator}/1000) intercept={b} (~{b.numerator*10//b.denominator}/10) max|resid|={max(abs(r) for r in res)} (~{max(abs(r) for r in res).numerator//max(abs(r) for r in res).denominator}) monotone_nondecreasing={mono}")
    d=[rows[i+1]['refusal']-rows[i]['refusal'] for i in range(n-1) if rows[i+1]['cap']-rows[i]['cap']==1]
    if d: print('   unit-N jumps seen:',sorted(set(d)), 'count by value',{v:d.count(v) for v in sorted(set(d))})
fit(load(['ns_p11_orig_a.jsonl','ns_p11_orig_b.jsonl']),'p=11 original pulse, w=6')
fit(load(['ns_p11_21_a.jsonl','ns_p11_21_b.jsonl']),'p=11 pulse (2,-1,0,0), w=6')
fit(load(['ns_p29_orig_a.jsonl','ns_p29_orig_b.jsonl']),'p=29 pulse (1,-1,0,0), w=6')
