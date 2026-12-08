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




{
const add=(a,b)=>Array.from({length:Math.max(a.length,b.length)},(_,i)=>(a[i]??0n)+(b[i]??0n));
const mul=(a,b)=>{const c=Array(a.length+b.length-1).fill(0n);a.forEach((x,i)=>b.forEach((y,j)=>c[i+j]+=x*y));return c};
const scale=(a,k)=>a.map(x=>x*k);
let n=[0n,1n],d=[1n];
for(let i=0;i<3;i++){
 const s=add(mul(n,n),scale(mul(n,d),-1n)),t=mul(d,d);
 [n,d]=[add(s,scale(t,-1n)),add(s,t)];
}
assert.deepEqual(n,[-11n,-4n,14n,-32n,47n,-40n,18n,-4n,1n]);
assert.deepEqual(d,[7n,-4n,26n,-56n,61n,-48n,30n,-12n,3n]);
const ev=(a,x,m)=>a.reduceRight((v,c)=>mod(v*x+c,m),0n);
const p=11n,counts=[];
for(let m=1;m<=5;m++){
 const Q=p**BigInt(m),P=p*Q, stride=Number(Q/p);
 const phi=x=>mod((x*x-x-1n)*inverse(x*x-x+1n,P),P);
 const F=h=>{const z=ev(n,-p*h,P)*inverse(ev(d,-p*h,P),P);const hz=mod(-z,P);assert.equal(hz%p,0n);return hz/p};
 let h=0n;
 const seen=new Set();
 for(let i=0;i<Number(Q);i++){
  assert.ok(!seen.has(h));seen.add(h);
  if(i%stride===0)assert.equal(h,mod(BigInt(i/stride)*8n*BigInt(stride),Q));
  if(m<5||i%211===0){const z=phi(phi(phi(-p*h)));assert.equal(z%p,0n);assert.equal(F(h),mod(-z/p,Q));}
  h=F(h);
 }
 assert.equal(h,0n);counts.push(seen.size);
}
console.log(JSON.stringify({fullCycles:counts}));

}
{
const p=11n,limit=200, rows=[];
for(const m of [1,2,3,4,5]){
 const Q=p**BigInt(m),P=p*Q;
 const phi=u=>mod((u*u-u-1n)*inverse(u*u-u+1n,P),P);
 const F=h=>{const z=phi(phi(phi(mod(-p*h,P))));assert.equal(z%p,0n);return mod(-z/p,Q);};
 let q={x:[2n,-1n,0n,0n],e:0,w:140},en=null,previous=null,checks=0,early=[];
 for(let t=0;t<=limit;t++){
  const next=step(q,p);
  if(next.beta){
   const [d,j]=full(q.x);const rho=10000n*p**BigInt(q.e)+d[1];assert.equal(rho%p,0n);
   const h=mod(rho/p*inverse(j[1],Q),Q);
   assert.equal(h===0n,next.beta>=m+1);
   if(previous) {assert.equal(t-previous[0],3);assert.equal(h,F(previous[2]));checks++;}
   if(q.e>=m){if(!en)en=[t,q.e,h];previous=[t,q.e,h];}
   else early.push([t,q.e,Number(h),next.beta]);
  }q=next;
 }
 let h=en[2],i=0;while(h!==0n){h=F(h);i++;assert.ok(i<Number(Q));}
 rows.push({m,entry:en.map(Number),early,checks,firstLate:en[0]+3*i,period:3*Number(Q)});
}
assert.deepEqual(rows.map(r=>[r.entry,r.firstLate,r.period]),[[[8,2,8],38,33],[[8,2,30],104,363],[[11,3,1072],1556,3993],[[14,4,5447],21521,43923],[[17,5,107942],416828,483153]]);
console.log(JSON.stringify({source:rows}));

}
