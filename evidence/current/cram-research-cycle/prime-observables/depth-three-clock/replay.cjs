'use strict';
const assert = require('node:assert/strict');
const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m){
  let a=mod(x,m),b=m,u=1n,v=0n;
  while(b){const q=a/b;[a,b]=[b,a%b];[u,v]=[v,u-q*v]}
  assert.equal(a,1n);return mod(u,m);
}
function val(x,p,w){
  if(x===0n)return w;
  let k=0;while(k<w&&x%p===0n){k++;x/=p}return k;
}
function full([d0,d1,j0,j1]){return [[d0,d1,-d0-d1],[j0,j1,-j0-j1]]}
function step(state,p){
  let {x,e,w}=state;
  const [d,j]=full(x);
  const rho=d.map(v=>v+10000n*p**BigInt(e));
  const r=rho.map(v=>val(v,p,w)),s=j.map(v=>val(v,p,w));
  assert.ok(r.every(v=>v<w));
  const beta=Math.max(0,...r.map((v,i)=>v-2*s[i]));
  // Conservative density/momentum error budget, deliberately not the shape chart.
  const loss=Math.max(0,...r.map(v=>2*v-beta));
  assert.ok(w>loss);
  w-=loss;
  const m=p**BigInt(w), B=p**BigInt(beta), h=inverse(2n,m), h6=inverse(6n,m);
  const g=rho.map((R,i)=>{
    const a=p**BigInt(r[i]), J=B*j[i]*j[i];
    assert.equal(J%a,0n);
    return mod(J/a*inverse(2n*(R/a),m),m);
  });
  x=[0,1,0,1].map((i,k)=>{
    const l=(i+2)%3,q=(i+1)%3;
    const z=k<2 ? B*h*(d[i]+j[l]-j[q])+g[l]+g[q]-2n*g[i]
                : B*(h6*(d[l]-d[q])-h*j[i])+g[l]-g[q];
    return mod(z,m);
  });
  return {x,e:e+beta,w,beta};
}


const p=11n,P=p**3n,P2=p*p;
const phi=u=>mod((u*u-u-1n)*inverse(u*u-u+1n,P),P);
const F=h=>mod(-phi(phi(phi(mod(-p*h,P))))/p,P2);
const poly=h=>mod(h+52n-11n*h*h,P2);
const packet=q=>{
  const [d,j]=full(q.x), R=d[1]+10000n*p**BigInt(q.e);
  assert.equal(R%p,0n);assert.ok(q.w>=3);
  return mod(R/p*inverse(j[1],P2),P2);
};
const stride=(h,n)=>{for(let j=0;j<n;j++)h=F(h);return h;};
for(let h=0n;h<P2;h++){
  assert.equal(F(h),poly(h));
  assert.equal(stride(h,11),mod(h+88n,P2));
}
const seen=new Set();for(let j=0,h=30n;j<121;j++,h=F(h))seen.add(h);assert.equal(seen.size,121);
const hits=[];
let q={x:[2n,-1n,0n,0n],e:0,w:260},prev=null,comparisons=0;
for(let t=0;t<=600;t++){
 const stepQ=step(q,p);
 if(stepQ.beta){
  const h=packet(q);
  assert.equal(h===0n,stepQ.beta>=3);
  if(prev){assert.equal(t-prev.t,3);if(prev.e>=2){assert.equal(h,F(prev.h));comparisons++;}}
  if(t===5){assert.equal(q.e,0);assert.equal(h,22n);}
  if(t===8){assert.equal(q.e,2);assert.equal(h,30n);assert.ok(F(22n)!==h);}
  assert.equal(h===0n,t>=104&&(t-104)%363===0);
  if(h===0n)hits.push(t);
  prev={t,e:q.e,h};
 }
 q=stepQ;
}
const local=(x,e,j)=>({x:[2n*x,-x,0n,j],e,w:24});
const a=local(-11n*47n,3,1n),b=local(-11n*58n,3,1n);
assert.deepEqual(a.x.map(x=>mod(x,P2)),b.x.map(x=>mod(x,P2)));
const outs=[a,b].map(q=>{
 const h=packet(q);
 for(let i=0;i<3;i++){q=step(q,p);assert.equal(q.beta,i===0?1:0);}
 const g=packet(q),depth=step(q,p).beta;
 assert.equal(g,F(h));
 return [Number(h),Number(g),depth];
});
assert.deepEqual(outs.map(x=>x.slice(0,2)),[[47,0],[58,11]]);
assert.ok(outs[0][2]>=3&&outs[1][2]===2);
const sameR=[local(-11n*47n,3,1n), local(-11n*47n,3,12n)];
assert.equal(sameR[0].x[1],sameR[1].x[1]);assert.equal(mod(sameR[0].x[3],p),mod(sameR[1].x[3],p));
const momentumShort=sameR.map(s=>{
 const h=packet(s);
 for(let i=0;i<3;i++){s=step(s,p);assert.equal(s.beta,i===0?1:0);}
 const g=packet(s),depth=step(s,p).beta;assert.equal(g,F(h));
 return [Number(h),Number(g),depth];
});
assert.deepEqual(momentumShort.map(x=>x.slice(0,2)),[[47,0],[14,88]]);
assert.ok(momentumShort[0][2]>=3&&momentumShort[1][2]===2);
console.log(JSON.stringify({momentumShort,allPhases:seen.size,polyChecks:121,strideChecks:121,trajectoryReturns:comparisons,firstSecondDigits:[[5,22],[8,30]],deepHits:hits,oneShort:outs,remainingReferenceWidth:q.w}));

