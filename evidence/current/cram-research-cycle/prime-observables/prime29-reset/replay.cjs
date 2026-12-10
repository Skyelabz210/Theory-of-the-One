'use strict';
const assert=require('node:assert/strict');
const p=29n;
const mod=(x,m)=>(x%m+m)%m;
const pow=(x,k,m)=>{
 let y=1n;x=mod(x,m);
 while(k){if(k&1n)y=y*x%m;x=x*x%m;k>>=1n;}
 return y;
};
const inv=(x,m)=>{
 assert.notEqual(mod(x,p),0n);
 const y=pow(x,m-m/p-1n,m);assert.equal(mod(x*y,m),1n);return y;
};
function v(x,w) {
 let k=0;
 while(k<w&&x%p===0n){x/=p;k++;}
 return k;
}
function advance(s, forceUnit=false) {
 const {R,J,b,w}=s;
 const rr=R.map(x=>v(x,w)),aa=J.map(x=>v(x,w));
 assert.ok(rr.every(r=>r<w));
 const deficits=rr.map((r,i)=>r-2*aa[i]);
 const beta=Math.max(0,...deficits);
 const loss=Math.max(0,...rr.map(r=>2*r-beta));
 assert.ok(w>loss);
 if(forceUnit)assert.ok(rr.every(r=>r===0));
 const wOut=w-loss,m=p**BigInt(wOut),B=p**BigInt(beta);
 const half=inv(2n,m),sixth=inv(6n,m);
 const g=R.map((r,i)=>{
  const d=p**BigInt(rr[i]),numer=B*J[i]*J[i];
  assert.equal(numer%d,0n);
  return mod(numer/d*inv(2n*(r/d),m),m);
 });
 const pairs=R.map((r,i)=>{
  const l=(i+2)%3,q=(i+1)%3;
  return [
   mod(B*half*(r+b+J[l]-J[q])+g[l]+g[q]-2n*g[i],m),
   mod(B*(sixth*(R[l]-R[q])-half*J[i])+g[l]-g[q],m)
  ];
 });
 const next={R:pairs.map(x=>x[0]),J:pairs.map(x=>x[1]),b:mod(B*b,m),w:wOut};
 assert.equal(mod(next.R.reduce((a,b)=>a+b,0n)-3n*next.b,m),0n);
 assert.equal(mod(next.J.reduce((a,b)=>a+b,0n),m),0n);
 return {next,beta,deficits};
}
function prefix(w,d) {
 const m=p**BigInt(w), denom=inv(1n+p**20n,m);
 const x=d.map(z=>z*denom), seed=[-3n+x[0],-1n+x[1],-2n,-1n];
 const [d0,d1,j0,j1]=seed;
 let s={R:[10000n+d0,10000n+d1,10000n-d0-d1].map(x=>mod(x,m)),
        J:[j0,j1,-j0-j1].map(x=>mod(x,m)),b:10000n,w};
 const poles=[]; let reset;
 for(let t=0;t<27;t++){
  const a=advance(s,t>17);
  if(a.beta)poles.push([t,a.beta,a.deficits]);
  else assert.ok(s.R.every(r=>v(r,s.w)===0));
  s=a.next;if(t===17)reset=s;
 }
 assert.deepEqual(poles,[[17,1,[0,1,0]]]);
 return {reset,terminal:s};
}
function cut(s,w) {
 const m=p**BigInt(w);
 return {R:s.R.map(x=>mod(x,m)),J:s.J.map(x=>mod(x,m)),b:mod(s.b,m),w};
}
function pair(s) {
 return [s.R[1],mod(p*s.J[1]**2n,p**BigInt(s.w))];
}
function support(s) {
 assert.ok(s.w>=2);
 assert.deepEqual([v(s.R[0],s.w),v(s.R[2],s.w),v(s.J[0],s.w),v(s.J[2],s.w)],[1,1,0,0]);
 const [r,q]=pair(s);if(!r&&!q)return 'refuse';
 const a=v(r,s.w),b=v(q,s.w);
 return a<b?'sides':a>b?'center':'all';
}
const fixtures=[
 [[841n,0n],2,3,'sides',[6728n,0n]],
 [[0n,0n],3,4,'all',[512169n,170723n]],
 [[0n,487780n],4,4,'center',[0n,170723n]]
];
assert.ok(3n*11n**27n < 50n*10n**27n);
assert.ok(15n*7n*9912n+14n*400n < 11n*14n*7n*9912n/10n);
assert.ok(13n*9912n+12n*50n < 11n*12n*9912n/10n);
const rows=[];
for(const [d,r,w,answer,expect] of fixtures){
 const a=prefix(24,d),b=prefix(36,d);
 assert.deepEqual(b.terminal.R.map(x=>v(x,b.terminal.w)),[1,r,1]);
 assert.deepEqual(b.terminal.J.map(x=>v(x,b.terminal.w)),[0,1,0]);
 const reads=[];
 for(const width of [w-1,w]) {
  let s=cut(a.reset,width);
  assert.deepEqual(s,cut(b.reset,width));
  for(let t=18;t<27;t++)s=advance(s,true).next;
  assert.deepEqual(s,cut(a.terminal,width));assert.deepEqual(s,cut(b.terminal,width));
  const out=support(s);
  assert.equal(out,width<w?'refuse':answer);
  assert.deepEqual(pair(s),width<w?[0n,0n]:expect);
  reads.push({width,reset:cut(a.reset,width),terminal:s,pair:pair(s),support:out});
 }
 rows.push({delta:d,densityDepth:r,momentumDepth:1,reads});
}
const [a,b,c]=fixtures.map(([d])=>prefix(24,d));
assert.deepEqual(cut(b.reset,2),cut(c.reset,2));
assert.notDeepEqual(cut(b.reset,3),cut(c.reset,3));
assert.deepEqual([b,c].map(x=>pair(cut(x.terminal,3))),[[0n,0n],[0n,0n]]);
assert.deepEqual([a,b,c].map(x=>cut(x.reset,1)),Array(3).fill(cut(a.reset,1)));
console.log(JSON.stringify({schema:'prime29-reset-support-1',p,firstPole:17,reset:18,output:27,
 seed:'(-3+delta0/(1+29^20),-1+delta1/(1+29^20),-2,-1)',unitSteps:9,rows},
 (_,x)=>typeof x==='bigint'?x.toString():x,2));
