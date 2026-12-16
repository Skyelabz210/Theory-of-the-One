'use strict';
const assert=require('node:assert/strict');
const p=11n;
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
function prefix(w,delta=0n){
 const m=p**BigInt(w),u=mod(delta*inv(1n+p**24n,m),m);
 const start={R:[9996n+u,10000n,10004n-u].map(r=>mod(r,m)),J:[-4n,2n,2n].map(j=>mod(j,m)),b:10000n,w};
 let s=start; const poles=[];
 for(let t=0;t<10;t++){
  const a=advance(s);
  if(a.beta)poles.push([t,a.beta,a.deficits]);
  s=a.next;
  if(t===7)start.reset=s;
 }
 assert.deepEqual(poles,[[7,1,[0,1,0]]]);
 return {reset:start.reset, terminal:s};
}
function cut(s,w){
 const m=p**BigInt(w);
 return {R:s.R.map(x=>mod(x,m)),J:s.J.map(x=>mod(x,m)),b:mod(s.b,m),w};
}
function support(s){
 const m=p**BigInt(s.w),r=mod(s.R[1],m),q=mod(p*s.J[1]*s.J[1],m);
 assert.deepEqual([v(s.R[0],s.w),v(s.R[2],s.w),v(s.J[0],s.w),v(s.J[2],s.w)],[1,1,0,0]);
 if(!r&&!q)return 'refuse';
 const a=v(r,s.w),b=v(q,s.w);
 return a<b?'sides':a>b?'center':'all';
}
const fixtures=[[0n,4,'sides',9317n,6897n,3],[5324n,5,'sides',87846n,65461n,4],[78529n,6,'all',644204n,1192818n,5],[1205886n,6,'center',0n,1192818n,6]];
const rows=[];
for(const [delta,want,expected,r,j,rhoDepth] of fixtures){
 const narrow=prefix(28,delta),wide=prefix(40,delta),results=[];
 for(const w of [want-1,want]){
  const reset=cut(narrow.reset,w);
  assert.deepEqual(reset,cut(wide.reset,w));
  const result=advance(advance(reset,true).next,true).next;
  assert.deepEqual(result,cut(narrow.terminal,w));
  assert.deepEqual(result,cut(wide.terminal,w));
  results.push({width:w,reset,terminal:result,support:support(result)});
 }
 assert.equal(results[0].support,'refuse');
 assert.equal(results[1].support,expected);
 assert.equal(results[1].terminal.R[1],r);
 assert.equal(results[1].terminal.J[1],j);
 assert.equal(r%p**3n,0n);
 assert.equal(j%p**2n,0n);
 for(const t of [narrow.terminal,wide.terminal])assert.deepEqual([v(t.R[1],t.w),v(t.J[1],t.w)],[rhoDepth,2]);
 rows.push({delta,rhoDepth,momentumDepth:2,results});
}
const basePacket=delta=>prefix(28,delta).reset;
const named=[5324n,78529n,1205886n].map(basePacket);
assert.deepEqual(cut(named[0],3),cut(named[1],3));
assert.deepEqual(cut(named[1],3),cut(named[2],3));
assert.deepEqual(cut(named[1],4),cut(named[2],4));
assert.notDeepEqual(cut(named[1],5),cut(named[2],5));
console.log(JSON.stringify({sharedResetDigitsAllThree:3,sharedResetDigitsTieAndCenter:4,p,seedFamily:'(-4+delta/(1+11^24),0,-4,2)',firstPole:7,reset:8,return:10,rows},(_,x)=>typeof x==='bigint'?x.toString():x));
