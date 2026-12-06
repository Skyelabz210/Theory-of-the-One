import json,glob
rows=[]
for f in sorted(glob.glob('out/pulses_p*.jsonl'), key=lambda s:int(s.split('_p')[1].split('.')[0])):
    rows+= [json.loads(l) for l in open(f)]
print("p  seed            refusal reason        e    exactMis oracle fieldMis scaleMis trueCons chart-true[min,max,last]")
for r in rows:
    print(f"{r['p']:<3}{str(tuple(r['seed'])):<16}{r['refusal']:>7} {r['reason'][:16]:<16}{r['e']:>5} {r.get('exact_mismatch_steps','-'):>4}/{r.get('exact_steps','-'):<3} {r.get('status','-')[:9]:<9}{r.get('field_mismatch_steps','-'):>4} {r.get('scale_mismatch_steps','-'):>4} {r.get('true_consumption_final','-'):>5} {r.get('chart_minus_true_consumption','-')}")
