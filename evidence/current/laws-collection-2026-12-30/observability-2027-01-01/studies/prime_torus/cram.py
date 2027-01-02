"""Bounded residue engine. No division or source accumulator in the arithmetic path."""
from dataclasses import dataclass
M,A,B=30030,13432,10800
BASE={4:0,8:0,23:0,73:0,584:0,A:0,2:1,3:1,5:1,7:1,11:1,13:1,39:1,65:1,91:1,M:1,20:16,52:40,78:40,260:196,780:196,364:92,365:146,520:456,1820:456,1460:876,2920:2336,11960:10856,18980:18396,37960:37376}
W={t:(w,1-w,0) for t,w in BASE.items()}
W.update({B:(0,0,1),208:(144,0,65),2340:(1080,0,1261),4680:(1080,0,3601),7280:(2640,0,4641),702:(378,0,325),14040:(1080,0,12961),109200:(90000,0,19201),189800:(14600,33800,141401),9100:(8100,0,1001)})
@dataclass(frozen=True)
class State:
    r:int
    s:int
    b:object=None
    def __post_init__(self):
        r,s,b=self.r,self.s,self.b
        if any(type(x)!=int or not 0<=x<t for x,t in [(r,M),(s,A)]+([] if b is None else [(b,B)])): raise ValueError('range')
        if (r-s)%2 or b is not None and ((r-b)%30 or (s-b)%8): raise ValueError('phase lock')
    @staticmethod
    def literal(d,wide=True):
        if type(d)!=int: raise ValueError('integer required')
        return State(d%M,d%A,d%B if wide else None)
    def read(self,t):
        if t not in W: raise ValueError('unsupported port')
        x,y,z=W[t]
        if z and self.b is None: raise ValueError('extension required')
        return (x*self.r+y*self.s+z*(self.b or 0))%t
    def add(self,d):
        return State((self.r+d)%M,(self.s+d)%A,None if self.b is None else (self.b+d)%B)
    def mac(self,u,v,sign=1):
        if sign not in (-1,1) or len({x.b is None for x in (self,u,v)})>1: raise ValueError('incompatible')
        return State((self.r+sign*u.r*v.r)%M,(self.s+sign*u.s*v.s)%A,None if self.b is None else (self.b+sign*u.b*v.b)%B)
    def address(self):
        return (self.read(11960)-self.read(365))%52
    def date(self):
        return ((self.read(13)+21)%13+1,(self.read(20)+17)%20+1)
    def delta_coords(self,origin):
        dv=(self.read(584)-origin.read(584))%584
        de=(self.read(11960)-origin.read(11960))%11960
        if dv%8 or de%520 or (self.read(780)-origin.read(780))%780: raise ValueError('outside difference orbit')
        return (-2*de)%23,(64*dv)%73
def operand(digits,wide=True):
    if len(digits)!=6 or any(type(i)!=int or not 0<=i<t for i,t in zip(digits,[20,20,20,20,18,20])): raise ValueError('digit')
    q=State.literal(0,wide)
    for digit,w in zip(digits,[2880000,144000,7200,360,20,1]):
        q=q.mac(State.literal(digit,wide),State.literal(w,wide))
    return q
def words(p):
    if not p['word']: raise ValueError('unresolved')
    return p['word']*p['repeat']
def seed(p):
    if p['key'] in ('SEAM','FLOOD','LINK','G122'): return 1567314
    if p['key']=='Y52':return 1569135
    if p['key'] in ('ROW','LIFT','Y4','Y13'):return 1585195
    return 0
def dated(p,state,initial):
    c,s=p['anchor']
    d=state.read(260)-initial.read(260)
    return ((c-1+d)%13+1 if c else 0,(s-1+d)%20+1 if s else 0)
def execute(q,p,undo=False):
    if p['digits']:
        return q.mac(operand(p['digits'],q.b is not None),State.literal(1,q.b is not None),-1 if undo else 1)
    w=words(p)
    for v in reversed(w) if undo else w: q=q.add(-v if undo else v)
    return q
if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    db=json.loads(Path(__file__).with_name('atlas.json').read_text())
    cli=argparse.ArgumentParser(description='Run named blocks in order. Supply two or three register residues or use the first block preset.')
    cli.add_argument('keys',nargs='+')
    cli.add_argument('--state',nargs='+',type=int)
    cli.add_argument('--undo',action='store_true')
    args=cli.parse_args()
    try:
        ps=[db['programs'][k] for k in args.keys]
        q=State(*args.state) if args.state else State.literal(seed(ps[0]))
        for p in reversed(ps) if args.undo else ps:
            q=execute(q,p,args.undo)
            print(p['key'],q,'H',q.read(365),'E',q.read(11960),'V',q.read(584),'address',q.address())
    except (ValueError,KeyError,TypeError) as e: cli.error(str(e))
