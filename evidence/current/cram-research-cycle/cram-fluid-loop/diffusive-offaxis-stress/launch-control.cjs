"use strict";
const assert=require("node:assert/strict");
// All returned amplitudes are divided by the common epsilon squared.
const a=[1,2], b=[2,1], ap=[2n,-1n], bp=[1n,-2n];
const qs=[[3,3],[-1,1],[1,0],[0,1],[2,0],[0,2],[4,0],[0,4]];
function run(N,p){
 const Q=p**3n,n=BigInt(N),d=N/2;
 const m=x=>(x%Q+Q)%Q;
 const inv=x=>{let a=m(x),b=Q,s=1n,t=0n;while(b){const k=a/b;[a,b]=[b,a-k*b];[s,t]=[t,s-k*t];}assert.equal(a,1n);return m(s);};
 const Z=()=>Array(d).fill(0n), C=x=>{const z=Z();z[0]=m(x);return z;};
 const sc=(x,a)=>x.map(y=>m(a*y));
 const plus=(x,y)=>x.map((v,i)=>m(v+y[i]));
 const mul=(x,y)=>{
  const z=Z();for(let i=0;i<d;i++)if(x[i])for(let j=0;j<d;j++)if(y[j]){
   const k=i+j;z[k%d]+=x[i]*y[j]*(k>=d?-1n:1n);
  }return z.map(m);
 };
 const z=t=>{t=(t%N+N)%N;const w=Z();w[t%d]=t<d?1n:Q-1n;return w;};
 const co=t=>sc(plus(z(t),z(-t)),inv(2n));
 const sin=t=>sc(mul(plus(z(t),sc(z(-t),-1n)),z(N/4)),-inv(2n));
 const uv=(x,y,s)=>ap.map((v,i)=>plus(sc(sin(a[0]*x+a[1]*y),v),sc(sin(b[0]*x+b[1]*y),s*bp[i])));
 const reads=[];
 for(const s of [1n,-1n])for(let u=0;u<qs.length;u++){
  const [i,j]=qs[u],qx=BigInt(i),qy=BigInt(j);
  let sum=Z(), diag=Z();
  for(let x=0;x<N;x++)for(let y=0;y<N;y++){
   const [U,V]=uv(x,y,s), c=co(i*x+j*y), Uq=sc(U,qx), Vq=sc(V,qy), qv=plus(Uq,Vq);
   sum=plus(sum,mul(mul(qv,qv),c));
   diag=plus(diag,mul(plus(mul(Uq,Uq),mul(Vq,Vq)),c));
  }
  // Exclude the axial Nyquist probe on the smallest grid. The ordinary
  // two-sided cosine convention is only used for distinct ±q.
  if(N===8&&(i===4||j===4))continue;
  const fac=-2n*inv(n*n*(qx*qx+qy*qy));
  const read=sc(sum,fac),noCross=sc(diag,fac);
  const exact=u===0?-s*inv(2n):u===1?-9n*s*inv(2n):0n;
  const omit=u===0?2n*s:u===1?-2n*s:0n;
  assert.deepEqual(read,C(exact));assert.deepEqual(noCross,C(omit));
  reads.push({sign:String(s),q:[i,j],actual:String(read[0]),withoutCross:String(noCross[0])});
 }
 return {N,p:String(p),modulus:String(Q),reads};
}
console.log(JSON.stringify([8,16,32].flatMap(N=>[11n,17n].map(p=>run(N,p)))));
