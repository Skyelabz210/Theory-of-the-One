"use strict";
const assert=require("node:assert/strict");
const H=64, ps=[2n,3n,5n,7n,11n,13n,17n,19n];
const m=(x,p)=>(x%p+p)%p, zeros=n=>Array(n).fill(0n);
const add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]);
const mul=(c,a)=>a.map(x=>c*x), sum=a=>a.reduce((x,y)=>x+y,0n);
const V=(a,p)=>a.map(x=>m(x,p)), shift=(a,j)=>a.map((_,i)=>a[(i+j+a.length)%a.length]);
function stream(d,J,q){
  const plus=add(q,J), rest=sub(sub(d,q),plus);
  return [...add(add(shift(plus,-1),rest),shift(q,1)),...sub(shift(plus,-1),shift(q,1))];
}
function A(v){
 const N=v.length/2,d=v.slice(0,N),J=v.slice(N);
 return stream(mul(6n,d),mul(6n,J),sub(d,mul(3n,J)));
}
// Coefficients of unaltered Ramanujan f, computed afresh within a lane.
function f(p){
 const result=zeros(H+1);let row=zeros(H+1);row[0]=1n;
 for(let k=0;k*k<=H;k++){
   if(k>0)for(let power=0;power<2;power++)for(let i=k;i<=H;i++)row[i]=m(row[i]-row[i-k],p);
   for(let i=k*k;i<=H;i++)result[i]=m(result[i]+row[i-k*k],p);
 }
 return result;
}
const fp=f(2n), odd=zeros(H+1);odd[0]=1n;
for(let j=1;j<=H;j+=2)for(let i=H;i>=j;i--)odd[i]=m(odd[i]+odd[i-j],2n);
assert.deepEqual(fp,odd);assert.deepEqual(fp.slice(0,4),[1n,1n,0n,1n]);
function packet(series, ff,p){
 return series.map((_,i)=>V(series.slice(0,i+1).reduce((a,v,j)=>add(a,mul(ff[i-j],v)),zeros(series[0].length)),p));
}
function readAt(w, ff, p) {
 const decoded=[];
 for(let i=0;i<w.length;i++){
   let v=w[i];for(let j=1;j<=i;j++)v=sub(v,mul(ff[j],decoded[i-j]));
   decoded.push(V(v,p));
 }
 return decoded;
}
let linear=0;const v0=[1n,-1n,0n,0n,0n,0n],v1=A(v0);
assert.deepEqual(v1,[3n,-3n,0n,1n,1n,-2n]);
for(const p of ps){
 const ff=f(p);
 for(const v of [v0,[0n,1n,-1n,0n,0n,0n],[0n,0n,0n,1n,-1n,0n],[0n,0n,0n,0n,1n,-1n]]){
  const av=A(v);
  // Time-jump packet directly from the two initial coefficients; no rounded steps.
  const w=ff.map((fi,i)=>V(add(mul(fi,v),mul(i===0?0n:ff[i-1],av)),p));
  const u=readAt(w,ff,p); let ref=V(v,p);
  for(let t=0;t<=H;t++){assert.deepEqual(u[t],ref);ref=V(A(ref),p);linear+=v.length;}
  assert(u.slice(2).every(x=>x.every(y=>y===0n)));
  assert(w.slice(2).some(x=>x.some(y=>y!==0n))); // Packet is not physical state.
 }
}
// Independent exact rational recurrence, used only as an oracle.
const abs=x=>x<0n?-x:x;
function gcd(a,b){a=abs(a);b=abs(b);while(b!==0n)[a,b]=[b,a%b];return a;}
function rat(n,d=1n){assert(d>0n);const g=gcd(n,d);return [n/g,d/g];}
const radd=([a,b],[c,d])=>rat(a*d+b*c,b*d);
const rneg=([a,b])=>[-a,b], rsub=(a,b)=>radd(a,rneg(b));
const rscale=([a,b],k)=>rat(a*k,b), rdiv=([a,b],k)=>rat(a,b*k);
const rmul=([a,b],[c,d])=>rat(a*c,b*d);
function rstep([d,J]){
 const q=d.map((x,i)=>{
    const [n,k]=radd(rat(10000n),x);
    return radd(rdiv(rsub(x,rscale(J[i],3n)),6n),rmul(rmul(J[i],J[i]),rat(k,2n*n)));
 });
 const u=q.map((x,i)=>radd(x,J[i])), rest=d.map((x,i)=>rsub(rsub(x,q[i]),u[i]));
 const a=shift(u,-1),b=shift(q,1);
 return [d.map((_,i)=>radd(radd(a[i],rest[i]),b[i])),J.map((_,i)=>rsub(a[i],b[i]))];
}
function inv(a,p){const z=m(a,p);for(let x=1n;x<p;x++)if(m(x*z,p)===1n)return x;return null;}
const init=[v0.slice(0,3).map(x=>rat(x)),v0.slice(3).map(x=>rat(x))];
const h1=rstep(init), h2=rstep(h1), oracle=[init.flat(),h1.flat(),h2.flat()];
assert.deepEqual(h1.flat(),v1.map(x=>rat(x,6n)));
assert(h2.flat().every(x=>x[0]!==0n));
let unitLanes=[],refused=[],nonlinear=0;
for(const p of ps){
 let v=V(v0,p), history=[v], failed=false;
 const a6=inv(6n,p);
 if(a6===null){refused.push([String(p),"6"]);continue;}
 for(let t=0;t<2;t++){
   const d=v.slice(0,3),J=v.slice(3);
   const iq=d.map(x=>inv(2n*(10000n+x),p));
   if(iq.some(x=>x===null)){refused.push([String(p),"2*rho at step "+(t+1)]);failed=true;break;}
   const q=d.map((x,i)=>m((x-3n*J[i])*a6+J[i]*J[i]*iq[i],p));
   v=V(stream(d,J,q),p);history.push(v);
 }
 if(failed)continue;
 const w=packet(history,f(p),p), observation=readAt(w,f(p),p);
 for(let t=0;t<3;t++){
   const wanted=oracle[t].map(([a,b])=>{const x=inv(b,p);assert(x!==null);return m(a*x,p);});
   assert.deepEqual(observation[t],wanted);nonlinear+=wanted.length;
 }
 unitLanes.push(String(p));
}
assert(unitLanes.length>=3);
const format=xs=>xs.map(([a,b])=>a+"/"+b).join(", ");
console.log("exact linear packet coefficient reads:",linear);
console.log("independent unaltered f parity check through degree", H);
console.log("first-step original-scale state:",format(h1.flat()));
console.log("nonlinear step 2 exact density:",format(h2[0]));
console.log("nonlinear step 2 exact momentum:",format(h2[1]));
console.log("nonlinear coefficient reads:",nonlinear,"on unit lanes",unitLanes.join(","));
console.log("explicit nonunit refusals:",JSON.stringify(refused));

