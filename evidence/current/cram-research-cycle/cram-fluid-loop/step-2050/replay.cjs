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

const K=370, Q=P(K), i2=inv(2n,Q), i6=inv(6n,Q);
const V=([a,b,c,d])=>[[a,b,-a-b],[c,d,-c-d]];
const F=(a,b)=>[a[0],a[1],b[0],b[1]];
const read=(x,k)=>F(x.d,x.j).map(a=>m(a,P(k)));
function run(x,last,cb=()=>{}){
 for(let t=6;t<last;t++){const y=full(x);cb(x,y,t);x=y;}return x;
}
function tangent(x,y,z){
 const [d,j]=V(z),w=x.w;
 const r=x.d.map(a=>m(a+b*P(x.e),P(w))),a=y.vr,s=y.vj,ell=y.loss,B=P(ell+y.beta);
 const q=r.map((u,i)=>{
   const v=m((x.j[i]/P(s[i]))*inv(u/P(a[i]),Q),Q);
   return m(B*(d[i]-3n*j[i])*i6
     -P(ell+y.beta+2*s[i]-2*a[i])*v*v*d[i]*i2
     +P(ell+y.beta+s[i]-a[i])*v*j[i],Q);
 });
 return F(d.map((z,i)=>m(B*(z+at(j,i-1)-j[i])+at(q,i-1)+at(q,i+1)-2n*q[i],Q)),
          j.map((_,i)=>m(B*at(j,i-1)+at(q,i-1)-at(q,i+1),Q)));
}
const seed=atTime(900,6);
let cols=Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>i===j?1n:0n)),sum=0,h=0,maxh=0,maxGuard=0,maxQuad=0,inner=-Infinity;
const pinch={};
const final=run(seed,2050,(x,y,t)=>{
 assert(x.w-Math.max(...y.vr,...y.vj)>=K);
 const C=Math.max(0,...y.vr.map((r,i)=>r-y.beta+2*Math.max(0,r-y.vj[i])));
 maxGuard=Math.max(maxGuard,h+1+Math.max(...y.vr,...y.vj));
 sum+=y.loss;inner=Math.max(inner,2*h+C-sum);
 cols=cols.map(z=>tangent(x,y,z));
 const nu=Math.min(...cols.flat().map(z=>val(z,K)));
 assert(nu<K);
 h=sum-nu;maxh=Math.max(maxh,h);maxQuad=Math.max(maxQuad,sum-h+inner);
 if(t===1356||t===2049){
  const d=x.d.map(a=>m(a,121n)),r=x.d.map(a=>m(a+b*P(x.e),121n)),j=x.j.map(a=>m(a,121n));
  const at2={e:x.e,w:2,d,j},alt={...at2,d:d.map((a,i)=>m(a+[0n,11n,-11n][i],121n))};
  const f0=full(at2),f1=full(alt);
  assert.deepEqual(f0.vr,f1.vr);assert.deepEqual(f0.vj,f1.vj);
  pinch[t]={rho:r.map(String),j:j.map(String),scales:[x.e,y.e],vr:y.vr,vj:y.vj,outputs:[f0,f1].map(z=>[z.d.map(String),z.j.map(String)])};
 }
});
assert.equal(sum,500);assert.equal(h,246);assert.equal(maxh,246);assert.equal(maxGuard,247);assert.equal(maxQuad,258);
let failed;
for(let x=zero(320),t=0;t<2050;t++){
 if(x.d.some(a=>m(a+b*P(x.e),P(x.w))===0n)){failed=[t,x.w,x.e];break;}
 x=full(x);
}
assert.equal(failed[0],1356);
const input=read(seed,319), wide=820;
function from4(z){const [d,j]=V(z);return {e:seed.e,w:wide,d:d.map(a=>m(a,P(wide))),j:j.map(a=>m(a,P(wide)))};}
const terminal=run(from4(input),2050);
const gap=(a,b)=>Math.min(...read(a,74).map((x,i)=>val(m(x-read(b,74)[i],P(74)),74)));
assert.equal(gap(terminal,final),73);
const aliases=input.map((_,i)=>gap(run(from4(input.map((a,j)=>a+(i===j?P(319):0n))),2050),terminal));
assert.deepEqual(aliases,[73,73,73,73]);assert.equal(pinch[2049].rho[2],"66");assert.equal(pinch[2049].j[2],"34");
assert.deepEqual(pinch[2049].outputs,[[["1","1","9"],["1","10","0"]],[["10","10","2"],["10","1","0"]]]);
console.log(JSON.stringify({sum,h,maxh,maxGuard,maxQuad,failed,pinch,canonicalGap:gap(terminal,final),aliases}));
