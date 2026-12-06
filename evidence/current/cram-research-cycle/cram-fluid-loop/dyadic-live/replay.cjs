
const assert=require("node:assert/strict"), b=10000n,H=256;
const m=(x,p)=>(x%p+p)%p, abs=x=>x<0n?-x:x;
function gcd(a,b){a=abs(a);while(b!==0n)[a,b]=[b,a%b];return a;}
function R(a,b=1n){assert(b>0n);const g=gcd(a,b);return [a/g,b/g];}
const plus=([a,b],[c,d])=>R(a*d+b*c,b*d),times=([a,b],[c,d])=>R(a*c,b*d),
div=([a,b],[c,d])=>R(a*d,b*c),sub=(x,[a,b])=>plus(x,[-a,b]);
const S=(a,i)=>a[(i+a.length)%a.length];
function ref(u){
 const cs=u.map(([d,j])=>{
  const q=plus(div(sub(d,times(R(3n),j)),R(6n)),div(times(j,j),times(R(2n),plus(R(b),d))));
  return [q,plus(q,j),sub(sub(d,q),plus(q,j))];
 });
 return u.map((_,i)=>{
  const l=S(cs,i-1)[1],r=S(cs,i+1)[0];
  return [plus(plus(l,r),cs[i][2]),sub(l,r)];
 });
}
function inv(x,p){let a=m(x,p),b=p,u=1n,v=0n;while(b!==0n){const q=a/b;[a,b]=[b,a%b];[u,v]=[v,u-q*v];}assert.equal(a,1n);return m(u,p);}
function coeffs(p) {
 const row=Array(H+1).fill(0n),out=row.slice();row[0]=1n;
 for(let n=0;n*n<=H;n++){
  if(n)for(let repeat=0;repeat<2;repeat++)for(let i=n;i<=H;i++)row[i]=m(row[i]-row[i-n],p);
  for(let i=n*n;i<=H;i++)out[i]=m(out[i]+row[i-n*n],p);
 }
 return out;
}
function fixture(n){
 if(n===3)return [1n,-1n,0n].map(d=>[R(d),R(0n)]);
 return Array.from({length:n},(_,i)=>[R(BigInt(2*(n/2-Math.abs(i-n/2))),BigInt(n/2)),R(0n)]);
}
const start=fixture(3),oracle=[start];
for(let t=1;t<=6;t++)oracle.push(ref(oracle[t-1]));
const bits=x=>x.toString(2).length,den=u=>u.flat().reduce((l,x)=>l*x[1]/gcd(l,x[1]),1n);
console.log("three-plane reduced common denominator bits:",oracle.map(u=>bits(den(u))).join(","));
const check=(u,mass)=>{
 assert.deepEqual(u.reduce((s,x)=>plus(s,x[0]),R(0n)),mass);
 assert.deepEqual(u.reduce((s,x)=>plus(s,x[1]),R(0n)),R(0n));assert(u.every(x=>plus(x[0],R(b))[0]>0n));
};
oracle.forEach(u=>check(u,R(0n)));
// Homogeneous transport retains [rho numerator, J numerator, denominator].
// No full integer state, scalar reconstruction, or denominator inversions in the transport.
function homog(u,p){
 const v=x=>m(x,p), groups=u.map(([a,j,d])=>{
  const q=v(a*(a-b*d-3n*j)+3n*j*j), J=v(6n*a*j), rho=v(6n*a*(a-b*d));
  return [q,v(q+J),v(rho-2n*q-J),v(6n*a*d)];
 });
 return u.map((_,i)=>{
  const L=S(groups,i-1),C=groups[i],R=S(groups,i+1),d=v(L[3]*C[3]*R[3]);
  const l=v(L[1]*C[3]*R[3]),r=v(R[0]*L[3]*C[3]),s=v(C[2]*L[3]*R[3]);
  return [v(l+r+s+b*d),v(l-r),d];
 });
}
const proj=(xs,t,decoded,f,p,sgn)=>xs.map((cell,i)=>cell.map((x,j)=>{
 for(let h=1;h<=t;h++)x+=sgn*f[h]*decoded[t-h][i][j];
 return m(x,p);
}));
for(const n of [3,8,16,32]){
 const initial=fixture(n),T=n===3?6:n/8, refs=n===3?oracle:[initial];
 const mass=initial.reduce((s,x)=>plus(s,x[0]),R(0n));
 if(n!==3)for(let t=1;t<=T;t++)refs.push(ref(refs[t-1]));
 refs.forEach(u=>check(u,mass));
 const states=[];
 for(const p of [2n,3n,5n,7n,11n,13n,17n,19n,65519n,65521n]){
  const f=coeffs(p),decoded=[];
  let x=initial.map(([[d,s]])=>[m(b*s+d,p),0n,m(s,p)]),zero=null,nonunit=null,count=0;
  for(let t=0;t<=T;t++){
   decoded[t]=proj(proj(x,t,decoded,f,p,1n),t,decoded,f,p,-1n);
   assert.deepEqual(decoded[t],x);
   x.forEach(([a,j,d],i)=>{
    if(d===0n){nonunit??=[t,i];if(a===0n&&j===0n)zero??=[t,i];return;}
    const reference=[plus(refs[t][i][0],R(b)),refs[t][i][1]];
    [a,j].forEach((v,k)=>{const [num,dd]=reference[k];assert.equal(m(num*inv(dd,p),p),m(v*inv(d,p),p));if(t)count++;});
   });
   if(t<T)x=homog(decoded[t],p);
  }
  states.push([String(p),nonunit,zero,count]);
 }
 console.log("grid",n,"steps",T,"reduced common den bits",bits(den(refs[T])),"lane nonunit/zero/unit-coordinate reads:",JSON.stringify(states));
}
let pattern=0,read=0;
for(let k=2;k<=12;k++){
 const p=2n**BigInt(k),f=coeffs(p),decoded=[];
 const readRef=(t,e)=>oracle[t].map(c=>c.map(([a,d])=>{const [n,w]=R(a*2n**e,d);return m(n*inv(w,p),p);}));
 let x=readRef(2,5n);
 for(let t=0;t<=H;t++){
  decoded[t]=proj(proj(x,t,decoded,f,p,1n),t,decoded,f,p,-1n);
  assert.deepEqual(decoded[t],x);const d=x.map(v=>v[0]),J=x.map(v=>v[1]);
  const e=BigInt(t+5),B=e>=BigInt(k)?0n:m(b*2n**e,p);
  if(t<=4){assert.deepEqual(x,readRef(t+2,e));read+=6;}
  assert(d[0]%2n===1n&&d[1]%2n===1n&&d[2]%4n===2n);
  assert(J[0]%2n===1n&&J[1]%2n===1n&&J[2]%4n===0n);
  assert.equal(m(d[0]+d[1]+d[2],p),0n);assert.equal(m(J[0]+J[1]+J[2],p),0n);pattern++;
  const Q=d.map((d,i)=>{
   const l=(d-3n*J[i])*inv(3n,p);
   if(i!==2)return m(l+J[i]**2n*inv(B+d,p),p);
   if(k<=3)return m(l,p);
   return m(l+8n*(J[i]/4n)**2n*inv(m(B+d,p)/2n,p),p);
  });
  x=x.map((_,i)=>[m(2n*d[i]+2n*(S(J,i-1)-J[i])+S(Q,i-1)+S(Q,i+1)-2n*Q[i],p),
         m(2n*S(J,i-1)+S(Q,i-1)-S(Q,i+1),p)]);
 }
}
console.log("dyadic fixed-window pattern checks and independent rational coordinate reads:",pattern,read);

const final=oracle[6], D=den(final);
const tested=[30030n,30031n**2n,2n**12n,3n**5n,17n,19n,65519n,65521n];
const L=tested.reduce((a,x)=>a*x/gcd(a,x),1n);
assert(L*10000n<D);
const nums=final.map(c=>c.map(([n,d])=>n*(D/d)));
const other=nums.map((c,i)=>[c[0]+(i===0?L:i===1?-L:0n),c[1]]);
assert(other[0][0]!==nums[0][0]);check(other.map(c=>c.map(x=>R(x,D))),R(0n));
for(const p of tested)assert.deepEqual(nums.map(c=>c.map(x=>m(x,p))),other.map(c=>c.map(x=>m(x,p))));
console.log("fixed-frame positive same-mass alias at step 6: observation-period bits",bits(L));
