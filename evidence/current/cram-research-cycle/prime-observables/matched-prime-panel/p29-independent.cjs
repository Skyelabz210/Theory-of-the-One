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
  return {x,e:e+beta,w,beta,terms:g};
}

let q={x:[1n,-1n,0n,0n],e:0,w:760};
const seen=[];
for(let t=0;t<=3275;t++){
 const n=step(q,29n);
 if(t===3275){
  const [d,j]=full(q.x), H=d.map(x=>val(x+10000n*29n**BigInt(q.e),29n,q.w));
  const caps=[[9,5],[8,4]].map(z=>z.map((w,i)=>String(mod(n.terms[i]-n.terms[2],29n**BigInt(w)))));
  assert.deepEqual(caps,[["9332877583492","7543023"],["328442150194","470213"]]);
  assert.deepEqual(H,[0,2,0]);assert.equal(q.e,450);assert.equal(n.beta,2);
  console.log(JSON.stringify({t,e:q.e,bump:n.beta,densityValuations:H,momentumValuations:j.map(x=>val(x,29n,q.w)),width:q.w,pressure:caps}));
 }
 q=n;
}
