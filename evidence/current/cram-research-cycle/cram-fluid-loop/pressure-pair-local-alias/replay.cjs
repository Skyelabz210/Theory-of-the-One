"use strict";
const assert=require("node:assert/strict"), b=10000n,p=11n;
const P=w=>p**BigInt(w), m=(x,q)=>(x%q+q)%q, at=(xs,i)=>xs[(i+xs.length)%xs.length];
function inv(a,q){
 let u=1n;while(u<11n&&(a*u-1n)%11n)u++;
 assert(u<11n);let mod=11n;
 while(mod<q){mod*=mod;if(mod>q)mod=q;u=m(u*(2n-m(a,mod)*u),mod);}
 return u;
}
function val(a,w){if(a===0n)return w;let d=0;while(a%p===0n){a/=p;d++;}return d;}
const zero=w=>({e:0,w,d:[1n,P(w)-1n,0n],j:[0n,0n,0n]});
function full(x,linearized=false){
 const {d,j,e,w}=x,Q=P(w),r=d.map(z=>m(b*P(e)+z,Q)),vr=r.map(z=>val(z,w)),vj=j.map(z=>val(z,w));
 if(vr.includes(w))throw Error("unknown density valuation");
 const beta=Math.max(0,...vr.map((a,i)=>a-2*vj[i])),
 loss=Math.max(0,...vr.map((a,i)=>2*(a-vj[i])-beta),...vr.map((a,i)=>a-vj[i]-beta)),W=w-loss,L=P(W),B=P(beta);
 const g=j.map((z,i)=>z===0n?0n:m(P(beta+2*vj[i]-vr[i])*(z/P(vj[i]))**2n*inv(2n*(r[i]/P(vr[i])),L),L));
 let ds,js;
 if(linearized){
  ds=d.map((z,i)=>m(B*(z*inv(2n,L)+(at(j,i-1)-at(j,i+1))*inv(2n,L))+at(g,i-1)+at(g,i+1)-2n*g[i],L));
  js=j.map((z,i)=>m(B*(-z*inv(2n,L)+(at(d,i-1)-at(d,i+1))*inv(6n,L))+at(g,i-1)-at(g,i+1),L));
 }else{
  const q=d.map((z,i)=>m(B*(z-3n*j[i])*inv(6n,L)+g[i],L));
  const plus=q.map((z,i)=>m(z+B*j[i],L)),stay=q.map((z,i)=>m(B*d[i]-plus[i]-z,L));
  ds=d.map((_,i)=>m(at(plus,i-1)+stay[i]+at(q,i+1),L));
  js=j.map((_,i)=>m(at(plus,i-1)-at(q,i+1),L));
 }
 assert.equal(m(ds.reduce((a,z)=>a+z,0n),L),0n);
 assert.equal(m(js.reduce((a,z)=>a+z,0n),L),0n);
 return {e:e+beta,w:W,d:ds,j:js,vr,vj,beta,loss,g};
}
function atTime(w,t,lin=false){let x=zero(w);for(let k=0;k<t;k++)x=full(x,lin);return x;}


const C=(x,w)=>x.g.slice(0,2).map(a=>m(a-x.g[2],P(w))), fs=x=>[x.d,x.j].flat().map(String);
function attempt(t,c){
 const cp=rr[t],d=cp.d.map(BigInt),j=cp.j.map(BigInt);
 d[0]+=11n*BigInt(c[0]);d[1]+=11n*BigInt(c[1]);d[2]-=11n*BigInt(c[0]+c[1]);
 j[0]+=11n*BigInt(c[2]);j[1]+=11n*BigInt(c[3]);j[2]-=11n*BigInt(c[2]+c[3]);
 const x={e:cp.e,w:2,d:d.map(a=>m(a,121n)),j:j.map(a=>m(a,121n))};
 const y=full(x,true),z=full(y,true);if(y.beta||z.beta)throw Error("unexpected");
 const rh=z.d.map(a=>m(a+b*P(z.e),121n).toString());
 if(rh.includes("0"))return {error:"unknown density valuation",rh};
 {const q=full(z,true);return {x:fs(x), pair:[C(z,1).map(String),C(y,1).map(String)], widerPair:[C(z,2).map(String),C(y,2).map(String)],vr:q.vr,vj:q.vj,beta:q.beta,rh,output:fs(q),g:C(q,1).map(String)};}
}
// Independent moving-population source referee; only materialize capped residues.
const rr={}; let ref=zero(580);
for(let time=0;time<=2047;time++){
 if(time===1354||time===2047)rr[time]={e:ref.e,d:ref.d.map(a=>String(m(a,121n))),j:ref.j.map(a=>String(m(a,121n)))};
 if(time<2047)ref=full(ref,false);
}
const out=[];
for(const t of [1354,2047]){
 const base=attempt(t,[0,0,0,0]);let found,all=new Set();
 for(let i=0;i<14641;i++){const c=Array.from({length:4},(_,j)=>Math.floor(i/11**j)%11),a=attempt(t,c);
 if(a.error||String(a.pair)!==String(base.pair)||String(a.vr)!==String(base.vr)||String(a.vj)!==String(base.vj))continue;
 all.add(String(a.g));if(String(a.g)!==String(base.g)&&!found)found={c,a};}
 const expected=t===1354?
  {count:80,change:[2,0,0,0],pair:[["1","1"],["10","10"]],from:["6","10"],to:["5","7"]}:
  {count:10,change:[1,0,0,0],pair:[["9","6"],["0","7"]],from:["10","10"],to:["9","9"]};
 assert.equal(all.size,expected.count);
 assert.deepEqual(found.c,expected.change);
 assert.deepEqual(base.pair,expected.pair);
 assert.deepEqual(base.g,expected.from);
 assert.deepEqual(found.a.g,expected.to);
 out.push({t,base,found,n:all.size});
}console.log(JSON.stringify(out,null,2));
