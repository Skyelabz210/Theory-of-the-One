"use strict";
const assert=require("node:assert/strict"), b=10000n,p=11n;
const P=w=>p**BigInt(w), m=(x,q)=>(x%q+q)%q, at=(xs,i)=>xs[(i+xs.length)%xs.length];
function inv(a,q){let x=m(a,q),y=q,u=1n,v=0n;while(y){const h=x/y;[x,y]=[y,x%y];[u,v]=[v,u-h*v];}assert.equal(x,1n);return m(u,q);}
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
function gUnit(x,i,K,c){
 if(x.w<K)throw Error("insufficient live digits");
 const Q=P(K),r=m(x.d[i]+b*P(x.e),Q);
 if(r%p===0n)throw Error("nonunit source reached");
 c.push(i);
 return m(x.j[i]**2n*inv(2n*r,Q),Q);
}
const H=(x,i)=>m(at(x.d,i-1)-at(x.d,i+1)+3n*x.j[i],P(x.w));
const targeted=(x,i,K,c)=>m(-6n*(gUnit(x,(i+2)%3,K,c)-gUnit(x,(i+1)%3,K,c)),P(K));
const x4=atTime(6,4,true), c=[];
const z=targeted(x4,1,6,c), wider=atTime(18,6);
assert.equal(x4.e,0);assert.equal(wider.e,1);
assert.deepEqual(c,[0,2]);
assert.equal(m(H(wider,1),P(7)),p*z);
assert.throws(()=>targeted(atTime(5,4,true),1,6,[]),/insufficient/);
assert.throws(()=>targeted(x4,0,6,[]),/nonunit/);
// Source-derived pole: nested-width state and valuation cross-check.
const short=atTime(6,4), long=atTime(22,4);
assert.deepEqual(short.d,long.d.map(z=>m(z,P(6))));
assert.deepEqual(short.j,long.j.map(z=>m(z,P(6))));
const v=full(long); assert.deepEqual(v.vr,[0,1,0]);assert.deepEqual(v.vj,[0,0,1]);
const x7=atTime(18,7), step8=full(x7);

// Nonlinear producer chart: recent and older hold pressure contrasts in the SAME physical scale.
const crop=(g,Q)=>g.slice(0,2).map(z=>m(z-g[2],Q));
const boot=full(full(zero(76),true),true);
let C={e:boot.e,w:boot.w,recent:crop(boot.g,P(boot.w)),older:[0n,0n]};
function fields(C){
 const q=P(C.w),a=[...C.recent,0n],c=[...C.older,0n],
 u=a.map((z,i)=>z+c[i]),v=a.map((z,i)=>z-c[i]);
 return {e:C.e,w:C.w,d:u.map((z,i)=>m(at(u,i-1)+at(u,i+1)-2n*z,q)),
  j:v.map((_,i)=>m(at(v,i-1)-at(v,i+1),q))};
}
function pressureAdvance(x){
 const {d,j,e,w}=x, Q=P(w),rho=d.map(z=>m(z+b*P(e),Q)), rs=rho.map(z=>val(z,w)),ss=j.map(z=>val(z,w));
 if(rs.includes(w))return {stop:"density valuation not observed"};
 const beta=Math.max(0,...rs.map((r,i)=>r-2*ss[i]));
 const W=w-Math.max(0,...rs.flatMap((r,i)=>[2*(r-ss[i])-beta,r-ss[i]-beta])),L=P(W);
 if(W<=0)return {stop:"no certified output digit"};
 let divisions=0;
 const g=j.map((z,i)=>{const h=beta+2*ss[i]-rs[i];if(h>=W)return 0n;
  const slim=P(W-h),a=(rho[i]/P(rs[i]))%slim,u=(z/P(ss[i]))%slim;divisions++;
  return P(h)*m(u*u*inv(2n*a,slim),slim);
 });
 return {beta,W,L,g,divisions};
}
let R=atTime(86,2),coord=0,bumps=0,divisions=0;
for(let t=2;t<=256;t++){
 const x=fields(C),Q=P(x.w);assert.equal(x.e,R.e);
 for(const f of ["d","j"]){assert.deepEqual(x[f],R[f].map(z=>m(z,Q)));coord+=3;}
 if(t===256)break;
 const y=pressureAdvance(x);if(y.beta)bumps++;divisions+=y.divisions;
 C={e:x.e+y.beta,w:y.W,recent:crop(y.g,y.L),older:C.recent.map(z=>m(P(y.beta)*z,y.L))};
 R=full(R);
}
assert.equal(C.e,66);assert.equal(C.w,10);
const final=C;let firstRefusal;
for(let t=256;t<600;t++){
 const x=fields(C),y=pressureAdvance(x);
 if(y.stop){firstRefusal=[t,C.w,C.e,y.stop];break;}
 C={e:x.e+y.beta,w:y.W,recent:crop(y.g,y.L),older:C.recent.map(z=>m(P(y.beta)*z,y.L))};
}
assert(firstRefusal);
C=final;
console.log(JSON.stringify({contrastChart:{coord,bumps,divisions,width:C.w,exponent:C.e,firstRefusal},target:String(z),wideAtScale:String(m(H(wider,1),P(7))),targetReads:c,step4DensityVal:v.vr,step7DensityVal:step8.vr,step7MomentumVal:step8.vj}));
