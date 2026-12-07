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
  return {x,e:e+beta,w,beta,winners:beta?g.flatMap((v,i)=>v%p!==0n?[i]:[]):[],low:r,vel:s};
}

const control=[[11n,[-3,-2,-3,-3],3], [11n,[-3,-1,-2,-3],0], [29n,[-3,-2,-3,-3],0], [29n,[-3,-1,-2,-1],17], [13n,[-3,-2,-3,-3],0]];
function label(v,p){
 const [d,J]=full(v.x).map(z=>z.map(x=>mod(x,p))), planes=[0,1,2].filter(i=>J[i]===0n&&d[(i+1)%3]===d[(i+2)%3]&&J[(i+1)%3]!==0n);
 return {d:d.map(String),J:J.map(String),leadingReflectionCenters:planes};
}
const data=control.map(([p,seed,t])=>[36,48].map(w=>{
 let s={x:seed.map(BigInt),e:0,w};
 const period=p===11n?3:p===29n?10:12;
 let out=[];
 for(let j=0;j<=t+period;j++){
  s=step(s,p);if(j>=t)out.push({t:j,bump:s.beta,stepScale:s.e,winners:s.winners,label:label(s,p)});
 }
 return {p:String(p),seed,start:t,out};
})).map(([a,b])=>{assert.deepEqual(a,b); return a;});
assert.ok(data[4].out.slice(1).every(x=>x.bump===0));
assert.deepEqual(data.map(x=>x.out[0].winners.length),[1,1,1,1,1]);
assert.deepEqual(data.slice(0,4).map(x=>x.out.at(-1).winners.length),[2,3,2,3]);
assert.deepEqual(data.slice(0,4).map(x=>x.out.at(-1).label.leadingReflectionCenters),[[],[0],[],[]]);
console.log(JSON.stringify(data));