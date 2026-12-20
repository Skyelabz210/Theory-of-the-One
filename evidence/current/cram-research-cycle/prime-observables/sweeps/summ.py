import json
from pathlib import Path

rows=[]
results = Path(__file__).resolve().parent / "results"
for f in sorted(results.glob('pulses_p*.jsonl'), key=lambda path: int(path.stem.split('_p')[1])):
    rows.extend(json.loads(line) for line in f.read_text().splitlines())
print("p  seed               stop reason        e    exactMis oracle fieldMis scaleMis ringLoss chart-ring[min,max,last]")
for r in rows:
    print(f"{r['p']:<3}{str(tuple(r['seed'])):<16}{r['refusal']:>7} {r['reason'][:16]:<16}{r['e']:>5} {r.get('exact_mismatch_steps','-'):>4}/{r.get('exact_steps','-'):<3} {r.get('status','-')[:9]:<9}{r.get('field_mismatch_steps','-'):>4} {r.get('scale_mismatch_steps','-'):>4} {r.get('true_consumption_final','-'):>5} {r.get('chart_minus_true_consumption','-')}")
