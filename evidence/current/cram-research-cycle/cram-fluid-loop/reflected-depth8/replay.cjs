'use strict';
const assert = require('node:assert/strict');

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



class Factored {
  constructor(p,cap,target){
    Object.assign(this,{p,cap,target,t:0,e:0,w:cap,k:cap,a:1n,X:1n,J:0n});
  }
  pow(k){return this.p===11n?pow(k):this.p**BigInt(k)}
  fields(m){
    const x=mod(this.a*this.X,m), j=mod(this.a*this.J,m);
    return [mod(2n*x,m),mod(-x,m),0n,j];
  }
  plan(){
    if(this.t===0)return {r:0,initial:true,w1:this.w,k1:this.k};
    const {p,k,w,X,J,e,a}=this, N=this.pow(k);
    assert.ok(e+w>=k);
    const L=this.pow(Math.max(0,k-e));
    const lambda=L===1n?0n:this.pow(e)*mod(10000n*inverse(a,L),L);
    const R=mod(lambda-X,N);
    const r=val(R,p,k);
    if(r===k)return {r,R,reason:'valuation unresolved'};
    if(r && J%p===0n)return {r,R,reason:'nonunit momentum at density pole'};
    const w1=r?Math.min(w,k-r):w;
    const k1=k;
    return {r,R,w1,k1,reason:w1<this.target?'target below capacity gate':null};
  }
  advance(){
    const q=this.plan();if(q.reason)return q;
    const {r,R,w1,k1}=q, {a,X,J}=this;
    if(q.initial){this.X=inverse(2n,this.pow(this.k));this.J=this.X;this.t++;return {...q,g:0n};}
    if(r===0){
      const N=this.pow(this.k), h=inverse(2n,N), F=mod(J*J*inverse(2n*R,N),N);
      const S=mod(h*(X-J),N);
      this.X=mod(S+F,N);this.J=mod(S-F,N);this.t++;
      return {...q,g:mod(a*F,this.pow(w1))};
    }
    const M=this.pow(w1), B=this.pow(r), N=this.pow(k1), L=this.pow(k1-r);
    const F=mod(inverse(2n,L)*B*(X-J)+J*J*inverse(2n*(R/B),L),L);
    const invF=inverse(F,L);
    const g=mod(a*J*J*inverse(2n*(R/B),M),M);
    this.a=mod(a*F,M);this.X=1n;this.J=mod(-1n+B*mod((X-J)*invF,L),N);
    const newE=this.e+r;
    this.e=newE;this.w=w1;this.k=k1;this.t++;
    return {...q,g};
  }
}
function refFlux(q,p,beta,m){
  const [d,j]=full(q.x), R=10000n*p**BigInt(q.e)+d[1];
  const r=val(R,p,q.w), factor=p**BigInt(r), num=p**BigInt(beta)*j[1]**2n;
  assert.equal(num%factor,0n);
  return mod(num/factor*inverse(2n*(R/factor),m),m);
}



