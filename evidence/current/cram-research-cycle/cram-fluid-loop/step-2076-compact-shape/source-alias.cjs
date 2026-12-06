'use strict';
const assert=require('node:assert/strict');

function direct(x,e,W,first){
 const p=11n,P=n=>p**BigInt(n),[D,J]=full(x), A=D.map(v=>10000n*P(e)+v),r=A.map(v=>val(v,p,W)),s=J.map(v=>val(v,p,W)), beta=first?0:Math.max(0,...r.map((v,i)=>v-2*s[i]));
 const H=first?0:Math.max(0,...r.map(v=>2*v-beta)); W-=H; assert.ok(W>0);
 const m=P(W), F=P(beta), h=inverse(2n,m),k=inverse(6n,m);
 const g=first?[0n,0n,0n]:r.map((v,i)=>{const z=P(v);assert.equal(F*J[i]*J[i]%z,0n);return mod((F*J[i]*J[i]/z)*inverse(2n*(A[i]/z),m),m)});
 const [i,j,l]=g,[u,v,z]=D,[a,b,c]=J;
 return {x:[F*h*(u+c-b)+j+l-2n*i,F*h*(v+a-c)+i+l-2n*j,F*k*(z-v)-F*h*a+l-j,F*k*(u-z)-F*h*b+i-l].map(t=>mod(t,m)), e:e+beta,W,r,s,g:[mod(i-l,m),mod(j-l,m)]};
}
const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m) {
  // All scored experiments are over a power of 11.
  x=mod(x,m);
  let u=1n;
  while(u<11n && x*u%11n!==1n)u++;
  assert.ok(u<11n);
  let q=11n;
  while(q<m){q=q*q; if(q>m)q=m; u=mod(u*(2n-x*u),q);}
  return u;
}
function val(x,p,w){
  if(x===0n)return w;
  let k=0;while(k<w&&x%p===0n){k++;x/=p}return k;
}
function full([d0,d1,j0,j1]){return [[d0,d1,-d0-d1],[j0,j1,-j0-j1]]}


function sourceAlias(cap,W,last){
 const P=n=>11n**BigInt(n), N=850,m=P(W), L=P(W-1);
 const h=P(cap)*inverse(1n+P(N),P(N))%P(N);
 let x=[1n,-1n,0n,0n],y=[1n+h,-1n,0n,0n],w=N,e=0;
 let A,B;
 for(let t=0;t<last;t++){
  A=direct(x,e,w,t===0);B=direct(y,e,w,t===0);
  assert.equal(A.e,B.e);assert.equal(A.W,B.W);
  assert.equal(A.r.join(),B.r.join());assert.equal(A.s.join(),B.s.join());
  [x,y,w,e]=[A.x,B.x,A.W,A.e];
 }
 const a=[...x,...A.g], b=[...y,...B.g];
 return {cap,W,last,e,delta:a.map((v,i)=>{const d=mod(b[i]-v,m);assert.equal(d%L,0n);return Number(d/L);})};
}
const out=[[256,6,2096],[394,144,2096],[257,6,2109],[395,144,2109]].map(a=>sourceAlias(...a));
console.log(JSON.stringify(out,null,2));
