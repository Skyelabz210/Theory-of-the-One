"use strict";
const assert = require("node:assert/strict");
const mod=(x,m)=>((x%m)+m)%m;
const floor=(x,m)=>(x-mod(x,m))/m;
const sum=a=>a.reduce((t,x)=>t+x,0n);
const zeros=n=>Array(n).fill(0n);
const shift=(a,i)=>a[(i+a.length)%a.length];
// Direct streaming of the three outgoing groups, not the invariant formulas.
function stream(d,J,q){
  const plus=q.map((x,i)=>x+J[i]), rest=d.map((x,i)=>x-q[i]-plus[i]);
  return [d.map((_,i)=>shift(plus,i-1)+rest[i]+shift(q,i+1)),
          J.map((_,i)=>shift(plus,i-1)-shift(q,i+1))];
}
const parity=(d,J)=>d.map((x,i)=>mod(x-J[i],2n));
const fold=a=>a.reduce((out,x,i)=>(out[i%3]+=x,out),zeros(3));
const fd=d=>fold(d).map((x,i,ds)=>mod(shift(ds,i-1)-x,3n));
const ny=J=>sum(J.map((x,i)=>i%2?-x:x));
let rng=109n;
const draw=()=>{rng=mod(48271n*rng,2147483647n);return mod(rng,2001n)-1000n;};
let parityChecks=0,foldChecks=0,nyChecks=0;
for(let n=3;n<=48;n++){
  for(let test=0;test<256;test++){
    const d=zeros(n).map(draw), J=zeros(n).map(draw), q=zeros(n).map(draw);
    if(test%2===0) J[0]-=mod(sum(J),3n);
    const [dn,Jn]=stream(d,J,q);
    assert.deepEqual(parity(dn,Jn),parity(d,J)); parityChecks+=n;
    assert.equal(sum(dn),sum(d)); assert.equal(sum(Jn),sum(J));
    if(n%3===0){
      const c=mod(sum(J),3n);
      assert.deepEqual(fd(dn),fd(d).map(x=>mod(x+c,3n)));foldChecks+=3;
    }
    if(n%2===0){assert.equal(ny(Jn),-ny(J));nyChecks++;}
  }
}
let replays=0;
for(let s=1n;s<=60n;s++) for(let r0=0n;r0<6n;r0++){
  let d=[s,-s,0n],J=zeros(3),r=zeros(3).fill(r0);
  const ph=parity(d,J), shadow=fd(d);
  for(let t=1;t<=64;t++){
    const u=d.map((x,i)=>x-3n*J[i]+r[i]),q=u.map(x=>floor(x,6n));
    r=u.map(x=>mod(x,6n)); [d,J]=stream(d,J,q);
    assert.deepEqual(parity(d,J),ph);assert.deepEqual(fd(d),shadow);
    if(t===2&&s%6n===0n) assert.deepEqual([...d,...J],zeros(6));
    if(s%6n!==0n) assert([...d,...J].some(x=>x!==0n));
  }
  replays++;
}
// Sixfold population scale, specific nonlinear second-step control.
const b=60000n,D=b**3n,G=6n*D;
function move(d,J,r){
  const n=d.map((x,i)=>(x-3n*J[i])*D+3n*J[i]**2n*(b*b-b*x+x*x)+r[i]);
  const rr=n.map(x=>mod(x,G));
  const q=n.map((x,i)=>floor(x, G));
  for(const p of [7n,11n,13n,19n,17n]){
    const inv=Array.from({length:Number(p)},(_,i)=>BigInt(i)).find(i=>mod(G*i,p)===1n);
    assert.deepEqual(n.map((x,i)=>mod((mod(x,p)-mod(rr[i],p))*inv,p)),q.map(x=>mod(x,p)));
  }
  return [...stream(d,J,q),rr];
}
const [d1,J1,r1]=move([6n,-6n,0n],zeros(3),zeros(3));
assert.deepEqual(d1,[3n,-3n,0n]);assert.deepEqual(J1,[1n,1n,-2n]);assert.deepEqual(r1,zeros(3));
const [d2,J2,r2]=move(d1,J1,r1);
assert.deepEqual([...d2,...J2],zeros(6));assert(r2.every(x=>x>0n));
// g is the honest nonlinear correction. The linear contribution at step 2 is zero.
const g=J1.map((x,i)=>[x*x,2n*(b+d1[i])]);
const H=g.reduce((a,x)=>a*x[1],1n),v=g.map(([n,k])=>n*(H/k));
const dv=v.map((x,i)=>shift(v,i-1)+shift(v,i+1)-2n*x);
const jv=v.map((_,i)=>shift(v,i-1)-shift(v,i+1));
assert(dv.some(x=>x!==0n)&&jv.some(x=>x!==0n));
const abs=x=>x<0n?-x:x;
assert(dv.every(x=>abs(x)*15000n<H));
assert(jv.every(x=>abs(x)*30000n<H));
const str=(a)=>a.map(String).join(",");
console.log("arbitrary-q plane parity checks:",parityChecks);
console.log("folded density comparisons (including nonzero-total controls):",foldChecks);
console.log("true even-grid alternating-momentum checks:",nyChecks);
console.log("linear scale/initial-phase replays (64 steps each):",replays);
console.log("scale-6 nonlinear step 2 integer moments zero with positive parking remainders");
console.log("unrounded nonlinear step 2 rational density numerators:",str(dv));
console.log("unrounded nonlinear step 2 rational momentum numerators:",str(jv));
console.log("common denominator:",String(H));
