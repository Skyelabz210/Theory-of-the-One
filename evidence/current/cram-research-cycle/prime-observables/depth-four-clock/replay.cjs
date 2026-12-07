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



const p=11n,Q=p**3n,P=p*Q;
const phi=u=>mod((u*u-u-1n)*inverse(u*u-u+1n,P),P);
const F=h=>{const z=phi(phi(phi(mod(-p*h,P))));assert.equal(z%p,0n);return mod(-z/p,Q);};
const old=h=>mod(h+52n-11n*h*h,121n);
const stride=(h,n)=>{for(let j=0;j<n;j++)h=F(h);return h;};
let q={x:[2n,-1n,0n,0n],e:0,w:625},entry=null,comp=0, prior=null;const zeroExact=[],early=[];
const H=s=>{const [d,j]=full(s.x),R=10000n*p**BigInt(s.e)+d[1];assert.equal(R%p,0n);assert.ok(s.w>=4);return mod(R/p*inverse(j[1],Q),Q);};
for(let t=0;t<=1600;t++){
 const next=step(q,p);
 if(next.beta){
  const h=H(q);
  if(t<11)early.push([t,q.e,Number(h),next.beta]);
  if(t===11)entry=[t,q.e,Number(h)];
  if(t>11){assert.equal(t-prior.t,3);assert.equal(h,F(prior.h));comp++;}
  if(next.beta>=4)zeroExact.push(t);
  assert.equal(h===0n,next.beta>=4);
  prior={t,h};
 }
 q=next;
}
assert.deepEqual(entry,[11,3,1072]);assert.deepEqual(zeroExact,[1556]);assert.ok(early.every(x=>x[3]<4));
for(let h=0n;h<Q;h++){
 assert.equal(F(h)%121n,old(h));
 assert.equal(F(h),mod(1141n+243n*h-11n*h*h+968n*h*h*h,Q));
 assert.equal(stride(h,121),mod(h+968n,Q));
}
let h=BigInt(entry[2]),steps=0;const seen=new Set(),zeros=[];
while(!seen.has(h)){seen.add(h);if(h===0n)zeros.push(entry[0]+3*steps);h=F(h);steps++;}
assert.equal(seen.size,1331);assert.deepEqual(zeros,[1556]);
let m=0n;while(F(m)!==0n)m++;
assert.ok(m%p);
const local=(h,j)=>({x:[-2n*p*h,p*h,0n,j],e:4,w:28});
const modDensity=[local(m,1n),local(m+121n,1n)],modMomentum=[local(m,1n),local(m,122n)];
assert.deepEqual(modDensity[0].x.map(x=>mod(x,Q)),modDensity[1].x.map(x=>mod(x,Q)));
assert.equal(mod(modMomentum[0].x[3],121n),mod(modMomentum[1].x[3],121n));
const compare=input=>input.map(s=>{
 const h=H(s);for(let i=0;i<3;i++){s=step(s,p);assert.equal(s.beta,i===0?1:0);}
 const f=H(s),d=step(s,p).beta;assert.equal(f,F(h));return [Number(h),Number(f),d];
});
const controls=[compare(modDensity),compare(modMomentum)];
for(const r of controls){assert.ok(r[0][2]>=4);assert.equal(r[1][2],3);}
console.log(JSON.stringify({entry,early,cycle:seen.size,zeros,returnSpacing:3993,stride121:968,comp,zeroExact,controls,remainingOracleWidth:q.w}));
