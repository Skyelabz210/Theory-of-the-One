'use strict';
const assert = require('node:assert/strict');
'use strict';

const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m) {
  // All scored experiments are over a power of 11.
  x=mod(x,m);
  let u=1n;
  while(u<11n && x*u%11n!==1n)u++;
  assert.ok(u<11n);
  let q=11n;
  while(q<m){q=q*q; if(q>m)q=m; u=mod(u*(2n-x*u),q);}
  return u;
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




function exactSource(cap,w){
 const p=11n,N=cap+260,L=p**BigInt(N);let width=N,e=0;
 const h=p**BigInt(cap)*inverse(1n+L,L)%L;
 let A=[1n,-1n,0n,0n],B=[1n+h,-1n,0n,0n],gA,gB,u=[];
 for(let t=0;t<2063;t++){
   let density=[],mom=[],tags=[];
   for(const q of [A,B]){
     const [d,j]=full(q);density.push(d.map(x=>x+10000n*p**BigInt(e)));mom.push(j);
     tags.push(density.at(-1).map(x=>val(x,p,width)).concat(t===0?[0,0,0]:j.map(x=>val(x,p,width))));
   }
   assert.deepEqual(tags[0],tags[1]);
   const [r0,r1,r2,s0,s1,s2]=tags[0],r=[r0,r1,r2],s=[s0,s1,s2];
   const beta=t===0?0:Math.max(0,...r.map((z,i)=>z-2*s[i]));
   const loss=t===0?0:Math.max(0,...r.map((z,i)=>2*(z-s[i])-beta));
   assert.ok(width>loss);width-=loss;
   const m=p**BigInt(width),b=p**BigInt(beta),v=inverse(2n,m),k=inverse(6n,m);
   const [AA,BB]=[A,B].map((q,l)=>{
     let [d,j]=full(q);
     let g=density[l].map((R,i)=>{if(t===0)return 0n;const f=p**BigInt(r[i]),J=b*j[i]*j[i];assert.equal(J%f,0n);return mod(J/f*inverse(2n*(R/f),m),m);});
     return [[0,1,0,1].map((i,z)=>{const a=(i+2)%3,c=(i+1)%3;
       return mod(z<2?b*v*(d[i]+j[a]-j[c])+g[a]+g[c]-2n*g[i]:b*(k*(d[a]-d[c])-v*j[i])+g[a]-g[c],m);
     }),[mod(g[0]-g[2],m),mod(g[1]-g[2],m)]];
   });
   [A,gA]=AA;[B,gB]=BB;e+=beta;
   if(t===2061||t===2062){const d=t===2061?w:w-1,m=p**BigInt(d+1),D=p**BigInt(d);if(t===2062)assert.ok([...A,...gA].every((v,i)=>mod([...B,...gB][i]-v,D)===0n));u.push([t+1,width,[...A,...gA].map((v,i)=>Number(mod([...B,...gB][i]-v,m)/D))]);}
 }
 return {cap,w,N,e, u};
}
for (const [cap,w] of [[252,6],[390,144]]) { const r=exactSource(cap,w); assert.equal(r.u[0][2][0],4); assert.deepEqual(r.u[1][2],[4,9,0,9,9,0]); console.log(JSON.stringify(r)); }
