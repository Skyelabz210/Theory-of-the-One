"use strict";
const assert=require("node:assert/strict");
const mod=(x,m)=>(x%m+m)%m, M=30030n;
function carrier(r,s,A,g,inverse){
 const gap=mod(s-r,A);
 if(gap%g!==0n)return null;
 return mod((gap/g)*inverse,A/g);
}
let routes=0;
for(let k=-1152n;k<=1152n;k++)for(const r of [0n,1n,5n,6n,143n,2730n,15015n,30029n]){
 const x=r+M*k,c4=carrier(r,mod(x,24n),24n,6n,1n);
 const c3=carrier(r,mod(x,18n),18n,6n,1n);
 const c12=carrier(r,mod(x,72n),72n,6n,1n);
 assert.equal(c4,mod(k,4n)); assert.equal(c3,mod(k,3n));assert.equal(c12,mod(k,12n));
 assert.equal(mod(c12,4n),c4);assert.equal(mod(c12,3n),c3);
 const r6=r%6n;
 assert.equal(mod((r-r6)/6n+c12,12n),mod((x-mod(x,6n))/6n,12n));
 assert.equal(carrier(r,mod(x+1n,72n),72n,6n,1n),null);
 assert.equal(carrier(r,mod(x+12n*M,72n),72n,6n,1n),c12);
 routes++;
}
// Exact nonlinear two-step fixture numerator and the first two earlier tags.
// Independently project the unaltered f packet (terms 1,+1,-2).
const af=[60003n,59997n,60000n],j=[1n,1n,-2n];
const u0=[1n,-1n,0n,0n,0n,0n],u1=[3n,-3n,0n,1n,1n,-2n];
function N2(p){
 const g=j.map((x,i)=>mod(x*x*af[(i+1)%3]*af[(i+2)%3],p));
 return [...g.map((x,i)=>g[(i+1)%3]+g[(i+2)%3]-2n*x),
         ...g.map((_,i)=>g[(i+2)%3]-g[(i+1)%3])].map(x=>mod(x,p));
}
function source(p) {
 const w0=u0.map(x=>mod(x,p));
 const w1=u1.map((x,i)=>mod(x+u0[i],p));
 const w2=N2(p).map((x,i)=>mod(x+u1[i]-2n*u0[i],p));
 return w2.map((x,i)=>mod(x-mod(w1[i]-w0[i],p)+2n*w0[i],p));
}
const r=source(M), denominators=[12n,...af];
function v(x,p){let z=0;assert(x!==0n);while(x%p===0n){z++;x/=p;}return z;}
for(const [p,A,g,inverse,expected] of [
 [2n,128n,2n,23n,[5,5,4,5,5,1]],
 [3n,243n,3n,50n,[3,3,3,2,3,3]]
]){
 assert.equal(mod(M/g*inverse,A/g),1n);
 const e=denominators.reduce((x,d)=>x+v(d,p),0);
 assert.equal(A,p**BigInt(e));
 const s=source(A);
 const deficits=r.map((chart,i)=>{
   const k=carrier(chart,s[i],A,g,inverse);
   assert(k!==null);
   const residue=mod(chart+M*k,A);
   assert.equal(residue,N2(A)[i]);
   assert(residue!==0n);
   const t=v(residue,p);
   assert.equal(residue%(p**BigInt(t)),0n);
   assert.notEqual((residue/(p**BigInt(t)))%p,0n);
   return e-t;
 });
 assert.deepEqual(deficits,expected);
 console.log("remaining denominator exponents mod "+String(p)+":",deficits.join(","));
}
console.log("signed carrier, alias, incompatible-source and quotient controls:",routes);