const p=11n, powers=Array.from({length:24},(_,i)=>11n**BigInt(i)), pow=n=>powers[n]??p**BigInt(n);
function conv(a,b,L,m=0n) {
 const c=Array(L).fill(0n);
 for(let i=0;i<a.length&&i<L;i++) if(a[i]) for(let j=0;j<b.length&&i+j<L;j++) if(b[j]) c[i+j]+=a[i]*b[j];
 return m?c.map(z=>mod(z,m)):c;
}
function homPhi(a,b) {
 const L=2*Math.max(a.length,b.length)-1;
 const aa=conv(a,a,L),ab=conv(a,b,L),bb=conv(b,b,L);
 return [aa.map((z,i)=>z-ab[i]-bb[i]),aa.map((z,i)=>z-ab[i]+bb[i])];
}
const [A,B]=homPhi(...homPhi(...homPhi([0n,1n],[1n])));
function phaseMap(K) {
 const M=K-1, L=M+1, ring=pow(M);
 const a=Array.from({length:L},(_,i)=>mod(i===0?(A[0]/p):(A[i]??0n)*pow(i-1),ring));
 assert.equal(A[0]%p,0n);
 const b=Array.from({length:L},(_,i)=>mod((B[i]??0n)*pow(i),ring));
 const bb=[inverse(b[0],ring)];
 for(let i=1;i<L;i++) {
   let x=0n;
   for(let k=1;k<=i;k++)x+=b[k]*bb[i-k];
   bb.push(mod(-bb[0]*x,ring));
 }
 const f=conv(a,bb,L,ring), ladder=[f];
 assert.equal(f[0]%p,mod(-inverse(7n,p),p));assert.equal(f[1]%p,1n);
 function compose(a,b) {
   let c=Array(L).fill(0n);
   for(let i=L-1;i>=0;i--){
      c=conv(c,b,L,ring);c[0]=mod(c[0]+a[i],ring);
   }
   for(let i=2;i<L;i++)assert.equal(c[i]%pow(i-1),0n);
   return c;
 }
 for(let t=2n;t<ring;t*=2n)ladder.push(compose(ladder.at(-1),ladder.at(-1)));
 function get(y,n) {
   n=mod(n,ring);
   let i=0;
   while(n) {
      if(n&1n){
         let z=0n;
         for(let k=L-1;k>=0;k--)z=mod(z*y+ladder[i][k],ring);
         y=z;
      }
      n>>=1n;i++;
   }
   return y;
 }
 function derivative(y,n) {
   n=mod(n,ring);let i=0,d=1n;
   while(n){
     if(n&1n){
       let value=0n, deriv=0n;
       for(let k=L-1;k>=0;k--){deriv=mod(deriv*y+value,ring);value=mod(value*y+ladder[i][k],ring);}
       y=value;d=mod(d*deriv,ring);
     }
     n>>=1n;i++;
   }
   return d;
 }
 return {get,derivative,ring,coeffSlots:ladder.length*L,coeffDigits:M,levels:ladder.length};
}
function next(u,v,M){
 const D=mod(v-u,M),F=mod((u-1n)*D-1n,M),I=inverse(F,M);
 return [mod(1n+2n*I,M),mod(2n*v*D*I,M),D,F];
}

