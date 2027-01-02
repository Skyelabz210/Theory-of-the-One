"""Program counter, leaf addressing, conditional dispatch, and contexts."""
from pathlib import Path
import json
from cram import State,seed,execute,words
DB=json.loads(Path(__file__).with_name('atlas.json').read_text(encoding='utf8'))
def dispatch(q):
    if q.read(365):return None
    return 'F'+str(25+(q.address()+1)%4)
def scan():
    seen=set()
    for f in DB['faces']:
        for key in f['keys']:
            p=DB['programs'][key]
            if p['word'] and key not in seen:
                seen.add(key)
                yield f['id'],key,p
def whole(wide=True):
    tape=list(scan())
    contexts={}
    length=0
    for face,key,p in tape:
        contexts[key]=execute(State.literal(seed(p),wide),p)
        length+=len(words(p))
    restored=contexts.copy()
    for face,key,p in reversed(tape):
        restored[key]=execute(restored[key],p,True)
        assert restored[key]==State.literal(seed(p),wide)
    return contexts,length
def linked(q):
    for i,d in enumerate(words(DB['programs']['LINK']),1):
        q=q.add(d)
        yield i,q,dispatch(q)
if __name__=='__main__':
    for wide in [False,True]:
        c,n=whole(wide)
        print('Registers',3 if wide else 2,'programs',len(c),'instructions',n,'reverse sweep passed')
    for pc,q,f in linked(State(5754,9202,1314)):
        if f or pc==1:print(pc,q,f,q.date())
