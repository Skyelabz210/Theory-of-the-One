"""Index saved run records without collapsing repeated labels or regrading results."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import argparse, csv, json

here = Path(__file__).absolute().parent
base = here.parent
mode = argparse.ArgumentParser(description=__doc__)
mode.add_argument('--write', action='store_true', help='refresh generated files')
write = mode.parse_args().write
if not __debug__:
    raise SystemExit('enable assertions')
def save(path, text):
    f = here / path
    if write:
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(text.encode())
    elif not f.is_file() or f.read_bytes()!=text.encode():
        raise SystemExit(f'{path} needs review and regeneration')
def dump(path, rows):
    save('registry/'+path+'.jsonl', ''.join(json.dumps(r, ensure_ascii=False,
        separators=(',',':'), sort_keys=True)+'\n' for r in rows))
def esc(s):
    return s.replace('|', r'\|').replace('\n',' ')
def table(md, head):
    md.extend(['',' | '.join(head),' | '.join(['---']*len(head))])
def row(md,*cols):
    md.append(' | '.join(map(str,cols)))
def group(c):
    return c['status'].split('(')[0]

runs = {}
rows = []
hashes = []
for kind, d in [('primary','tests'), ('parallel','parallel-runs/pr-42/tests')]:
    for path in sorted((base/d).rglob('result.json')):
        raw = path.read_bytes()
        obj = json.loads(raw)
        key = path.parent.relative_to(base/d).as_posix()
        assert key.split('/')[0]==obj['tid']
        family = kind if '/' not in key else 'archived'
        name = kind+'/'+key
        source = '../'+path.relative_to(base).as_posix()
        digest = sha256(raw).hexdigest()
        hashes.append(digest+'  '+source)
        crit = {c['id']:c for c in obj['criteria']}
        assert len(crit)==len(obj['criteria']) and name not in runs
        runs[name] = (family,source,obj,crit)
        for i, c in enumerate(obj['criteria']):
            rows.append(dict(run=name,family=family,source=source,pointer='/criteria/'+str(i),
                             preregistration=obj['prereg_sha256'],run_kind=obj['run_kind'],criterion=c))
assert len({(r['run'],r['criterion']['id']) for r in rows})==len(rows)
assert {'parallel/N5b','parallel/N7','primary/N7','primary/P6b'} <= runs.keys()
save('registry/results.sha256','\n'.join(hashes)+'\n')
md=['# Register of tests and observations','',
    '[Operating rules and research questions](README.md) · [Historical collection](../REPORT.md) · [Earlier law records](../collect/)','',
    'Each result is keyed by run path and criterion ID. Counting the same experiment in two runs does not create independent evidence. The saved source retains its connections, dependency graph, frictions and recorded outcomes. A pass describes that criterion only. Verification of the index checks transcription and source integrity.']
table(md,['Data file','Result files','Criteria','PASS','FAIL','BLOCKED','NOT_RUN'])
for family in ('primary','parallel','archived'):
    sub=[r for r in rows if r['family']==family]
    dump(family, sub)
    counts=Counter(group(r['criterion']) for r in sub)
    assert set(counts)<={'PASS','FAIL','BLOCKED','NOT_RUN'}
    row(md,f'[{family}](registry/{family}.jsonl)',sum(v[0]==family for v in runs.values()),len(sub),
        *(counts[g] for g in ('PASS','FAIL','BLOCKED','NOT_RUN')))
md.extend(['','[SHA-256 of each full result](registry/results.sha256). Nested drafts and missing-input attempts stay under archived.','',
           '## What changes across the two readings','',
           'The comparison uses the same criterion ID in both sources. Observation text can differ in formatting or precision. A changed claim or window needs inspection before a numerical comparison. N5b has its own registration.'])
changes=[]
table(md,['Test','Same registration','Shared IDs','Changed claim or window','Changed observation text','Changed status class','Unpaired IDs'])
for name in sorted(runs):
    kind, tid = name.split('/',1)
    if kind!='parallel' or 'primary/'+tid not in runs:continue
    _,src,a,aa=runs['primary/'+tid]
    _,src2,b,bb=runs[name]
    both=sorted(aa.keys() & bb.keys())
    unpaired=sorted(aa.keys() ^ bb.keys())
    diff = []
    for k in both:
        changed=sorted(field for field in aa[k].keys()|bb[k].keys() if aa[k].get(field)!=bb[k].get(field))
        if changed:
            diff.append(dict(test=tid,criterion=k,changed=changed,status_change=group(aa[k])!=group(bb[k])))
    changes.extend(diff)
    row(md,f'[{tid}]({src}) / [42]({src2})','yes' if a['prereg_sha256']==b['prereg_sha256'] else 'no',len(both),
        sum(bool({'window','claim'}.intersection(x['changed'])) for x in diff),sum('observed' in x['changed'] for x in diff),
        ', '.join(x['criterion'] for x in diff if x['status_change']) or '—',', '.join(unpaired) or '—')
dump('differences',changes)
md+=['','[Field differences by criterion](registry/differences.jsonl). All primary and parallel values are preserved in the files above.','',
     '## Run directory']
table(md,['Run and source','Subject','Pass / fail / blocked / skipped','Connections','Frictions'])
for name, (family,source,obj,criteria) in runs.items():
    counts=Counter(map(group,criteria.values()))
    row(md,f'[{name}]({source})',esc(obj['title']),' / '.join(str(counts[g]) for g in ('PASS','FAIL','BLOCKED','NOT_RUN')),
        len(obj.get('connections',[])),len(obj.get('frictions',[])))
branch='../../cram-branch-continuity-2027-01-01/'
bc=json.loads((base.parent/'cram-branch-continuity-2027-01-01'/'laws.json').read_bytes())
findings=[dict(**x,evidence=branch+'README.md') for x in bc]
md+=['','## Branch findings','',f'[Source keys and checks]({branch}README.md) · [Replay]({branch}result.json) · [All branch and session rules](registry/findings.jsonl)','',
     'Live denotes a run of the Python reference contract. Oracle denotes an external calculation. Derived denotes a deduction. Reported entries need further testing.']
table(md,['ID','Source','Status','Rule or observation'])
for x in bc:
    row(md,x['id'],esc(x['source']),x['status'],esc(x['rule']))
md+=['','## Session rules and findings','',
     'Each row identifies what to read and when it applies. Follow the evidence link for inputs, controls and exceptions. The prefix distinguishes these records from historical itinerary labels.']
table(md,['ID','Status','Observable','Rule and scope','Evidence'])
with (here/'rules.tsv').open(encoding='utf8') as f:
    for x in csv.DictReader(f,delimiter='\t'):
        assert None not in x and all(x.values())
        findings.append(x)
        row(md,x['id'],x['status'],esc(x['observable']),esc(x['rule']),f"[source]({x['evidence']})")
assert len(findings)==len({x['id'] for x in findings})
dump('findings',findings)
save('REGISTER.md','\n'.join(md)+'\n')
print(len(runs),'result files,',len(rows),'criterion records,',len(findings),'rules and findings')