function affineLookup(K,W,anchorY,R) {
 const clock=phaseMap(K), m=pow(W);
 const rows=[];
 let n=0n;
 for(let r=1;r<=R+1;r++){
  const stride=pow(r-1);
  if(r>1){
   let candidates=[];
   for(let d=0n;d<p;d++){
    const s=n+d*pow(r-2);
    if(clock.get(anchorY,s)%stride===0n)candidates.push(s);
   }
   assert.equal(candidates.length,1);
   n=candidates[0];
  }
  if(r>=4){
   const y=clock.get(anchorY,n);
   assert.equal(y%stride,0n);
   const z=clock.get(0n,stride);
   const row={r,n,stride};
   if(r<=R){
    assert.equal(z%stride,0n);
    row.y=mod(y/stride,m); row.A=mod(z/stride,m);
   }
   rows.push(row);
  }
 }
 return rows;
}
function affineRun(H,R){
 const W=4,K=W+R,S=W+3,M=pow(K),s=pow(S),m=pow(W);
 let boot=[1n,mod(20000n,M)],u=1n,v=mod(20000n,s),j=inverse(2n,m),scale=0,anchor=null,rows=null;
 let ref=new Factored(p,13,W);ref.advance();
 let lowRef=new Factored(p,S,W);lowRef.advance();
 let hiChecks=0,loChecks=0,firstOldRefusal=null, high=[],counts={},sf=null,depthFirst={};
 for(let t=1;t<=H;t++){
  let r,dn;
  const [u1,v1,D,F]=next(u,v,s);
  if(anchor===null&&scale>=K&&boot[0]%p===0n){
   assert.equal(boot[1],0n);
   anchor={t,y:boot[0]/p,e:scale};
   rows=affineLookup(K,W,anchor.y,R);
   const clock=phaseMap(K), stride=pow(3), m5=pow(R), at=rows[0].n;
   const y0=clock.get(anchor.y,at), alphaNum=clock.get(0n,stride);
   assert.equal(y0%stride,0n);assert.equal(alphaNum%stride,0n);
   sf={at,z0:mod(y0/stride,m5),A:mod(alphaNum/stride,m5),B:mod(clock.derivative(0n,stride),m5)};
   assert.equal(mod(sf.B-1n,pow(4)),0n);
   boot=null;
  }
  if(boot){
   const [U,V,d]=next(...boot,M);
   r=val(d,p,K);dn=mod(d/pow(r),m);boot=[U,V];
  } else if(D%pow(4)===0n) {
   assert.equal((t-anchor.t)%3,0);
   const n=BigInt((t-anchor.t)/3);
   assert.equal(mod(n-sf.at,pow(3)),0n);
   const L=(n-sf.at)/pow(3), m5=pow(R);
   const Z=mod(sf.z0+L*sf.A+(sf.B-1n)*(L*sf.z0+(L*(L-1n)/2n)*sf.A),m5);
   r=Math.min(R+1,4+val(Z,p,R));assert.equal(rows.filter(a=>mod(n-a.n,a.stride)===0n).at(-1).r,r);
   if(r>=5){assert.equal(mod(L,p),5n);assert.equal(mod(sf.z0,p),7n);assert.equal(mod(sf.A,p),3n);}
   if(r>R){
      const z=ref.advance();assert.ok(!z.reason);assert.equal(z.r,r);
      const witness=[mod(z.g,m),mod(2n*z.g,m)];assert.notEqual(witness[0]%p,witness[1]%p);
      return {W,S,certifiedThroughInput:t-1,certifiedThroughOutput:t,firstRefusedOutput:t+1,firstRefusedDepth:r,oldRefusal:firstOldRefusal,loChecks,hiChecks,counts,high,depthFirst,scale,firstRefusedReferencePressure:String(witness[0]),affine:Object.fromEntries(Object.entries(sf).map(([k,v])=>[k,String(v)])),anchor:{...anchor,y:String(anchor.y)},rows:rows.map(Z=>Object.fromEntries(Object.entries(Z).map(([k,v])=>[k,typeof v==='bigint'?String(v):v])))};
   }
   dn=mod(-(Z/pow(r-4)),m);assert.notEqual(dn%p,0n);
   hiChecks++;if(high.length<14)high.push({input:t,r,unit:String(dn)});
  } else {
   r=val(D,p,S);assert.ok(r<4);
   dn=mod(D/pow(r),m);loChecks++;
  }
  counts[r]=(counts[r]??0)+1;
  const g=mod(j*inverse(2n*dn,m),m), j1=mod(g*F,m), x1=mod(u1*j1,m);
  if(r>=4 && !depthFirst[r])depthFirst[r]={input:t,output:t+1,unit:String(dn),pressure:String(g),field:[mod(2n*x1,m),mod(-x1,m),0n,j1].map(String)};
  const z=ref.advance();
  assert.ok(!z.reason);assert.equal(z.r,r);
  assert.equal(g,mod(z.g,m));assert.deepEqual([mod(2n*x1,m),mod(-x1,m),0n,j1],ref.fields(m));
  if(firstOldRefusal===null){
   const old=lowRef.advance();if(old.reason)firstOldRefusal=t+1;
  }
  [u,v,j]=[u1,v1,j1];scale+=r;assert.equal(scale,ref.e);
 }
 const threshold=rows.at(-1);
 assert.equal(depthFirst[8].input,9113582);assert.equal(depthFirst[8].unit,'13259');assert.equal(depthFirst[8].pressure,'108');
 assert.equal(loChecks+hiChecks+anchor.t-1,H); assert.equal(Object.values(counts).reduce((a,b)=>a+b,0),H);assert.equal(anchor.t+3*Number(threshold.n),301421147);
 return {certifiedThroughOutput:H+1,certifiedThroughInput:H,firstRefusedOutput:null,stop:'bounded horizon',W,S,K,oldRefusal:firstOldRefusal,nextDepthClockInput:anchor.t+3*Number(threshold.n),loChecks,hiChecks,counts,depthFirst,high,scale,
  affine:Object.fromEntries(Object.entries(sf).map(([k,v])=>[k,String(v)])),anchor:{...anchor,y:String(anchor.y)},rows:rows.map(Z=>Object.fromEntries(Object.entries(Z).map(([k,v])=>[k,typeof v==='bigint'?String(v):v])))};
}
const out=[affineRun(9120000,8)];
console.log(JSON.stringify(out,null,2));
