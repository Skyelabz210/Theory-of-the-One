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
  pow(k){return this.p**BigInt(k)}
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

function run(cap,target,H){
 const p=11n, c=new Factored(p,cap,target);
 let q={x:[2n,-1n,0n,0n],e:0,w:1100}, depths={},maxR=0;
 for(let t=0;t<=H;t++){
   assert.equal(c.e,q.e);const read=p**BigInt(c.w);assert.deepEqual(c.fields(read),q.x.map(v=>mod(v,read)));
   if(t===H)break;
   const n=c.advance(), next=step(q,p);
   assert.equal(n.r,next.beta);assert.ok(!n.reason);
   assert.equal(n.g,refFlux(q,p,next.beta,p**BigInt(c.w)));
   if(n.r){depths[n.r]=(depths[n.r]||0)+1;maxR=Math.max(maxR,n.r);}
   assert.equal(c.w,cap-maxR);assert.equal(c.k,cap);
   q=next;
 }
 return {cap,target,steps:H,depths,scale:c.e,finalWidth:c.w,normalizedWidth:c.k,refWidth:q.w};
}
const out=[run(32,6,2400),run(48,12,2400)];


const lengths=[];
for(let d=1;d<=5;d++){
 const p=11n, m=p**BigInt(d), orbit=new Set();
 let x=0n;
 do{
  assert.ok(!orbit.has(x));orbit.add(x);assert.equal(x%p,0n);
  for(let i=0;i<3;i++){
   const A=mod(x*x-x,m); x=mod((A-1n)*inverse(A+1n,m),m);
  }
 }while(x!==0n);
 assert.equal(orbit.size,11**(d-1));lengths.push(orbit.size);
}

console.log(JSON.stringify({profiles:out,homogeneousReturnLengths:lengths},null,2));
