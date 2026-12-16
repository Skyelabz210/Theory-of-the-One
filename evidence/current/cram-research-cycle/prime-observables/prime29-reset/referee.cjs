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




const seed=[-3n,-1n,-2n,-1n];
function run(delta,w=30){
 const m=p**BigInt(w);
 let s={x:seed.map((x,i)=>x+mod(delta[i]*inverse(1n+p**20n,m),m)),e:0,w};
 const poles=[];let reset;
 for(let t=0;t<27;t++){
  s=step(s,p);if(s.beta)poles.push([t,s.beta]);if(t===17)reset=s;
 }
 const [D,J]=full(s.x),R=D.map(d=>d+10000n*p**BigInt(s.e));
 return {R,J,poles,reset,s};
}
const p=29n;
const a=JSON.parse(require('node:fs').readFileSync(require('node:path').join(__dirname,'receipt.json')));
for(const row of a.rows){
 const z=run([...row.delta.map(BigInt),0n,0n],35);
 assert.deepEqual(z.poles,[[17,1]]);
 for(const v of row.reads){
 const m=p**BigInt(v.width),slice=xs=>xs.map(x=>String(mod(x,m)));
 for(const [src,key] of [[z.reset,'reset'],[z.s,'terminal']]){
  const [D,J]=full(src.x);
  const R=D.map(d=>d+10000n*p**BigInt(src.e));
  assert.deepEqual(slice(R),v[key].R);assert.deepEqual(slice(J),v[key].J);
  assert.equal(String(mod(10000n*p**BigInt(src.e),m)),v[key].b);
 }
 }
}
console.log('PASS: all six reset and terminal pairs independently matched through the four-coordinate representation with Euclidean inverses.');