// Nonunit-safe local lift: the two-step fixture's denominator factors stay
// separate. Compute the cleared numerator by leave-one-out products per lane.
const af=[60003n,59997n,60000n], jnum=[1n,1n,-2n];
const bound=16n*60003n**2n, M=30030n,B=M+1n,A2=B*B,W=M*A2;
assert(W>2n*bound);
function liftPacket(p){
 const g=jnum.map((x,i)=>m(x*x*af[(i+1)%3]*af[(i+2)%3],p));
 const u2=V([...add(add(shift(g,-1),shift(g,1)),mul(-2n,g)),...sub(shift(g,-1),shift(g,1))],p);
 // Degree-dependent exact denominator tags are 1, 6, and 12*product(af).
 const ff=f(p),w=packet([V(v0,p),V(v1,p),u2],ff,p);
 if(p===M)assert(w[2].some((x,i)=>x!==u2[i]));
 return readAt(w,ff,p)[2];
}
const rr=liftPacket(M),ss=liftPacket(A2);
for(const p of ps.slice(0,6))assert.deepEqual(V(rr,p),liftPacket(p));
const nums=rr.map((r,i)=>{
 const k=m((r-ss[i])*(1n+B),A2), n=r+M*k, signed=2n*n>W?n-W:n;
 assert(abs(signed)<=bound); return signed;
});
const denom=12n*af.reduce((a,x)=>a*x,1n);
assert.deepEqual(nums.map(n=>rat(n,denom)),h2.flat());
assert.deepEqual(V(nums,17n),liftPacket(17n)); // independent of reconstruction
console.log("nonunit-safe local factored lift matched six exact nonlinear values");
console.log("fixed-frame numerator bound",String(bound),"period",String(W));
