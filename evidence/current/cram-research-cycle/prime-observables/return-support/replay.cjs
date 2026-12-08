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




const rows=[
 [11n,[-3,-2,-3,-3],6,1,[3289,4686,14564],[15,99,7],2],
 [11n,[-3,-1,-2,-3],3,1,[10670,6655,5214],[41,11,69],3],
 [29n,[-3,-2,-3,-3],10,2,[492188,98890,278922],[291,376,174],2],
 [29n,[-3,-1,-2,-1],27,1,[615728,512169,449384],[41,174,626],3]
];
const analyze=(R,J,p)=>{const h=R.map((x,i)=>val(x,p,30)-2*val(J[i],p,30));const H=Math.max(...h);return h.flatMap((v,i)=>v===H?[i]:[]);};
const take=(a,P)=>a.map(x=>Number(mod(x,P)));
const bump=(a,c,s,b)=>a.map((x,i)=>x+(i===c?b:i===s?-b:0n));
const out=[];
for(const [p,seed,t,c,expectedR,expectedJ,count] of rows){
 const states=[36,48].map(w=>{let s={x:seed.map(BigInt),e:0,w};for(let i=0;i<t;i++)s=step(s,p);return s;});
 const extract=s=>{const [D,J]=full(s.x);return [D.map(x=>x+10000n*p**BigInt(s.e)),J]};
 const [R,J]=extract(states[1]), [R0,J0]=extract(states[0]);
 assert.deepEqual(take(R,p**5n),take(R0,p**5n));assert.deepEqual(take(J,p**3n),take(J0,p**3n));
 assert.deepEqual(take(R,p**4n),expectedR);assert.deepEqual(take(J,p**2n),expectedJ);
 const [a,z]=[0,1,2].filter(i=>i!==c);
 assert.equal(J[c]%p,0n);
 for(const i of [a,z]){assert.equal(val(R[i],p,30),1);assert.equal(val(J[i],p,30),0);}
 const W=analyze(R,J,p);assert.equal(W.length,count);
 let aliases=[],saturated=[];
 if(count===3){
  const p2=p*p,p3=p2*p,p4=p3*p,p5=p4*p;
  const R2=bump(R,c,a,p2),R4=bump(R,c,a,mod(p4-R[c],p5)), J2=bump(J,c,a,mod(p2-J[c],p3));
  assert.equal(val(R4[c],p,30),4);assert.equal(val(J2[c],p,30),2);
  assert.deepEqual(take(R2,p2),take(R,p2));assert.deepEqual(take(R4,p3),take(R,p3));assert.deepEqual(take(J2,p),take(J,p));
  aliases=[analyze(R2,J,p),analyze(R4,J,p),analyze(R,J2,p)];
  assert.deepEqual(aliases,[[a,z],[c],[a,z]]);
  for(let depth=4;depth<=6;depth++){
   const P=p**BigInt(depth), Rp=bump(R4,c,a,mod(P-R4[c],P*p));
   assert.deepEqual(take(Rp,p4),take(R4,p4));saturated.push(analyze(Rp,J2,p));
  }
  assert.deepEqual(saturated,[[a,z],[0,1,2],[c]]);
 }
 out.push({p:Number(p),seed,t,c,R:expectedR,J:expectedJ,winners:W,aliases,saturated});
}
console.log(JSON.stringify(out));
